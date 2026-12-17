# The one-street demo: rules, state and wiring.
#
# This is the Godot port of demo/index.html. It keeps the same structure on
# purpose, so the two can be played side by side while the stealth is being
# tuned. Milestone 1 is finished when this plays better than the prototype
# on a phone.
#
# Everything is built in code rather than laid out in the editor. That is a
# scaffold decision, not a final one: once the real tile art exists, the
# street becomes a TileMapLayer and this shrinks a lot.

extends Node2D

const FOLK_VARIANTS := ["folk_a", "folk_b", "folk_c"]

var player: Player
var guards: Array[Guard] = []
var folk: Array[Actor] = []

var elapsed := 0.0
var suspicion := 0.0
var suspicion_reason := ""
var reason_timer := 0.0
var vision_range := Tuning.VISION_RANGE

## Counts down from the theft to the merchant noticing. 0 means not running.
var alarm_timer := 0.0
## While positive, the whole town is on edge and guards see further.
var alert_timer := 0.0
## True if a guard had eyes on the yard around the moment of the theft.
var witnessed := false
var last_seen_in_yard := -99.0

var caught_timer := 0.0
var times_caught := 0
var won := false

## Test-menu only: guards cannot see you at all. Lets a playtester walk
## straight to the part they are checking without replaying the stealth.
var ghost := false

var pebble_active := false
var pebble_from := Vector2.ZERO
var pebble_to := Vector2.ZERO
var pebble_t := 0.0
var _throw_cooldown := 0.0

var _camera: Camera2D
var _overlay: WorldOverlay
var _hud: Node
var _folk_spots: Array[Vector2] = []
var _folk_routes: Array = []
var _folk_waits: PackedFloat32Array = PackedFloat32Array()

## What the player is asking for this frame, after keyboard and touch are
## resolved against each other.
var _move_input := Vector2.ZERO
## The on-screen stick's current value, written by the HUD.
var _touch_input := Vector2.ZERO


var audio: Audio


func _ready() -> void:
	_build_audio()
	_build_background()
	_build_actors()
	_build_overlay()
	_build_camera()
	_build_hud()
	_build_debug_menu()


func _build_audio() -> void:
	audio = Audio.new()
	add_child(audio)


func _build_background() -> void:
	var bg := Sprite2D.new()
	bg.texture = load("res://assets/sprites/bg.png")
	bg.centered = false
	bg.z_index = -100
	add_child(bg)


func _build_actors() -> void:
	player = Player.new()
	player.made_noise.connect(_on_noise)
	player.footstep.connect(audio.play_step)
	add_child(player)

	for i in MapData.GUARD_ROUTES.size():
		var g := Guard.new()
		add_child(g)
		g.setup(MapData.GUARD_ROUTES[i], MapData.LOOK_CYCLES.get(i, []))
		guards.append(g)

	_folk_spots = MapData.street_spots()
	for i in FOLK_VARIANTS.size():
		var f := Actor.new()
		f.variant = FOLK_VARIANTS[i]
		# Spread them out deterministically rather than randomly, so a
		# playtest can be repeated.
		f.tile_pos = _folk_spots[(i * 37 + 11) % _folk_spots.size()]
		add_child(f)
		folk.append(f)
		_folk_routes.append([] as Array[Vector2])
		_folk_waits.append(float(i))


func _build_overlay() -> void:
	_overlay = WorldOverlay.new()
	_overlay.game = self
	_overlay.z_index = -50
	add_child(_overlay)


func _build_camera() -> void:
	_camera = Camera2D.new()
	_camera.position_smoothing_enabled = true
	_camera.position_smoothing_speed = 8.0
	# Keep the view inside the map so there is never a black border.
	_camera.limit_left = 0
	_camera.limit_top = 0
	_camera.limit_right = MapData.WIDTH * MapData.TILE
	_camera.limit_bottom = MapData.HEIGHT * MapData.TILE
	add_child(_camera)
	_camera.make_current()


func _build_hud() -> void:
	_hud = preload("res://scripts/hud.gd").new()
	_hud.game = self
	add_child(_hud)


## Let the test menu redraw the HUD after it changes state behind its back.
func refresh_hud() -> void:
	_hud.refresh()


