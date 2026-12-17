# Prints the project settings and input actions that actually matter, as the
# engine sees them rather than as project.godot happens to spell them.
#
#   Godot_v4.8-stable_win64_console.exe --headless --path godot --script res://tools/check_settings.gd
#
# Worth having because ProjectSettings.save() drops any value equal to the
# engine default, so a setting vanishing from project.godot does not mean it
# changed. This says what is in force.

extends SceneTree

const WANT := {
	"display/window/size/viewport_width": 480,
	"display/window/size/viewport_height": 270,
	"display/window/stretch/mode": "canvas_items",
	"display/window/handheld/orientation": 0,
	"rendering/textures/canvas_textures/default_texture_filter": 0,
	"rendering/renderer/rendering_method": "mobile",
	# Android export refuses to run without this, and nothing else notices it
	# is missing until the export fails.
	"rendering/textures/vram_compression/import_etc2_astc": true,
}

const EXPECTED_ACTIONS := [
	"move_left", "move_right", "move_up", "move_down",
	"sneak", "throw_pebble", "interact", "debug_menu",
]

var _bad := 0


func _initialize() -> void:
	print("Project settings in force\n")
	for key: String in WANT:
		var actual: Variant = ProjectSettings.get_setting(key)
		var want: Variant = WANT[key]
		var ok: bool = actual == want
		if not ok:
			_bad += 1
		print("  %s %-55s %s" % ["PASS " if ok else "FAIL ", key, str(actual)])

	print("\nInput actions\n")
	for action: String in EXPECTED_ACTIONS:
		var exists := InputMap.has_action(action)
		if not exists:
			_bad += 1
			print("  FAIL  %s is missing" % action)
			continue
		var keys: Array[String] = []
		for ev in InputMap.action_get_events(action):
			if ev is InputEventKey:
				keys.append(OS.get_keycode_string(ev.physical_keycode))
		print("  PASS  %-14s %s" % [action, ", ".join(keys)])

	print("")
	if _bad == 0:
		print("All settings and actions are as intended.")
		quit(0)
	else:
		print("%d problem(s)." % _bad)
		quit(1)
