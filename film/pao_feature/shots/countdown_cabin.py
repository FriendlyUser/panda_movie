"""Buckled in, small inside the curved shell: the last human-scale beat before the fire.

S017. 35 mm medium close on Pao buckled into a small padded seat, cyan readout reflected
in his eyes, Frankie's shoulder warm at frame right. Straps cinch, Frankie tugs the
harness twice and gives a steady thumbs-up; Pao's own attempt wobbles, he presses his
paw flat to his tummy instead; the readout flashes 3, 2, 1 on slow heartbeat beats and
Pao holds his breath, determined.
"""
import math

import numpy as np

from kit import sets
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 300
SET = "ark_cabin"
CUES = {"harness_tug": 3.000, "thumbs_up": 4.500, "count_3": 7.500, "count_2": 8.750, "count_1": 10.000}
STILLS = (3.00, 4.50, 7.50, 8.75, 10.00, 12.40)

PAO_AT = (0.0, 1.05, 0.55)
FRANKIE_AT = (1.30, 1.35, -0.35)
CAM_A = np.array([-0.55, -1.7, 1.5])
LOOK_A = np.array([0.15, 1.1, 1.3])


def camera(t):
    """Locked close to f89; then a slow 0.6 m push toward Pao's face to f299."""
    from kit import fx as _fx
    k = _fx.smooth(t, 3.75, 8.75)
    at = CAM_A + np.array([0.14, 0.56, -0.04]) * k
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=35.0, blur=0.5)


def dress(stage):
    kept = stage.kept
    # Pao's small padded seat (the set's seats are at x=+-0.9/+-2.5; he gets his own).
    seat_mat = stage.paint("s017_seat", "#566774", rough=0.85)
    _box(stage, "s017_seatbase", np.array([0.0, 1.18, 0.32]), (0.66, 0.6, 0.55), seat_mat)
    _box(stage, "s017_seatback", np.array([0.0, 1.42, 0.95]), (0.66, 0.16, 1.05), seat_mat)
    # Harness straps across his chest + buckle (scale-cinch in tick).
    strap_mat = stage.paint("s017_strap", "#b86b2e", rough=0.8)
    straps = []
    for i, (cx, cz, rz) in enumerate(((-0.13, 1.18, 0.5), (0.13, 1.18, -0.5))):
        s = stage.shape("s017_strap%d" % i, np.array([[-0.035, 0, -0.22], [0.035, 0, -0.22], [0.035, 0, 0.22], [-0.035, 0, 0.22]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=strap_mat)
        s.location = (cx, 0.70, cz - 0.16)
        s.rotation_euler = (0.15, 0.0, rz)
        s.visible_shadow = False
        straps.append(s)
    kept["straps"] = straps
    buckle = _box(stage, "s017_buckle", np.array([0.0, 0.66, 1.02]), (0.16, 0.05, 0.12),
                  stage.paint("s017_buckle", "#9a9da2", rough=0.35, metal=0.85))
    buckle.visible_shadow = False
    kept["buckle"] = buckle
    # Frankie, close at frame right, leaning in.
    stage.paint("frankie_sage", "#7a8c6a", rough=0.9)
    stage.paint("frankie_head", "#8c9a7a", rough=0.85)
    stage.paint("frankie_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("frankie_dark", "#403e38", rough=0.8)
    stage.paint("frankie_wood", "#8c6842", rough=0.9)
    frankie = keepers.bring(stage, "frankie")
    frankie.place(at=FRANKIE_AT, heading=20.0, lean=16.0)  # turned toward Pao/camera: Pao-side arm is arm_l
    stage.lamp(at=(1.6, -1.2, 2.9), strength=26, colour="#ffd9a8", size=0.4, name="s017_key")  # off the porthole axis
    stage.lamp(at=(-0.6, -0.5, 2.2), strength=0, colour="#7fe8ff", size=0.35, name="s017_screenlamp")  # in front of Pao: flash washes his face
    stage.lamp(at=(-0.9, 1.9, 2.1), strength=20, colour="#7fe8ff", size=0.3, name="s017_rim")
    kept["frankie"] = frankie
    # Countdown screen material (shared with the set; flashed in tick).
    kept["screen_mat"] = stage.glow("cabin_screen", world.CYAN, 1.2, lights=False)
    # Pao's pocket vial at his chest, ticking green.
    from .pebble_seed_jars import _jar
    kept["vial"] = _jar(stage, "s017_vial", (0.0, 0.62, 0.92), (0.0, 0.62, 0.92))
    kept["vial"].scale = (0.7, 0.7, 0.7)
    kept["vial_mat"] = stage.glow("s017_vialglow", world.GREEN, 1.4, lights=False)
    kept["vial_seed"] = stage.shape("s017_vialseed", np.array([[0.035 * math.cos(a), 0.035 * math.sin(a), 0.0] for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)] + [(0, 0, 0.05)], float),
                                    np.array([[i, (i + 1) % 8, 8] for i in range(8)]), material=kept["vial_mat"])
    kept["vial_seed"].visible_shadow = False


def act(t):
    """Seated, paws to buckle; wobbly thumbs-up attempt; paw flat to tummy; eyes wide at
    the beats; held breath, determined."""
    f = t * 24.0
    from kit import fx as _fx
    pose = dict(_sitting_alive(t), at=PAO_AT, heading=0.0)
    grip = 1.0 - _fx.smooth(f, 60, 16)
    pose["arm_l"] = mf.arm(30.0 * grip + 6.0, 42.0 * grip + 8.0, 8.0, 12.0)
    pose["arm_r"] = mf.arm(30.0 * grip + 6.0, 42.0 * grip + 8.0, 8.0, 12.0)
    # Failed thumbs-up f120-160: right paw rises wobbling, then both settle to the tummy.
    try_up = _fx.smooth(f, 120, 12) * (1.0 - _fx.smooth(f, 156, 12))
    if try_up > 0.01:
        wob = math.sin(2 * math.pi * (f - 120) / 9.0)
        pose["arm_r"] = mf.arm(85.0 * try_up + 6.0, 30.0 * try_up + 8.0, 10.0, 12.0)
        pose["head_nod"] = pose.get("head_nod", 0.0) + 6.0 * try_up * wob
    tummy = _fx.smooth(f, 150, 16)
    if tummy > 0.01:
        pose["arm_l"] = mf.arm(16.0 * tummy + 6.0, 34.0 * tummy + 8.0, 18.0, 14.0)
        pose["arm_r"] = mf.arm(16.0 * tummy + 6.0, 34.0 * tummy + 8.0, 18.0, 14.0)
    # Countdown beats: eyes wide, ears back, held breath from f240.
    beats = mf.bump(f, 180, 10) + mf.bump(f, 210, 10) + mf.bump(f, 240, 10)
    pose = moves.face(pose, "wonder", 0.55 * _fx.smooth(f, 176, 10))
    if beats > 0.01:
        pose["head_nod"] = pose.get("head_nod", 0.0) - 9.0 * beats
        pose["mouth"] = max(pose.get("mouth", 0.0), 0.3 * beats)
    if f < 240:
        pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 1.6)
    else:
        pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * 10.0 / 1.6)  # held
    settle = _fx.smooth(f, 265, 20)
    squeeze = min(1.0, mf.bump(f, 247, 14))
    pose["eyes"] = mf.lids(max(0.05, 0.35 * (1.0 - _fx.smooth(f, 176, 10))), 0.05) if squeeze < 0.5 and settle < 0.5 else mf.lids(0.92 * squeeze + 0.30 * settle, 0.05)
    pose["mouth"] = pose.get("mouth", 0.0) * (1.0 - settle)  # determined closed mouth after the blink
    return pose


