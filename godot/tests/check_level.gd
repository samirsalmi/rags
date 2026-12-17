# Automatic checks, run without opening the editor:
#
#   Godot_v4.8-stable_win64_console.exe --headless --path godot --script res://tests/check_level.gd
#
# The production plan asks for these from the demo onward: every objective
# reachable, the act finishable, the town never left unwinnable. Cheap to run,
# and they catch the kind of mistake that a playtest finds only after twenty
# minutes of walking.
#
# Exits non-zero if anything fails, so CI can use it later.

extends SceneTree

var _failures: Array[String] = []


func _initialize() -> void:
	print("Checking the one-street demo...\n")

	_check_spawn_points()
	_check_objective_chain()
	_check_guard_routes()
	_check_hide_spots()
	_check_yard_needs_the_yard()

	print("")
	if _failures.is_empty():
		print("All checks passed.")
		quit(0)
	else:
		print("%d check(s) FAILED:" % _failures.size())
		for f in _failures:
			print("  - " + f)
		quit(1)


func _ok(label: String, passed: bool, detail := "") -> void:
	print(("  PASS  " if passed else "  FAIL  ") + label + ("" if detail == "" else "  (" + detail + ")"))
	if not passed:
		_failures.append(label + ("" if detail == "" else ": " + detail))


## Nobody should start or respawn inside a wall.
func _check_spawn_points() -> void:
	print("Spawn points")
	_ok("Bram's start is walkable", GridNav.is_free(MapData.START))
	_ok("The coat is reachable ground", GridNav.is_free(MapData.COAT))
	for i in MapData.GUARD_ROUTES.size():
		var pts: Array = MapData.GUARD_ROUTES[i]
		var all_free := true
		for p: Vector2 in pts:
			if not GridNav.is_free(p):
				all_free = false
		_ok("Guard %d's waypoints are all walkable" % i, all_free)


## The spine of the demo: start, coat, chest, out. If any leg is impossible
## the level cannot be finished, however good the stealth feels.
func _check_objective_chain() -> void:
	print("\nCan the act be finished?")
	var chest_front := Vector2(MapData.CHEST.x + 0.5, MapData.CHEST.y + 1.7)
	var exit_point := Vector2(MapData.EXIT_X - 0.4, MapData.START.y)

	var to_coat := GridNav.find_path(MapData.START, MapData.COAT)
	_ok("start -> worker's coat", not to_coat.is_empty(), "%d tiles" % to_coat.size())

	var to_chest := GridNav.find_path(MapData.COAT, chest_front)
	_ok("coat -> the yard chest", not to_chest.is_empty(), "%d tiles" % to_chest.size())

	var to_exit := GridNav.find_path(chest_front, exit_point)
	_ok("chest -> west gate", not to_exit.is_empty(), "%d tiles" % to_exit.size())

	_ok("the chest tile itself is solid", MapData.is_solid(MapData.CHEST.x, MapData.CHEST.y),
		"you should not be able to stand on it")


## A guard that cannot walk its own route gets stuck and stops being a threat.
func _check_guard_routes() -> void:
	print("\nGuard routes")
	for i in MapData.GUARD_ROUTES.size():
		var pts: Array = MapData.GUARD_ROUTES[i]
		if pts.size() <= 1:
			_ok("Guard %d is a posted guard" % i, MapData.LOOK_CYCLES.has(i),
				"needs a look cycle to turn on the spot")
			continue
		var closed := true
		for j in pts.size():
			var a: Vector2 = pts[j]
			var b: Vector2 = pts[(j + 1) % pts.size()]
			if GridNav.find_path(a, b).is_empty():
				closed = false
		_ok("Guard %d can walk its full loop" % i, closed)


## A haystack you cannot reach is decoration.
func _check_hide_spots() -> void:
	print("\nHiding places")
	for spot in MapData.HIDE_SPOTS:
		var beside := Vector2(spot.x + 0.5, spot.y + 0.9)
		var reachable := not GridNav.find_path(MapData.START, beside).is_empty()
		_ok("haystack at %d,%d is reachable" % [spot.x, spot.y], reachable)


## The yard is the only place rags are wrong. If the chest were outside it,
## the disguise would be pointless and the demo would have no idea in it.
func _check_yard_needs_the_yard() -> void:
	print("\nThe disguise actually matters")
	_ok("the chest is inside the yard", MapData.in_yard(Vector2(MapData.CHEST.x + 0.5, MapData.CHEST.y + 0.9)))
	_ok("the coat is outside the yard", not MapData.in_yard(MapData.COAT),
		"you must be able to get it while still in rags")
	_ok("the start is outside the yard", not MapData.in_yard(MapData.START))
