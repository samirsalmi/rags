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
var folk := ""               ## a row of folk.png (the newer villagers)
var people := ""             ## a row of warren_people.png (the painted style), overrides both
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
static var _people: Texture2D
static var _folk: Texture2D
static var folk_meta := {}
static var people_meta := {}


func _ready() -> void:
	if _chars == null:
		_chars = load("res://assets/sprites/chars.png")
		_cast = load("res://assets/sprites/cast.png")
		_people = load("res://assets/sprites/warren_people.png")
		people_meta = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/warren_people.json"))
	if _folk == null:
		_folk = load("res://assets/sprites/folk.png")
		folk_meta = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/folk.json"))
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


## Where a frame of the painted-style sheet is, for this person facing `dir`.
static func people_frame(who: String, dir: String, n: int) -> Rect2:
	var cell: Array = people_meta["cell"]
	var row: int = people_meta["rows"].find(who)
	var key := "side" if dir in ["left", "right"] else dir
	var fr: Array = people_meta["frames"][who][key]
	var col: int = int(fr[0]) + (n % maxi(1, int(fr[1])))
	return Rect2(col * cell[0], row * cell[1], cell[0], cell[1])


func _draw() -> void:
	if folk != "":
		var cell: Array = folk_meta["cell"]
		var row: int = folk_meta["rows"].find(folk)
		var view := 0
		match facing:
			"up": view = 3
			"left", "right": view = 2
			_: view = 1 if (moving and int(anim) % 2 == 1) else 0
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1, 0.45))
		draw_circle(Vector2.ZERO, 6.0, Color(0.05, 0.03, 0.02, 0.45))
		var bob := -1.0 if (moving and int(anim) % 2 == 0) else 0.0
		draw_set_transform(Vector2(0, bob), 0.0, Vector2(-1.0 if facing == "right" else 1.0, 1.0))
		draw_texture_rect_region(_folk, Rect2(-cell[0] / 2.0, -cell[1] + 2.0, cell[0], cell[1]), Rect2(view * cell[0], row * cell[1], cell[0], cell[1]), tint)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		return
	if people != "":
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1, 0.45))
		draw_circle(Vector2.ZERO, 6.0, Color(0.05, 0.03, 0.02, 0.45))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		var n: int = int(anim) if moving else 0
		var r := people_frame(people, facing, n)
		var dst := Rect2(-r.size.x / 2.0, -r.size.y + 2.0, r.size.x, r.size.y)
		if facing == "left":
			draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1, 1))
		draw_texture_rect_region(_people, dst, r, tint)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		return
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
