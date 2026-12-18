# Every explorable map: its art, where you can walk, the ways out, who is there.
#
# Positions are in PIXELS on the map image, at the feet. People are snapped to
# the nearest walkable spot when the map loads, so a position a few pixels off
# does no harm. `talk` is a list of [condition, dialogue id]; the first whose
# condition holds is the one that plays (see Story.check for conditions).
# `on_enter` works the same way and plays when you arrive.

class_name Maps
extends RefCounted

const DATA := {
	"warren": {
		"title": "The Warren",
		"ground": "res://assets/maps/warren_ground.png",
		"walk": "res://assets/maps/warren_walk.png",
		"light": "res://assets/maps/warren_light.png",
		"surface": "dirt",
		## Camera zoom: the street around Bram fills the screen. The Map button shows the rest.
		"zoom": 2.0,
		"hub": true,
		"spawns": {
			"start": Vector2(880, 476),
			"north": Vector2(830, 112),
			"travel": Vector2(905, 476),
		},
		"exits": [
			{"rect": Rect2(800, 36, 60, 36), "to": "road", "spawn": "east"},
		],
		"on_enter": [["!met_mags", "mags_first"]],
		"npcs": [
			{"id": "mags", "who": "mags", "pos": Vector2(858, 412), "face": "down", "talk": [
				["read_notice & !day1_done", "mags_end"],
				["day1_done", "mags_rest"],
				["job_notice & !read_notice", "mags_job_again"],
				["met:5 & !job_notice", "mags_job"],
				["", "mags_meet_others"],
			]},
			{"id": "hob", "who": "hob", "pos": Vector2(372, 232), "face": "down", "talk": [["!met_hob", "hob_meet"], ["", "hob_idle"]]},
			{"id": "nell", "who": "nell", "pos": Vector2(600, 846), "face": "right", "talk": [["!met_nell", "nell_meet"], ["day1_done", "nell_tomorrow"], ["", "nell_idle"]]},
			{"id": "sim", "who": "sim", "pos": Vector2(275, 918), "face": "right", "talk": [["!met_sim", "sim_meet"], ["", "sim_idle"]]},
			{"id": "brack", "who": "brack", "pos": Vector2(800, 132), "face": "right", "talk": [["!met_brack", "brack_meet"], ["job_notice & !has:notice & !read_notice", "brack_road"], ["", "brack_idle"]]},
			{"id": "wren", "who": "wren", "pos": Vector2(325, 676), "face": "down", "talk": [
				["has:notice", "wren_reads"], ["!met_wren", "wren_meet"], ["", "wren_idle"]]},
		],
		"folk": 16,
		"folk_kinds": ["people:old_man", "people:laundress", "people:boy", "people:seller"],
	},
	"road": {
		"title": "The long road",
		"ground": "res://assets/maps/road_ground.png",
		"walk": "res://assets/maps/road_walk.png",
		"surface": "dirt",
		"hub": false,
		"spawns": {
			"west": Vector2(26, 212),
			"east": Vector2(1252, 202),
		},
		"exits": [
			{"rect": Rect2(0, 150, 8, 120), "to": "town", "spawn": "east"},
			{"rect": Rect2(1272, 140, 8, 120), "to": "warren", "spawn": "north"},
		],
		"on_enter": [["!been_road", "road_first"]],
		"npcs": [
			{"id": "pedlar", "who": "pedlar", "pos": Vector2(612, 250), "face": "up", "talk": [["", "pedlar"]]},
		],
		"folk": 0,
	},
	"town": {
		"title": "{town}",
		"ground": "res://assets/maps/town_ground.png",
		"walk": "res://assets/maps/town_walk.png",
		"surface": "stone",
		"hub": true,
		"spawns": {
			"east": Vector2(872, 312),
			"travel": Vector2(840, 312),
		},
		"exits": [
			{"rect": Rect2(888, 270, 8, 70), "to": "road", "spawn": "west"},
		],
		"on_enter": [["!been_town", "town_first"]],
		"npcs": [
			{"id": "notice", "who": "", "pos": Vector2(298, 132), "label": "Look", "talk": [
				["job_notice & !has:notice & !read_notice", "notice_take"],
				["", "notice_gone"],
			]},
			{"id": "smithy_guard", "who": "guard", "pos": Vector2(362, 140), "face": "left", "talk": [["", "smithy_guard"]]},
			{"id": "edda", "who": "edda", "pos": Vector2(330, 318), "face": "down", "talk": [["!met_edda", "edda_meet"], ["", "edda_idle"]]},
			{"id": "keep_guard_l", "who": "guard", "pos": Vector2(398, 140), "face": "down", "talk": [["", "keep_guard"]]},
			{"id": "keep_guard_r", "who": "guard", "pos": Vector2(430, 140), "face": "down", "talk": [["", "keep_guard"]]},
		],
		"folk": 12,
		"folk_kinds": ["folk_a", "folk_b", "folk_c", "worker_down"],
	},
}


static func get_map(id: String) -> Dictionary:
	return DATA.get(id, {})


static func title(id: String) -> String:
	var t: String = DATA.get(id, {}).get("title", id)
	if Engine.get_main_loop() != null and Engine.get_main_loop().root.has_node("Story"):
		return Engine.get_main_loop().root.get_node("Story").fill(t)
	return t