def _sitting_alive(t):
    base = moves.alive(t, seed=17)
    sit = dict(mf.sitting(), yaw=0.0)
    for k in ("crouch", "plump", "foot_l", "foot_r"):
        base[k] = sit[k]
    return base


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    from kit import fx as _fx
    frankie = kept["frankie"]
    tug = mf.bump(f, 72, 10) + mf.bump(f, 96, 10)
    thumb = _fx.smooth(f, 98, 10) * (1.0 - _fx.smooth(f, 202, 14))  # fully raised by the f108 cue
    wink = mf.bump(f, 176, 12)
    frankie.tick(t, head_yaw=10.0 * tug - 14.0 * wink, lean=16.0 + 10.0 * tug - 4.0 * thumb,
                 bob=0.005 * math.sin(2 * math.pi * t / 3.1),
                 arm_r_swing=10.0 * tug, arm_l_swing=28.0 * tug + 80.0 * thumb)  # positive = forward (keepers _spin negates)
    # Straps cinch f0-59.
    cinch = 1.0 + 0.18 * (1.0 - _fx.smooth(f, 0, 59))
    for s in kept["straps"]:
        s.scale = (cinch, 1.0, 1.0)
    # Readout: stream flicker, flashing hard on 3/2/1 beats; cyan wash hits Pao's face.
    flash = mf.bump(f, 180, 8) + mf.bump(f, 210, 8) + mf.bump(f, 240, 14)
    stage.glows(kept["screen_mat"], 1.1 + 0.25 * math.sin(f * 2.3) + 2.6 * min(1.0, flash))
    _sl = stage.thing("s017_screenlamp")
    if _sl is not None:
        _sl.data.energy = 55.0 * min(1.0, flash) + 4.0
    # Vial tick on the 96-beat (15-frame pulse).
    stage.glows(kept["vial_mat"], 1.0 + 1.2 * math.exp(-3.0 * ((f % 15) / 15.0)))
    if stage.pao is not None:
        chest = props._np(stage.socket("chest"))[:3, 3]
        kept["vial"].location = tuple(chest + np.array([0.10, -0.16, -0.06]))
        kept["vial"].rotation_euler = (0.3, 0.0, 0.0)
        kept["vial_seed"].location = tuple(chest + np.array([0.10, -0.18, -0.02]))
