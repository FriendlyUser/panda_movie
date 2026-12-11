"""Crater bounds to ramp: three buoyant arcs crater-floor leftward to the pod, landing
on the boarding ramp and loping up into the warm hatch mouth.

S114. Wide 28mm ground-level tracking right-to-left following the arcs (moon set; pod
cheated at (14,58) size2.2 so the bounds read, ramp plank dressed at its door)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import moon as moonset
from .pebble_seed_jars import _box

FRAMES = 360
SET = "moon"
CUES = {"touchdown_dust": 0.500, "first_bound": 2.500, "second_bound": 5.000, "boarding_ramp_landing": 10.000}
STILLS = (0.50, 2.50, 5.00, 7.50, 10.00, 12.50, 14.96)

POD2 = (14.0, 58.0, moonset._ground(14.0, 58.0))
G = POD2[2]
KEYS = [(0.0, (19.0, 25.0, G + 3.4)), (12.0, (18.5, 28.0, G + 0.2)), (60.0, (16.5, 33.0, G + 3.2)),  # opening descent within one-frame travel limit
        (75.0, (15.5, 36.0, G + 5.0)), (119.0, (13.5, 42.0, G + 0.1)), (150.0, (11.5, 47.0, G + 6.5)),
        (179.0, (10.0, 52.0, G + 0.1)), (210.0, (9.2, 55.0, G + 3.6)), (240.0, (11.2, 56.8, G + 1.4)),
        (300.0, (13.0, 57.6, G + 2.8)), (359.0, (13.6, 58.2, G + 3.4))]
LANDS = (12.0, 119.0, 179.0, 240.0)


def _path(f):
    for (f0, p0), (f1, p1) in zip(KEYS, KEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, f1 - f0)
            return np.array(p0, float) * (1.0 - u) + np.array(p1, float) * u
    return np.array(KEYS[-1][1], float)


def camera(t):
    f = t * 24.0
    pos = _path(f)
    anchor = _path(min(f, 240.0))  # track stops at ramp landing: camera holds as he enters the hatch
    return dict(at=tuple(anchor + np.array([2.6, -3.4, 1.1])), look=tuple(pos + np.array([0.0, 0.4, 0.9])), lens=28.0, blur=0.30)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    moonset.pod_at(stage, at=POD2, heading=0.0, size=2.2)
    kept["bandmat"] = stage.glow("s114_band", world.CYAN, 1.6, lights=False)
    pts = [(POD2[0] + 2.53 * math.cos(a), POD2[1] + 2.53 * math.sin(a), POD2[2] + 3.74) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(pts, 0.14, around=8)
    stage.shape("s114_bandring", cs, ts, material=kept["bandmat"])
    steel = stage.paint("s114_rampm", "#6d7278", rough=0.45, metal=0.7)
    ramp = _box(stage, "s114_ramp", (0.0, 0.0, 0.0), (1.15, 3.6, 0.12), steel)
    ramp.location = (POD2[0], POD2[1] - 3.55, POD2[2] + 1.55)
    ramp.rotation_euler = (math.radians(57.0), 0.0, 0.0)
    kept["ramp"] = ramp
    kept["dustmat"] = props._chalky(stage.paint("s114_dustm", "#c9ccd2", rough=1.0), "#c9ccd2", see=0.7, soft=True)


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=114), at=tuple(_path(f)), heading=178.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # seed tight to chest through every arc
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    pose["foot_l"] = (0.0, 6.0, -18.0, 24.0, 0.0)  # trailing in flight, tucking for landings
    pose["foot_r"] = (0.0, 6.0, -14.0, 20.0, 0.0)
    crouch = sum(10.0 * mf.bump(f, lf, 26) for lf in LANDS)
    pose["crouch"] = pose.get("crouch", 0.0) + crouch  # knees bend at each touchdown
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.8)
    pose["mouth"] = 0.10
    pose["eyes"] = mf.lids(0.10, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.5)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)
    moonset.pod_at(stage, at=POD2, heading=0.0, size=2.2)
    moonset.pod_door(stage, 1.0, glows=fx.smooth(f, 180, 60))  # hatch open, welcome glow rising
    moonset.pod_lamp(stage, t, k=1.0)
    pts, szs = [], []
    for lf in LANDS:  # ballistic regolith sprays: out fast, drop straight back (vacuum)
        age = (f - lf) / 24.0
        if 0.0 <= age <= 1.6:
            lp = _path(lf)
            for i in range(12):
                ang = i * 2.39996
                spd = 1.2 + 0.35 * (i % 4)
                x = lp[0] + math.cos(ang) * spd * age
                y = lp[1] + math.sin(ang) * spd * age
                z = lp[2] + 0.25 + 1.1 * age - 0.5 * fx.MOON * age * age
                if z > G:
                    pts.append((x, y, z))
                    szs.append(0.05 * (1.0 - age / 1.6) + 0.008)
    if not pts:
        pts, szs = [(0.0, 0.0, G - 30.0)], [0.001]
    props._motes(stage, "s114_dust", np.array(pts, float), np.array(szs, float), material=kept["dustmat"], round_=True)
