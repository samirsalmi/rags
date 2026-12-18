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

The Warren is Mr.Salmi's own painted sketch of a walled night town on a hill
above a river (`art/source/warren_sketch.png`), used at full size (1536x1024).
Its doors are about the height of Bram, so the cast stands in it at 1x.
`art/warren_sketch.py` lights each mentor's quarter in its own colour, puts a
banner where you walk into it, and holds the hand-traced walk mask. The town is
laid out as if the people who live there built it, one quarter for each mentor:

| Who | Where | Colour and banner |
|---|---|---|
| Old Mags | By the fire in the middle of the market, where every road meets | Warm firelight; purple banner with a gold key |
| Brack | Inside the north gate, between the gate towers | Red torchlight; red banner with crossed swords |
| Hob | The scrap yard in the north-west, under the big pipes and his chimney | Orange forge glow; orange banner with a gear |
| Wren | The green-lit workshop beside the domed house in the west | Green lamplight; green banner with a quill |
| Sim | The landing in the south-west where the sewer spills into the river | Cold blue light; blue banner with a rat |
| Quiet Nell | The dark nook under the stairs at the west end of the lower deck | Left darker than anywhere else, and no banner |

- **Roads:** the gate square leads west to Hob's yard and east to the stairs up
  to the watchtower yard. Both sides come down to the market, so there is
  always a second way round. From the market, roads run south-west to Wren and
  down the stairs to Sim, and south to the lower deck and the docks.
- **Docks:** the boardwalk along the river, the diagonal boardwalk, the east
  piers and the crane are for the townsfolk.
- **Walking:** cobble, yards, stairs and planks are walkable; stalls, the fire,
  Wren's table and the big pipe in Hob's yard are not.
