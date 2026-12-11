"""Lantern ticks: slumped on the loft porch beside the round-windowed door, breath slowing, brow wipe, reflection in the window, rises and shoves the door wide into spilling gold.

S080. Medium 35mm outside the loft door (loft set porch), locked breathing
with his panting, pan following him up to the door. Door leaf swung manually."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import loft as loftset

FRAMES = 480
SET = "loft"
CUES = {"lantern_ticks": 2.000, "breath_slows": 6.500, "paw_on_door": 12.500, "door_creaks_open": 17.500}
STILLS = (2.00, 6.50, 12.50, 17.50,)

SIT_AT = (1.62, -3.62, 0.0)
DOOR_AT = (1.2, -3.18, 0.0)
INSIDE_AT = (1.2, -2.35, 0.0)


def camera(t):
    """Locked breathing with his panting, then panning up with him to the door."""
    f = t * 24.0
    breathe = 0.03 * math.sin(2 * math.pi * t / 1.6) * (1.0 - fx.smooth(f, 156, 80))
    pan = fx.smooth(f, 288, 120)
    at = np.array([3.1, -7.6, 1.35 + breathe]) * (1.0 - pan) + np.array([2.6, -7.0, 1.45]) * pan
    look0 = np.array([0.9, -3.2, 0.95])
    look1 = np.array([1.2, -3.0, 1.05])
    look = look0 * (1.0 - pan) + look1 * pan
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    kept["spill"] = stage.lamp(at=(1.2, -2.3, 1.3), strength=0, colour="#ffc878", size=0.6, name="s080_spill")
    kept["dust"] = fx.burst(16, 81, (1.2, -3.1, 0.8), speed=0.1, up=0.05, spread=(0.5, 0.3, 0.6), life=(2.0, 3.5), size=(0.03, 0.08))
    kept["dust_mat"] = props._chalky(stage.paint("s080_dustm", "#d8c8a8", rough=1.0), "#d8c8a8", see=0.5, soft=True)
    _sv = [(-1.0, -0.03, 0.02), (0.0, -0.03, 0.02), (0.0, 0.03, 0.02), (-1.0, 0.03, 0.02), (-1.0, -0.03, 2.02), (0.0, -0.03, 2.02), (0.0, 0.03, 2.02), (-1.0, 0.03, 2.02)]
    _st2 = [[0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6], [4, 5, 6], [4, 6, 7], [0, 2, 1], [0, 3, 2], [3, 0, 4], [3, 4, 7], [1, 2, 6], [1, 6, 5]]
    slab = stage.shape("s080_doorleaf", np.array(_sv, float), np.array(_st2), material=stage.paint("s080_doorm", "#6e5a44", rough=0.9))  # own hinged leaf: set leaf never covers the doorway from outside
    slab.location = (1.7, -3.02, 0.0)  # hinge at the door's east jamb
    kept["door_leaf"] = slab
    kept["door_rest"] = slab.rotation_euler.copy()


def act(t):
    """Slumped panting, breath slows, brow wipe, watches reflection, rises, both paws shove the door, steps through into gold."""
    f = t * 24.0
    if f < 288:
        pose = dict(mf.sitting(), **moves.alive(t, seed=80), at=SIT_AT)
        pose.pop("yaw", None)
        pose["heading"] = 168.0  # back 3/4 to camera, face toward door/window
        slump = fx.smooth(f, 0, 40)
        pose["bow"] = pose.get("bow", 0.0) + 12.0 * slump
        pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * slump - 16.0 * fx.smooth(f, 72, 60)
        pose["head_yaw"] = -28.0 * fx.smooth(f, 168, 60)  # notices his warm reflection in the round window
        wipe = mf.bump(f, 168, 40)
        pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(85, 25, 35, 26), wipe)  # wipes his brow
        pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / (1.6 + 1.8 * fx.smooth(f, 72, 150)))
        pose["eyes"] = mf.lids(0.3 * (1.0 - fx.smooth(f, 72, 60)), 0.0)
        return pose
    rise = fx.smooth(f, 288, 60)
    pose = dict(mf.sitting(), **moves.alive(t, seed=80), at=SIT_AT)
    pose.pop("yaw", None)
    pose["heading"] = moves.turned(168.0, 182.0, rise)
    sit_crouch = pose.get("crouch", 0.0)
    pose["crouch"] = sit_crouch * (1.0 - rise)
    push = fx.smooth(f, 348, 30)
    at = np.array(SIT_AT) * (1.0 - fx.smooth(f, 288, 120)) + np.array(DOOR_AT) * fx.smooth(f, 288, 120)
    pose["at"] = tuple(at)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(25, 65, 25, 20), push)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(25, 65, 25, 20), push)
    pose["bow"] = 14.0 * push
    step = fx.smooth(f, 408, 72)
    pose["at"] = tuple(np.array(pose["at"]) * (1.0 - step) + np.array(INSIDE_AT) * step)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.4)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 1.0, swing=2.2 * math.sin(2 * math.pi * t / 4.2))
    except Exception:
        pass
    if kept.get("door_leaf") is not None:
        op = fx.smooth(f, 348, 110)
        try:
            kept["door_leaf"].rotation_euler = (kept["door_rest"].x, kept["door_rest"].y, kept["door_rest"].z - 1.9 * op)  # hinged slab swings inward as he shoves
        except Exception:
            pass
    try:
        stage.lit(kept["spill"], 150.0 * fx.smooth(f, 348, 110))
    except Exception:
        pass
    if f >= 400:  # dust drifts in the doorway behind him
        dtf = (t - 420 / 24.0) % 2.6
        places, there = fx.fly(kept["dust"], dtf, pull=0.15, floor=0.1)
        if np.any(there):
            thing = props._motes(stage, "s080_dust", places[there], fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 408, 30), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
