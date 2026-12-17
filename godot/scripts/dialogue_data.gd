# The dialogue files, loaded once: speakers and dialogues by id.
# Kept apart from DialogueBox so the headless checks can read the data
# without the Story autoload, which only exists in the running game.

class_name DialogueData
extends RefCounted

const FILES := ["res://dialogue/act1.json"]

static var speakers := {}
static var dialogues := {}


static func load_all() -> void:
	if not dialogues.is_empty():
		return
	for path in FILES:
		var data = JSON.parse_string(FileAccess.get_file_as_string(path))
		if typeof(data) != TYPE_DICTIONARY:
			push_error("Bad dialogue file: %s" % path)
			continue
		speakers.merge(data.get("speakers", {}), true)
		dialogues.merge(data.get("dialogues", {}), true)
