# The one street, carried over unchanged from the browser prototype.
#
# Positions are in TILES, not pixels. A whole number is a tile corner; the
# characters stand on x.5 (middle of the tile) and y.7 (slightly below middle,
# so their feet sit right). Multiply by TILE for pixels.
#
# This is deliberately plain data. When the real tile art arrives, SOLID gets
# replaced by a TileMapLayer's collision and this file shrinks to the spawn
# points. Until then, keeping the grid here means the Godot build and the
# prototype behave identically, which makes them worth comparing.

class_name MapData
extends RefCounted

const TILE := 16
const WIDTH := 30
const HEIGHT := 18

## '1' is wall, '0' is walkable. 30 wide, 18 tall.
const SOLID := [
	"111111111111111111111111111111",
	"101010101010101001000001100001",
	"000000000000001001001000000001",
	"000000000000001000000000000001",
	"010000010000011001000010000101",
	"011111000111111001000000000001",
	"011111000111111001111111111111",
	"011111000111111101111111100000",
	"011111000111111001111111100000",
	"111111000111111001111111100000",
	"000000000000000000111111100001",
	"000000000000000000111111100001",
	"000000000000000000000000000001",
	"000000000000000000000010001001",
	"100000000000100000000000000001",
	"100000000000000000000000000111",
	"111111111111111111111111111111",
	"111111111111111111111111111111",
]

## Haystacks you can dive into.
const HIDE_SPOTS := [Vector2i(12, 14), Vector2i(26, 13), Vector2i(20, 2)]

## The merchant's yard. Being in here out of a worker's coat is what gets you
## looked at; everywhere else on this street, rags are unremarkable.
## x 17..28, y 1..5 inclusive.
const YARD := Rect2i(17, 1, 12, 5)

## The chest holding the forge deed. Solid, so you cannot walk onto it.
const CHEST := Vector2i(28, 2)
## The worker's coat on a washing line in the alley.
const COAT := Vector2(15.5, 3.4)
## Where Bram starts, and where the guards dump him when caught.
const START := Vector2(1.6, 12.9)
## Walk west past this x with the deed and you have won.
const EXIT_X := 0.95

## Rows of chars.png, in order. Each row is 4 directions x 4 frames of 16x24.
const VARIANTS := [
	"rags_up", "rags_down", "worker_up", "worker_down",
	"guard", "folk_a", "folk_b", "folk_c",
]

## Source rects in items.png: x, y, width, height.
const ITEMS := {
	"outfit": Rect2(0, 0, 12, 8),
	"deed": Rect2(16, 0, 12, 9),
	"chest": Rect2(32, 0, 16, 10),
	"chest_open": Rect2(48, 0, 16, 10),
	"pebble": Rect2(64, 0, 4, 4),
}

## Guard patrol routes, in tiles. A route of one point means a posted guard
## who stands still and turns on the spot; LOOK_CYCLES holds its facings.
const GUARD_ROUTES := [
	[Vector2(3.5, 12.6), Vector2(13.5, 12.6)],
	[Vector2(16.0, 11.7)],
	[Vector2(18.6, 5.6), Vector2(26.5, 5.6), Vector2(26.5, 2.6), Vector2(21.5, 2.6)],
	[Vector2(19.5, 14.7), Vector2(27.5, 14.7), Vector2(27.5, 12.6), Vector2(19.5, 12.6)],
]

## Facings in radians for each posted guard, keyed by index into GUARD_ROUTES.
## The gate guard at index 1 sweeps south, west, south, east.
const LOOK_CYCLES := {
	1: [-PI / 2.0, PI, -PI / 2.0, 0.0],
}

## The grid as rows of ints, built once. CHEST is punched in as solid.
static var _solid_grid: Array = []

static func _build_grid() -> void:
	if not _solid_grid.is_empty():
		return
	for row in SOLID:
		var out := PackedByteArray()
		for ch in row:
			out.append(1 if ch == "1" else 0)
		_solid_grid.append(out)
	_solid_grid[CHEST.y][CHEST.x] = 1

## True for walls and for anything off the edge of the map.
static func is_solid(tx: int, ty: int) -> bool:
	_build_grid()
	if tx < 0 or ty < 0 or tx >= WIDTH or ty >= HEIGHT:
		return true
	return _solid_grid[ty][tx] == 1

## Is this point (in tiles) inside the merchant's yard? The y is nudged up so
## the test uses the tile the feet are standing on, not the one below.
static func in_yard(p: Vector2) -> bool:
	return YARD.has_point(Vector2i(int(floor(p.x)), int(floor(p.y - 0.1))))

## Every walkable tile in the lower street, used to wander townsfolk around.
static func street_spots() -> Array[Vector2]:
	var out: Array[Vector2] = []
	for y in range(10, 16):
		for x in range(1, 29):
			if not is_solid(x, y):
				out.append(Vector2(x + 0.5, y + 0.7))
	return out

## Tiles to pixels.
static func to_px(tiles: Vector2) -> Vector2:
	return tiles * float(TILE)
