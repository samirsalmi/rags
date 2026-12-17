# Everything the story remembers, and saving it.
#
# Autoloaded as `Story`. Flags are plain strings ("met_mags"), items are
# counts, and Warren trust is one number that maps onto the five ranks from the
# design doc. Dialogue changes all of this through do_command(), so the
# dialogue files can drive the story without code.

extends Node

signal changed()
signal toast(text: String)

const SAVE_PATH := "user://save.json"
const HOME_TOWNS := ["Palmbrook", "Saltreach", "Ironcrag", "Gildmere"]
## Trust needed for each rank, from the design doc's five ranks.
const RANKS := [[0, "Stranger"], [4, "Friend"], [10, "Crew"], [18, "Trusted"], [30, "Warren's"]]
const MENTORS := ["hob", "nell", "sim", "brack", "wren"]

var flags := {}
var items := {}
var trust := 0
var goal := ""
var home_town := "Palmbrook"
var unlocked: Array = []
var map_id := "warren"
var spawn := "start"
var pos := Vector2(-1, -1)


func new_game() -> void:
	flags = {}
	items = {}
	trust = 0
	goal = ""
	home_town = HOME_TOWNS[randi() % HOME_TOWNS.size()]
	unlocked = ["warren"]
	map_id = "warren"
	spawn = "start"
	pos = Vector2(-1, -1)
	changed.emit()


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func save_game() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		push_warning("Could not save: %s" % FileAccess.get_open_error())
		return
	f.store_string(JSON.stringify({
		"version": 1, "flags": flags, "items": items, "trust": trust, "goal": goal,
		"home_town": home_town, "unlocked": unlocked, "map": map_id,
		"pos": [pos.x, pos.y],
	}, "  "))


func load_game() -> bool:
	if not has_save():
		return false
	var data = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if typeof(data) != TYPE_DICTIONARY:
		return false
	flags = data.get("flags", {})
	items = data.get("items", {})
	trust = int(data.get("trust", 0))
	goal = data.get("goal", "")
	home_town = data.get("home_town", "Palmbrook")
	unlocked = data.get("unlocked", ["warren"])
	map_id = data.get("map", "warren")
	var p: Array = data.get("pos", [-1, -1])
	pos = Vector2(p[0], p[1])
	spawn = ""
	changed.emit()
	return true


func delete_save() -> void:
	if has_save():
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))


func has_flag(f: String) -> bool:
	return flags.get(f, false)


func has_item(i: String) -> bool:
	return int(items.get(i, 0)) > 0


func rank() -> String:
	var r: String = RANKS[0][1]
	for pair in RANKS:
		if trust >= pair[0]:
			r = pair[1]
	return r


func mentors_met() -> int:
	var n := 0
	for m in MENTORS:
		if has_flag("met_" + m):
			n += 1
	return n


## A condition from the map or dialogue files: words joined by "&".
## "met_mags" needs the flag, "!met_mags" needs it missing, "has:notice"
## needs the item, "met:5" needs that many mentors met. Empty is always true.
func check(cond: String) -> bool:
	for raw in cond.split("&", false):
		var c := raw.strip_edges()
		var neg := c.begins_with("!")
		if neg:
			c = c.substr(1)
		var ok: bool
		if c.begins_with("has:"):
			ok = has_item(c.substr(4))
		elif c.begins_with("met:"):
			ok = mentors_met() >= int(c.substr(4))
		else:
			ok = has_flag(c)
		if ok == neg:
			return false
	return true


## Fill in {town}, {met} and {rank} in any text shown to the player.
func fill(text: String) -> String:
	return text.replace("{town}", home_town).replace("{met}", str(mentors_met())).replace("{rank}", rank())


## One command from a dialogue "do" list.
func do_command(cmd: String) -> void:
	var i := cmd.find(":")
	var verb := cmd.substr(0, i) if i >= 0 else cmd
	var arg := cmd.substr(i + 1) if i >= 0 else ""
	match verb:
		"set":
			flags[arg] = true
		"clear":
			flags.erase(arg)
		"trust":
			var before := rank()
			trust += int(arg)
			if rank() != before:
				toast.emit("Warren trust: %s" % rank())
		"goal":
			goal = arg
		"give":
			items[arg] = int(items.get(arg, 0)) + 1
			toast.emit("Got: %s" % arg.capitalize())
		"take":
			items[arg] = maxi(0, int(items.get(arg, 0)) - 1)
		"unlock":
			if not unlocked.has(arg):
				unlocked.append(arg)
				toast.emit("You can travel straight to %s now" % Maps.title(arg))
		"save":
			save_game()
		"toast":
			toast.emit(fill(arg))
		_:
			push_warning("Unknown story command: %s" % cmd)
	changed.emit()
