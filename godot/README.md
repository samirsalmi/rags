# The Godot project

Milestone 1: the one-street demo, rebuilt from `../demo/index.html`.

**State:** compiles clean on Godot 4.8, runs headless without errors, and all
21 level checks pass. It has **not been played by a human yet** — nobody has
seen it move. Everything below the line "What is not here yet" is still
missing, and the HUD layout in particular was written blind.

## Opening it

Install Godot 4.8 or newer, then *Import* and pick `project.godot` in this
folder. Press F5 to play.

### Controls

Keyboard, for testing on a desktop:

| Key | Does |
| --- | --- |
| Arrows or WASD | Walk |
| Shift | Sneak on/off |
| Q | Throw a pebble |
| Space or E | Take the deed, hide, leave a haystack |

Bound to **physical** key positions, so WASD stays under the same fingers on
an AZERTY keyboard. Sneak toggles rather than being held, matching the touch
button — on a phone there is no spare thumb to hold anything.

On a phone: drag anywhere to walk (the stick appears under your thumb), and
use the on-screen buttons.

The keyboard is a testing convenience. The phone is the target, and the touch
controls are what get tuned.

To change a binding, use *Project → Project Settings → Input Map*, or edit
`tools/setup_input.gd` and re-run it (see below).

## How it is put together

```
project.godot        Mobile renderer, 480x270 viewport, nearest-neighbour, landscape
icon.svg
scenes/main.tscn     One node, running game.gd. Everything else is built in code.
scripts/
  tuning.gd          Every number worth arguing about, in one place
  map_data.gd        The street: collision grid, spawn points, patrol routes
  grid_nav.gd        Grid collision, BFS routes, line of sight
  actor.gd           Base for anyone drawn from chars.png
  player.gd          Bram: outfits, hood, hiding, sneaking
  guard.gd           Patrol, post, vision cone, investigate, give up
  world_overlay.gd   Vision cones, items, pebble, suspicion meter
  game.gd            The rules: suspicion, the alarm, caught, won
  hud.gd             Touch joystick, buttons, toasts
  debug_menu.gd      The test menu — debug builds only
  audio.gd           Eight-voice sound effect playback
assets/sfx/          14 generated WAVs — see Sound below
tests/
  check_level.gd     The plan's automatic checks — see below
tools/
  setup_input.gd     Writes the input map into project.godot
  check_settings.gd  Reports the settings and key bindings actually in force
  make_sfx.gd        Generates the sound effects
assets/sprites/      bg.png, chars.png, items.png — copied from the prototype
```

Two scaffold decisions worth knowing, because both are meant to be undone:

**Collision is done by hand**, against the grid in `map_data.gd`, not by
Godot's physics. That is so this build and the browser prototype move
identically while the stealth is being tuned — if they feel different, it is
the tuning, not the engine. When the real tile art lands, swap to a
`TileMapLayer` with collision and `CharacterBody2D`.

**Everything is built in code**, not laid out in the editor. It keeps the
scaffold to one scene file, which is easier to review than a binary-ish
`.tscn`. The HUD especially will be far nicer to rebuild visually.

## Automatic checks

The production plan wants these running after every change. No editor needed:

```powershell
& "$env:USERPROFILE\Desktop\Godot_v4.8-stable_win64_console.exe" --headless --path godot --script res://tests/check_level.gd
```

It verifies that nothing spawns inside a wall, that start → coat → chest →
west gate is walkable end to end, that every guard can complete its patrol
loop, that all three haystacks are reachable, and that the chest is inside the
yard while the coat is outside it — which is what makes the disguise the point
of the level rather than decoration. Exits non-zero on failure, ready for CI.

## Sound

The browser prototype has no audio files — it synthesises everything with
WebAudio. Those recipes *are* the sound design and were already tuned, so
`tools/make_sfx.gd` ports them and writes 14 WAVs into `assets/sfx/`:

- Footsteps on stone, dirt and planks (planks are the yard, duller and louder)
- Picking something up, changing clothes, hiding
- Spotted, the merchant's alarm, caught
- Taking the deed, throwing a pebble, it landing, winning, a UI click

The WAVs are committed, so the game runs without anyone generating them. To
change a sound, edit the `SOUNDS` dictionary in `make_sfx.gd` and re-run it;
the noise seed is fixed, so unchanged sounds stay byte-identical and will not
show up as spurious diffs.

