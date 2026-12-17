# Draws the things that are not people: the street, the vision cones, the
# chest and coat, a thrown pebble, and the suspicion meter.
#
# Kept apart from game.gd so the game script stays about rules and this one
# stays about pixels. It reads the game state; it never changes it.

class_name WorldOverlay
extends Node2D

## How many rays make up the edge of a cone. 12 is enough that the edge
## reads as straight at this tile size.
const CONE_RAYS := 12

var game: Node = null

var _items_sheet: Texture2D


func _ready() -> void:
	_items_sheet = load("res://assets/sprites/items.png")


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if game == null:
		return
	_draw_cones()
	_draw_items()
	_draw_pebble()
	_draw_suspicion()


## Each cone is a fan of rays, each stopped by the first wall it meets, so the
## cone visibly cuts off at corners. That is the main way the player reads
## where it is safe to stand.
func _draw_cones() -> void:
	for guard in game.guards:
		var eye: Vector2 = guard.tile_pos - Vector2(0.0, 0.6)
		var points := PackedVector2Array()
		points.append(MapData.to_px(eye))
		for i in range(CONE_RAYS + 1):
			var t := float(i) / float(CONE_RAYS)
			var angle: float = guard.face_angle - Tuning.VISION_HALF_ANGLE + 2.0 * Tuning.VISION_HALF_ANGLE * t
			var dir := Vector2.RIGHT.rotated(angle)
			var dist := 0.2
			while dist < game.vision_range:
				var p := eye + dir * dist
				if MapData.is_solid(int(floor(p.x)), int(floor(p.y))):
					break
				dist += 0.15
			points.append(MapData.to_px(eye + dir * dist))
		var colour := (
			Color(0.894, 0.231, 0.267, 0.32) if guard.sees_player
			else Color(0.996, 0.906, 0.380, 0.17)
		)
		draw_colored_polygon(points, colour)


func _draw_items() -> void:
	var chest_key := "chest_open" if game.player.has_deed else "chest"
	_blit(chest_key, Vector2(MapData.CHEST.x * MapData.TILE, MapData.CHEST.y * MapData.TILE + 4))
	if not game.player.owns_worker_coat:
		var bob := sin(game.elapsed * 3.0)
		_blit("outfit", MapData.to_px(MapData.COAT) - Vector2(6, 6 - bob))


func _draw_pebble() -> void:
	if not game.pebble_active:
		return
	var t: float = game.pebble_t
	var pos: Vector2 = game.pebble_from.lerp(game.pebble_to, t)
	# A little arc, so it reads as thrown rather than slid.
	pos.y -= sin(t * PI) * 1.2
	_blit("pebble", MapData.to_px(pos) - Vector2(2, 2))


func _blit(key: String, at: Vector2) -> void:
	if _items_sheet == null or not MapData.ITEMS.has(key):
		return
	var src: Rect2 = MapData.ITEMS[key]
	draw_texture_rect_region(_items_sheet, Rect2(at.round(), src.size), src)


## A small bar over Bram's head, plus the reason he is being looked at.
## Telling the player *why* is what stops the stealth feeling arbitrary.
func _draw_suspicion() -> void:
	if game.suspicion <= 0.01:
		return
	var head := MapData.to_px(game.player.tile_pos) + Vector2(-9, -30)
	draw_rect(Rect2(head, Vector2(18, 4)), Color("#181425"))
	var fill := Color("#e43b44") if game.suspicion > 0.6 else Color("#fee761")
	draw_rect(Rect2(head + Vector2.ONE, Vector2(round(16.0 * game.suspicion), 2)), fill)

	var reason: String = game.suspicion_reason
	if reason != "" and game.reason_timer > 0.0:
		var font := ThemeDB.fallback_font
		var at := MapData.to_px(game.player.tile_pos) + Vector2(0, -33)
		var w := font.get_string_size(reason, HORIZONTAL_ALIGNMENT_LEFT, -1, 5).x
		at.x -= w / 2.0
		draw_string(font, at + Vector2(1, 1), reason, HORIZONTAL_ALIGNMENT_LEFT, -1, 5, Color("#181425"))
		draw_string(font, at, reason, HORIZONTAL_ALIGNMENT_LEFT, -1, 5, Color("#fee761"))
