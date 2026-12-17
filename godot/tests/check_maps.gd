# Automatic checks for the explorable maps and the dialogue files.
#
#   godot --headless --path godot --script res://tests/check_maps.gd
#
# For every map: each spawn stands on walkable ground, every exit can be
# walked to from the first spawn, every person can be reached, and every exit
# leads to a map and spawn that exist. For the dialogue: every dialogue the
# maps mention exists, every "next" points somewhere real, every speaker is
# known, and every story command is one Story understands.
# Exits non-zero on any failure.

extends SceneTree

const CELL := 2
var failures := 0


func _init() -> void:
	DialogueData.load_all()
	for id in Maps.DATA:
		_check_map(id)
	_check_dialogue()
	if failures == 0:
		print("\nAll map checks passed.")
		quit(0)
	else:
		print("\n%d check(s) FAILED." % failures)
		quit(1)


func _ok(cond: bool, what: String) -> void:
	print(("  PASS  " if cond else "  FAIL  ") + what)
	if not cond:
		failures += 1


func _check_map(id: String) -> void:
	print("\n%s" % id)
	var d: Dictionary = Maps.DATA[id]
	var img: Image = (load(d["walk"]) as Texture2D).get_image()
	var w := img.get_width()
	var h := img.get_height()
	var walk := func(p: Vector2) -> bool:
		return p.x >= 0 and p.y >= 0 and p.x < w and p.y < h and img.get_pixel(int(p.x), int(p.y)).r > 0.5
	var snap := func(p: Vector2) -> Vector2:
		if walk.call(p):
			return p
		for r in range(2, 48, 2):
			for k in 16:
				var q := p + Vector2.from_angle(k * TAU / 16.0) * r
				if walk.call(q):
					return q
		return Vector2(-1, -1)

	for s in d["spawns"]:
		_ok(walk.call(d["spawns"][s]), "spawn '%s' is on walkable ground" % s)

	# Flood fill on a coarse grid from the first spawn.
	var gw := w / CELL
	var gh := h / CELL
	var seen := PackedByteArray()
	seen.resize(gw * gh)
	var start: Vector2 = d["spawns"].values()[0]
	var q: Array[Vector2i] = [Vector2i(int(start.x) / CELL, int(start.y) / CELL)]
	seen[q[0].y * gw + q[0].x] = 1
	while not q.is_empty():
		var c: Vector2i = q.pop_back()
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + o
			if n.x < 0 or n.y < 0 or n.x >= gw or n.y >= gh or seen[n.y * gw + n.x] == 1:
				continue
			if walk.call(Vector2(n.x * CELL + CELL / 2.0, n.y * CELL + CELL / 2.0)):
				seen[n.y * gw + n.x] = 1
				q.append(n)
	var reach := func(p: Vector2) -> bool:
		var c := Vector2i(int(p.x) / CELL, int(p.y) / CELL)
		for dy in range(-4, 5):
			for dx in range(-4, 5):
				var n := c + Vector2i(dx, dy)
				if n.x >= 0 and n.y >= 0 and n.x < gw and n.y < gh and seen[n.y * gw + n.x] == 1:
					return true
		return false

	for s in d["spawns"]:
		_ok(reach.call(d["spawns"][s]), "spawn '%s' is reachable" % s)
	for ex in d["exits"]:
		var r: Rect2 = ex["rect"]
		var hit := false
		for y in range(int(r.position.y), int(r.end.y), 2):
			for x in range(int(r.position.x), int(r.end.x), 2):
				if reach.call(Vector2(x, y)) and walk.call(Vector2(x, y)):
					hit = true
		_ok(hit, "exit to %s can be walked into" % ex["to"])
		var to: Dictionary = Maps.DATA.get(ex["to"], {})
		_ok(not to.is_empty() and to["spawns"].has(ex["spawn"]), "exit to %s lands on spawn '%s', which exists" % [ex["to"], ex["spawn"]])
		if not to.is_empty() and to["spawns"].has(ex["spawn"]):
			var sp: Vector2 = to["spawns"][ex["spawn"]]
			var back := false
			for ex2 in to["exits"]:
				if (ex2["rect"] as Rect2).grow(2).has_point(sp):
					back = true
			_ok(not back, "arriving at %s '%s' does not stand you in an exit" % [ex["to"], ex["spawn"]])
	if d.get("hub", false):
		_ok(d["spawns"].has("travel"), "fast-travel spot exists")
	for n in d["npcs"]:
		var p: Vector2 = snap.call(n["pos"])
		_ok(p.x >= 0 and reach.call(p), "%s can be reached" % n["id"])
		for rule in n.get("talk", []):
			_ok(DialogueData.dialogues.has(rule[1]), "%s's dialogue '%s' exists" % [n["id"], rule[1]])
		if n.get("who", "") != "":
			_ok(DialogueData.speakers.has(n["who"]), "%s's speaker '%s' is known" % [n["id"], n["who"]])
	for rule in d.get("on_enter", []):
		_ok(DialogueData.dialogues.has(rule[1]), "arrival dialogue '%s' exists" % rule[1])


func _check_dialogue() -> void:
	print("\ndialogue")
	var verbs := ["set", "clear", "trust", "goal", "give", "take", "unlock", "save", "toast"]
	var bad := []
	for id in DialogueData.dialogues:
		for s in DialogueData.dialogues[id]:
			if s.has("who") and not DialogueData.speakers.has(s["who"]):
				bad.append("%s: unknown speaker %s" % [id, s["who"]])
			if s.has("next") and not DialogueData.dialogues.has(s["next"]):
				bad.append("%s: next '%s' missing" % [id, s["next"]])
			var cmds: Array = s.get("do", [])
			for opt in s.get("choice", []):
				if opt.has("next") and not DialogueData.dialogues.has(opt["next"]):
					bad.append("%s: choice next '%s' missing" % [id, opt["next"]])
				cmds = cmds + opt.get("do", [])
			for c in cmds:
				var verb: String = c.split(":")[0]
				if not verbs.has(verb):
					bad.append("%s: unknown command %s" % [id, c])
				if verb == "unlock" and not Maps.DATA.has(c.split(":")[1]):
					bad.append("%s: unlocks unknown map %s" % [id, c])
	for b in bad:
		print("  FAIL  " + b)
	failures += bad.size()
	_ok(bad.is_empty(), "%d dialogues, all links, speakers and commands valid" % DialogueData.dialogues.size())
