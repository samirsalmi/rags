# A person on an explorable map, positioned in PIXELS (the feet are the origin).
#
# Drawn either from chars.png (animated, 4 directions) or from cast.png (the
# named characters: one front-facing frame each until their walk cycles are
# drawn). Wanderers pick nearby walkable spots and stroll between them.

class_name Walker
extends Node2D

const FRAME_W := 16
const FRAME_H := 24
const WALK_FRAMES := [1, 0, 3, 0]

var variant := "folk_a"      ## a row of chars.png
var cast_index := -1         ## a column of cast.png, overrides variant
var facing := "down"
var moving := false
var anim := 0.0
var tint := Color.WHITE      ## from the map's light, for dark places
var talk: Array = []
var npc_id := ""
var label := "Talk"
var speaker := ""

## Wandering
var wander := false
var home := Vector2.ZERO
var _target := Vector2.ZERO
var _wait := 0.0
var _map: Node = null

static var _chars: Texture2D
static var _cast: Texture2D


func _ready() -> void:
	if _chars == null:
		_chars = load("res://assets/sprites/chars.png")
		_cast = load("res://assets/sprites/cast.png")
	_wait = randf_range(0.5, 3.0)


func setup_wander(map: Node, at: Vector2) -> void:
	wander = true
	_map = map
	home = at
	_target = at


func _process(delta: float) -> void:
	if wander and _map != null and not _map.paused_for_dialogue():
		_step_wander(delta)
	queue_redraw()


func _step_wander(delta: float) -> void:
	if _wait > 0.0:
		_wait -= delta
		moving = false
		if _wait <= 0.0:
			for i in 8:
				var t := home + Vector2(randf_range(-70, 70), randf_range(-40, 40))
				if _map.walkable(t) and _map.clear_line(position, t):
					_target = t
					break
		return
	var to := _target - position
	if to.length() < 1.5:
		_wait = randf_range(1.5, 5.0)
		return
	var step := to.normalized() * 26.0 * delta
	if not _map.walkable(position + step):
		_wait = randf_range(0.5, 2.0)
		return
	position += step
	facing = dir_from(to)
	moving = true
	anim += delta * 6.0


static func dir_from(v: Vector2) -> String:
	if absf(v.x) > absf(v.y):
		return "left" if v.x < 0.0 else "right"
	return "up" if v.y < 0.0 else "down"


func face_towards(p: Vector2) -> void:
	facing = dir_from(p - position)


func _draw() -> void:
	draw_rect(Rect2(-5, -1, 10, 2), Color(0.094, 0.078, 0.145, 0.35))
	var tex: Texture2D
	var src: Rect2
	var flip := false
	if cast_index >= 0:
		tex = _cast
		src = Rect2(cast_index * FRAME_W, 0, FRAME_W, FRAME_H)
		flip = facing == "left"
	else:
		tex = _chars
		var row := MapData.VARIANTS.find(variant)
		if row < 0:
			row = 0
		var dir_col: int = {"down": 0, "up": 1, "right": 2, "left": 2}.get(facing, 0)
		var frame: int = WALK_FRAMES[int(anim) % 4] if moving else 0
		src = Rect2((dir_col * 4 + frame) * FRAME_W, row * FRAME_H, FRAME_W, FRAME_H)
		flip = facing == "left"
	var bob := -1.0 if (cast_index >= 0 and moving and int(anim) % 2 == 0) else 0.0
	var dest := Rect2(-FRAME_W / 2.0, -(FRAME_H - 1.0) + bob, FRAME_W, FRAME_H)
	if flip:
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1, 1))
	draw_texture_rect_region(tex, dest, src, tint)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
