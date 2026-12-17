# Bram. Walks, sneaks, changes clothes, hides, throws pebbles.
#
# The outfit is the whole game: guards do not react to you, they react to
# what you are wearing and where you are wearing it. See is_out_of_place().

class_name Player
extends Actor

signal made_noise(at: Vector2, radius: float)
signal footstep(surface: String)
signal outfit_changed()

enum Outfit { RAGS, WORKER }

var outfit := Outfit.RAGS
var hood_up := true
var owns_worker_coat := false
var has_deed := false
## True once the theft has been pinned on the blue coat specifically.
var wanted := false

var sneaking := false
var hiding_at: Vector2i = Vector2i(-1, -1)
var change_timer := 0.0

var _step_timer := 0.0
var _noise_timer := 0.0
var _pending_outfit := Outfit.RAGS


func _ready() -> void:
	super()
	tile_pos = MapData.START
	facing = "right"
	_refresh_variant()


func is_hiding() -> bool:
	return hiding_at.x >= 0


func is_changing() -> bool:
	return change_timer > 0.0


## The rule the whole demo turns on. Rags are fine on the street and wrong in
## the yard. Once the alarm names the blue coat, the coat becomes the problem
## and the rags become the disguise — so the right move flips halfway through.
func is_out_of_place() -> bool:
	if MapData.in_yard(tile_pos) and outfit != Outfit.WORKER:
		return true
	if wanted and outfit == Outfit.WORKER:
		return true
	return false


## Shown over the suspicion meter, so being spotted always explains itself.
func why_suspicious() -> String:
	if MapData.in_yard(tile_pos) and outfit != Outfit.WORKER:
		return "Wrong clothes for the yard"
	if wanted and outfit == Outfit.WORKER:
		return "They want the blue coat"
	return ""


func _refresh_variant() -> void:
	var base := "worker" if outfit == Outfit.WORKER else "rags"
	variant = base + ("_up" if hood_up else "_down")


func toggle_hood() -> void:
	if is_hiding():
		return
	hood_up = not hood_up
	_refresh_variant()
	outfit_changed.emit()


## Start changing clothes. It takes CHANGE_TIME and leaves you standing still
## and obvious, which is the cost of the disguise.
func begin_change(to: Outfit) -> void:
	if is_changing() or is_hiding() or outfit == to:
		return
	if to == Outfit.WORKER and not owns_worker_coat:
		return
	change_timer = Tuning.CHANGE_TIME
	_pending_outfit = to


func enter_hiding(spot: Vector2i) -> void:
	hiding_at = spot


func leave_hiding() -> void:
	hiding_at = Vector2i(-1, -1)


func pick_up_coat() -> void:
	owns_worker_coat = true


func step(delta: float, move_input: Vector2) -> void:
	if is_changing():
		change_timer -= delta
		# Pulse while half-dressed. Set here rather than in _draw: modulate
		# is applied when the node renders, so _draw cannot touch it.
		modulate.a = 0.55 + sin(float(Time.get_ticks_msec()) / 1000.0 * 30.0) * 0.3
		if change_timer <= 0.0:
			outfit = _pending_outfit
			_refresh_variant()
			outfit_changed.emit()
			modulate.a = 1.0
		is_moving = false
		return
	modulate.a = 1.0

	var strength := minf(move_input.length(), 1.0)
	# Shoving the stick while hidden climbs back out of the haystack.
	if is_hiding():
		if strength > 0.6:
			leave_hiding()
		is_moving = false
		return

	if strength <= 0.05:
		is_moving = false
		anim_time = 0.0
		return

	var speed := Tuning.PLAYER_SNEAK if sneaking else Tuning.PLAYER_WALK * strength
	var dir := move_input.normalized()
	tile_pos = GridNav.move_with_walls(tile_pos, dir * speed * delta)
	facing = Actor.dir_from(move_input)
	is_moving = true
	anim_time += delta * (5.0 if sneaking else 9.0)

	_step_timer -= delta
	if _step_timer <= 0.0:
		_step_timer = Tuning.STEP_INTERVAL_SNEAK if sneaking else Tuning.STEP_INTERVAL_WALK
		footstep.emit(_surface_under_foot())

	# Sneaking is silent. Walking is not, and that is the trade.
	if not sneaking and speed > 3.2:
		_noise_timer -= delta
		if _noise_timer <= 0.0:
			_noise_timer = Tuning.NOISE_INTERVAL
			made_noise.emit(tile_pos, Tuning.NOISE_RADIUS)


func _surface_under_foot() -> String:
	if MapData.in_yard(tile_pos):
		return "plank"
	var tx := int(floor(tile_pos.x))
	var ty := int(floor(tile_pos.y - 0.1))
	if tx >= 15 and tx <= 16 and ty < 10:
		return "dirt"
	return "stone"


## Thrown out of town: back to the gate, and the deed goes back in the chest.
func reset_after_caught() -> void:
	tile_pos = MapData.START
	leave_hiding()
	has_deed = false
	wanted = false
	change_timer = 0.0


## Bram is drawn differently while hiding and while changing, and both matter
## more than they look: without them, hiding reads as standing in the open and
## a change in progress reads as a button that did nothing.
func _draw() -> void:
	if is_hiding():
		# In the haystack: no body, just two eyes peeking out, as the
		# prototype does it. The node sits at the hide spot, so this is drawn
		# relative to the player's own origin.
		var eye := Color("#181425")
		draw_rect(Rect2(-3.0, -6.0, 2.0, 1.0), eye)
		draw_rect(Rect2(1.0, -6.0, 2.0, 1.0), eye)
		return

	super()

	if is_changing():
		# Sparks going round while half-dressed. The pulsing alpha that goes
		# with them is set in step(): modulate is applied when the node is
		# rendered, so setting it in here would do nothing.
		var t := float(Time.get_ticks_msec()) / 1000.0
		for i in range(6):
			var a: float = t * 6.0 + float(i)
			draw_rect(Rect2(cos(a) * 9.0, -12.0 + sin(a) * 9.0, 1.0, 1.0), Color("#c0cbdc"))
