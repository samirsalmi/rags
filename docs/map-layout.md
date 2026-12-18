# Map layout rules

How the explorable maps are laid out so they read at a glance on a phone,
through the 480x270 camera. The rules come from how other top-down games and
level-design writers build towns. The art itself stays our own.

## Where each rule comes from

1. **Paths, edges, districts, nodes, landmarks** (Kevin Lynch, *The Image of the
   City*, as used to explain why Zelda: Breath of the Wild is easy to find your
   way around). Every map has one centre (node), roads that lead somewhere
   (paths), a clear border (edges), quarters that each look different
   (districts), and a landmark you can see beside each node.
2. **Pokémon towns, measured.** About half the ground is walkable, streets are
   3 to 7 tiles wide, walks between doors are nearly straight, and there are
   almost no dead ends.
3. **Stardew Valley map-making guide.** One focal point with everything arranged
   round it; a road hierarchy (main roads, then quieter side lanes); light only
   the main roads; keep heavy detail for open spaces.
4. **Eastward's developers.** Paths should stay visible and line up with screen
   directions; never hide the player behind scenery by accident.
5. **Reducing visual confusion.** Walkable ground has low contrast inside it and
   a clearly different value from walls and obstacles; characters carry the
   most contrast. Check a screenshot in grey to see if it still reads.
6. **Pixel tile guides (Slynyrd).** Few colours on the ground, a busy texture
   always next to a calm one, and check tiles zoomed out.
7. **Payday 2 stealth levels.** Loops and more than one way round; fences and a
   consistent visual language show where areas end.

## How the Warren uses them

The Warren is Mr.Salmi's high-resolution painted map (`art/source/warren_map_hd.png`,
1536x1024), used as it is. Bram is 46 px tall on it, the size of Mr.Salmi's
reference (`art/source/warren_map_walkable.png`); the camera zooms in 2x so the
street around him fills the screen.

**Walking** (`art/warren_walk.py`, preview in `art/warren_walk_preview.png`) is
traced by hand on that map, following Mr.Salmi's highlighted version. The
Warren has three levels, and the only ways between them are stairs:

| Level | What is on it |
|---|---|
| High | The north gate and its stairs, the gate square, the north road east, the road west past Hob's yard to the sewer pipe; the watchtower yard a step higher |
| Market | The fire and the stalls, Wren's street, the road behind the east stalls, the east road and bridge, the front of the east houses |
| Low | The south road above the sewer; below it the docks square, boardwalks and piers, and the sewer bank |

Nine flights of stairs join them. Each level is smoothed into one continuous
shape (no notches or squeezes narrower than 14 px), stairs reach onto the
ground at both ends, and the script checks that no two levels touch except
through stairs. In the game, Bram slides along edges he walks into at an angle
instead of stopping.

| Who | Where |
|---|---|
| Old Mags | Beside the fire in the market |
| Brack | At the foot of the gate stairs |
| Hob | His yard by the workshop in the north-west |
| Wren | In front of her green-lit workshop on Wren's street |
| Sim | The sewer bank at the bottom left |
| Quiet Nell | The dark west end of the south road |
