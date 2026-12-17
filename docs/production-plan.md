# Rags: production plan

Dec 17, 2026 · @Mr.Salmi

Build Rags in Godot, one playable piece at a time: a one-street demo first, then the game act by act, about 18 to 24 months of part-time work to release on Android.

## Tools and setup

Everything below is free except the Google Play account. Setup takes one evening.

| Need | Tool | Why | Cost |
| --- | --- | --- | --- |
| Game engine | Godot 4 | Made for 2D pixel games, exports Android APKs directly, small and fast to learn | Free |
| Code language | GDScript (Godot's own) | Simple, Python-like; Claude writes it well | Free |
| Pixel art | LibreSprite (free) or Aseprite (paid) | Draw sprites and animations frame by frame | Free / about $20 |
| Maps | Godot's built-in TileMap | Paint towns from tiles, set walls and collisions in the same place | Free |
| Sound effects | jsfxr (in the browser) | Makes retro sound effects in seconds, like the ones in the prototype | Free |
| Code storage | GitHub, private repository | Saves every version; Claude can read and change the project there | Free |
| Planning | The two design docs | The design doc says what to build; this plan says when | Free |
| Android testing | Your own phone, USB debugging on | Godot installs the game on the phone in one click | Free |

**First evening:** install Godot 4 and LibreSprite, create a GitHub account and an empty private repository called rags, turn on developer mode and USB debugging on your phone.

## How we work

You are the director and the tester; Claude writes the code and the first-pass art and checks it. Small steps, played on the phone after every step.

| Who | Does |
| --- | --- |
| You | Decide what each feature should feel like, play every build on your phone, say what is wrong, draw or approve the final art |
| Claude | Writes the Godot code, draws placeholder sprites, runs automatic checks, keeps the design doc up to date |
| Friends | Play one act each from the test menu and say where they got confused |

**The loop for every feature:**

1. Pick one small feature from the current milestone (for example "guards turn to look at a thrown pebble").
2. Claude writes it and pushes it to GitHub.
3. You pull it, run it on your phone, and play it for 5 to 10 minutes.
4. You say what feels wrong; Claude fixes it. Repeat until it feels right.
5. Tick it off in the milestone checklist and move to the next one.

**Rules that keep it moving:**

- One feature at a time. Nothing new starts until the current one feels right.
- Placeholder art first, final art later: never wait on art to test a mechanic.
- If the design changes, update the design doc the same day.

## Milestones

The game is built in eight milestones that follow the story's acts, so every milestone ends in a build you can play from start to that point.

*[Diagram in the original doc: roadmap · 8 milestones, about 18 to 24 months part-time]*

The demo is the turning point: if sneaking through one street is not fun, nothing after it will be, so it gets tuned before anything else is built. Times assume a few evenings a week; they shrink if you can give it more.

## The demo: one street

The demo proves the core of the game is fun: sneaking past guards in a disguise to steal one thing. It uses one character body for everyone and one house shape in three sizes.

**Art**

- [ ] Bram: walk animation in 4 directions (front, back, side, side flipped), 4 frames each
- [ ] Colour swaps of Bram for guards, townsfolk and 3 outfits (rags, worker, guard)
- [ ] One house shape in small (2 tiles), medium (3) and large (4)
- [ ] Ground tiles: cobblestone, dirt, grass, wall
- [ ] Props: crate, barrel, haystack (hiding spot), one item to steal

**Gameplay**

- [ ] One street with a market square, an alley and one locked back yard
- [ ] Joystick movement (floating, with fixed as a setting)
- [ ] 4 guards with vision cones, patrol routes, and searching when they lose you
- [ ] Suspicion meter, getting caught and thrown out
- [ ] Disguises: pick up the worker outfit, change out of sight, quick-change bar
- [ ] Sneak button, hiding in the haystack, throwing a pebble
- [ ] Steal the item from the back yard and walk out of town to win
- [ ] Interaction sounds (footsteps, pickup, spotted, caught)

**Done when:** a friend who has never seen it plays it on your phone, understands it without help, and wants to play it again.

## Art plan

Art is the biggest job in the whole game, so it is built from reusable parts and grows in the same order as the milestones.

**Rules for every sprite**

- Characters 16×16 pixels, tiles 16×16, items 10×10, shown at 3× to 4× on the phone.
- One fixed palette of about 32 colours for the whole game, so everything matches.
- One character body for everyone; people differ by colour swaps, hoods, hats and beards drawn as layers.
- Buildings from parts: one shape in three sizes, with different roofs, doors and signs per town.

**Order of work**

| When | What to draw |
| --- | --- |
| Demo | Bram, colour swaps, one house in 3 sizes, 4 ground tiles, 5 props, 1 item |
| Milestone 2 | Home town tile set, Ledger House inside, the Warren camp, the 6 mentors, Lina, prologue scenes |
| Milestone 3 | Cabin, woods, Judge Aldous, crafting icons, food and tool icons |
| Milestone 4 | Hollowford ruins and restored buildings, main villagers, raid cinematic frames |
| Milestone 5 | Tile sets for the other towns (roof and colour changes on the same parts), Teo, dogs |
| Milestone 6 | Highseat, Varro, ending and epilogue scenes, title screen |

**Start with placeholders:** Claude draws simple versions in code (like the prototype), and you replace them with final art when a milestone's gameplay feels right.

## Testing

A 20 to 25 hour game cannot be replayed from the start for every change, so testing is built into the game from the demo onward.

- **Test menu** (hidden, only in test builds): jump to any act or town, give yourself any item, outfit or coins, set trust and reputation, skip time, trigger a raid or an event, make yourself invisible to guards.
- **Story-only mode:** plays every story scene and dialogue in order, skipping the gameplay between them. About an hour, to check the story holds together.
- **Automatic checks** (run by Claude after every change): every item and objective can be reached, every act can be finished, no town can be left unwinnable, and no save file breaks after an update.
- **Split playtesting:** each friend plays one act from the test menu, so nobody needs 25 hours. Watch them play without helping, and note where they stop or get confused.
- **Phone check:** every build runs on your own phone before it counts as done, including on a small screen and in landscape.

## Release

The game ships on Google Play; the only fixed cost is a one-time $25 developer registration, and a new personal account must first pass a 14-day closed test with 12 testers.

- **Before then:** share test builds as APK files with friends (Godot exports them directly), no store needed.
- **Google Play account:** a one-time $25 registration fee, the same for personal and organisation accounts.
- **Closed test:** personal accounts created after 13 November 2023 must run a closed test with at least 12 testers who stay opted in for 14 days in a row before the game can go public. Recruit 15 to 20 friends to be safe, since some drop out.
- **Good moment for it:** run the closed test with the finished demo or the Act 1 build, long before the full game, so the account is ready when the game is.
- **Also possible:** itch.io (free) for a PC or browser version of the demo, to get early feedback.

Sources: [Google Play testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465), [Google Play account fee](https://dev.to/tizoc_araujo_3cd9fb67191f/google-play-personal-account-vs-organization-account-does-the-12-tester-rule-apply-to-you-242n).

## Risks

The biggest risk is the size of the game; every fix below is about keeping each step small enough to finish.

| Risk | What it looks like | How to handle it |
| --- | --- | --- |
| Too big to finish | Months pass with nothing playable | Every milestone ends in a build you can play on your phone; cut features before cutting milestones |
| Art takes forever | Mechanics wait on sprites | Placeholders first; reuse one body and one building shape; final art only after gameplay feels right |
| Losing motivation | Long stretches of invisible work | Share each milestone build with friends; keep a short devlog with screenshots |
| Design keeps changing | Rebuilding finished parts | Changes go into the design doc first; only change a finished milestone if playtesting says it is broken |
| Stealth not fun | Guards feel unfair or too easy | The demo exists to answer this first; tune cones, speed and suspicion until friends enjoy it |
| Too many systems at once | Crafting, building and stealth fight for attention | Each milestone adds one system; the test menu lets each be tested alone |
| Losing work | A broken file or a lost phone | Everything pushed to GitHub after every working change |

---

*Source: [Rags: production plan](https://claude.ai/artifact/4EQ4A47i412kEXfTnRMjgf) — the live doc on claude.ai. This is a local copy taken 2026-12-17.*
