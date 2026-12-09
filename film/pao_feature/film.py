"""PAO: 5,000 Years Above Earth - the featurette cut: 120 shots, 30 minutes, in five acts.

The story and the cut are in ../pao_feature/STORY.md and ../pao_feature/acts/*.md (the
bible; the shots here implement it and never change it). One shot module per act shot,
named by its act slug, in S001-S120 order. Every cut falls on a beat of 15 frames
(96 bpm, 2,880 beats).
"""

TITLE = "PAO: 5,000 Years Above Earth"
SECONDS = 1800
SIZE = (1920, 1080)

SHOOT = {"final": dict(size=(1280, 720), samples=8, bounces=3)}

SHOTS = (
    "dust_ridge_overlook", "grove_morning_dew", "bamboo_juggle_belly_pat", "amber_gust_yellow_leaf",
    "stream_trickle_cracked_mud", "pebble_seed_jars", "seed_vial_trade", "horn_crawler_dust",
    "ark_yard_reveal", "frankie_cryo_bolt", "twiga_level_pane", "kibo_rope_ember_lantern",
    "crayon_sneeze", "sapling_loaded", "seed_rack_tap", "boarding_gantry_dusk",
    "countdown_cabin", "pad_ignition", "cabin_g_force", "dust_deck_sunlight",
    "weightless_leaf", "porthole_marble", "lunar_flip_burn", "touchdown_helmet",
    "final_ring", "first_roots", "bamboo_again", "canopy_bridge",
    "lantern_hung", "keepers_wall", "sister_domes", "twilight_picnic",
    "streaks_above", "dome_two_struck", "pipeline_snap", "hairline_star",
    "resin_patch", "cells_failing", "months_of_grey", "five_thousand_years",
    "sensor_buried", "last_seed", "helmet_stencil", "plan_pinned",
    "pod_standby", "goodnight_pods", "lights_out", "centuries_pass",
    "wake_countdown_five_thousand", "pod_lid_thaw", "first_tummy_rumble", "dead_neighbour_pods",
    "handprint_ghost_rim", "power_alcove_last_ember", "hand_wheel_breaks_free", "blast_door_grinds_open",
    "dead_dome_reveal", "cracked_panel_plume", "riverbed_silt_plate", "old_ribbon_draft",
    "keeper_bell_silence", "petrified_trunk_look_up", "nose_sniff_grove", "waddle_toward_grove",
    "petrified_bamboo_snap", "juggling_echo", "stone_ash_bite", "panic_stalk_test",
    "desperate_digging", "lowest_moment_ash", "sensor_pad_awakens", "gold_beacon_face",
    "tree_foot", "carved_notch", "vertigo_gap", "canopy_landing",
    "rope_step", "plank_snap", "belly_haul", "lantern_ticks",
    "warm_loft_return", "crayon_wall_remembered", "dead_rack", "one_living_capsule",
    "food_instinct", "mouth_height", "frost_melt_echo", "five_thousand",
    "belly_argument", "seed_to_heart", "cheek_on_glass", "warning_groan",
    "pane_explodes", "red_beacons", "drawings_fly", "plan_under_alarms",
    "one_pawed_stair_climb", "helmet_bracket_glance", "ear_jam_pull_tab", "hop_pop_helmet_seat",
    "visor_readout_breath", "button_and_inner_shutter", "iris_open_total_silence", "first_step_that_floats",
    "crown_rise_soft_landing", "dead_colony_beacon_out", "earth_across_the_visor", "hunger_in_vacuum",
    "seed_pat_fourth_note", "gold_glint_caretaker_chime", "crater_pod_beacon", "heartbeat_sync_nod",
    "poster_leap_bubble_chain", "crater_bounds_to_ramp", "twin_cradle_seed_setdown", "seat_buckle_launch_button",
    "hatch_seal_thruster_lift", "year_zero_counter", "orbital_wide_homeward", "title_crescent_fade",
)

