"""Grinds open: the blast door swings, Earthlight spills, Pao crosses the threshold into the leak whistle.

S056. Wide low 24mm from inside the vault, slight tilt up as light spills; Pao a
small silhouette against the shaft."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import vault as vaultset

FRAMES = 390
SET = "vault"
CUES = {"door_grind": 0.500, "air_seam_hiss": 2.750, "earthlight_spill": 4.000, "leak_whistle_birth": 9.000, "door_boom": 13.500}
STILLS = (0.50, 2.75, 4.00, 9.00, 13.50,)

PATH = [(0.0, 5.25, 1.0), (0.0, 5.72, 1.0), (0.0, 6.5, 1.0)]


def camera(t):
    """Lock-off low at the ramp foot, tilting up slightly as the light spills."""
    f = t * 24.0
    look_z = 1.55 + 0.35 * fx.smooth(f, 150, 180)
    return dict(at=(0.75, 0.7, 0.45), look=(0.0, 5.7, look_z), lens=24.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    kept["sift"] = fx.burst(24, 56, (0.0, 5.9, 2.6), speed=0.1, up=-0.3, spread=(0.9, 0.2, 0.3), life=(1.5, 3.0))
    kept["sift_mat"] = props._chalky(stage.paint("s056_siftm", "#e6dfd0", rough=1.0), "#e6dfd0", see=0.5, soft=True)


def act(t):
    """Blinks in the spill, steps forward paw raised against the light, crosses the threshold as cold air lifts his fur."""
    f = t * 24.0
    alive0 = dict(moves.alive(t, seed=56), at=tuple(PATH[0]), heading=180.0)
    pose = moves.walk(PATH, t, starts=241 / 24.0, speed=0.24)
    pose.pop("far", None)
    pose.pop("walking", None)
    pose = acting.blend(alive0, pose, fx.smooth(f, 241, 16))
    squint = mf.bump(f, 140, 26)
    if squint > 0.2:
        pose["eyes"] = mf.lids(0.55 * squint, 0.1)  # blinks in the light
    pk = fx.smooth(f, 241, 20) * (1.0 - fx.smooth(f, 325, 35))
    pose["arm_r"] = mf.arm(72.0 * pk, 24.0 * pk, 12.0, 14.0)  # paw raised against the light
    fur = fx.smooth(f, 331, 30)
    pose["ears"] = ((10.0 * fur, 0.0), (10.0 * fur, 0.0))  # cold air lifts his fur at the threshold
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    k = fx.smooth(f, 15, 305) * 0.9 + 0.006 * math.sin(f * 1.3) * fx.smooth(f, 0, 20) * (1.0 - fx.smooth(f, 120, 60))
    vaultset.door(stage, min(1.0, k))  # grinds wider: seam, shaft, whistle crack, boom-settle
    vaultset.lid(stage, 1.0)
    vaultset.frost(stage, 0.05)
    vaultset.power(stage, 0.0)
    vaultset.lamp(stage, 0.12)
    vaultset.dust(stage, t)
    dtf = (t % 3.0)  # dust sifting from the frame into the shaft
    places, there = fx.fly(kept["sift"], dtf, pull=fx.EARTH, floor=1.0)
    if np.any(there):
        thing = props._motes(stage, "s056_sift", places[there],
                             fx.fade(kept["sift"], dtf)[there] * fx.smooth(f, 90, 60),
                             material=kept["sift_mat"], round_=True)
        stage.hide(thing, False)
