# Generates the sound effects as WAV files.
#
#   Godot_v4.8-stable_win64_console.exe --headless --path godot --script res://tools/make_sfx.gd
#
# The browser prototype has no audio files: it synthesises everything with
# WebAudio oscillators and filtered noise. Those recipes are the sound design,
# and they are already tuned, so this ports them rather than inventing new
# ones — a square wave sliding 660 -> 900 Hz is the "spotted" sting, and it
# should stay that.
#
# Keeping it as a generator instead of committing opaque binaries means the
# sounds stay editable: change a number in SOUNDS below, re-run, listen.
# jsfxr is still the right tool for inventing a *new* sound; this is for
# keeping the ones that already work.
#
# Output goes to res://assets/sfx/*.wav, which IS committed, so the game runs
# without anyone needing to run this.

extends SceneTree

## 22 kHz is plenty for short retro effects and keeps the files tiny.
const RATE := 44100 / 2
## Fixed seed, so re-running produces byte-identical files and a rebuild
## does not show up as a spurious diff.
const NOISE_SEED := 20261217

## Every sound, as a list of layers. Each layer is one of:
##   {"tone": hz, "dur": s, "at": s, "vol": v, "slide": hz, "type": "square"|"triangle"}
##   {"noise": hz, "q": q, "dur": s, "at": s, "vol": v}
## "at" and "slide" default to 0, "vol" to 0.3, "type" to square.
const SOUNDS := {
	# Footsteps: a filtered click, pitched by what is underfoot. Planks are
	# the yard, and they are duller and louder than the street.
	"step_stone": [{"noise": 2500.0, "q": 2.0, "dur": 0.05, "vol": 0.15}],
	"step_dirt": [{"noise": 1100.0, "q": 2.0, "dur": 0.05, "vol": 0.15}],
	"step_plank": [{"noise": 500.0, "q": 2.0, "dur": 0.05, "vol": 0.25}],

	# Picking something up: two rising notes, E5 then B5.
	"pick": [
		{"tone": 659.26, "dur": 0.08, "vol": 0.2},
		{"tone": 987.77, "dur": 0.12, "at": 0.06, "vol": 0.2},
	],

	# Changing clothes: two cloth rustles.
	"wear": [
		{"noise": 2500.0, "q": 0.7, "dur": 0.18, "vol": 0.3},
		{"noise": 1800.0, "q": 0.7, "dur": 0.18, "at": 0.12, "vol": 0.25},
	],

	# Spotted: a short rising sting. Has to cut through everything.
	"spot": [{"tone": 660.0, "dur": 0.1, "vol": 0.18, "slide": 900.0}],

	# The merchant's alarm: two falling blasts.
	"alarm": [
		{"tone": 1800.0, "dur": 0.25, "vol": 0.18, "slide": 1300.0},
		{"tone": 1800.0, "dur": 0.35, "at": 0.3, "vol": 0.18, "slide": 1300.0},
	],

	# Caught: everything falls.
	"caught": [
		{"tone": 300.0, "dur": 0.2, "vol": 0.3, "slide": 150.0},
		{"tone": 200.0, "dur": 0.4, "at": 0.2, "vol": 0.3, "slide": 90.0},
	],

	# The deed: a four-note arpeggio, C5 E5 G5 C6. The one unambiguously
	# good thing that happens in the demo, so it gets a chord.
	"deed": [
		{"tone": 523.25, "dur": 0.18, "at": 0.0, "vol": 0.25},
		{"tone": 659.26, "dur": 0.18, "at": 0.07, "vol": 0.25},
		{"tone": 783.99, "dur": 0.18, "at": 0.14, "vol": 0.25},
		{"tone": 1046.50, "dur": 0.18, "at": 0.21, "vol": 0.25},
	],

	"hide": [{"noise": 900.0, "q": 0.6, "dur": 0.25, "vol": 0.3}],
	"throw": [{"noise": 3000.0, "q": 0.8, "dur": 0.12, "vol": 0.15}],
	"land": [
		{"tone": 1200.0, "dur": 0.05, "vol": 0.2},
		{"tone": 2600.0, "dur": 0.06, "vol": 0.0},
		{"noise": 2600.0, "q": 3.0, "dur": 0.06, "vol": 0.25},
	],

	# Winning: a seven-note triangle-wave run up two octaves.
	"win": [
		{"tone": 261.63, "dur": 0.4, "at": 0.0, "vol": 0.3, "type": "triangle"},
		{"tone": 329.63, "dur": 0.4, "at": 0.1, "vol": 0.3, "type": "triangle"},
		{"tone": 392.00, "dur": 0.4, "at": 0.2, "vol": 0.3, "type": "triangle"},
		{"tone": 523.25, "dur": 0.4, "at": 0.3, "vol": 0.3, "type": "triangle"},
		{"tone": 659.26, "dur": 0.4, "at": 0.4, "vol": 0.3, "type": "triangle"},
		{"tone": 783.99, "dur": 0.4, "at": 0.5, "vol": 0.3, "type": "triangle"},
		{"tone": 1046.50, "dur": 0.4, "at": 0.6, "vol": 0.3, "type": "triangle"},
	],

	"click": [{"tone": 880.0, "dur": 0.04, "vol": 0.1}],
}