## Only in a debug build or an export tagged "test_menu". In a Play release
## the node is never created, so there is nothing to stumble into.
func _build_debug_menu() -> void:
	var script: GDScript = preload("res://scripts/debug_menu.gd")
	if not script.is_enabled():
		return
	var menu: Node = script.new()
	menu.game = self
	add_child(menu)


func _process(delta: float) -> void:
	if won:
		return
	elapsed += delta
	reason_timer -= delta
	_throw_cooldown -= delta

	if caught_timer > 0.0:
		caught_timer -= delta
		if caught_timer <= 0.0:
			_throw_out()
		return

	_read_input()
	player.step(delta, _move_input)
	_step_pickups()
	_step_alarm(delta)
	_step_pebble(delta)
	_step_guards(delta)
	_step_folk(delta)

	if player.has_deed and player.tile_pos.x < MapData.EXIT_X:
		_win()


func _read_input() -> void:
	# Keyboard wins while a key is held, otherwise the on-screen stick does.
	# Kept this way round so a desktop tester can grab the keyboard without
	# the stick's last value sticking, and a phone never sees the keyboard.
	var kb := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	_move_input = kb if kb != Vector2.ZERO else _touch_input

	# Sneak toggles rather than being held: on a phone there is no spare
	# thumb to hold anything, so the keyboard matches the touch button.
	if Input.is_action_just_pressed("sneak"):
		player.sneaking = not player.sneaking
		_hud.set_sneak(player.sneaking)
	if Input.is_action_just_pressed("throw_pebble"):
		do_throw()
	if Input.is_action_just_pressed("interact"):
		do_action()


## Called by the HUD's virtual joystick.
func set_move_input(v: Vector2) -> void:
	_touch_input = v


func _step_pickups() -> void:
	if not player.owns_worker_coat and player.tile_pos.distance_to(MapData.COAT) < 0.9:
		player.pick_up_coat()
		audio.play("pick")
		_hud.show_toast(
			"A worker's coat on the washing line. Tap it in the bar to wear it, out of sight.", 4.0
		)
		_hud.refresh()


## The theft is not the hard part; getting out afterwards is. What happens
## when the alarm goes depends on whether anyone could tie the theft to the
## coat you are wearing.
func _step_alarm(delta: float) -> void:
	if alarm_timer > 0.0:
		alarm_timer -= delta
		if alarm_timer <= 0.0:
			audio.play("alarm")
			if witnessed and player.outfit == Player.Outfit.WORKER:
				player.wanted = true
				_hud.show_toast(
					"\"Thief! A man in a blue work coat!\" Every guard now looks for that coat.", 4.5
				)
			else:
				alert_timer = Tuning.ALERT_TIME
				_hud.show_toast(
					"The merchant finds his chest empty and shouts for the guards. "
					+ "Nobody saw who did it, but they are on edge.", 4.5
				)
				var g: Guard = guards[2]
				g.investigate(Vector2(MapData.CHEST.x + 0.5, MapData.CHEST.y + 1.7))
				g.alert = 3.0
			_hud.refresh()

	if alert_timer > 0.0:
		alert_timer -= delta
		vision_range = Tuning.VISION_RANGE_ALERT
	else:
		vision_range = Tuning.VISION_RANGE


func _step_pebble(delta: float) -> void:
	if not pebble_active:
		return
	pebble_t += delta / Tuning.THROW_FLIGHT_TIME
	if pebble_t >= 1.0:
		pebble_active = false
		audio.play("land")
		_on_noise(pebble_to, Tuning.THROW_NOISE_RADIUS)


func _step_guards(delta: float) -> void:
	var out_of_place := player.is_out_of_place()
	var closest := 0.0

	for g in guards:
		var sees := g.can_see(player.tile_pos, player.is_hiding() or ghost, vision_range)
		if sees and MapData.in_yard(player.tile_pos):
			last_seen_in_yard = elapsed
			if player.has_deed and alarm_timer > 0.0:
				witnessed = true
		# Being seen only matters if you look wrong. A beggar on the street
		# is invisible in the way that matters.
		var reacting := sees and out_of_place
		var was_seeing := g.sees_player
		g.step(delta, player.tile_pos, reacting)
		# The sting fires on the moment of being noticed, not every frame.
		if g.sees_player and not was_seeing:
			audio.play("spot")
		g.set_loud(suspicion > 0.6)
		if reacting:
			var d := player.tile_pos.distance_to(g.tile_pos)
			closest = maxf(closest, 1.0 - d / vision_range)
			suspicion_reason = player.why_suspicious()
			reason_timer = 2.0

	if closest > 0.0:
		var hood := Tuning.SUS_HOOD_FACTOR if player.hood_up else 1.0
		suspicion = minf(1.0, suspicion + delta * (Tuning.SUS_BASE_RATE + closest * Tuning.SUS_CLOSE_RATE) * hood)
	else:
		suspicion = maxf(0.0, suspicion - delta * Tuning.SUS_DECAY)

	if suspicion >= 1.0 and caught_timer <= 0.0:
		caught_timer = Tuning.CAUGHT_TIME
		audio.play("caught")
		_hud.flash()


