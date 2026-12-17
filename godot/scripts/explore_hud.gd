# Touch controls and panels for the explorable maps.
#
# A floating joystick (it appears under the thumb), one action button that
# shows what it will do ("Talk", "Look"), the current goal and Warren trust at
# the top, and two small buttons: Map (fast travel) and Menu.

class_name ExploreHud
extends CanvasLayer

const JOY_RADIUS := 40.0
const JOY_DEADZONE := 6.0

var explore: Node = null
var move := Vector2.ZERO

var _goal := Label.new()
var _rank := Label.new()
var _place := Label.new()
var _toast := Label.new()
var _toast_t := 0.0
var _place_t := 0.0
var _act := Button.new()
var _map_btn := Button.new()
var _menu_btn := Button.new()
var _panel := PanelContainer.new()
var _panel_box := VBoxContainer.new()
var _joy_touch := -1
var _joy_origin := Vector2.ZERO
var _joy_point := Vector2.ZERO
var _joy_draw := Control.new()


func _ready() -> void:
	layer = 10
	_joy_draw.set_anchors_preset(Control.PRESET_FULL_RECT)
	_joy_draw.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_joy_draw.draw.connect(_draw_joy)
	add_child(_joy_draw)

	_goal.position = Vector2(8, 6)
	_goal.size = Vector2(330, 30)
	_goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_style_label(_goal, 9, "#ead4aa")
	add_child(_goal)
	_rank.position = Vector2(8, 0)
	_style_label(_rank, 8, "#feae34")
	_rank.anchor_top = 0.0
	add_child(_rank)

	_place.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_place.offset_top = 40
	_place.offset_left = -120
	_place.offset_right = 120
	_place.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_style_label(_place, 14, "#ead4aa")
	add_child(_place)

	_toast.set_anchors_preset(Control.PRESET_CENTER)
	_toast.offset_left = -160
	_toast.offset_right = 160
	_toast.offset_top = 20
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_style_label(_toast, 10, "#feae34")
	add_child(_toast)

	_act.custom_minimum_size = Vector2(56, 56)
	_act.add_theme_font_size_override("font_size", 10)
	_act.anchor_left = 1.0
	_act.anchor_right = 1.0
	_act.anchor_top = 1.0
	_act.anchor_bottom = 1.0
	_act.offset_left = -70
	_act.offset_top = -72
	_act.offset_right = -14
	_act.offset_bottom = -16
	_act.focus_mode = Control.FOCUS_NONE
	_act.modulate.a = 0.85
	_act.pressed.connect(func() -> void: explore.do_action())
	add_child(_act)

	for b in [_map_btn, _menu_btn]:
		b.custom_minimum_size = Vector2(40, 22)
		b.add_theme_font_size_override("font_size", 9)
		b.focus_mode = Control.FOCUS_NONE
		b.modulate.a = 0.85
		b.anchor_left = 1.0
		b.anchor_right = 1.0
		add_child(b)
	_map_btn.text = "Map"
	_map_btn.offset_left = -92
	_map_btn.offset_right = -50
	_map_btn.offset_top = 6
	_map_btn.pressed.connect(open_travel)
	_menu_btn.text = "Menu"
	_menu_btn.offset_left = -46
	_menu_btn.offset_right = -6
	_menu_btn.offset_top = 6
	_menu_btn.pressed.connect(open_menu)

	var style := StyleBoxFlat.new()
	style.bg_color = Color("#181425f0")
	style.border_color = Color("#c0cbdc")
	style.set_border_width_all(1)
	style.set_content_margin_all(8)
	_panel.add_theme_stylebox_override("panel", style)
	_panel.set_anchors_preset(Control.PRESET_CENTER)
	_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	_panel.custom_minimum_size = Vector2(180, 0)
	_panel_box.add_theme_constant_override("separation", 4)
	_panel.add_child(_panel_box)
	_panel.visible = false
	add_child(_panel)
	refresh()


