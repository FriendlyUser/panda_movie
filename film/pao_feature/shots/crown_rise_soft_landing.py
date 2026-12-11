"""Crown rise, soft landing: out of the open iris in one-sixth gravity, a slow arc and
spin over Dome-04's cap, toes-first touchdown and a thump felt through the boots.

S105. Extreme wide 21mm crane just off the crown edge; dark steel cap lower third,
hard stars, bone-grey horizon (real moon set)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 450
SET = "moon"
CUES = {"crown_iris_below": 1.000, "moon_gravity_arc": 3.750, "soft_crown_thump": 13.750}
STILLS = (0.50, 1.00, 3.75, 7.50, 10.00, 13.75, 18.71)

LAND_AT = np.array([2.5, 2.8])
LAND_Z = moonset.deck(3.75)
KEYS = [(0.0, (0.0, 0.0, 0.55)), (60.0, (0.3, 0.5, 2.3)), (120.0, (0.8, 1.2, 3.7)),
        (180.0, (1.4, 1.9, 3.5)), (240.0, (2.0, 2.4, 2.3)), (300.0, (2.4, 2.7, 0.7)),
        (330.0, (2.5, 2.8, LAND_Z + 0.08)), (360.0, (2.5, 2.8, LAND_Z)), (449.0, (2.5, 2.8, LAND_Z))]


def _path(f):
    for (f0, p0), (f1, p1) in zip(KEYS, KEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, f1 - f0)
            return np.array(p0, float) * (1.0 - u) + np.array(p1, float) * u
    return np.array(KEYS[-1][1], float)


def camera(t):
    f = t * 24.0
    follow = fx.smooth(f, 90, 300)
    look = np.array([0.0, 0.8, 1.6]) * (1.0 - follow) + np.array([1.8, 2.2, 1.3]) * follow
    return dict(at=(9.5, -8.5, 2.8), look=tuple(look), lens=21.0, blur=0.22)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)


def act(t):
    f = t * 24.0
    at = _path(f)
    heading = 180.0 + 360.0 * fx.smooth(f, 120, 180)  # slow somersault-turn at the arc apex
    heading = moves.turned(heading, 185.0, fx.smooth(f, 240, 90))
    pose = dict(moves.alive(t, seed=105), at=tuple(at), heading=heading)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # seed held tight through the turn
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    drift = 1.0 - fx.smooth(f, 240, 60)
    pose["foot_l"] = (0.0, 10.0 * drift * (0.5 + 0.5 * math.sin(f * 0.07)), -14.0 * drift, 18.0 * drift, 0.0)
    pose["foot_r"] = (0.0, 10.0 * drift * (0.5 + 0.5 * math.sin(f * 0.07 + 2.0)), -10.0 * drift, 14.0 * drift, 0.0)
    pose["crouch"] = pose.get("crouch", 0.0) + 11.0 * mf.bump(f, 330, 42)  # knees bend on touchdown
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 14.0 * math.sin(t * 0.35) * fx.smooth(f, 360, 60)  # looks around once standing
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4)
    pose["mouth"] = 0.07
    pose["eyes"] = mf.lids(0.12, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.4)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)  # dome empty since S103: pane jet dead, pipes only
