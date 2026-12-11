"""Dead colony, beacon out: sweeping wide over three shattered sister domes, snapped
pipeline breathing frost, last red mast beacon stuttering and dying in silence.

S106. 24mm from behind/above Pao, slow lateral drift right-to-left settling on the dying
beacon; real moon ruins + beacons + pipe plumes."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 420
SET = "moon"
CUES = {"sister_domes_sprawl": 2.500, "pipeline_ghost_plume": 7.500, "last_red_beacon_dies": 15.000}
STILLS = (0.50, 2.50, 5.00, 7.50, 10.00, 12.50, 15.00, 17.46)

_BRINK = moonset.PLACES["brink"]  # bearing 180, r5.7: far railing looking south over the ruins
PAO_AT = np.array(_BRINK["at"], float)


def camera(t):
    f = t * 24.0
    drift = fx.smooth(f, 0, 360)
    base = np.array(moonset._eye(150.0, 0.5, 2.9), float)  # set's own ruin-view eye (NEON)
    at = base + np.array([0.9 - 1.8 * drift, 0.0, 0.25 - 0.4 * drift])  # slow drift, settling on the dying beacon
    look = moonset._aim(tuple(base), 172.0, -13.5)
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.18)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=106), at=tuple(PAO_AT), heading=0.0)  # facing south over the sister domes
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    pose = moves.look_at(pose, moonset.PLACES["ruins"][0])  # gaze on the nearest shattered dome
    pose = moves.face(pose, "sad", 0.6)
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4)
    pose["mouth"] = 0.05
    pose["eyes"] = mf.lids(0.15, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.5)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)  # dome empty: only the torn pipes breathe
    moonset.beacons(stage, t, alive=1.0 - fx.smooth(f, 295, 65))  # last beacon stutters and dies by f360
    moonset.beacon(stage, t, k=0.0)  # pod beacon dark here: only the red mast light lives, then dies
