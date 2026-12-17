# Touch controls and on-screen text.
#
# Built in code to keep the scaffold to one scene. This is the part most
# worth rebuilding in the editor once the game is real: HUD layout is
# fiddly and much easier to nudge visually than in GDScript.
#
# Phone-first: every button is at least 44px, and the thumb areas are kept
# clear of the goal text at the top.

extends CanvasLayer

const BUTTON_MIN := 48
const JOY_RADIUS := 55.0
const JOY_DEADZONE := 8.0

var game: Node = null

var _goal := Label.new()
var _toast := Label.new()
var _toast_timer := 0.0
var _flash := ColorRect.new()
var _act_button := Button.new()
var _sneak_button := Button.new()
var _throw_button := Button.new()
var _rags_button := Button.new()
var _worker_button := Button.new()
var _hood_button := Button.new()
var _win_panel := PanelContainer.new()
var _win_label := Label.new()

## Which finger owns the joystick, and where it started.
var _joy_touch := -1
var _joy_origin := Vector2.ZERO
var _joy_point := Vector2.ZERO


func _ready() -> void:
	layer = 10
	_build_flash()
	_build_goal()
	_build_quick_bar()
	_build_action_buttons()
	_build_toast()
	_build_win_panel()
	_drop_focus()
	refresh()
	set_process_unhandled_input(true)


## Touch buttons must never take keyboard focus. Otherwise Space, which is
## the interact key, also activates whichever button Godot focused last, and
## every press fires twice.
##
## Every button also gets a click, so a tap that does nothing — a disabled
## action, an outfit you are already wearing — still feels answered.
func _drop_focus() -> void:
	for b in [
		_act_button, _sneak_button, _throw_button,
		_rags_button, _worker_button, _hood_button,
	]:
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(func() -> void: game.audio.play("click"))


func _build_flash() -> void:
	_flash.color = Color(0.635, 0.149, 0.200, 0.0)
	_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_flash)


func _build_goal() -> void:
	_goal.position = Vector2(10, 8)
	_goal.add_theme_color_override("font_color", Color("#ead4aa"))
	_goal.add_theme_color_override("font_shadow_color", Color("#181425"))
	_goal.add_theme_constant_override("shadow_offset_y", 1)
	add_child(_goal)


func _build_quick_bar() -> void:
	var bar := VBoxContainer.new()
	bar.position = Vector2(10, 46)
	bar.add_theme_constant_override("separation", 6)
	add_child(bar)

	_rags_button.text = "Rags"
	_rags_button.custom_minimum_size = Vector2(BUTTON_MIN, BUTTON_MIN)
	_rags_button.pressed.connect(func() -> void: game.begin_change(false))
	bar.add_child(_rags_button)

	_worker_button.text = "Coat"
	_worker_button.custom_minimum_size = Vector2(BUTTON_MIN, BUTTON_MIN)
	_worker_button.pressed.connect(func() -> void: game.begin_change(true))
	bar.add_child(_worker_button)

	_hood_button.text = "Hood"
	_hood_button.custom_minimum_size = Vector2(BUTTON_MIN, BUTTON_MIN)
	_hood_button.pressed.connect(func() -> void: game.toggle_hood())
	bar.add_child(_hood_button)


func _build_action_buttons() -> void:
	# Anchored bottom-right: right-handed by default. Left-handed layout is
	# a settings toggle in the prototype and is still to do here.
	_act_button.custom_minimum_size = Vector2(76, 76)
	_act_button.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_act_button.position = Vector2(-92, -104)
	_act_button.pressed.connect(func() -> void: game.do_action())
	add_child(_act_button)

	_sneak_button.text = "Sneak"
	_sneak_button.toggle_mode = true
	_sneak_button.custom_minimum_size = Vector2(BUTTON_MIN, BUTTON_MIN)
	_sneak_button.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_sneak_button.position = Vector2(-80, -170)
	_sneak_button.toggled.connect(func(on: bool) -> void: game.player.sneaking = on)
	add_child(_sneak_button)

	_throw_button.text = "Throw"
	_throw_button.custom_minimum_size = Vector2(BUTTON_MIN, BUTTON_MIN)
	_throw_button.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_throw_button.position = Vector2(-168, -104)
	_throw_button.pressed.connect(func() -> void: game.do_throw())
	add_child(_throw_button)


