# Dialogue: a box at the bottom with a portrait, a name and the line,
# typed out letter by letter. Tap anywhere (or Space/E) to finish the line or
# go to the next one. Choices appear as buttons above the box.
#
# Dialogues live in res://dialogue/*.json. Each one is a list of steps:
#   {"who": "mags", "text": "..."}            a line
#   {"choice": [{"text": "...", "next": "id", "do": [...]}]}
#   {"do": ["set:flag", "trust:1", ...]}       story commands, see Story
#   {"next": "id"}                            jump to another dialogue

class_name DialogueBox
extends CanvasLayer

signal finished(id: String)

const CHARS_PER_SEC := 45.0

var active := false
var _id := ""
var _steps: Array = []
var _i := 0
var _shown := 0.0
var _full := ""
var _choosing := false

var _panel := PanelContainer.new()
var _portrait := TextureRect.new()
var _name := Label.new()
var _text := Label.new()
var _more := Label.new()
var _choices := VBoxContainer.new()


func _ready() -> void:
	DialogueData.load_all()
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	var style := StyleBoxFlat.new()
	style.bg_color = Color("#181425e6")
	style.border_color = Color("#c0cbdc")
	style.set_border_width_all(1)
	style.set_content_margin_all(5)
	_panel.add_theme_stylebox_override("panel", style)
	_panel.anchor_left = 0.0
	_panel.anchor_right = 1.0
	_panel.anchor_top = 1.0
	_panel.anchor_bottom = 1.0
	_panel.offset_left = 8
	_panel.offset_right = -8
	_panel.offset_top = -74
	_panel.offset_bottom = -6
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_panel)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(row)
	_portrait.custom_minimum_size = Vector2(40, 58)
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	row.add_child(_portrait)

	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 1)
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(col)
	_name.add_theme_color_override("font_color", Color("#feae34"))
	_name.add_theme_font_size_override("font_size", 10)
	col.add_child(_name)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_text.add_theme_color_override("font_color", Color("#ead4aa"))
	_text.add_theme_font_size_override("font_size", 10)
	_text.custom_minimum_size = Vector2(300, 0)
	col.add_child(_text)

	_more.text = "tap >"
	_more.add_theme_font_size_override("font_size", 8)
	_more.add_theme_color_override("font_color", Color("#8b9bb4"))
	_more.anchor_left = 1.0
	_more.anchor_right = 1.0
	_more.anchor_top = 1.0
	_more.anchor_bottom = 1.0
	_more.offset_left = -40
	_more.offset_top = -18
	_more.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_more)

	_choices.anchor_left = 0.5
	_choices.anchor_right = 0.5
	_choices.anchor_top = 1.0
	_choices.anchor_bottom = 1.0
	_choices.offset_left = -150
	_choices.offset_right = 150
	_choices.offset_top = -170
	_choices.offset_bottom = -80
	_choices.alignment = BoxContainer.ALIGNMENT_END
	_choices.add_theme_constant_override("separation", 4)
	add_child(_choices)
	visible = false


func play(id: String) -> void:
	if not DialogueData.dialogues.has(id):
		push_warning("No dialogue called %s" % id)
		return
	_id = id
	_steps = DialogueData.dialogues[id]
	_i = -1
	active = true
	visible = true
	_advance()


func _advance() -> void:
	_i += 1
	while _i < _steps.size():
		var s: Dictionary = _steps[_i]
		if s.has("do"):
			for c in s["do"]:
				Story.do_command(c)
		if s.has("next"):
			_id = s["next"]
			_steps = DialogueData.dialogues.get(_id, [])
			_i = 0
			continue
		if s.has("choice"):
			_show_choices(s["choice"])
			return
		if s.has("text"):
			_show_line(s)
			return
		_i += 1
	_end()


func _show_line(s: Dictionary) -> void:
	_choosing = false
	var who: String = s.get("who", "narrator")
	var sp: Dictionary = DialogueData.speakers.get(who, {})
	_name.text = sp.get("name", "")
	_portrait.texture = portrait_for(sp)
	_portrait.visible = _portrait.texture != null
	_full = Story.fill(s["text"])
	_shown = 0.0
	_text.text = _full
	_text.visible_characters = 0
	_more.visible = false


func _show_choices(list: Array) -> void:
	_choosing = true
	_more.visible = false
	for c in _choices.get_children():
		c.queue_free()
	for opt in list:
		var b := Button.new()
		b.text = Story.fill(opt["text"])
		b.custom_minimum_size = Vector2(0, 26)
		b.add_theme_font_size_override("font_size", 10)
		b.focus_mode = Control.FOCUS_NONE
		var o: Dictionary = opt
		b.pressed.connect(func() -> void: _pick(o))
		_choices.add_child(b)


func _pick(opt: Dictionary) -> void:
	for c in _choices.get_children():
		c.queue_free()
	_choosing = false
	for c in opt.get("do", []):
		Story.do_command(c)
	if opt.has("next"):
		_id = opt["next"]
		_steps = DialogueData.dialogues.get(_id, [])
		_i = -1
	_advance()


func _end() -> void:
	active = false
	visible = false
	finished.emit(_id)


static func portrait_for(sp: Dictionary) -> Texture2D:
	var at := AtlasTexture.new()
	if sp.has("people"):
		if Walker.people_meta.is_empty():
			Walker.people_meta = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/warren_people.json"))
		at.atlas = load("res://assets/sprites/warren_people.png")
		var r := Walker.people_frame(sp["people"], "down", 0)
		at.region = Rect2(r.position.x + 4, r.position.y, r.size.x - 8, r.size.y - 14)   # head and shoulders
		return at
	if sp.has("cast"):
		at.atlas = load("res://assets/sprites/cast.png")
		at.region = Rect2(int(sp["cast"]) * 16, 0, 16, 24)
	elif sp.has("chars"):
		at.atlas = load("res://assets/sprites/chars.png")
		var row := MapData.VARIANTS.find(sp["chars"])
		at.region = Rect2(0, maxi(row, 0) * 24, 16, 24)
	else:
		return null
	return at


func _process(delta: float) -> void:
	if not active or _choosing:
		return
	if _shown < _full.length():
		_shown += delta * CHARS_PER_SEC
		_text.visible_characters = int(_shown)
	else:
		_more.visible = true


func _tap() -> void:
	if not active or _choosing:
		return
	if _shown < _full.length():
		_shown = _full.length()
		_text.visible_characters = -1
	else:
		_advance()


func _unhandled_input(event: InputEvent) -> void:
	if not active:
		return
	var tapped := false
	# Touches arrive as emulated mouse clicks too, so listen to clicks only,
	# or every tap would count twice.
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		tapped = true
	elif event.is_action_pressed("interact"):
		tapped = true
	if tapped:
		get_viewport().set_input_as_handled()
		_tap()
