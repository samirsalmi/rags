# Walking around a map: the town, the road, the Warren.
#
# Builds the map from Maps.DATA: the ground image, the walk mask (white is
# walkable), optional overhead covers that fade around Bram, and an optional
# light map that tints everyone by how lit the spot they stand on is.
# People, exits, talking and fast travel all live here.

extends Node2D

const SPEED := 68.0
const TALK_RANGE := 24.0
const FOOT_HALF := 3.0

var map_id := ""
var def := {}
var map_size := Vector2.ZERO
var player: Walker
var npcs: Array[Walker] = []
var critters: Array[Critter] = []
var audio: Audio
var hud: ExploreHud
var dlg: DialogueBox

var _walk: Image
var _light: Image
var _ground := Sprite2D.new()
var _covers: Sprite2D
var _people := Node2D.new()
var _camera := Camera2D.new()
var _exit_lock := 0.0
var _step_t := 0.0
var _after_dialogue: Callable


func _ready() -> void:
	audio = Audio.new()
	add_child(audio)
	_ground.centered = false
	_ground.z_index = -10
	add_child(_ground)
	_people.y_sort_enabled = true
	add_child(_people)
	_camera.position_smoothing_enabled = true
	_camera.position_smoothing_speed = 8.0
	add_child(_camera)
	hud = ExploreHud.new()
	hud.explore = self
	add_child(hud)
	dlg = DialogueBox.new()
	add_child(dlg)
	dlg.finished.connect(_on_dialogue_done)
	Story.toast.connect(func(t: String) -> void: hud.toast(t))
	Story.changed.connect(func() -> void: hud.refresh())
	if OS.is_debug_build() or OS.has_feature("test_menu"):
		var dm := ExploreDebug.new()
		dm.explore = self
		add_child(dm)

	player = Walker.new()
	player.variant = "rags_up"
	player.people = "bram_hood"
	player.facing = "down"
	_people.add_child(player)

	load_map(Story.map_id, Story.spawn, Story.pos)
	if not Story.has_flag("intro_seen"):
		Story.do_command("set:intro_seen")
		play_dialogue("intro", func() -> void: _run_on_enter())
	else:
		_run_on_enter()


func paused_for_dialogue() -> bool:
	return dlg.active or hud.panel_open()


# ---------------- loading ----------------

func load_map(id: String, spawn: String, at := Vector2(-1, -1)) -> void:
	map_id = id
	def = Maps.get_map(id)
	var tex: Texture2D = load(def["ground"])
	_ground.texture = tex
	map_size = tex.get_size()
	_walk = (load(def["walk"]) as Texture2D).get_image()
	_light = (load(def["light"]) as Texture2D).get_image() if def.has("light") else null
	if _covers != null:
		_covers.queue_free()
		_covers = null
	if def.has("covers"):
		_covers = Sprite2D.new()
		_covers.centered = false
		_covers.texture = load(def["covers"])
		_covers.z_index = 50
		var mat := ShaderMaterial.new()
		mat.shader = load("res://shaders/covers.gdshader")
		_covers.material = mat
		add_child(_covers)

	for n in npcs:
		n.queue_free()
	npcs.clear()
	for nd in def.get("npcs", []):
		var w := Walker.new()
		w.npc_id = nd["id"]
		w.talk = nd.get("talk", [])
		w.label = nd.get("label", "Talk")
		w.speaker = nd.get("who", "")
		w.facing = nd.get("face", "down")
		var sp: Dictionary = DialogueData.speakers.get(w.speaker, {})
		if sp.has("people"):
			w.people = sp["people"]
		elif sp.has("cast"):
			w.cast_index = int(sp["cast"])
		elif sp.has("chars"):
			w.variant = sp["chars"]
		else:
			w.visible = false      # a thing to look at, not a person
		w.position = snap(nd["pos"])
		_people.add_child(w)
		npcs.append(w)
	for c in critters:
		c.queue_free()
	critters.clear()
	for fs in def.get("folk_spots", []):
		var fw := Walker.new()
		fw.folk = fs[0]
		fw.position = snap(fs[1])
		fw.facing = ["down", "left", "right", "up"][randi() % 4]
		fw.setup_wander(self, fw.position)
		_people.add_child(fw)
		npcs.append(fw)
	for an in def.get("animals", []):
		var cr := Critter.new()
		cr.kind = an[0]
		_people.add_child(cr)
		cr.setup(self, snap(an[1]))
		critters.append(cr)
	var kinds: Array = def.get("folk_kinds", ["folk_a"])
	for i in int(def.get("folk", 0)):
		var w := Walker.new()
		var kind: String = kinds[i % kinds.size()]
		if kind.begins_with("people:"):
			w.people = kind.substr(7)
		else:
			w.variant = kind
		w.position = _random_walkable()
		w.setup_wander(self, w.position)
		_people.add_child(w)
		npcs.append(w)

	var start: Vector2 = at if at.x >= 0 else def["spawns"].get(spawn, def["spawns"].values()[0])
	player.position = snap(start)
	var z: float = def.get("zoom", 1.0)
	_camera.zoom = Vector2(z, z)
	_camera.limit_left = 0
	_camera.limit_top = 0
	_camera.limit_right = int(map_size.x)
	_camera.limit_bottom = int(map_size.y)
	_camera.position = player.position
	_camera.reset_smoothing()
	_exit_lock = 0.6
	Story.map_id = id
	Story.pos = player.position
	hud.refresh()
	hud.show_place(Maps.title(id))


