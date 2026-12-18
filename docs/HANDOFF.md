# Rags: handoff for a new chat

Read this first, then docs/game-design-document.md and docs/production-plan.md.

## Project
2D top-down pixel-art story game "Rags" (Godot 4, GDScript). Repo: samirsalmi/rags. Owner: Mr. Samir Salmi, works from his phone (Claude app); his PC is reachable only by AnyDesk. Claude builds here, pushes to GitHub (always `git fetch` and rebase first, the user also commits from the PC).

## Standing rules
- No Arabic names. Faith optional (Islam only via the traveller Elian, accept or decline).
- Playable characters never fight. Guards may carry weapons. Family is never taken prisoner.
- Setting: late-medieval 1400s-1500s kingdom market town. The Warren is dark, underground-feeling, far from town.
- Town builder: roads auto-drawn, workers invisible, trade is passive income.

## Art direction (decided)
Painted map plus sprite characters did NOT work. Every map is now built from a KIT: tiles and separate sprites on a 32x32 grid, walkability derived from object footprints, real dynamic lighting (dark base plus light sources). The painted Warren (art/source/warren_map_hd.png) is only the layout and mood reference.
Camera: top-down 3/4, NOT isometric. Bram is 46 px tall for scale.

## Assets in the repo
- art/source/kit/: ground, fences, shacks, props, gate_walls, watchtower, big_houses, wren_dome_workshop, hob_sewer_pipes, water_docks, clutter, rocks_trees, ground2_metal_sewer, ground3_more, town_houses_a, town_houses_b, overview_reference.
- art/source/folk/: 20 villagers, 4 views each (standing).
- art/source/animals/: crow (hop, fly, peck), dog_brown, dog_grey, cat_tabby, pig, rat_brown, rat_grey. Dogs/cat/pig: rows = walk left, walk front, walk back, then sit/sleep/scratch/sniff.
- art/source/walk/: Bram walk cycles (hooded: bram_hood_walk_v2.png, hood down: bram_walk.png). 3 rows (front, back, side facing left) x 4 frames.
- art/source/warren_cast_named.png: Bram plus six mentors (Mags, Hob, Nell, Sim, Brack, Wren).
- art/kit_test.py: working example of cutting the sheets and lighting a scene (output art/kit_test*.png).
- Scripts that cut and build live in art/ (see art/README.md).
- IGNORE old v1 walk sheet (deleted) and any painted-map pipeline except as layout reference.

## Walk animation
Mentors and folk only have standing poses: animate them in code (bob, lean, flip side view). Only Bram has real walk frames. Front/back rows are subtle: add a small code bob.

## Next tasks (in order)
1. Build the full Warren from the kit, following the painted layout: three levels, nine stairs, gate and Brack north, Hob's scrap yard NW, Wren's dome W, Sim's sewer SW, Nell's dark nook, Mags's fire in the market, docks and piers SE. Show results in chat only until the user approves.
2. Auto walkability from footprints, dynamic lighting.
3. Integrate into Godot (tile map, sprites, light system), replace the painted Warren.
4. Map button: district-by-district discovery, POIs only once discovered, full map when all visited, fast travel.
5. Redo road and town in the kit style, then the town builder grid.
6. Remaining Act 1: prologue animation, mentor lessons, guards, animals (still to generate).

## Godot tooling
Godot 4.8 Linux editor at /home/claude/godot_bin/ (re-download if missing). Headless checks: godot/tests/check_maps.gd, play_act1.tscn. Web build is published as an artifact via godot/tools/web_for_artifact.py.