func _style_label(l: Label, size: int, col: String) -> void:
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Color(col))
	l.add_theme_color_override("font_shadow_color", Color("#181425"))
	l.add_theme_constant_override("shadow_offset_y", 1)
	l.add_theme_constant_override("shadow_offset_x", 1)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE


func refresh() -> void:
	_goal.text = Story.fill(Story.goal)
	_goal.position.y = 16
	_rank.text = "Warren trust: %s" % Story.rank()
	_rank.position.y = 4


func set_action(text: String) -> void:
	_act.text = text
	_act.visible = text != ""


func show_place(text: String) -> void:
	_place.text = text
	_place_t = 2.5


func toast(text: String) -> void:
	_toast.text = text
	_toast_t = 2.8


func panel_open() -> bool:
	return _panel.visible


func _process(delta: float) -> void:
	_toast_t -= delta
	_toast.modulate.a = clampf(_toast_t * 2.0, 0.0, 1.0)
	_place_t -= delta
	_place.modulate.a = clampf(_place_t, 0.0, 1.0)
	var hide_ui: bool = explore != null and explore.paused_for_dialogue()
	for c in [_act, _map_btn, _menu_btn, _goal, _rank]:
		c.visible = not hide_ui and (c != _act or _act.text != "")
	if _joy_touch >= 0:
		var off := _joy_point - _joy_origin
		move = off.normalized() * minf(1.0, off.length() / JOY_RADIUS) if off.length() > JOY_DEADZONE else Vector2.ZERO
	else:
		move = Vector2.ZERO
	_joy_draw.queue_redraw()


func _draw_joy() -> void:
	if _joy_touch < 0:
		return
	_joy_draw.draw_arc(_joy_origin, JOY_RADIUS, 0, TAU, 32, Color(1, 1, 1, 0.35), 2.0)
	var off := (_joy_point - _joy_origin).limit_length(JOY_RADIUS)
	_joy_draw.draw_circle(_joy_origin + off, 12, Color(1, 1, 1, 0.4))


func _unhandled_input(event: InputEvent) -> void:
	if explore != null and explore.paused_for_dialogue():
		_joy_touch = -1
		return
	if event is InputEventScreenTouch:
		if event.pressed and _joy_touch < 0:
			_joy_touch = event.index
			_joy_origin = event.position
			_joy_point = event.position
		elif not event.pressed and event.index == _joy_touch:
			_joy_touch = -1
	elif event is InputEventScreenDrag and event.index == _joy_touch:
		_joy_point = event.position


# ---------------- panels ----------------

func _clear_panel(title: String) -> void:
	for c in _panel_box.get_children():
		c.queue_free()
	var t := Label.new()
	t.text = title
	_style_label(t, 12, "#feae34")
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_panel_box.add_child(t)
	_panel.visible = true


func _add_button(text: String, fn: Callable, enabled := true) -> void:
	var b := Button.new()
	b.text = text
	b.disabled = not enabled
	b.custom_minimum_size = Vector2(0, 26)
	b.add_theme_font_size_override("font_size", 10)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(fn)
	_panel_box.add_child(b)


func close_panel() -> void:
	_panel.visible = false


func open_travel() -> void:
	_clear_panel("Travel")
	var any := false
	for id in Story.unlocked:
		if not Maps.get_map(id).get("hub", false):
			continue
		any = true
		var here: bool = id == explore.map_id
		_add_button(Maps.title(id) + ("  (here)" if here else ""), func() -> void:
			close_panel()
			explore.travel_to(id), not here)
	if not any:
		var l := Label.new()
		l.text = "Walk somewhere first to learn the way."
		_style_label(l, 9, "#ead4aa")
		_panel_box.add_child(l)
	_add_button("Close", close_panel)


func open_menu() -> void:
	_clear_panel("Rags")
	_add_button("Resume", close_panel)
	_add_button("Save", func() -> void:
		explore.save_now()
		close_panel())
	_add_button("Save and quit to title", func() -> void:
		explore.save_now()
		get_tree().change_scene_to_file("res://scenes/title.tscn"))
