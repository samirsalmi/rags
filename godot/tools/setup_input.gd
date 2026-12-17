# Writes the input map into project.godot.
#
#   Godot_v4.8-stable_win64_console.exe --headless --path godot --script res://tools/setup_input.gd
#
# Done as a script rather than by hand because Godot's serialisation of
# InputEventKey into project.godot is long and easy to get subtly wrong.
# Let the engine write its own format.
#
# Safe to re-run: it overwrites these actions and leaves everything else.
#
# The keyboard is for desktop testing only. The phone is the real target, and
# the on-screen controls are what get tuned.

extends SceneTree

## Physical keycodes, so the bindings follow the key's position rather than
## its letter. On an AZERTY keyboard WASD stays where ZQSD is printed.
const ACTIONS := {
	"move_left": [KEY_LEFT, KEY_A],
	"move_right": [KEY_RIGHT, KEY_D],
	"move_up": [KEY_UP, KEY_W],
	"move_down": [KEY_DOWN, KEY_S],
	"sneak": [KEY_SHIFT],
	"throw_pebble": [KEY_Q],
	"interact": [KEY_SPACE, KEY_E],
	# Opens the test menu, in builds that have one. On a phone, three taps
	# in the top-left corner do the same.
	"debug_menu": [KEY_F1],
}

## Below this, a held direction counts as nothing. Keys are all-or-nothing so
## it barely matters here, but it is what a gamepad stick would use.
const DEADZONE := 0.2


func _initialize() -> void:
	for action_name: String in ACTIONS:
		var events: Array = []
		for keycode: int in ACTIONS[action_name]:
			var ev := InputEventKey.new()
			ev.physical_keycode = keycode
			events.append(ev)
		ProjectSettings.set_setting(
			"input/" + action_name, {"deadzone": DEADZONE, "events": events}
		)
		print("  set input/%s -> %d key(s)" % [action_name, events.size()])

	var err := ProjectSettings.save()
	if err != OK:
		push_error("Could not save project.godot: %d" % err)
		quit(1)
		return
	print("\nWrote %d actions into project.godot." % ACTIONS.size())
	quit(0)
