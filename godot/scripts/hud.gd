# Touch controls and on-screen text.
#
# Built in code to keep the scaffold to one scene. This is the part most
# worth rebuilding in the editor once the game is real: HUD layout is
# fiddly and much easier to nudge visually than in GDScript.
#
# Phone-first: every button is at least 44px, and the thumb areas are kept
# clear of the goal text at the top.

extends CanvasLayer

# Everything here is in the 480x270 design viewport, NOT device pixels.
# That distinction is the whole game: on a 1080p phone the viewport is
# scaled 4x, so a 20px button here lands as 80 real pixels, about 10mm of
# glass, which is a comfortable thumb target. Sizing these as though they
# were device pixels is what made the first build's HUD enormous.
const SCREEN_H := 270
const FONT_SIZE := 8
const BUTTON_MIN := 20
## The quick-bar buttons hold a 16x24 sprite at 1:1, plus a little padding.
const QUICK_W := 22
const QUICK_H := 30
const JOY_RADIUS := 26.0
const JOY_DEADZONE := 4.0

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
var _mute_button := Button.new()

## Atlas slices of chars.png for the quick-change buttons. The prototype
## shows Bram wearing each outfit rather than its name, which reads faster
## than a word and survives not speaking English. Hood up and hood down are
## separate rows, so the icon follows the hood too.
var _rags_icon: AtlasTexture = null
var _worker_icon: AtlasTexture = null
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
	_build_mute_button()
	_build_action_buttons()
	_build_toast()
	_build_win_panel()
	_apply_font_sizes()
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
		_rags_button, _worker_button, _hood_button, _mute_button,
	]:
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(func() -> void: game.audio.play("click"))


## The default theme font is 16px. In a 270-tall viewport that is enormous -
## two thirds the height of a person - so every piece of text is set to
## FONT_SIZE instead. Done in one place so the HUD cannot drift apart.
func _apply_font_sizes() -> void:
	for b in [
		_act_button, _sneak_button, _throw_button,
		_rags_button, _worker_button, _hood_button, _mute_button,
	]:
		b.add_theme_font_size_override("font_size", FONT_SIZE)
	for l in [_goal, _toast, _win_label]:
		l.add_theme_font_size_override("font_size", FONT_SIZE)
	_goal.add_theme_constant_override("shadow_offset_x", 1)


func _build_flash() -> void:
	_flash.color = Color(0.635, 0.149, 0.200, 0.0)
	_flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_flash)


func _build_goal() -> void:
	_goal.position = Vector2(6, 4)
	_goal.add_theme_color_override("font_color", Color("#ead4aa"))
	_goal.add_theme_color_override("font_shadow_color", Color("#181425"))
	_goal.add_theme_constant_override("shadow_offset_y", 1)
	add_child(_goal)


func _build_quick_bar() -> void:
	var bar := VBoxContainer.new()
	bar.position = Vector2(6, 18)
	bar.add_theme_constant_override("separation", 3)
	add_child(bar)

	var sheet: Texture2D = load("res://assets/sprites/chars.png")
	_rags_icon = _outfit_icon(sheet, MapData.VARIANTS.find("rags_down"))
	_worker_icon = _outfit_icon(sheet, MapData.VARIANTS.find("worker_down"))

	# The sprite is drawn at 1:1 inside the button and the viewport scaling
	# enlarges it, so it stays on whole pixels. expand_icon would stretch it
	# to the box and land on halves, which smears pixel art.
	_rags_button.icon = _rags_icon
	_rags_button.custom_minimum_size = Vector2(QUICK_W, QUICK_H)
	_rags_button.pressed.connect(func() -> void: game.begin_change(false))
	bar.add_child(_rags_button)

	_worker_button.icon = _worker_icon
	_worker_button.custom_minimum_size = Vector2(QUICK_W, QUICK_H)
	_worker_button.pressed.connect(func() -> void: game.begin_change(true))
	bar.add_child(_worker_button)

	_hood_button.text = "Hood"
	_hood_button.custom_minimum_size = Vector2(QUICK_W, 14)
	_hood_button.pressed.connect(func() -> void: game.toggle_hood())
	bar.add_child(_hood_button)


