# An animal on an explorable map: dogs, a cat, a pig, rats and crows.
#
# Drawn from animals.png (see animals.json). Every pose in the sheet faces left,
# so facing right is a mirror. Each kind has its own habits: dogs and the cat
# stroll and rest, the pig roots about, rats dart and flee from you, crows hop,
# peck, and fly off when you come close, then land somewhere nearby.

class_name Critter
extends Node2D

const KINDS := {
	"dog_brown": {"speed": 24.0, "range": 90.0, "idle": [0, 1, 2, 3], "rest": [1.5, 6.0]},
	"dog_grey": {"speed": 24.0, "range": 90.0, "idle": [0, 1, 2, 3], "rest": [1.5, 6.0]},
	"cat_tabby": {"speed": 18.0, "range": 70.0, "idle": [0, 1, 2], "rest": [3.0, 9.0]},
	"pig": {"speed": 12.0, "range": 60.0, "idle": [1, 2, 3], "rest": [2.0, 7.0]},
	"rat_brown": {"speed": 46.0, "range": 60.0, "idle": [0, 2, 3], "rest": [0.6, 3.0], "flee": 38.0},
	"rat_grey": {"speed": 46.0, "range": 60.0, "idle": [0, 2, 3], "rest": [0.6, 3.0], "flee": 38.0},
	"crow": {"speed": 16.0, "range": 50.0, "idle": [], "rest": [1.0, 4.0], "flee": 52.0},
}

static var _tex: Texture2D
static var _meta := {}

var kind := "dog_brown"
var tint := Color.WHITE
var facing_left := true
var _dir := "side"            ## side, front or back
var _map: Node = null
var _home := Vector2.ZERO
var _target := Vector2.ZERO
var _moving := false
var _wait := 0.0
var _pose := -1               ## idle pose (column of the last row), -1 when not resting
var _anim := 0.0
var _flying := 0.0            ## crows: seconds of flight left
var _height := 0.0
var _fly_to := Vector2.ZERO


func setup(map: Node, at: Vector2) -> void:
	_map = map
	_home = at
	position = at
	_target = at
	_wait = randf_range(0.2, 3.0)
	facing_left = randf() < 0.5


func _ready() -> void:
	if _tex == null:
		_tex = load("res://assets/sprites/animals.png")
		_meta = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/animals.json"))


func _process(delta: float) -> void:
	if _map != null and not _map.paused_for_dialogue():
		_think(delta)
	queue_redraw()


func _think(delta: float) -> void:
	var k: Dictionary = KINDS[kind]
	var d: float = _map.player.position.distance_to(position)
	if k.has("flee") and d < float(k["flee"]) and _flying <= 0.0 and (kind != "crow" or _wait > -9.0):
		_scare()
	if _flying > 0.0:
		_flying -= delta
		_anim += delta * 10.0
		position = position.move_toward(_fly_to, 92.0 * delta)
		_height = lerpf(_height, 16.0 if _flying > 0.5 else 0.0, 0.2)
		if position.distance_to(_fly_to) < 2.0 or _flying <= 0.0:
			_flying = 0.0
			_height = 0.0
			_home = position
			_wait = randf_range(1.0, 3.0)
		return
	if _wait > 0.0:
		_wait -= delta
		_moving = false
		if _wait <= 0.0:
			_pose = -1
			_pick_target(k)
		return
	var to := _target - position
	if to.length() < 1.5:
		_moving = false
		_wait = randf_range(k["rest"][0], k["rest"][1])
		var idle: Array = k["idle"]
		if not idle.is_empty() and randf() < 0.7:
			_pose = idle[randi() % idle.size()]
		elif kind == "crow":
			_pose = 1 if randf() < 0.5 else 0      # peck or stand
		return
	var step: Vector2 = to.normalized() * float(k["speed"]) * delta
	if not _map.walkable(position + step):
		_wait = randf_range(0.5, 1.5)
		_moving = false
		return
	position += step
	_moving = true
	_anim += delta * (7.0 if kind.begins_with("rat") else 5.0)
	if absf(to.x) > absf(to.y) * 0.8:
		_dir = "side"
		facing_left = to.x < 0.0
	else:
		_dir = "front" if to.y > 0.0 else "back"


func _pick_target(k: Dictionary) -> void:
	for i in 10:
		var r: float = k["range"]
		var t := _home + Vector2(randf_range(-r, r), randf_range(-r * 0.6, r * 0.6))
		if _map.walkable(t) and _map.clear_line(position, t):
			_target = t
			return
	_target = position


func _scare() -> void:
	if kind == "crow":
		var away: Vector2 = (position - _map.player.position).normalized()
		for i in 12:
			var t: Vector2 = position + away.rotated(randf_range(-0.9, 0.9)) * randf_range(90.0, 170.0)
			if _map.walkable(t):
				_fly_to = t
				_flying = 1.6
				facing_left = t.x < position.x
				return
		return
	var away2: Vector2 = (position - _map.player.position).normalized()
	for i in 10:
		var t2: Vector2 = position + away2.rotated(randf_range(-0.8, 0.8)) * randf_range(40.0, 80.0)
		if _map.walkable(t2) and _map.clear_line(position, t2):
			_target = t2
			_wait = 0.0
			_pose = -1
			return


func _frame() -> Rect2:
	var cell: Array = _meta["cell"]
	var base: int = int(_meta["rows"][kind])
	var row := 0
	var col := 0
	if kind == "crow":
		if _flying > 0.0:
			row = 1
			col = int(_anim) % 4
		elif _wait > 0.0 and _pose >= 0:
			row = 2
			col = 1 if _pose == 1 else 0
		elif _moving:
			row = 0
			col = int(_anim) % 4
		else:
			row = 2
			col = 0
	elif _wait > 0.0 and _pose >= 0 and not _moving:
		row = 3
		col = _pose
	elif _moving:
		match _dir:
			"side": row = 0
			"front": row = 1
			_: row = 2
		col = int(_anim) % 4
	else:
		row = 0
		col = 0
	return Rect2(col * cell[0], (base + row) * cell[1], cell[0], cell[1])


func _draw() -> void:
	var cell: Array = _meta["cell"]
	var r := _frame()
	var sh := Vector2.ONE if _height < 1.0 else Vector2(0.6, 0.6)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(sh.x, 0.45 * sh.y))
	draw_circle(Vector2.ZERO, float(cell[0]) * 0.3, Color(0.05, 0.03, 0.02, 0.4))
	var flip := not facing_left and (_dir == "side" or kind == "crow")
	draw_set_transform(Vector2(0, -_height), 0.0, Vector2(-1.0 if flip else 1.0, 1.0))
	var dst := Rect2(-cell[0] / 2.0, -cell[1] + 1.0, cell[0], cell[1])
	draw_texture_rect_region(_tex, dst, r, tint)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
