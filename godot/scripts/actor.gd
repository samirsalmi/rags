# Anything that walks around and is drawn from chars.png.
#
# One sprite sheet for every person in the game: 8 rows (one per variant),
# each 4 directions x 4 frames of 16x24. Left is the right-facing frames
# drawn mirrored, which is why there are 4 directions and not 5.
#
# Position is kept in TILES in `tile_pos`, and pushed to the node's pixel
# `position` every frame. Keeping the logic in tiles is what lets the tuning
# numbers stay readable.

class_name Actor
extends Node2D

const FRAME_W := 16
const FRAME_H := 24
## Walk cycle: contact, pass, contact, pass. Frame 0 is standing still.
const WALK_FRAMES := [1, 0, 3, 0]

@export var variant := "rags_up"

var tile_pos := Vector2.ZERO
var facing := "down"
var anim_time := 0.0
var is_moving := false

var _sheet: Texture2D


func _ready() -> void:
	_sheet = load("res://assets/sprites/chars.png")
	z_as_relative = false


func _process(_delta: float) -> void:
	position = MapData.to_px(tile_pos).round()
	# Characters further down the screen are nearer the camera, so they draw
	# over the ones behind them. y_sort on the parent uses this.
	z_index = 0
	queue_redraw()


## Which of the 4 directions a movement vector points in.
static func dir_from(v: Vector2) -> String:
	if absf(v.x) > absf(v.y):
		return "left" if v.x < 0.0 else "right"
	return "up" if v.y < 0.0 else "down"


func _current_frame() -> int:
	if not is_moving:
		return 0
	return WALK_FRAMES[int(anim_time) % WALK_FRAMES.size()]


func _draw() -> void:
	if _sheet == null:
		return
	var row := MapData.VARIANTS.find(variant)
	if row < 0:
		row = 0
	var dir_col := {"down": 0, "up": 1, "right": 2, "left": 2}.get(facing, 0) as int
	var col: int = dir_col * 4 + _current_frame()

	var src := Rect2(col * FRAME_W, row * FRAME_H, FRAME_W, FRAME_H)
	# The sprite is drawn so the feet sit on the node's origin.
	var dest := Rect2(-FRAME_W / 2.0, -(FRAME_H - 1.0), FRAME_W, FRAME_H)

	# A soft blob of shadow, so people read as standing on the ground.
	draw_rect(Rect2(-5, -1, 10, 2), Color(0.094, 0.078, 0.145, 0.35))

	if facing == "left":
		# Mirror horizontally by flipping the transform around the origin.
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1.0, 1.0))
		draw_texture_rect_region(_sheet, Rect2(-dest.position.x - dest.size.x, dest.position.y, dest.size.x, dest.size.y), src)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	else:
		draw_texture_rect_region(_sheet, dest, src)


## Walk along a list of tile waypoints. Returns true when the route is spent.
## Shared by guards going to investigate and by townsfolk wandering.
func follow_route(route: Array[Vector2], speed: float, delta: float) -> bool:
	if route.is_empty():
		is_moving = false
		return true
	var target: Vector2 = route[0]
	var to_target := target - tile_pos
	var dist := to_target.length()
	if dist < 0.08:
		route.pop_front()
		return route.is_empty()
	var step: float = minf(dist, speed * delta)
	tile_pos += to_target / dist * step
	facing = dir_from(to_target)
	is_moving = true
	anim_time += delta * 7.0
	return false