```powershell
& $GODOT --headless --path godot --script res://tools/make_sfx.gd
```

> **Keep the import at PCM.** Godot 4.4+ defaults new WAVs to `compress/mode=2`
> (QOA, lossy). The `.import` files here are set to `0` instead. At 165 KB
> total there is nothing worth saving, and lossy compression smears the sharp
> transients that make a footstep read as a footstep. If you add a sound,
> check its `.import` file says `compress/mode=0`.

Playback is `scripts/audio.gd`: eight voices, round-robin, so a footstep
landing under a blaring alarm does not cut it off. Footsteps get ±8% random
pitch so they do not sound like a machine gun. Mute is in the test menu.

## The test menu

Open it with **F1**, or by tapping the **top-left corner three times** within a
second. It pauses the game while it is open.

- **Go to** — the west gate, the coat, outside the yard, the yard chest
- **Give** — the coat, the coat already worn, the deed, or take the deed back
- **Make something happen** — alarm now, put the town on edge or calm it,
  make the guards hunt the blue coat, fill or clear suspicion
- **Cheats** — invisible to guards
- **Restart the demo**

It shows a live state line at the top: elapsed time, times caught, suspicion,
and whether you hold the deed, are wanted, or the town is on edge.

**It is not in a release build.** `debug_menu.gd` is only instantiated when
`OS.is_debug_build()` is true, or when the export carries the custom feature
tag `test_menu`. A Play Store release has neither, so the node is never
created — not merely hidden. To put it in an APK for a playtester, add
`test_menu` under *Feature Tags* in the export preset.

## Tools

Both run headless, like the checks above. `GODOT` below is the path to
`Godot_v4.8-stable_win64_console.exe`.

**`tools/check_settings.gd`** prints the project settings and key bindings as
the *engine* sees them, and exits non-zero if any is not what was intended.

```powershell
& $GODOT --headless --path godot --script res://tools/check_settings.gd
```

**`tools/setup_input.gd`** writes the input map into `project.godot`. Edit its
`ACTIONS` dictionary to change a binding, then re-run it. Safe to run twice.

```powershell
& $GODOT --headless --path godot --script res://tools/setup_input.gd
```

> **`project.godot` is engine-managed.** Anything that calls
> `ProjectSettings.save()` — the editor, or `setup_input.gd` — rewrites the
> whole file. It strips comments, and it drops any value that equals an engine
> default. That is why the file has no comments and no explicit landscape
> orientation: landscape *is* the default, so Godot removed the line. Nothing
> changed. Run `check_settings.gd` rather than reading `project.godot` when you
> want to know what is actually in force, and keep explanations in this README
> instead of in that file, where they will not survive.

## Putting it on a phone

The Android toolchain is set up on this machine and a signed debug APK builds
in about 12 seconds:

```powershell
& $GODOT --headless --path godot --export-debug "Android"
```

It lands at `build/rags-debug.apk` — roughly 26 MB, `com.samirsalmi.rags`,
arm64-v8a, minSdk 24, targetSdk 36. `build/`, `*.apk` and `export_presets.cfg`
are all gitignored: the preset holds keystore passwords and this repo is
public.

Full setup, how to redo it elsewhere, and how to verify a build without a
phone: `../docs/android-export.md`.

## Known rough edges

Found by reading, not by playing — so this list is certainly incomplete:

- **HUD layout is guesswork.** The buttons use anchor presets with hand-picked
  offsets and have never been looked at. Expect them in the wrong places,
  especially on a phone. This is the first thing to fix in the editor.
- **Fonts are wrong.** The guard `?`/`!` marks and the suspicion reason use
  `ThemeDB.fallback_font` at 5–8px. The prototype uses Pixelify Sans, which
  still needs importing; until then the text will not match the pixel art.
- **`window/handheld/orientation=0`** is an enum index whose meaning has moved
  between Godot versions. If the phone comes up portrait, set it in *Project
  Settings* and keep whatever value the editor writes.
- **Nothing has been timed on a phone.** The camera smoothing, the joystick
  deadzone and the walk speed all felt right in a browser at 60fps; none of
  that transfers automatically.

## What is not here yet

Carried over from the demo checklist in `../docs/production-plan.md`:

- [ ] Music, and any ambience. Only effects exist so far.
- [ ] The settings menu: fixed vs floating stick, left-handed layout, vibration
- [ ] Title screen and the "play again" loop
- [ ] Final art. Everything here is the prototype's placeholder pixels.
