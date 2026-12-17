# A guard: patrols a route or stands a post, sees in a cone, investigates
# noises, and gives up after a while.
#
# Guards never chase. Being seen fills the suspicion meter instead, and the
# meter is what catches you. That keeps the demo about staying unremarkable
# rather than about outrunning anyone, which is the point of the game.

class_name Guard
extends Actor

enum Mode { PATROL, WATCH, INVESTIGATE, RETURN }

var mode := Mode.PATROL
## Patrol waypoints in tiles. One entry means a posted guard.
var route_points: Array[Vector2] = []
var look_cycle: Array = []
var is_posted := false

var face_angle := 0.0
var home := Vector2.ZERO
var sees_player := false
var last_seen: Vector2 = Vector2.INF
## Counts down while the guard has reason to be twitchy; drives the '?' mark.
var alert := 0.0

var _waypoint := 0
var _wait := 0.0
var _look_time := 0.0
var _look_index := 0
var _route: Array[Vector2] = []


func setup(points: Array, cycle: Array) -> void:
	route_points.assign(points)
	look_cycle = cycle
	is_posted = points.size() <= 1
	tile_pos = route_points[0]
	home = route_points[0]
	variant = "guard"
	_waypoint = 1 % maxi(route_points.size(), 1)
	if is_posted and not look_cycle.is_empty():
		face_angle = look_cycle[0]


## Can this guard see that point right now? Range, then cone, then walls.
## Hidden players are unseeable, which is the whole value of a haystack.
func can_see(target: Vector2, player_hidden: bool, range_tiles: float) -> bool:
	if player_hidden:
		return false
	var eye := tile_pos - Vector2(0.0, 0.6)
	var head := target - Vector2(0.0, 0.6)
	var to_target := head - eye
	var dist := to_target.length()
	if dist > range_tiles:
		return false
	if dist < Tuning.VISION_POINT_BLANK:
		return true
	var off := wrapf(to_target.angle() - face_angle, -PI, PI)
	if absf(off) > Tuning.VISION_HALF_ANGLE:
		return false
	return GridNav.has_line_of_sight(eye, head)


## Come and look at something — a noise, or where the player just was.
func investigate(at: Vector2) -> void:
	if mode == Mode.INVESTIGATE and last_seen == at:
		return
	mode = Mode.INVESTIGATE
	_route = GridNav.find_path(tile_pos, at)
	_look_time = 0.0
	alert = maxf(alert, 1.5)


func step(delta: float, player_pos: Vector2, seen_now: bool) -> void:
	is_moving = false
	alert = maxf(0.0, alert - delta)

	if seen_now:
		sees_player = true
		last_seen = player_pos
		var want := (player_pos - tile_pos).angle()
		face_angle = _turn_toward(face_angle, want, delta * 10.0)
		mode = Mode.WATCH
		return

	# Just lost sight of them: go and check where they were.
	if sees_player:
		sees_player = false
		if last_seen != Vector2.INF:
			investigate(last_seen)
			alert = maxf(alert, 2.0)
			return

	if mode == Mode.WATCH:
		mode = Mode.PATROL

	match mode:
		Mode.INVESTIGATE:
			if follow_route(_route, Tuning.GUARD_INVESTIGATE, delta):
				# Arrived: look around for a few seconds, then give up.
				_look_time += delta
				face_angle += delta * 2.2
				if _look_time > Tuning.INVESTIGATE_LOOK_TIME:
					mode = Mode.RETURN
					var back := home if is_posted else route_points[_waypoint]
					_route = GridNav.find_path(tile_pos, back)
		Mode.RETURN:
			if follow_route(_route, Tuning.GUARD_RETURN, delta):
				mode = Mode.PATROL
		Mode.PATROL:
			if is_posted:
				_stand_post(delta)
			else:
				_walk_patrol(delta)
		_:
			pass


func _stand_post(delta: float) -> void:
	# Drifted off the post while investigating? Walk back to it first.
	if tile_pos.distance_to(home) > 0.1:
		_route = GridNav.find_path(tile_pos, home)
		mode = Mode.RETURN
		return
	if look_cycle.is_empty():
		return
	_wait -= delta
	if _wait <= 0.0:
		_wait = Tuning.POST_LOOK_INTERVAL
		_look_index = (_look_index + 1) % look_cycle.size()
	face_angle = _turn_toward(face_angle, look_cycle[_look_index], delta * 3.0)


func _walk_patrol(delta: float) -> void:
	if _wait > 0.0:
		_wait -= delta
		return
	var target: Vector2 = route_points[_waypoint]
	var to_target := target - tile_pos
	var dist := to_target.length()
	if dist < 0.08:
		_waypoint = (_waypoint + 1) % route_points.size()
		_wait = Tuning.PATROL_PAUSE
		return
	var stride: float = minf(dist, Tuning.GUARD_PATROL * delta)
	tile_pos += to_target / dist * stride
	facing = Actor.dir_from(to_target)
	is_moving = true
	anim_time += delta * 6.0
	face_angle = _turn_toward(face_angle, to_target.angle(), delta * 6.0)


## Rotate toward an angle the short way round.
static func _turn_toward(from: float, to: float, amount: float) -> float:
	return from + wrapf(to - from, -PI, PI) * minf(1.0, amount)


func reset() -> void:
	tile_pos = home
	mode = Mode.PATROL
	sees_player = false
	last_seen = Vector2.INF
	alert = 0.0
	_route.clear()


func _draw() -> void:
	super()
	# A '?' when something is off, a '!' when they are sure. The mark is the
	# only warning the player gets, so it has to be readable at a glance.
	if sees_player:
		_draw_mark("!" if _loud else "?", Color("#e43b44") if _loud else Color("#fee761"))
	elif alert > 0.0:
		_draw_mark("?", Color("#c0cbdc"))


## Set by the game each frame: true once suspicion is high enough that the
## mark should go red.
var _loud := false

func set_loud(v: bool) -> void:
	_loud = v


func _draw_mark(text: String, colour: Color) -> void:
	var font := ThemeDB.fallback_font
	var bob := sin(Time.get_ticks_msec() / 1000.0 * 7.0)
	var at := Vector2(0.0, -26.0 + bob)
	draw_string(font, at + Vector2(1, 1), text, HORIZONTAL_ALIGNMENT_CENTER, -1, 8, Color("#181425"))
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_CENTER, -1, 8, colour)
