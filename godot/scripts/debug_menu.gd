# The hidden test menu.
#
# The production plan asks for this from the demo onward, and for a good
# reason: a 20-to-25 hour game cannot be replayed from the start to check one
# thing, and even this one street takes a few minutes to walk. Every button
# here exists to put the game into a state in one tap.
#
# Hidden two ways, so a friend playing a test APK never stumbles into it:
#
#   - It is only built at all in a debug build, or in an export that carries
#     the custom feature tag "test_menu". A Play Store release has neither,
#     so the whole node is absent, not merely invisible.
#   - Opening it takes a deliberate act: F1, or three taps in the top-left
#     corner within a second.
#
# Keep it crude. It is scaffolding for the people making the game, and time
# spent prettifying it is time not spent on the game.

extends CanvasLayer

## Taps in the corner needed to open it, and how long they have to arrive in.
const TAPS_TO_OPEN := 3
const TAP_WINDOW := 1.0
## The corner that listens, in pixels from the top-left.
const CORNER := Vector2(64, 64)

var game: Node = null

var _panel := PanelContainer.new()
var _rows := VBoxContainer.new()
var _state := Label.new()
var _taps := 0
var _first_tap_at := 0.0


## True when this build should have a test menu at all.
static func is_enabled() -> bool:
	return OS.is_debug_build() or OS.has_feature("test_menu")


func _ready() -> void:
	layer = 100
	# The menu pauses the game, so it must be exempt from the pause itself,
	# or it would freeze with the game still open behind it.
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build()
	_panel.visible = false
	set_process_unhandled_input(true)


func _build() -> void:
	_panel.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_panel.position = Vector2(8, 8)
	_panel.custom_minimum_size = Vector2(250, 0)
	add_child(_panel)

	var outer := VBoxContainer.new()
	outer.add_theme_constant_override("separation", 4)
	_panel.add_child(outer)

	var title := Label.new()
	title.text = "TEST MENU  (F1 to close)"
	outer.add_child(title)

	_state.text = ""
	outer.add_child(_state)

	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(240, 380)
	outer.add_child(scroll)
	_rows.add_theme_constant_override("separation", 2)
	scroll.add_child(_rows)

	_heading("Go to")
	_button("Start (west gate)", func() -> void: game.debug_teleport(MapData.START))
	_button("The worker's coat", func() -> void: game.debug_teleport(MapData.COAT + Vector2(0, 0.6)))
	_button("Outside the yard", func() -> void: game.debug_teleport(Vector2(17.5, 6.7)))
	_button("The yard chest", func() -> void:
		game.debug_teleport(Vector2(MapData.CHEST.x + 0.5, MapData.CHEST.y + 1.7))
	)

	_heading("Give")
	_button("Worker's coat", func() -> void: game.debug_grant_coat())
	_button("Wear the coat", func() -> void:
		game.debug_grant_coat()
		game.player.outfit = Player.Outfit.WORKER
		game.player.change_timer = 0.0
		game.refresh_hud()
	)
	_button("The deed", func() -> void: game.debug_set_deed(true))
	_button("Take the deed back", func() -> void: game.debug_set_deed(false))

	_heading("Make something happen")
	_button("Alarm, now", func() -> void: game.debug_trigger_alarm())
	_button("Town on edge", func() -> void: game.debug_set_alert(true))
	_button("Calm the town", func() -> void: game.debug_set_alert(false))
	_button("Hunt the blue coat", func() -> void: game.debug_set_wanted(true))
	_button("Fill suspicion (get caught)", func() -> void: game.debug_set_suspicion(1.0))
	_button("Clear suspicion", func() -> void: game.debug_set_suspicion(0.0))

	_heading("Cheats")
	_toggle("Invisible to guards", func(on: bool) -> void: game.ghost = on)
	_toggle("Mute sound", func(on: bool) -> void: game.audio.muted = on)

	_heading("")
	_button("Restart the demo", func() -> void:
		game.debug_restart()
		close()
	)


func _heading(text: String) -> void:
	var sep := HSeparator.new()
	_rows.add_child(sep)
	if text == "":
		return
	var l := Label.new()
	l.text = text
	_rows.add_child(l)


func _button(text: String, on_press: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 34)
	b.pressed.connect(on_press)
	_rows.add_child(b)


func _toggle(text: String, on_change: Callable) -> void:
	var b := CheckBox.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 34)
	b.toggled.connect(on_change)
	_rows.add_child(b)


func _process(_delta: float) -> void:
	if _panel.visible and game != null:
		_state.text = game.debug_state_line()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_menu"):
		toggle()
		get_viewport().set_input_as_handled()
		return

	# The corner tap, for a phone with no keyboard.
	if event is InputEventScreenTouch and event.pressed:
		if event.position.x < CORNER.x and event.position.y < CORNER.y:
			var now := Time.get_ticks_msec() / 1000.0
			if now - _first_tap_at > TAP_WINDOW:
				_first_tap_at = now
				_taps = 0
			_taps += 1
			if _taps >= TAPS_TO_OPEN:
				_taps = 0
				toggle()
				get_viewport().set_input_as_handled()


func toggle() -> void:
	_panel.visible = not _panel.visible
	# Pause while it is open, so nothing creeps up on you mid-decision.
	get_tree().paused = _panel.visible


func close() -> void:
	_panel.visible = false
	get_tree().paused = false
