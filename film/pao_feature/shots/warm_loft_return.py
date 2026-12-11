"""Warm loft return: Pao steps in as the door settles shut behind him, crosses the gold room past the broken corner where the cracked pane stars, breath steadying toward the table.

S081. Wide 24mm floating dolly behind him at shoulder height (loft set)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 390
SET = "loft"
CUES = {"door_closes": 1.500, "dust_motes": 5.500, "pane_star": 10.500, "breath_steadies": 14.500}
STILLS = (1.50, 5.50, 10.50, 14.50,)


def _pos(f):
    """In the door, across the room past the broken corner, toward the table."""
    if f < 60:
        u = fx.smooth(f, 0, 60)
        return np.array([1.2, -2.3 + 0.45 * u, 0.0]), 178.0
    if f < 156:
        u = fx.smooth(f, 60, 96)
        return np.array([1.2 - 0.25 * u, -1.85 + 0.75 * u, 0.0]), moves.turned(178.0, 140.0, u)
    if f < 264:
        u = fx.smooth(f, 156, 108)
        return np.array([0.95 + 0.15 * u, -1.10 + 0.85 * u, 0.0]), moves.turned(140.0, 95.0, u)
    u = fx.smooth(f, 264, 126)
    return np.array([1.10 + 0.35 * u, -0.25 + 0.85 * u, 0.0]), moves.turned(95.0, 55.0, u)


def camera(t):
    """Slow floating dolly behind him, settling to shoulder height."""
    f = t * 24.0
    pao, _h = _pos(f)
    settle = fx.smooth(f, 60, 95)
    cam = pao + np.array([0.25, -1.95, 1.5 - 0.25 * settle])
    cam[1] = max(cam[1], -2.82)  # stay inside the room
    look = pao + np.array([0.0, 0.25, 0.95])
    return dict(at=tuple(cam), look=tuple(look), lens=24.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    kept["door_leaf"] = None
    for _o in stage.scene.objects:
        if _o.name == "loft_door":
            kept["door_leaf"] = _o
            kept["door_rest_q"] = _o.rotation_quaternion.copy()
            break


def act(t):
    """Steps in panting, scans the room, crosses past the broken corner (uneasy pause, shake-off), breath steadies toward the table."""
    f = t * 24.0
    at, heading = _pos(f)
    pose = dict(moves.alive(t, seed=81), at=tuple(at), heading=heading)
    walking = 1.0 if (f < 60 or 156 < f < 264 or f > 264) else 0.35
    bob = 2.5 * math.sin(f * 0.62) * walking
    pose["crouch"] = pose.get("crouch", 0.0) + bob
    pose["rock"] = 1.6 * math.sin(f * 0.62) * walking
    pant = 1.0 - fx.smooth(f, 264, 110)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / (1.5 + 1.7 * fx.smooth(f, 200, 148)))  # easing breath
    pose["head_yaw"] = 24.0 * math.sin(f * 0.045) * pant + 10.0 * math.sin(f * 0.11) * (1.0 - pant)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 8.0 * pant
    uneasy = mf.bump(f, 210, 55)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * uneasy  # glance at the pane star through the broken corner
    shake = mf.bump(f, 258, 20)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 16.0 * math.sin(f * 1.3) * shake  # shakes it off
    pose["mouth"] = 0.3 * pant
    pose["eyes"] = mf.lids(0.25 * (1.0 - fx.smooth(f, 100, 120)), 0.0)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 1.0, swing=1.6 * math.sin(2 * math.pi * t / 4.6))
        loftset.crack(stage, 0.12)
        loftset.capsule(stage, True)
        _seed = stage.kept["set"]["capsule"]
        props.frost(stage, _seed, 1.0)
        props.glow(stage, _seed, 0.0)
        props.readout(stage, _seed, 0.0)  # background capsule stays dark/frosted until S084
        loftset.dust(stage, t)
        if kept.get("door_leaf") is not None:  # door settles shut behind him f0-36
            from mathutils import Quaternion
            _q = Quaternion((0.0, 0.0, 1.0), 1.745 * fx.smooth(f, 0, 36)) @ kept["door_rest_q"]
            kept["door_leaf"].rotation_quaternion = _q
    except Exception:
        pass
