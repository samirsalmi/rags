# Plays the sound effects in assets/sfx/, which tools/make_sfx.gd generates.
#
# A small pool of players rather than one per sound, so overlapping effects
# do not cut each other off — a footstep landing while the alarm is still
# blaring is normal.
#
# Everything here is non-positional. The camera follows Bram and the street
# is one screen wide, so panning would buy nothing.

class_name Audio
extends Node

## How many effects can sound at once. Past this, the oldest is reused.
const VOICES := 8
const SFX_DIR := "res://assets/sfx"

const SOUNDS := [
	"step_stone", "step_dirt", "step_plank",
	"pick", "wear", "spot", "alarm", "caught",
	"deed", "hide", "throw", "land", "win", "click",
]

## Footsteps repeat constantly, so they get a little random pitch to stop
## them sounding like a machine gun. Everything else plays as written.
const VARY_PITCH := {"step_stone": 0.08, "step_dirt": 0.08, "step_plank": 0.08}

var muted := false:
	set(value):
		muted = value
		for p in _players:
			p.volume_db = -80.0 if value else 0.0

var _streams := {}
var _players: Array[AudioStreamPlayer] = []
var _next := 0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	# Keep playing while the test menu has the tree paused, otherwise a
	# sound cuts off mid-note the moment you open it.
	process_mode = Node.PROCESS_MODE_ALWAYS
	for sound_name: String in SOUNDS:
		var path := "%s/%s.wav" % [SFX_DIR, sound_name]
		if not ResourceLoader.exists(path):
			push_warning("missing sound: %s — run tools/make_sfx.gd" % path)
			continue
		_streams[sound_name] = load(path)
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		p.process_mode = Node.PROCESS_MODE_ALWAYS
		add_child(p)
		_players.append(p)


func play(sound_name: String) -> void:
	if muted or not _streams.has(sound_name):
		return
	# Round-robin. Prefer a free player; if they are all busy, take the next
	# one in turn, which steals the oldest.
	var player: AudioStreamPlayer = null
	for p in _players:
		if not p.playing:
			player = p
			break
	if player == null:
		player = _players[_next]
		_next = (_next + 1) % _players.size()

	player.stream = _streams[sound_name]
	var vary: float = VARY_PITCH.get(sound_name, 0.0)
	player.pitch_scale = 1.0 if vary == 0.0 else _rng.randf_range(1.0 - vary, 1.0 + vary)
	player.play()


## Footsteps come through as a surface name from the player.
func play_step(surface: String) -> void:
	play("step_" + surface)