func _build_toast() -> void:
	_toast.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_toast.position = Vector2(-180, -230)
	_toast.custom_minimum_size = Vector2(360, 0)
	_toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast.add_theme_color_override("font_color", Color("#ead4aa"))
	_toast.modulate.a = 0.0
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_toast)


func _build_win_panel() -> void:
	_win_panel.set_anchors_preset(Control.PRESET_CENTER)
	_win_panel.position = Vector2(-200, -80)
	_win_panel.custom_minimum_size = Vector2(400, 160)
	_win_panel.visible = false
	_win_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_win_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_win_panel.add_child(_win_label)
	add_child(_win_panel)


func _process(delta: float) -> void:
	if game == null:
		return
	if _toast_timer > 0.0:
		_toast_timer -= delta
		_toast.modulate.a = minf(1.0, _toast_timer * 2.0)
	_act_button.text = game.current_action()
	_act_button.disabled = _act_button.text == ""
	_flash.color.a = maxf(0.0, _flash.color.a - delta * 1.2)

	# While a finger is down, feed the stick into the game every frame.
	if _joy_touch >= 0:
		var offset := _joy_point - _joy_origin
		if offset.length() > JOY_DEADZONE:
			game.set_move_input(offset.normalized() * minf(1.0, offset.length() / JOY_RADIUS))
		else:
			game.set_move_input(Vector2.ZERO)


func _unhandled_input(event: InputEvent) -> void:
	# A floating stick: it appears wherever the thumb lands, which is far
	# kinder on a phone than a fixed one. Fixed is a settings option in the
	# prototype and still to be ported.
	if event is InputEventScreenTouch:
		if event.pressed and _joy_touch < 0:
			_joy_touch = event.index
			_joy_origin = event.position
			_joy_point = event.position
		elif not event.pressed and event.index == _joy_touch:
			_joy_touch = -1
			game.set_move_input(Vector2.ZERO)
	elif event is InputEventScreenDrag and event.index == _joy_touch:
		_joy_point = event.position


## Keep the on-screen button in step when sneak is toggled from the keyboard.
## Uses the no-signal setter so it does not bounce back into the game.
func set_sneak(on: bool) -> void:
	_sneak_button.set_pressed_no_signal(on)


func refresh() -> void:
	if game == null:
		return
	var p: Player = game.player
	_worker_button.visible = p.owns_worker_coat
	_worker_button.disabled = p.outfit == Player.Outfit.WORKER
	_rags_button.disabled = p.outfit == Player.Outfit.RAGS
	_hood_button.text = "Hood up" if p.hood_up else "Hood down"
	_goal.text = _goal_text(p)


func _goal_text(p: Player) -> String:
	if not p.owns_worker_coat:
		return "Goal: Find something a worker would wear."
	if not p.has_deed:
		return "Goal: Wear the coat, take the deed from the yard chest."
	if p.wanted:
		return "Goal: Lose the blue coat out of sight, then exit west."
	return "Goal: Leave the yard and get out by the west gate."


func show_toast(text: String, seconds: float) -> void:
	_toast.text = text
	_toast_timer = seconds
	_toast.modulate.a = 1.0


func flash() -> void:
	_flash.color.a = 0.45


func clear_flash() -> void:
	_flash.color.a = 0.0


func show_win(seconds: float, caught: int) -> void:
	var mins := int(seconds / 60.0)
	var secs := int(fmod(seconds, 60.0))
	_win_label.text = (
		"The deed is yours again.\n\nBram walked out of the west gate with his family's "
		+ "forge deed in %dm %02ds, caught %d time%s.\n\nThis was the first street. The whole "
		+ "valley is still in the Ledger's hands."
	) % [mins, secs, caught, "" if caught == 1 else "s"]
	_win_panel.visible = true


func hide_win() -> void:
	_win_panel.visible = false