## One standing frame out of chars.png: column 0 of the row for that variant,
## the same frame the prototype draws into its quick-bar buttons.
func _outfit_icon(sheet: Texture2D, row: int) -> AtlasTexture:
	var tex := AtlasTexture.new()
	tex.atlas = sheet
	tex.region = Rect2(0, row * Actor.FRAME_H, Actor.FRAME_W, Actor.FRAME_H)
	return tex


## Mute, as the prototype has it. No fullscreen button: immersive mode makes
## Android fullscreen already. No settings button yet - there is no settings
## menu to open, and a button that does nothing is worse than none.
func _build_mute_button() -> void:
	_mute_button.text = "Sound"
	_mute_button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_mute_button.offset_left = -40
	_mute_button.offset_top = 4
	_mute_button.offset_right = -6
	_mute_button.offset_bottom = 18
	_mute_button.pressed.connect(func() -> void:
		game.audio.muted = not game.audio.muted
		_mute_button.text = "Muted" if game.audio.muted else "Sound"
	)
	add_child(_mute_button)


## Place a control against the bottom-right corner: `w` x `h`, sitting
## `up` pixels above the bottom, with a 10px margin from the right edge.
## Anchored controls take their size from their offsets, so all four are set.
func _place_br(c: Control, w: float, h: float, up: float) -> void:
	c.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	c.offset_right = -10.0
	c.offset_left = -10.0 - w
	c.offset_bottom = -up
	c.offset_top = -up - h
	c.clip_text = true if c is Button else false


func _build_action_buttons() -> void:
	# Anchored bottom-right: right-handed by default. Left-handed layout is
	# a settings toggle in the prototype and is still to do here.
	# All four offsets, not position + custom_minimum_size. With both anchors
	# at 1 the size IS the offsets, so setting position alone left these
	# buttons sized by accident - Sneak came out 42x68 and ran off the edge.
	_place_br(_act_button, 46, 40, 10)
	_act_button.pressed.connect(func() -> void: game.do_action())
	add_child(_act_button)

	_sneak_button.text = "Sneak"
	_sneak_button.toggle_mode = true
	_place_br(_sneak_button, 46, 18, 76)
	_sneak_button.toggled.connect(func(on: bool) -> void: game.player.sneaking = on)
	add_child(_sneak_button)

	_throw_button.text = "Throw"
	_place_br(_throw_button, 46, 18, 54)
	_throw_button.pressed.connect(func() -> void: game.do_throw())
	add_child(_throw_button)


func _build_toast() -> void:
	_toast.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_toast.position = Vector2(-90, -94)
	_toast.custom_minimum_size = Vector2(180, 0)
	_toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast.add_theme_color_override("font_color", Color("#ead4aa"))
	_toast.modulate.a = 0.0
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_toast)


func _build_win_panel() -> void:
	_win_panel.set_anchors_preset(Control.PRESET_CENTER)
	_win_panel.position = Vector2(-100, -34)
	_win_panel.custom_minimum_size = Vector2(200, 68)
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
	# The action button keeps its place even with nothing to do: an empty
	# disabled Button draws nothing at all, so the biggest target on screen
	# would blink out of existence and the thumb would lose where it lives.
	var action: String = game.current_action()
	_act_button.disabled = action == ""
	_act_button.text = action if action != "" else "–"
	_act_button.modulate.a = 1.0 if action != "" else 0.4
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
	# Greyed out while busy as well as while already worn, so the bar shows
	# what is actually available instead of refusing the tap afterwards.
	var busy := p.is_changing() or p.is_hiding()
	_worker_button.visible = p.owns_worker_coat
	_worker_button.disabled = busy or p.outfit == Player.Outfit.WORKER
	_rags_button.disabled = busy or p.outfit == Player.Outfit.RAGS
	_hood_button.disabled = busy
	_hood_button.text = "Hood up" if p.hood_up else "Hood down"
	# The quick-bar portraits wear the hood too, so the buttons show what
	# tapping them would actually put you in.
	var suffix := "_up" if p.hood_up else "_down"
	_rags_icon.region.position.y = MapData.VARIANTS.find("rags" + suffix) * Actor.FRAME_H
	_worker_icon.region.position.y = MapData.VARIANTS.find("worker" + suffix) * Actor.FRAME_H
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
