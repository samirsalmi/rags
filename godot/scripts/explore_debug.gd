# The test menu for the explorable maps. Debug builds only (or the
# `test_menu` feature tag), like the street demo's. Open with F1 or three
# quick taps in the top-left corner.

class_name ExploreDebug
extends CanvasLayer

var explore: Node = null
var _panel := PanelContainer.new()
var _box := VBoxContainer.new()
var _taps: Array[float] = []


func _ready() -> void:
	layer = 30
	process_mode = Node.PROCESS_MODE_ALWAYS
	var style := StyleBoxFlat.new()
	style.bg_color = Color("#262b44f2")
	style.set_content_margin_all(6)
	_panel.add_theme_stylebox_override("panel", style)
	_panel.position = Vector2(8, 8)
	_box.add_theme_constant_override("separation", 2)
	_panel.add_child(_box)
	_panel.visible = false
	add_child(_panel)
	_button("Go to the Warren", func() -> void: explore.travel_to("warren"))
	_button("Go to the road", func() -> void:
		explore.load_map("road", "west")
		explore._run_on_enter())
	_button("Go to the town", func() -> void: explore.travel_to("town"))
	_button("Meet all mentors", func() -> void:
		for c in ["set:met_mags", "set:met_hob", "set:met_nell", "set:met_sim", "set:met_brack", "set:met_wren"]:
			Story.do_command(c))
	_button("Give the notice", func() -> void:
		Story.do_command("set:job_notice")
		Story.do_command("give:notice"))
	_button("Trust +5", func() -> void: Story.do_command("trust:5"))
	_button("Unlock all travel", func() -> void:
		Story.do_command("unlock:town"))
	_button("Start over (new game)", func() -> void:
		Story.delete_save()
		Story.new_game()
		get_tree().reload_current_scene())
	_button("Close", func() -> void: _panel.visible = false)


func _button(text: String, fn: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.add_theme_font_size_override("font_size", 9)
	b.custom_minimum_size = Vector2(150, 18)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(fn)
	_box.add_child(b)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_menu"):
		_panel.visible = not _panel.visible
	elif event is InputEventScreenTouch and event.pressed and event.position.x < 40 and event.position.y < 40:
		var now := Time.get_ticks_msec() / 1000.0
		_taps.append(now)
		_taps = _taps.filter(func(t: float) -> bool: return now - t < 1.0)
		if _taps.size() >= 3:
			_taps.clear()
			_panel.visible = true
