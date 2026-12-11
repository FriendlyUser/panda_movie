"""Poster leap, bubble chain: spring off the rim in slow moon gravity, bubble carrying
a bubble across the face of the giant blue Earth, seed green at his centre.

S113. Wide 24mm lock-off very low over the crown rim looking up; Earth hangs high right."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 450
SET = "moon"
CUES = {"spring_off_rim": 1.250, "celesta_g": 6.250, "celesta_c": 7.500, "celesta_d": 8.750, "celesta_e_soaring": 10.000}
STILLS = (0.50, 1.25, 3.75, 6.25, 8.75, 10.00, 13.75, 16.25, 18.71)

_EDGE = moonset.PLACES["edge"]
RIM_AT = np.array(_EDGE["at"], float)
KEYS = [(0.0, tuple(RIM_AT + np.array([0.0, 0.0, -0.30]))), (30.0, tuple(RIM_AT + np.array([0.1, 0.4, 0.35]))),
        (90.0, (-1.0, 9.0, 3.2)), (150.0, (-2.2, 12.0, 5.6)), (210.0, (-3.6, 15.5, 6.4)),
        (270.0, (-5.2, 19.0, 6.2)), (330.0, (-6.8, 22.5, 5.4)), (390.0, (-8.2, 25.5, 4.6)),
        (449.0, (-9.0, 27.5, 4.0))]


def _path(f):
    for (f0, p0), (f1, p1) in zip(KEYS, KEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, f1 - f0)
            return np.array(p0, float) * (1.0 - u) + np.array(p1, float) * u
    return np.array(KEYS[-1][1], float)


def camera(t):
    return dict(at=(3.2, -2.2, RIM_AT[2] + 0.4), look=(-2.5, 10.0, 3.4), lens=24.0, blur=0.25)  # lock-off low over rim, Earth high right


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["podglow"] = stage.glow("s113_podglow", "#ffb347", 0.0, lights=False)
    kept["poddot"] = _ball(stage, "s113_poddot", (10.0, 42.0, moonset._ground(10.0, 42.0) + 6.0), (0.8, 0.8, 0.8), kept["podglow"])


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=113), at=tuple(_path(f)), heading=182.0)  # springs off right-to-left across frame... heading along travel
    pose["heading"] = 205.0 - 25.0 * fx.smooth(f, 150, 200)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # arms cradle the seed all the way
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    paddle = fx.smooth(f, 270, 60)
    pose["foot_l"] = (0.0, 8.0 * paddle * (0.5 + 0.5 * math.sin(f * 0.16)), -16.0, 20.0, 0.0)  # feet paddle slowly
    pose["foot_r"] = (0.0, 8.0 * paddle * (0.5 + 0.5 * math.sin(f * 0.16 + 3.1)), -12.0, 16.0, 0.0)
    pose["crouch"] = pose.get("crouch", 0.0) + 18.0 * (1.0 - fx.smooth(f, 30, 30))  # coiled at f0, springs free
    pose["head_nod"] = pose.get("head_nod", 0.0) - 10.0  # looking up into the arc
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4)
    pose["mouth"] = 0.06
    pose["eyes"] = mf.lids(0.10, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.6)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)
    stage.glows(kept["podglow"], 2.5 * (0.4 + 0.6 * fx.pulse(t, every=1.25, on=0.25, soft=0.08)))  # pod blink low-left far below
