"""The seeds are counted and ready; the centre slot is singled out.

S015. 65 mm insert to begin: the rack of twin cryo-vials fills the frame, each glowing
soft green and cyan with a tiny painted leaf. Pebble's paw sets the rack onto its rail,
latches snapping home one after another; she taps the centre capsule twice, matching
the painted bamboo leaf on Pao's pocket vial, and its counter blinks from blank to
ready, steady at zero. Pao presses his nose to the glass beside it; his breath fogs a
circle; inside, the seed glows brighter for a beat, as if it felt him. He holds up his
pocket vial beside the centre cradle; the two ticks run out of phase, then click into
one rhythm, and Pebble smiles sideways at him.

The rack is dressed at the cryo bay: rows of small vials (the set's capsule instances
read as the rack), a centre capsule with readout, Pao's pocket vial held up at the end.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box, _jar

FRAMES = 360
SET = "ark_yard"
CUES = {"rack_seats": 1.500, "latch_snap": 3.500, "center_tap": 7.500, "noses_close": 10.500}
STILLS = (1.50, 3.50, 7.50, 10.50, 13.50, 14.50)

RACK = np.array([-7.0, 5.15, 1.0])
CENTRE = np.array([-6.55, 5.02, 1.32])
PEBBLE_AT = (-5.7, 4.35, 0.5)
PAO_AT = (-7.85, 4.35, 0.5)
CAM_A = np.array([-5.8, 2.6, 1.55])
LOOK_A = CENTRE + np.array([0.0, 0.0, 0.1])


def camera(t):
    """Locked on the rack to f119; then a pull back of two and a half metres to reveal
    Pebble and Pao beside it, the rack between them in the lower third."""
    k = fx.smooth(t, 5.0, 11.0)
    at = CAM_A + np.array([1.0 * k, -1.8 * k, 0.2 * k])  # pulls back to (-4.8, 0.8, 1.75)
    look = LOOK_A + np.array([0.0, 0.3 * k, -0.2 * k])
    lens = 52.0 * (1.0 - k) + 38.0 * k
    return dict(at=tuple(at), look=tuple(look), lens=lens, blur=0.7)


def dress(stage):
    kept = stage.kept
    for _o in list(stage.scene.objects):
        if "pod_frame" in _o.name or "pod_lid" in _o.name or "pod_cradle" in _o.name or "pod_strip" in _o.name:
            _o.hide_render = _o.hide_viewport = True  # bay frame was occluding the whole shot
    dark = stage.paint("s015_dark", "#2c2c2c", rough=0.7, metal=0.5)
    # Rail the rack seats onto, plus latches (small boxes that snap down in tick).
    _box(stage, "s015_rail", RACK + np.array([0.0, 0.0, -0.35]), (4.4, 0.5, 0.12), dark)
    kept["latches"] = []
    for i in range(4):
        latch = _box(stage, "s015_latch%d" % i, (0.0, 0.0, 0.0), (0.16, 0.2, 0.34), dark)  # verts at origin; tick places (no double translation)
        kept["latches"].append((latch, RACK + np.array([-1.6 + 1.05 * i, 0.0, -0.18])))
    # Centre capsule: larger vial with dedicated counter screen beside it.
    centre_jar = _jar(stage, "s015_centre", CENTRE, CENTRE)
    centre_jar.scale = (2.2, 2.2, 2.2)
    kept["centre"] = centre_jar
    ctr_mat = stage.glow("s015_counter", world.CYAN, 0.0, lights=False)
    counter = stage.shape("s015_counter", np.array([[-0.16, 0, 0], [0.16, 0, 0], [0.16, 0, 0.22], [-0.16, 0, 0.22]], float),
                          np.array([[0, 1, 2], [0, 2, 3]]), material=ctr_mat)
    counter.location = tuple(CENTRE + np.array([0.32, -0.12, 0.05]))
    counter.rotation_euler = (0.0, 0.0, 0.0)  # quad already faces -y (camera); no -90 twist
    counter.visible_shadow = False
    kept["counter_mat"] = ctr_mat
    kept["counter"] = counter
    # Painted bamboo leaf on the centre capsule (small green quad on its front).
    leaf_cap = stage.shape("s015_centreleaf", np.array([[-0.025, 0, 0], [0.025, 0, 0], [0, 0.055, 0.012]], float),
                           np.array([[0, 1, 2]]), material=stage.paint("s015_cleaf", "#57a84b", rough=0.6))
    leaf_cap.location = tuple(CENTRE + np.array([0.0, -0.10, 0.22]))
    leaf_cap.rotation_euler = (0.9, 0.0, 0.0)
    leaf_cap.visible_shadow = False
    kept["centre_leaf"] = leaf_cap
    # The centre seed glow (brightens when Pao noses close).
    seed_glow = stage.glow("s015_seedglow", world.GREEN, 1.2, lights=False)
    kept["centre_seed_mat"] = seed_glow
    cseed = stage.shape("s015_cseed", np.array([[0, 0, 0], [0.03, 0, 0], [0.015, 0.02, 0.02]], float),
                        np.array([[0, 1, 2]]), material=seed_glow)
    cseed.location = tuple(CENTRE + np.array([0.0, 0.0, 0.10]))
    cseed.scale = (1.5, 1.5, 1.5)
    cseed.visible_shadow = False
    kept["centre_seed"] = cseed
    # Cyan status ring on the centre jar face (lights with the counter).
    _ringpts = [(CENTRE[0] + 0.17 * math.cos(a), CENTRE[1] - 0.30, CENTRE[2] + 0.02 + 0.17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
    _cs, _ts = props._tube(_ringpts, 0.012, around=6)
    _ring_mat = stage.glow("s015_ring", world.CYAN, 0.4, lights=False)
    _ring_obj = stage.shape("s015_centrering", _cs, _ts, material=_ring_mat)
    _ring_obj.scale = (0.001, 0.001, 0.001)  # ring read as a floating reticle; counter carries the beat
    kept["centre_ring_mat"] = _ring_mat
    # Breath fog circle on the centre glass (appears at noses_close).
    fog_mat = props._chalky(stage.paint("s015_fog", "#eef2e2", rough=1.0), "#eef2e2", see=0.30, soft=True)
    fog = stage.shape("s015_fog", np.array([[-0.13, 0, 0], [0.13, 0, 0], [0.13, 0, 0.16], [-0.13, 0, 0.16]], float),
                      np.array([[0, 1, 2], [0, 2, 3]]), material=fog_mat)
    fog.location = tuple(CENTRE + np.array([-0.05, -0.11, 0.08]))
    fog.rotation_euler = (0.0, 0.0, 0.0)
    fog.visible_shadow = False
    kept["fog"] = fog
    # Pao's pocket vial (held up beside the centre at the end).
    kept["pocket"] = _jar(stage, "s015_pocket", tuple(PAO_AT + np.array([0.0, 0.0, -60.0])), tuple(PAO_AT))
    kept["pocket"].scale = (0.8, 0.8, 0.8)
    pseed_glow = stage.glow("s015_pseedglow", world.GREEN, 1.4, lights=False)
    kept["pocket_seed_mat"] = pseed_glow
    pseed = stage.shape("s015_pseed", np.array([[0, 0, 0], [0.02, 0, 0], [0.01, 0.015, 0.012]], float),
                        np.array([[0, 1, 2]]), material=pseed_glow)
    pseed.scale = (0.8, 0.8, 0.8)
    pseed.visible_shadow = False
    kept["pocket_seed"] = pseed
    pcap = stage.shape("s015_pocketleaf", np.array([[-0.025, 0, 0], [0.025, 0, 0], [0, 0.055, 0.012]], float),
                       np.array([[0, 1, 2]]), material=stage.paint("s015_pleaf", "#57a84b", rough=0.6))
    pcap.visible_shadow = False
    kept["pocket_leaf"] = pcap
    # Pebble beside the rack.
    stage.paint("pebble_navy", "#22304f", rough=0.9)
    stage.paint("pebble_white", "#eceae4", rough=0.9)
    stage.paint("pebble_orange", "#f2a633", rough=0.8)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    stage.paint("pebble_eye", "#0d0d0f", rough=0.35)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=195.0)
    kept["pebble"] = pebble


def act(t):
    """Watches the rack seat; presses nose to the centre glass at f252; holds his
    pocket vial up beside it at the end, ticks clicking into one rhythm."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=15), at=tuple(PAO_AT), heading=115.0)
    nose = fx.smooth(f, 240, 16) * (1.0 - fx.smooth(f, 300, 16))
    if nose > 0.01:
        pose["head_nod"] = pose.get("head_nod", 0.0) + 14.0 * nose
        pose["crouch"] = pose.get("crouch", 0.0) + 5.0 * nose
        pose["mouth"] = 0.10 * nose
        pose["at"] = tuple(np.array(PAO_AT) + np.array([0.65, 0.25, 0.0]) * nose)  # pads in, nose to the centre glass
    hold = fx.smooth(f, 308, 16)
    if hold > 0.01:
        pose["arm_l"] = mf.arm(48.0 * hold + 8.0, 42.0 * hold + 10.0, 14.0, 14.0)  # camera-facing paw raises the vial
        pose["arm_r"] = mf.arm(10.0, 12.0, 6.0, 10.0)
        pose["at"] = tuple(np.array(PAO_AT) + np.array([0.45, 0.15, 0.0]) * hold)  # steps in close to the centre jar
        pose["head_nod"] = pose.get("head_nod", 0.0) - 6.0 * hold
    pose = moves.face(pose, "wonder", 0.45 * fx.smooth(f, 252, 20))
    pose["eyes"] = mf.lids(max(0.3 * nose, moves.blinks(t)), 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    # Pebble sets the rack (lean in f60-f143), taps centre twice (f180, f204), smiles sideways.
    setk = fx.smooth(f, 60, 30) * (1.0 - fx.smooth(f, 144, 16))
    tap = mf.bump(f, 180, 10) + mf.bump(f, 204, 10)
    smile = fx.smooth(f, 300, 20)
    pebble.tick(t, head_yaw=-12.0 * setk - 22.0 * smile, lean=5.0 * setk + 3.0 * tap,
                bob=0.004 * math.sin(2 * math.pi * t / 3.0))
    # Latches snap home one after another f84-f143.
    for i, (latch, home) in enumerate(kept["latches"]):
        snap = fx.smooth(f, 84 + 15 * i, 6)
        latch.location = (float(home[0]), float(home[1]), float(home[2] + 0.30 * (1.0 - snap)))
    # Counter: blank until the taps, then ready (cyan on) steady.
    ready = fx.smooth(f, 204, 10)
    stage.glows(kept["counter_mat"], 2.2 * ready)
    stage.glows(kept["centre_ring_mat"], 0.4 + 2.0 * ready)
    # Centre seed brightens a beat when he noses close (f252-f299).
    bright = 1.2 + 1.6 * mf.bump(f, 270, 30)
    stage.glows(kept["centre_seed_mat"], bright)
    # Fog circle blooms with his breath at noses_close.
    fogk = fx.smooth(f, 252, 16) * (1.0 - fx.smooth(f, 320, 24))
    fog = kept["fog"]
    fog.scale = (max(0.001, fogk),) * 3
    # Pocket vial: held up beside the centre from f308; the two ticks click into one
    # rhythm by f344 (phase sync shown by converging pulse phases).
    hold = fx.smooth(f, 308, 16)
    pocket, pseed, pcap = kept["pocket"], kept["pocket_seed"], kept["pocket_leaf"]
    if hold > 0.01 and stage.pao is not None:
        target = props._np(stage.socket("palm_l"))[:3, 3]  # anchored in the raised paw, never floating
        for o in (pocket, pseed):
            o.location = tuple(target)
            o.scale = (0.8, 0.8, 0.8)
        pcap.location = tuple(target + np.array([0.0, -0.035, 0.16]))
        pcap.rotation_euler = (0.9, 0.0, 0.0)
        pcap.scale = (0.8, 0.8, 0.8)
    else:
        for o in (pocket, pseed, pcap):
            o.scale = (0.001, 0.001, 0.001)
    sync = fx.smooth(f, 308, 36)
    phase_pocket = (f % 15) / 15.0
    phase_centre = ((f + 7.5 * (1.0 - sync)) % 15) / 15.0
    stage.glows(kept["pocket_seed_mat"], 1.0 + 1.4 * math.exp(-3.0 * phase_pocket) * hold)
    stage.glows(kept["centre_seed_mat"], bright * (0.8 + 0.5 * math.exp(-3.0 * phase_centre) * hold))