func _step_folk(delta: float) -> void:
	for i in folk.size():
		var f: Actor = folk[i]
		f.is_moving = false
		if _folk_waits[i] > 0.0:
			_folk_waits[i] -= delta
			continue
		var route: Array[Vector2] = _folk_routes[i]
		if route.is_empty():
			var spot: Vector2 = _folk_spots[randi() % _folk_spots.size()]
			_folk_routes[i] = GridNav.find_path(f.tile_pos, spot)
			_folk_waits[i] = 1.0 + randf() * 3.0
			continue
		f.follow_route(route, 1.2, delta)


func _on_noise(at: Vector2, radius: float) -> void:
	for g in guards:
		if g.tile_pos.distance_to(at) < radius and not g.sees_player:
			g.investigate(at)


# --- actions, called by the HUD ---

## What the big button does right now, or "" when there is nothing to do.
func current_action() -> String:
	if player.is_hiding():
		return "Leave"
	if not player.has_deed:
		var chest := Vector2(MapData.CHEST.x + 0.5, MapData.CHEST.y + 0.9)
		if player.tile_pos.distance_to(chest) < 1.5:
			return "Take deed"
	for spot in MapData.HIDE_SPOTS:
		if player.tile_pos.distance_to(Vector2(spot.x + 0.5, spot.y + 0.9)) < 1.45:
			return "Hide"
	return ""


func do_action() -> void:
	if won or caught_timer > 0.0:
		return
	match current_action():
		"Leave":
			player.leave_hiding()
			audio.play("hide")
		"Take deed":
			_take_deed()
		"Hide":
			for spot in MapData.HIDE_SPOTS:
				if player.tile_pos.distance_to(Vector2(spot.x + 0.5, spot.y + 0.9)) < 1.45:
					player.enter_hiding(spot)
					audio.play("hide")
					if _anyone_sees():
						suspicion = minf(1.0, suspicion + Tuning.SUS_SEEN_HIDING)
						_hud.show_toast("They saw you dive in!", 2.5)
					break
	_hud.refresh()


func _take_deed() -> void:
	player.has_deed = true
	if _anyone_sees() or elapsed - last_seen_in_yard < Tuning.WITNESS_WINDOW:
		witnessed = true
	alarm_timer = Tuning.ALARM_DELAY
	audio.play("deed")
	_hud.show_toast("You have the deed! Now get it out of town.", 3.2)


func do_throw() -> void:
	if won or player.is_hiding() or _throw_cooldown > 0.0 or caught_timer > 0.0:
		return
	_throw_cooldown = Tuning.THROW_COOLDOWN
	audio.play("throw")
	var dir := {
		"right": Vector2.RIGHT, "left": Vector2.LEFT,
		"up": Vector2.UP, "down": Vector2.DOWN,
	}.get(player.facing, Vector2.RIGHT) as Vector2
	# Walk the pebble forward until it meets a wall, so it never lands inside one.
	var to := player.tile_pos - Vector2(0.0, 0.3)
	for i in int(Tuning.THROW_RANGE / 0.25):
		var next := to + dir * 0.25
		if MapData.is_solid(int(floor(next.x)), int(floor(next.y))):
			break
		to = next
	pebble_from = player.tile_pos - Vector2(0.0, 0.8)
	pebble_to = to
	pebble_t = 0.0
	pebble_active = true
	if _anyone_sees():
		suspicion = minf(1.0, suspicion + Tuning.SUS_SEEN_THROWING)


