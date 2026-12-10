"""Waddle toward grove: eager bobbing waddle low along the silt into the pale stalks.

S064. Wide low lateral tracking dolly left keeping him centre-left, dust kicks,
one glance back at the dead dome, trot into the grove edge (dissolve to S065)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 300
SET = "dome"
CUES = {"waddle_step": 0.500, "dust_kick": 3.250, "grove_edge": 11.250}
STILLS = (0.50, 3.25, 11.25,)

def _gz(p):
    return (p[0], p[1], terrain.ground(p[0], p[1]))

PATH = [_gz(p) for p in [(-2.5, -15.5), (-5.5, -16.8), (-8.2, -17.6), (-10.2, -18.0)]]  # open silt east of grove -> edge at f240+ (outside GROVE_WIDE at start)


def camera(t):
    """Lateral dolly left, low, keeping him centre-left with the grove growing at frame left."""
    wp = moves.walk(PATH, t, starts=0.0, speed=0.62, lively=1.3)
    pao = np.array(wp["at"], float)
    return dict(at=tuple(pao + np.array([1.2, -4.2, 0.85])), look=tuple(pao + np.array([0.0, 0.15, 0.65])), lens=30.0, blur=0.4)  # south-open camera side: no stalk wipe-out


def dress(stage):
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-6.0, -21.0, 3.5), strength=180, colour="#c8d4e2", size=1.2, name="s064_key")  # cold key behind camera
    _pan = stage.panel(at=(-4.0, -21.0, 6.0), look=(-9.0, -17.0, 1.0), strength=1300, colour="#b9c8dd", size=(8.0, 5.0), name="s064_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    kept = stage.kept
    kept["kicks"] = fx.burst(22, 64, (-6.0, -16.9, terrain.ground(-6.0, -16.9) + 0.25), speed=0.3, up=0.5, spread=(2.5, 0.6, 0.15), life=(0.7, 1.3))  # spread along his moving path
    kept["kick_mat"] = props._chalky(stage.paint("s064_kickm", "#cfc8b8", rough=1.0), "#cfc8b8", see=0.5, soft=True)


def act(t):
    """Bobbing waddle picking up speed, belly sway dust, one glance back at the dead dome, trot into the grove edge."""
    f = t * 24.0
    pose = moves.walk(PATH, t, starts=0.0, speed=0.62, lively=1.3)
    pose.pop("far", None)
    pose.pop("walking", None)
    pose["head_yaw"] = 70.0 * mf.bump(f, 158, 28)  # glances back once at the dead dome (peak f172)
    pose["pupil"] = 1.25
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    if f >= 72:  # dust kicks up from his paws as he goes
        dtf = (t - 3.0) % 1.8
        places, there = fx.fly(kept["kicks"], dtf, pull=fx.EARTH, floor=terrain.ground(-6.0, -16.9))
        if np.any(there):
            thing = props._motes(stage, "s064_kicks", places[there],
                                 fx.fade(kept["kicks"], dtf)[there] * fx.smooth(f, 63, 15),  # dust already kicking BY the f78 cue
                                 material=kept["kick_mat"], round_=True)
            stage.hide(thing, False)
