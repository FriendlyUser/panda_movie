"""Orbital wide homeward: from behind/above the escaping pod as it arcs toward the
huge blue Earth ahead, the silver Moon falling away below-left, gold sunrise on the limb.

S119. Wide orbital 27mm, slow pull-back and drift (moon set dressed for orbit; pod
cheated along its climb and shrinking into the distance). No Panda visible (sealed inside)."""
import math

import numpy as np

from kit import fx

from .. import props, world
from ..sets import moon as moonset

FRAMES = 330
SET = "moon"
CUES = {"moon_falls_behind": 2.500, "earth_fills_ahead": 7.500, "sunrise_gold_horizon": 10.000, "pod_homeward_arc": 12.500}
STILLS = (0.50, 2.50, 7.50, 10.00, 12.50, 13.71)

POD0 = np.array([14.0, 58.0, moonset._ground(14.0, 58.0) + 60.0])  # S117 end state (lifted 60m)
POD1 = np.array([2.0, 150.0, moonset._ground(2.0, 150.0) + 230.0])  # higher arc: the climb reads against the plain


def _podpos(f):
    u = fx.smooth(f, 0, 329)
    p = POD0 * (1.0 - u) + POD1 * u
    return p + np.array([0.0, 0.0, 10.0 * math.sin(math.pi * u)])


def camera(t):
    f = t * 24.0
    pos = _podpos(f)
    back = 1.0 + 1.1 * fx.smooth(f, 0, 329)  # slow pull-back
    at = pos + np.array([7.0, -12.0, 3.0]) * back
    _az = math.radians(-38.0)
    look = pos + np.array([math.sin(_az) * 50.0, math.cos(_az) * 50.0, -2.0])
    return dict(at=tuple(at), look=tuple(look), lens=27.0, blur=0.22)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    stage.hide(kept["seed"]["capsule"], True)  # Panda sealed inside the pod: no loose capsule on the crown
    for _k in ("helmet", "pack", "hose"):
        stage.hide(kept["helmet_rig"][_k], True)


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    moonset.pod_at(stage, at=tuple(_podpos(f)), heading=172.0, size=2.2)
    moonset.pod_lamp(stage, t, k=1.0)
    moonset.plumes(stage, t, pane=0.0)