func begin_change(to_worker: bool) -> void:
	var target := Player.Outfit.WORKER if to_worker else Player.Outfit.RAGS
	# Every refusal says why. A tap that makes the click sound and then does
	# nothing reads as a broken button, not as a rule.
	if player.is_hiding():
		_hud.show_toast("Not while you are in the haystack.", 1.6)
		return
	if player.is_changing():
		return
	if player.outfit == target:
		return
	if to_worker and not player.owns_worker_coat:
		_hud.show_toast("You have no worker's coat yet.", 1.8)
		return
	player.begin_change(target)
	# The rustle plays as the change starts, not when it finishes: the 0.8s
	# of standing there helpless is the cost, and it should be audible.
	audio.play("wear")
	# Changing in the open is the classic mistake, so it costs a lot.
	if _anyone_sees():
		suspicion = minf(1.0, suspicion + Tuning.SUS_SEEN_CHANGING)
		suspicion_reason = "Seen changing clothes"
		reason_timer = 3.0
		_hud.show_toast("Someone saw you change!", 2.5)


## Pulling the hood up or down. Routed through here so it makes a sound.
func toggle_hood() -> void:
	if player.is_hiding():
		_hud.show_toast("Not while you are in the haystack.", 1.6)
		return
	player.toggle_hood()
	audio.play("wear")
	_hud.refresh()


func _anyone_sees() -> bool:
	for g in guards:
		if g.can_see(player.tile_pos, player.is_hiding() or ghost, vision_range):
			return true
	return false


func _throw_out() -> void:
	times_caught += 1
	var msg := "Caught! The guards throw you out at the west gate."
	if player.has_deed:
		msg += " They took the deed back to the chest."
	player.reset_after_caught()
	suspicion = 0.0
	alarm_timer = 0.0
	alert_timer = 0.0
	witnessed = false
	for g in guards:
		g.reset()
	_hud.clear_flash()
	_hud.show_toast(msg, 4.0)
	_hud.refresh()


func _win() -> void:
	won = true
	audio.play("win")
	_hud.show_win(elapsed, times_caught)


# --- the test menu calls these ---
#
# The production plan wants a test menu from the demo onward, so that nobody
# has to replay twenty minutes to check one thing. Everything below exists to
# put the game into a given state in one tap.

## Put Bram somewhere, without caring what is in the way.
func debug_teleport(to: Vector2) -> void:
	player.tile_pos = to
	player.leave_hiding()
	suspicion = 0.0


func debug_grant_coat() -> void:
	player.pick_up_coat()
	_hud.refresh()


## Hand over the deed without the theft, or take it back again.
func debug_set_deed(held: bool) -> void:
	player.has_deed = held
	if not held:
		alarm_timer = 0.0
		player.wanted = false
	_hud.refresh()


## Skip the wait and let the merchant notice right now.
func debug_trigger_alarm() -> void:
	if not player.has_deed:
		player.has_deed = true
	alarm_timer = 0.01
	_hud.refresh()


## Put the whole town on edge, as an unwitnessed theft does.
func debug_set_alert(on: bool) -> void:
	alert_timer = Tuning.ALERT_TIME if on else 0.0


## Name the blue coat as the thief's, which is the hard half of the level.
func debug_set_wanted(on: bool) -> void:
	player.wanted = on
	_hud.refresh()


func debug_set_suspicion(value: float) -> void:
	suspicion = clampf(value, 0.0, 1.0)


## Back to the opening state, without quitting.
func debug_restart() -> void:
	player.reset_after_caught()
	player.owns_worker_coat = false
	player.outfit = Player.Outfit.RAGS
	player.hood_up = true
	player.sneaking = false
	suspicion = 0.0
	alarm_timer = 0.0
	alert_timer = 0.0
	witnessed = false
	last_seen_in_yard = -99.0
	caught_timer = 0.0
	times_caught = 0
	elapsed = 0.0
	won = false
	pebble_active = false
	for g in guards:
		g.reset()
	_hud.clear_flash()
	_hud.set_sneak(false)
	_hud.hide_win()
	_hud.refresh()


## A one-line summary for the test menu to show.
func debug_state_line() -> String:
	return "t=%ds  caught=%d  sus=%.2f  %s%s%s" % [
		int(elapsed), times_caught, suspicion,
		"deed " if player.has_deed else "",
		"wanted " if player.wanted else "",
		"alert" if alert_timer > 0.0 else "",
	]
