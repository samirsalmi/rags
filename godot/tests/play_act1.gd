# Plays the Act 1 slice from a new game to the end, headless, the way a
# player would: walk up to someone, press the action button, tap through
# their dialogue (always taking the first choice), and travel between maps.
#
#   godot --headless --path godot res://tests/play_act1.tscn
#
# Prints each step and exits non-zero if the story gets stuck.

extends Node

var ex: Node
var failures := 0


func _ready() -> void:
	Story.delete_save()
	Story.new_game()
	ex = load("res://scenes/explore.tscn").instantiate()
	add_child(ex)
	await get_tree().process_frame
	await _finish_dialogue()          # the intro
	await _finish_dialogue()          # Mags on arrival
	_expect(Story.has_flag("met_mags"), "met Old Mags on arrival")

	for m in ["hob", "nell", "sim", "brack", "wren"]:
		await _talk(m)
	_expect(Story.mentors_met() == 5, "met all five mentors")
	await _talk("mags")
	_expect(Story.has_flag("job_notice"), "Mags gave the notice job")

	# Walk out north to the road, along it to the town.
	await _walk_into_exit("road")
	_expect(ex.map_id == "road", "on the road")
	await _finish_dialogue()
	await _walk_into_exit("town")
	_expect(ex.map_id == "town", "in town")
	await _finish_dialogue()
	_expect(Story.unlocked.has("town"), "town unlocked for fast travel")
	await _talk("edda")
	_expect(Story.has_item("bread"), "Edda gave bread")
	await _talk("notice")
	_expect(Story.has_item("notice"), "took the notice")

	ex.travel_to("warren")
	await get_tree().process_frame
	_expect(ex.map_id == "warren", "fast travelled back to the Warren")
	await _talk("wren")
	_expect(Story.has_flag("read_notice"), "Wren read the notice")
	await _talk("mags")
	_expect(Story.has_flag("day1_done"), "day one finished")
	_expect(Story.rank() != "Stranger", "Warren trust rose (now %s, %d)" % [Story.rank(), Story.trust])
	_expect(Story.has_save(), "the game saved")

	print("\nPlaythrough %s." % ("passed" if failures == 0 else "FAILED (%d)" % failures))
	get_tree().quit(1 if failures else 0)


func _expect(c: bool, what: String) -> void:
	print(("  PASS  " if c else "  FAIL  ") + what)
	if not c:
		failures += 1


func _finish_dialogue() -> void:
	for i in 400:
		await get_tree().process_frame
		if not ex.dlg.active:
			if i > 2:
				return
			continue
		if ex.dlg._choosing:
			var b: Button = ex.dlg._choices.get_child(0)
			b.pressed.emit()
		else:
			ex.dlg._tap()
			ex.dlg._tap()


func _npc(id: String) -> Walker:
	for n in ex.npcs:
		if n.npc_id == id:
			return n
	return null


func _talk(id: String) -> void:
	var n := _npc(id)
	if n == null:
		_expect(false, "%s is on this map" % id)
		return
	ex.player.position = ex.snap(n.position + Vector2(0, 8))
	await get_tree().process_frame
	var near: Walker = ex.nearest_interactable()
	_expect(near == n, "can talk to %s (standing %d px away)" % [id, int(ex.player.position.distance_to(n.position))])
	ex.do_action()
	await _finish_dialogue()


func _walk_into_exit(to: String) -> void:
	for e in ex.def["exits"]:
		if e["to"] == to:
			var r: Rect2 = e["rect"]
			ex._exit_lock = 0.0
			for y in range(int(r.position.y), int(r.end.y)):
				for x in range(int(r.position.x), int(r.end.x)):
					if ex.can_stand(Vector2(x, y)):
						ex.player.position = Vector2(x, y)
						for k in 5:
							await get_tree().process_frame
						return
	_expect(false, "found the exit to %s" % to)
