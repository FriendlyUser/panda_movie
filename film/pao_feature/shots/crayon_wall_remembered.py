"""Crayon wall remembered: six aged drawings on the plank wall; Pao reaches to the bamboo, stops at the keepers holding hands, touches the curled corner, lets his paw fall.

S082. Medium close 40mm slow push toward the wall, holding at last on
keepers with Pao small beneath it (loft set, drawings on the +x wall)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 420
SET = "loft"
CUES = {"drawings_glow": 1.500, "paw_reaches": 4.000, "keepers_drawing": 7.000, "ears_soft": 9.500, "corner_touched": 12.000}
STILLS = (1.50, 4.00, 7.00, 9.50, 12.00,)

WALL_X = 2.42


def _pos(f):
    if f < 60:
        u = fx.smooth(f, 0, 60)
        return np.array([1.45 + 0.2 * u, -1.5 + 1.5 * u, 0.0]), moves.turned(60.0, 45.0, u)
    at = np.array([1.65, 0.0, 0.0]) + np.array([0.0, 0.45, 0.0]) * fx.smooth(f, 150, 100)  # stands angled ~45deg, offset down-wall from keepers (y1.86)
    return at, 45.0


def camera(t):
    """Slow push toward the wall, drifting along it to the keepers; Pao held lower-frame."""
    f = t * 24.0
    k = fx.smooth(f, 0, 400)
    at = np.array([0.9 + 0.5 * k, -2.5 + 0.6 * k, 1.15 - 0.1 * k])
    pao_at, _h = _pos(f)
    look_y = -1.0 + 2.7 * fx.smooth(f, 40, 320)
    wall_pt = np.array([WALL_X, look_y, 1.05])
    pao_pt = pao_at + np.array([0.15, 0.0, 0.95])
    look = pao_pt * 0.38 + wall_pt * 0.62  # 3/4 wall angle: face, paw and keepers all read
    return dict(at=tuple(at), look=tuple(look), lens=40.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    kept["dust"] = fx.burst(14, 83, (2.2, 0.4, 1.3), speed=0.05, up=0.02, spread=(0.3, 1.6, 0.5), life=(3.0, 5.0), size=(0.02, 0.05))
    kept["dust_mat"] = props._chalky(stage.paint("s082_dustm", "#d8c8a8", rough=1.0), "#d8c8a8", see=0.5, soft=True)


def act(t):
    """Stands before the wall: paw hovers under the bamboo, stops at keepers with a small smile, touches the curled corner, lets the paw fall."""
    f = t * 24.0
    at, heading = _pos(f)
    pose = dict(moves.alive(t, seed=82), at=tuple(at), heading=heading)
    reach = mf.bump(f, 80, 64)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(52, 48, 16, 20), reach)  # hovers under the bamboo drawing (visible from front 3/4)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 10.0 * reach
    tender = mf.bump(f, 190, 110)
    if tender > 0.01:
        pose = moves.face(pose, "tender", 0.7 * tender)  # ears soften, small smile at the keepers
    touch = mf.bump(f, 270, 70)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(62, 48, 16, 22), touch)  # fingertip to the curled corner
    pose["head_nod"] = pose.get("head_nod", 0.0) - 6.0 * touch
    pose["mouth"] = 0.2 * tender
    fall = fx.smooth(f, 348, 40)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(10, 25, 10, 12), fall)  # lets the paw fall
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 1.0, swing=1.2 * math.sin(2 * math.pi * t / 4.6))
        loftset.capsule(stage, True)
        _seed = stage.kept["set"]["capsule"]
        props.frost(stage, _seed, 1.0)
        props.glow(stage, _seed, 0.0)
        props.readout(stage, _seed, 0.0)  # keep the set capsule dark until S084
        loftset.dust(stage, t)
    except Exception:
        pass
    kept["dust"]
    if f >= 24:
        dtf = (t - 36 / 24.0) % 4.0
        places, there = fx.fly(kept["dust"], dtf, pull=0.05, floor=0.3)
        if np.any(there):
            thing = props._motes(stage, "s082_dust", places[there], fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 30, 20), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