func _random_walkable() -> Vector2:
	for i in 200:
		var p := Vector2(randf() * map_size.x, randf() * map_size.y)
		if walkable(p) and p.y > 60:
			return p
	return def["spawns"].values()[0]


func _run_on_enter() -> void:
	for rule in def.get("on_enter", []):
		if Story.check(rule[0]):
			play_dialogue(rule[1])
			return


# ---------------- the walk mask ----------------

func walkable(p: Vector2) -> bool:
	if p.x < 0 or p.y < 0 or p.x >= map_size.x or p.y >= map_size.y:
		return false
	return _walk.get_pixel(int(p.x), int(p.y)).r > 0.5


func can_stand(p: Vector2) -> bool:
	return walkable(p) and walkable(p + Vector2(-FOOT_HALF, 0)) and walkable(p + Vector2(FOOT_HALF, 0))


func clear_line(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) / 4.0) + 1
	for i in n + 1:
		if not walkable(a.lerp(b, float(i) / n)):
			return false
	return true


## The nearest walkable spot, searching outwards up to 48px.
func snap(p: Vector2) -> Vector2:
	if can_stand(p):
		return p
	for r in range(2, 48, 2):
		for k in 16:
			var q := p + Vector2.from_angle(k * TAU / 16.0) * r
			if can_stand(q):
				return q
	return p


# ---------------- every frame ----------------

func _process(delta: float) -> void:
	var busy := paused_for_dialogue()
	var input := Vector2.ZERO
	if not busy:
		input = Input.get_vector("move_left", "move_right", "move_up", "move_down")
		if input == Vector2.ZERO:
			input = hud.move
	_move_player(input, delta)
	_tint_people()
	if _covers != null:
		(_covers.material as ShaderMaterial).set_shader_parameter("player_px", player.position + Vector2(0, -10))
	_camera.position = player.position
	if busy:
		return
	_exit_lock -= delta
	if _exit_lock <= 0.0:
		for ex in def.get("exits", []):
			if (ex["rect"] as Rect2).has_point(player.position):
				_take_exit(ex)
				return
	var near := nearest_interactable()
	hud.set_action(near.label if near != null else "")


func _move_player(input: Vector2, delta: float) -> void:
	if input.length() < 0.05:
		player.moving = false
		return
	var v := input.limit_length(1.0) * SPEED * delta
	var p := player.position
	if can_stand(p + v):
		p += v
	else:
		# Walking into an edge at an angle: slide along it instead of stopping dead.
		var slid := false
		for ang in [0.35, -0.35, 0.7, -0.7, 1.05, -1.05, 1.4, -1.4]:
			var w := v.rotated(ang) * cos(absf(ang) * 0.5)
			if can_stand(p + w):
				p += w
				slid = true
				break
		if not slid:
			if can_stand(p + Vector2(v.x, 0)):
				p.x += v.x
			elif can_stand(p + Vector2(0, v.y)):
				p.y += v.y
	var moved := p != player.position
	player.position = p
	player.facing = Walker.dir_from(input)
	player.moving = moved
	if moved:
		player.anim += delta * 7.0
		_step_t -= delta
		if _step_t <= 0.0:
			_step_t = 0.3
			audio.play_step(def.get("surface", "dirt"))
	Story.pos = player.position


func _tint_people() -> void:
	for w in [player] + npcs + critters:
		if _light == null:
			w.tint = Color.WHITE
			continue
		var x := clampi(int(w.position.x), 0, _light.get_width() - 1)
		var y := clampi(int(w.position.y - 6), 0, _light.get_height() - 1)
		var c := _light.get_pixel(x, y) * 1.35
		var target := Color(minf(c.r, 1.0), minf(c.g, 1.0), minf(c.b, 1.0))
		w.tint = w.tint.lerp(target, 0.2)


# ---------------- talking ----------------

func _rule_for(w: Walker) -> String:
	for rule in w.talk:
		if Story.check(rule[0]):
			return rule[1]
	return ""


func nearest_interactable() -> Walker:
	var best: Walker = null
	var best_d := TALK_RANGE
	for w in npcs:
		if w.talk.is_empty():
			continue
		var d := w.position.distance_to(player.position)
		if d < best_d and _rule_for(w) != "":
			best = w
			best_d = d
	return best


func do_action() -> void:
	if paused_for_dialogue():
		return
	var w := nearest_interactable()
	if w == null:
		return
	audio.play("click")
	if w.visible:
		w.face_towards(player.position)
	player.face_towards(w.position)
	play_dialogue(_rule_for(w))


func play_dialogue(id: String, then := Callable()) -> void:
	_after_dialogue = then
	hud.set_action("")
	dlg.play(id)


func _on_dialogue_done(_id: String) -> void:
	hud.refresh()
	if _after_dialogue.is_valid():
		var f := _after_dialogue
		_after_dialogue = Callable()
		f.call()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and not paused_for_dialogue():
		do_action()


# ---------------- travel ----------------

func _take_exit(ex: Dictionary) -> void:
	audio.play("click")
	load_map(ex["to"], ex["spawn"])
	Story.save_game()
	_run_on_enter()


func travel_to(id: String) -> void:
	load_map(id, "travel")
	Story.save_game()
	_run_on_enter()


func save_now() -> void:
	Story.pos = player.position
	Story.save_game()
	hud.toast("Saved")