const OUT_DIR := "res://assets/sfx"


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var total := 0
	for sound_name: String in SOUNDS:
		var layers: Array = SOUNDS[sound_name]
		var samples := _render(layers)
		var stream := AudioStreamWAV.new()
		stream.format = AudioStreamWAV.FORMAT_16_BITS
		stream.mix_rate = RATE
		stream.stereo = false
		stream.data = _to_pcm16(samples)
		var path := "%s/%s.wav" % [OUT_DIR, sound_name]
		var err := stream.save_to_wav(path)
		if err != OK:
			push_error("could not write %s: %d" % [path, err])
			quit(1)
			return
		var bytes := stream.data.size()
		total += bytes
		print("  %-12s %5.2fs  %6d bytes" % [sound_name, samples.size() / float(RATE), bytes])
	print("\n%d sounds, %.1f KB total." % [SOUNDS.size(), total / 1024.0])
	quit(0)


## Mix every layer of one sound into a single buffer of floats in -1..1.
func _render(layers: Array) -> PackedFloat32Array:
	var length := 0.0
	for layer: Dictionary in layers:
		length = maxf(length, float(layer.get("at", 0.0)) + float(layer["dur"]))
	var out := PackedFloat32Array()
	out.resize(int(ceil(length * RATE)) + 1)

	var rng := RandomNumberGenerator.new()
	rng.seed = NOISE_SEED

	for layer: Dictionary in layers:
		var vol := float(layer.get("vol", 0.3))
		if vol <= 0.0:
			continue
		if layer.has("tone"):
			_add_tone(out, layer, vol)
		else:
			_add_noise(out, layer, vol, rng)
	return out


## A square or triangle oscillator with an optional exponential pitch slide
## and an exponential decay, matching WebAudio's ramp behaviour.
func _add_tone(out: PackedFloat32Array, layer: Dictionary, vol: float) -> void:
	var freq := float(layer["tone"])
	var dur := float(layer["dur"])
	var at := float(layer.get("at", 0.0))
	var slide := float(layer.get("slide", 0.0))
	var triangle: bool = str(layer.get("type", "square")) == "triangle"

	var start := int(at * RATE)
	var count := int(dur * RATE)
	var phase := 0.0
	for i in count:
		var idx := start + i
		if idx >= out.size():
			break
		var t := i / float(RATE)
		var f := freq
		if slide > 0.0:
			f = freq * pow(slide / freq, t / dur)
		phase += TAU * f / RATE
		var wave := 0.0
		if triangle:
			wave = asin(sin(phase)) * 2.0 / PI
		else:
			wave = 1.0 if sin(phase) >= 0.0 else -1.0
		out[idx] += wave * _envelope(t, dur, vol)


## White noise through a biquad band-pass, which is what gives the footsteps
## and cloth their character. Coefficients are the standard RBJ cookbook.
func _add_noise(
	out: PackedFloat32Array, layer: Dictionary, vol: float, rng: RandomNumberGenerator
) -> void:
	var centre := float(layer["noise"])
	var q := float(layer.get("q", 1.0))
	var dur := float(layer["dur"])
	var at := float(layer.get("at", 0.0))

	var w0 := TAU * centre / RATE
	var alpha := sin(w0) / (2.0 * q)
	var a0 := 1.0 + alpha
	var b0 := alpha / a0
	var b2 := -alpha / a0
	var a1 := -2.0 * cos(w0) / a0
	var a2 := (1.0 - alpha) / a0

	var x1 := 0.0
	var x2 := 0.0
	var y1 := 0.0
	var y2 := 0.0

	var start := int(at * RATE)
	var count := int(dur * RATE)
	for i in count:
		var idx := start + i
		if idx >= out.size():
			break
		var x0 := rng.randf_range(-1.0, 1.0)
		# b1 is 0 for a band-pass, so the x1 term drops out.
		var y0 := b0 * x0 + b2 * x2 - a1 * y1 - a2 * y2
		x2 = x1
		x1 = x0
		y2 = y1
		y1 = y0
		out[idx] += y0 * _envelope(i / float(RATE), dur, vol)


## 5 ms linear attack so nothing clicks on, then exponential decay to silence.
func _envelope(t: float, dur: float, vol: float) -> float:
	const ATTACK := 0.005
	if t < ATTACK:
		return vol * t / ATTACK
	var span := maxf(dur - ATTACK, 0.0001)
	return vol * pow(0.001 / vol, (t - ATTACK) / span)


## Clip and convert to little-endian signed 16-bit.
func _to_pcm16(samples: PackedFloat32Array) -> PackedByteArray:
	var bytes := PackedByteArray()
	bytes.resize(samples.size() * 2)
	for i in samples.size():
		var v := clampf(samples[i], -1.0, 1.0)
		var s := int(round(v * 32767.0))
		bytes.encode_s16(i * 2, s)
	return bytes
