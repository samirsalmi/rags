# Warren kit build

Builds the Warren from the kit sheets (old kit in art/source/kit, Gemini sheets in art/source/kit2).
Island terraces, one winding road, houses packed in rows, real lighting, walk mask derived from footprints.

    python3 export_game.py   # writes godot/assets/maps/warren_ground.png, warren_walk.png, warren_light.png

The scripts expect to run from this folder with the kit paths in kit.py / newkit.py / build2.py (REPO) pointed at the repo.
`plan.py` draws the layout plan. Mentor and exit positions in godot/scripts/maps.gd were snapped to the walk mask by export_game.py.
