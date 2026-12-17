# Takes screenshots of the explorable maps, for checking the look without a
# phone. Needs a display (or xvfb-run) and a renderer, so not headless:
#
#   xvfb-run godot --path godot --rendering-method gl_compatibility res://tests/screens.tscn
#
# Writes PNGs to user://screens/.

extends Node

var ex: Node


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://screens"))
	Story.delete_save()
	Story.new_game()
	ex = load("res://scenes/explore.tscn").instantiate()
	add_child(ex)
	await _wait(1.2)
	await _shot("01_intro")
	ex.dlg._tap()
	ex.dlg._tap()
	ex.dlg._tap()
	ex.dlg._tap()
	ex.dlg._tap()
	ex.dlg._tap()
	await _wait(1.0)
	await _shot("02_mags")
	while ex.dlg.active:
		if ex.dlg._choosing:
			ex.dlg._choices.get_child(0).pressed.emit()
		ex.dlg._tap()
		ex.dlg._tap()
		await get_tree().process_frame
	await _wait(0.6)
	await _shot("03_fire")
	ex.player.position = ex.snap(Vector2(560, 244))
	await _wait(0.8)
	await _shot("04_alley_covers")
	ex.player.position = ex.snap(Vector2(450, 60))
	await _wait(0.8)
	await _shot("05_warren_way_in")
	ex.load_map("road", "west")
	ex.player.position = ex.snap(Vector2(640, 196))
	await _wait(0.8)
	await _shot("06_road_bridge")
	Story.do_command("set:been_town")
	ex.load_map("town", "east")
	ex.player.position = ex.snap(Vector2(300, 140))
	await _wait(0.8)
	await _shot("07_town_forge")
	ex.player.position = ex.snap(Vector2(430, 330))
	await _wait(0.8)
	await _shot("08_town_square")
	get_tree().quit()


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png("user://screens/%s.png" % name)
	print("shot ", name)
