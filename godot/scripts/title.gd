# The title screen: continue, start a new game, or play the street demo.

extends Control

var _confirm := false
var _new_btn: Button


func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var bg := TextureRect.new()
	bg.texture = load("res://assets/maps/warren_ground.png")
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.modulate = Color(0.55, 0.55, 0.65)
	add_child(bg)

	var box := VBoxContainer.new()
	box.set_anchors_preset(Control.PRESET_CENTER)
	box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	box.grow_vertical = Control.GROW_DIRECTION_BOTH
	box.custom_minimum_size = Vector2(170, 0)
	box.add_theme_constant_override("separation", 6)
	add_child(box)

	var title := Label.new()
	title.text = "RAGS"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 40)
	title.add_theme_color_override("font_color", Color("#feae34"))
	title.add_theme_color_override("font_shadow_color", Color("#181425"))
	title.add_theme_constant_override("shadow_offset_y", 2)
	box.add_child(title)

	if Story.has_save():
		_button(box, "Continue", func() -> void:
			if Story.load_game():
				get_tree().change_scene_to_file("res://scenes/explore.tscn"))
	_new_btn = _button(box, "New game", _new_game)
	_button(box, "Street demo", func() -> void: get_tree().change_scene_to_file("res://scenes/main.tscn"))

	var ver := Label.new()
	ver.text = "Act 1 work in progress"
	ver.add_theme_font_size_override("font_size", 8)
	ver.add_theme_color_override("font_color", Color("#8b9bb4"))
	ver.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	ver.offset_left = 6
	ver.offset_top = -14
	add_child(ver)


func _button(box: Container, text: String, fn: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 28)
	b.add_theme_font_size_override("font_size", 11)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(fn)
	box.add_child(b)
	return b


func _new_game() -> void:
	if Story.has_save() and not _confirm:
		_confirm = true
		_new_btn.text = "Tap again: overwrite save"
		return
	Story.delete_save()
	Story.new_game()
	get_tree().change_scene_to_file("res://scenes/explore.tscn")
