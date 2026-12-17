# Rags

A top-down pixel-art stealth and settlement game for Android. A ruined smith sneaks
through five towns in disguise to break the Ledger, a debt guild that owns his
children and half the valley, while his hidden camp in the woods grows into a free
town of its own.

Built in Godot 4 (GDScript), released on Google Play. Roughly 18–24 months of
part-time work across eight milestones.

## Play it

**Android:** [download the demo APK](releases/rags-0.1-debug.apk) (26 MB) —
copy it to your phone and tap it. It is a debug build, so Android warns that
the developer is unknown; that is expected. Android 7 and up, arm64.

**Desktop:** open `godot/project.godot` in Godot 4.8 and press F5.

## What's in here

```
docs/
  game-design-document.md   What to build — the full design (574 lines)
  production-plan.md        When to build it — tools, milestones, testing, release, risks
  android-export.md         Getting a build onto your phone
demo/
  index.html                The browser prototype: one street, stealth, disguises
  bg.png                    Street background (480×288)
  chars.png                 Character sheet, 8 variants × 4 directions × 4 frames (16×24 each)
  items.png                 Items: coat, deed, chest, open chest, pebble
godot/                      The real game — milestone 1, the demo rebuilt in Godot 4
```

The `demo/` folder is the **browser prototype**, not the game. It exists to prove the
stealth loop is fun before any Godot work starts. It is the reference to port from,
not code to reuse.

The `godot/` folder is the game proper. It compiles on Godot 4.8 and passes its
level checks, but **nobody has played it yet**. See `godot/README.md`.

## Running the prototype

It needs to be served over HTTP — opening `index.html` as a file works, but the
character icons in the quick bar come out blank, because `canvas.toDataURL()` is
blocked on `file://`.

```powershell
python -m http.server 8777 --directory rags/demo
```

Then open http://localhost:8777.

Controls: drag anywhere to walk (or WASD/arrows), Shift to sneak, Q to throw a
pebble, Space/E to act.

## Where this came from

The design work was done in a Claude chat and lives as artifacts on claude.ai. Those
are the source of truth for the docs; the copies here are snapshots taken
2026-12-17.

| Artifact | Link |
| --- | --- |
| Rags: game design document | https://claude.ai/artifact/BL6nWmQvEg9e5huZ7LFo5k |
| Rags: production plan | https://claude.ai/artifact/4EQ4A47i412kEXfTnRMjgf |
| Rags demo (public) | https://claude.ai/artifact/QNQtZC9rExHh3MnPvohdnd |
| Rags (earlier prototype, public) | https://claude.ai/artifact/DAAPXBfQUrehnysuqwoMVA |

If a doc changes on claude.ai, re-export it rather than editing the copy here — or
pick one side to be authoritative and drop the other.

## Next: the first evening

From the production plan, before any code:

- [ ] Install Godot 4
- [ ] Install LibreSprite (free) or Aseprite (~$20)
- [ ] Create a GitHub account and an empty private repository called `rags`
- [ ] Turn on developer mode and USB debugging on your phone

Then milestone 1 is the one-street demo rebuilt in Godot. Its checklist is in
`docs/production-plan.md`.