TRANSITIONS = [
    dict(between=("dust_ridge_overlook", "grove_morning_dew"), kind="dissolve", duration=0.5),
    dict(between=("amber_gust_yellow_leaf", "stream_trickle_cracked_mud"), kind="dissolve", duration=0.5),
    dict(between=("stream_trickle_cracked_mud", "pebble_seed_jars"), kind="dissolve", duration=0.5),
    dict(between=("seed_vial_trade", "horn_crawler_dust"), kind="dissolve", duration=0.5),
    dict(between=("horn_crawler_dust", "ark_yard_reveal"), kind="dip", duration=0.75),
    dict(between=("ark_yard_reveal", "frankie_cryo_bolt"), kind="dissolve", duration=0.5),
    dict(between=("crayon_sneeze", "sapling_loaded"), kind="dissolve", duration=0.5),
    dict(between=("seed_rack_tap", "boarding_gantry_dusk"), kind="dissolve", duration=0.5),
    dict(between=("boarding_gantry_dusk", "countdown_cabin"), kind="dip", duration=0.75),
    dict(between=("dust_deck_sunlight", "weightless_leaf"), kind="dissolve", duration=0.5),
    dict(between=("weightless_leaf", "porthole_marble"), kind="dissolve", duration=0.5),
    dict(between=("porthole_marble", "lunar_flip_burn"), kind="dissolve", duration=0.75),
    dict(between=("lunar_flip_burn", "touchdown_helmet"), kind="dissolve", duration=0.5),
    dict(between=("touchdown_helmet", "final_ring"), kind="dip", duration=0.75),
    dict(between=("final_ring", "first_roots"), kind="dissolve", duration=0.5),
    dict(between=("first_roots", "bamboo_again"), kind="dissolve", duration=0.75),
    dict(between=("bamboo_again", "canopy_bridge"), kind="dissolve", duration=0.5),
    dict(between=("lantern_hung", "keepers_wall"), kind="dissolve", duration=0.5),
    dict(between=("keepers_wall", "sister_domes"), kind="dissolve", duration=0.5),
    dict(between=("sister_domes", "twilight_picnic"), kind="dissolve", duration=0.75),
    dict(between=("twilight_picnic", "streaks_above"), kind="dip", duration=0.75),
    dict(between=("resin_patch", "cells_failing"), kind="dissolve", duration=0.5),
    dict(between=("cells_failing", "months_of_grey"), kind="dissolve", duration=0.75),
    dict(between=("months_of_grey", "five_thousand_years"), kind="dissolve", duration=0.5),
    dict(between=("five_thousand_years", "sensor_buried"), kind="dip", duration=0.75),
    dict(between=("sensor_buried", "last_seed"), kind="dissolve", duration=0.33),
    dict(between=("last_seed", "helmet_stencil"), kind="dissolve", duration=0.33),
    dict(between=("helmet_stencil", "plan_pinned"), kind="dissolve", duration=0.33),
    dict(between=("plan_pinned", "pod_standby"), kind="dissolve", duration=0.5),
    dict(between=("pod_standby", "goodnight_pods"), kind="dissolve", duration=0.75),
    dict(between=("goodnight_pods", "lights_out"), kind="dissolve", duration=0.5),
    dict(between=("lights_out", "centuries_pass"), kind="dissolve", duration=0.75),
    dict(between=("centuries_pass", "wake_countdown_five_thousand"), kind="dip", duration=0.75),
    dict(between=("handprint_ghost_rim", "power_alcove_last_ember"), kind="dissolve", duration=0.5),
    dict(between=("blast_door_grinds_open", "dead_dome_reveal"), kind="dip", duration=1.0),
    dict(between=("cracked_panel_plume", "riverbed_silt_plate"), kind="dissolve", duration=0.5),
    dict(between=("old_ribbon_draft", "keeper_bell_silence"), kind="dissolve", duration=0.33),
    dict(between=("petrified_trunk_look_up", "nose_sniff_grove"), kind="dissolve", duration=0.33),
    dict(between=("waddle_toward_grove", "petrified_bamboo_snap"), kind="dissolve", duration=0.75),
    dict(between=("desperate_digging", "lowest_moment_ash"), kind="dissolve", duration=0.5),
    dict(between=("gold_beacon_face", "tree_foot"), kind="dip", duration=0.5),
    dict(between=("tree_foot", "carved_notch"), kind="dissolve", duration=0.5),
    dict(between=("carved_notch", "vertigo_gap"), kind="dissolve", duration=0.5),
    dict(between=("vertigo_gap", "canopy_landing"), kind="dissolve", duration=0.5),
    dict(between=("belly_haul", "lantern_ticks"), kind="dissolve", duration=0.33),
    dict(between=("lantern_ticks", "warm_loft_return"), kind="dissolve", duration=0.75),
    dict(between=("warm_loft_return", "crayon_wall_remembered"), kind="dissolve", duration=0.5),
    dict(between=("crayon_wall_remembered", "dead_rack"), kind="dissolve", duration=0.5),
    dict(between=("mouth_height", "frost_melt_echo"), kind="dissolve", duration=0.25),
    dict(between=("frost_melt_echo", "five_thousand"), kind="dissolve", duration=0.25),
    dict(between=("five_thousand", "belly_argument"), kind="dissolve", duration=0.5),
    dict(between=("seed_to_heart", "cheek_on_glass"), kind="dissolve", duration=0.33),
    dict(between=("cheek_on_glass", "warning_groan"), kind="dip", duration=0.5),
    dict(between=("first_step_that_floats", "crown_rise_soft_landing"), kind="dip", duration=1.0),
    dict(between=("crown_rise_soft_landing", "dead_colony_beacon_out"), kind="dissolve", duration=0.5),
    dict(between=("dead_colony_beacon_out", "earth_across_the_visor"), kind="dissolve", duration=0.5),
    dict(between=("hunger_in_vacuum", "seed_pat_fourth_note"), kind="dissolve", duration=0.25),
    dict(between=("seed_pat_fourth_note", "gold_glint_caretaker_chime"), kind="dissolve", duration=0.5),
    dict(between=("gold_glint_caretaker_chime", "crater_pod_beacon"), kind="dissolve", duration=0.33),
    dict(between=("crater_pod_beacon", "heartbeat_sync_nod"), kind="dissolve", duration=0.33),
    dict(between=("heartbeat_sync_nod", "poster_leap_bubble_chain"), kind="dissolve", duration=1.0),
    dict(between=("poster_leap_bubble_chain", "crater_bounds_to_ramp"), kind="dissolve", duration=0.33),
    dict(between=("crater_bounds_to_ramp", "twin_cradle_seed_setdown"), kind="dissolve", duration=0.33),
    dict(between=("twin_cradle_seed_setdown", "seat_buckle_launch_button"), kind="dissolve", duration=0.33),
    dict(between=("hatch_seal_thruster_lift", "year_zero_counter"), kind="dissolve", duration=0.5),
    dict(between=("year_zero_counter", "orbital_wide_homeward"), kind="dissolve", duration=0.75),
    dict(between=("orbital_wide_homeward", "title_crescent_fade"), kind="dissolve", duration=0.75),
]

# The title comes up over the last shot (S120), in the black sky at frame left, clear of
# Earth, of Pao and of the pod's gold light, and holds to the last frame: STORY.md, The title.
TITLES = [
    dict(text="PAO", at=1787.50, lasts=12.50, fade=(0.75, 0.75), font="InterDisplay-ExtraLight.otf",
         size=0.15, spaced=0.62, x=0.25, y=0.36, colour=(246, 244, 238)),
    dict(text="5,000 YEARS ABOVE EARTH", at=1790.25, lasts=9.75, fade=(0.75, 0.75), font="Inter-Light.otf",
         size=0.03, spaced=0.36, x=0.25, y=0.49, colour=(232, 236, 240)),
]
# FADES: a hard open on frame one, and the 0.75 s fade out at 30:00.00 (STORY.md).
FADES = (0.0, 0.75)
GRAIN = 2
VIGNETTE = 0.3
THUMBNAIL = dict(shot="earth_across_the_visor", t=0.75)
