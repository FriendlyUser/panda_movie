"""Seed to heart: jaw closes with a click, paws lower the capsule from mouth to chest over his heart in one unbroken line, arms fold over it as the chord swells.

S090. Medium close 40mm backing off and descending with the capsule, then
holding as he curls around it (loft set; carry up->chest, same palm anchor)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 450
SET = "loft"
CUES = {"mouth_closes": 3.750, "capsule_descends": 7.500, "chest_reached": 10.500, "chord_swells": 13.000, "seed_held": 17.000}
STILLS = (3.75, 7.50, 10.50, 13.00, 17.00,)

PAO_AT = np.array([2.10, 1.85, 0.0])  # NEON: north step breaks STAND collinearity (0.26m lateral clearance)


def camera(t):
    """Starts tight on the mouth, backs off and descends with the capsule, then holds."""
    f = t * 24.0
    back = fx.smooth(f, 168, 120)
    at = np.array([0.7, 0.1, 0.95]) * (1.0 - back) + np.array([0.10, 0.65, 0.78]) * back  # NEON hug-azimuth end: clears STAND, pane 12deg left of centre
    look0 = np.array([1.84, 1.69, 0.9])
    look1 = np.array([1.94, 1.75, 0.72])  # shifted with PAO_AT north; whole capsule framed mouth->heart
    look = look0 * (1.0 - back) + look1 * back
    return dict(at=tuple(at), look=tuple(look), lens=40.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    kept["greenlamp"] = stage.lamp(at=(1.85, 1.42, 0.85), strength=12, colour="#3dff7a", size=0.12, name="s090_green")


def act(t):
    """Mouth closes (click); paws lower the capsule mouth->heart in one line; ears up; arms fold over it, body settling."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=90), at=tuple(PAO_AT), heading=-58.0)
    pose["mouth"] = 0.85 * (1.0 - fx.smooth(f, 72, 95))  # jaw closes, teeth meet
    pose["arm_l"] = mf.arm(*props.ARMS["up"]["arm_l"])
    pose["arm_r"] = mf.arm(*props.ARMS["up"]["arm_r"])
    down = fx.smooth(f, 168, 95)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(*props.ARMS["chest"]["arm_l"]), down)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(*props.ARMS["chest"]["arm_r"]), down)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 3.0 * mf.bump(f, 160, 14) + 12.0 * down  # click dip, then gaze follows it down
    ears_up = fx.smooth(f, 264, 60)
    pose["ears"] = ((4 - 8 * ears_up, 2 - 2 * ears_up), (4 - 8 * ears_up, 2 - 2 * ears_up))
    fold = fx.smooth(f, 360, 60)
    pose["bow"] = pose.get("bow", 0.0) + 10.0 * fold
    pose["crouch"] = pose.get("crouch", 0.0) + 5.0 * fold
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / (2.6 - 0.8 * fold))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 1.0, swing=1.2 * math.sin(2 * math.pi * t / 4.6))
        loftset.crack(stage, 0.25)
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        how = "up" if f < 215 else "chest"  # same palm-midpoint anchor: seamless switch mid-descent
        props.carry(stage, seed, how, t)
        try:  # capsule lowered clear of chin/lid teeth
            from mathutils import Matrix as _Mx9
            _rt = seed["capsule"]
            _rt.matrix_world = _Mx9.Translation((0.0, 0.0, -0.02)) @ _rt.matrix_world
        except Exception:
            pass
        props.frost(stage, seed, 0.15)
        props.glow(stage, seed, 2.2 + 0.9 * fx.smooth(f, 312, 80))
        _pl = np.array(stage.socket("palm_l").translation, float)
        _pr = np.array(stage.socket("palm_r").translation, float)
        kept["greenlamp"].location = tuple((_pl + _pr) / 2.0 + np.array([0.0, 0.0, 0.10]))
    except Exception:
        pass
