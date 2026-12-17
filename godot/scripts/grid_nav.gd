# Walking and route-finding on the tile grid.
#
# Collision is done by hand against MapData.SOLID rather than by Godot's
# physics. That is a deliberate choice for the scaffold: it is exactly what the
# prototype does, so the two builds move identically and can be compared while
# the demo is being tuned. Once the real tile art lands, this gets replaced by
# a TileMapLayer with collision and CharacterBody2D.move_and_slide().

class_name GridNav
extends RefCounted

## The four tiles you can step to. Typed so the loops over it stay typed.
const NEIGHBOURS: Array[Vector2i] = [
	Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1),
]
## Those four plus the diagonals, for finding a spot beside a blocked target.
const NEIGHBOURS_8: Array[Vector2i] = [
	Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1),
	Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1),
]

## Half-width of a character's footprint, in tiles.
const HALF_W := 0.28
## How far above the feet the body reaches, for collision.
const BODY_TOP := 0.3

## Can a character stand centred on this point without clipping a wall?
static func is_free(p: Vector2) -> bool:
	var l := int(floor(p.x - HALF_W))
	var r := int(floor(p.x + HALF_W))
	var t := int(floor(p.y - BODY_TOP))
	var b := int(floor(p.y - 0.02))
	return not (
		MapData.is_solid(l, t) or MapData.is_solid(r, t)
		or MapData.is_solid(l, b) or MapData.is_solid(r, b)
	)

## Move from `from` by `delta`, sliding along walls rather than stopping dead.
## Each axis is tried separately, which is what gives the sliding.
static func move_with_walls(from: Vector2, delta: Vector2) -> Vector2:
	var out := from
	var try_x := Vector2(out.x + delta.x, out.y)
	if is_free(try_x):
		out = try_x
	var try_y := Vector2(out.x, out.y + delta.y)
	if is_free(try_y):
		out = try_y
	return out

## Breadth-first search across walkable tiles. Returns a list of waypoints in
## tile coordinates, or an empty array if there is no way through.
##
## BFS rather than A* on purpose: the map is 30x18, so the whole grid is 540
## tiles and the search is instant. A* would be more code for no gain. If the
## towns in milestone 5 get much bigger, revisit this.
static func find_path(from: Vector2, to: Vector2) -> Array[Vector2]:
	var sx := int(floor(from.x))
	var sy := int(floor(from.y - 0.1))
	var tx := int(floor(to.x))
	var ty := int(floor(to.y - 0.1))

	# If the target itself is a wall (a guard investigating a chest, say), aim
	# for the first walkable tile beside it instead.
	if MapData.is_solid(tx, ty):
		var found := false
		for off: Vector2i in NEIGHBOURS_8:
			if not MapData.is_solid(tx + off.x, ty + off.y):
				tx += off.x
				ty += off.y
				found = true
				break
		if not found:
			return []

	var key := func(x: int, y: int) -> int: return y * MapData.WIDTH + x
	var start_k: int = key.call(sx, sy)
	var goal_k: int = key.call(tx, ty)

	var came_from := {start_k: -1}
	var queue: Array[Vector2i] = [Vector2i(sx, sy)]
	var head := 0
	while head < queue.size():
		var cur := queue[head]
		head += 1
		if cur.x == tx and cur.y == ty:
			break
		for off: Vector2i in NEIGHBOURS:
			var nx: int = cur.x + off.x
			var ny: int = cur.y + off.y
			var nk: int = key.call(nx, ny)
			if not MapData.is_solid(nx, ny) and not came_from.has(nk):
				came_from[nk] = key.call(cur.x, cur.y)
				queue.append(Vector2i(nx, ny))

	if not came_from.has(goal_k):
		return []

	var out: Array[Vector2] = []
	var c: int = goal_k
	while c != -1 and c != start_k:
		out.append(Vector2(c % MapData.WIDTH + 0.5, floor(c / float(MapData.WIDTH)) + 0.7))
		c = came_from[c]
	out.reverse()
	return out

## Is there a clear line between two points, or does a wall interrupt it?
## Stepped rather than analytic: close enough at this tile size, and cheap.
static func has_line_of_sight(from: Vector2, to: Vector2) -> bool:
	var dist := from.distance_to(to)
	var steps := int(ceil(dist / 0.2))
	for i in range(1, steps):
		var p := from.lerp(to, float(i) / float(steps))
		if MapData.is_solid(int(floor(p.x)), int(floor(p.y))):
			return false
	return true
