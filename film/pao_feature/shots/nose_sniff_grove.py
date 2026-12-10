"""Nose sniff grove: close nose in profile, three sniffs, rack focus to the pale grove rings.

S063. 65mm close on his nose (frame right, twitching), shallow focus racking
from nose to grove at the end; ears lift, eyes widen, leans toward the grove."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 300
SET = "dome"
CUES = {"sniff_one": 1.750, "sniff_two": 3.500, "sniff_three": 5.250, "grove_focus": 8.500}
STILLS = (1.75, 3.50, 5.25, 8.50,)

PAO_AT = np.array([-1.5, -14.5, terrain.ground(-1.5, -14.5)])  # open bank EAST of grove (9.5m from centre, outside GROVE_WIDE)
GROVE_PT = np.array([-10.5, -17.5, terrain.ground(-10.5, -17.5) + 1.5])


def camera(t):
    """Close 65mm on his nose profile; rack focus nose -> grove at the end."""
    f = t * 24.0
    k = fx.smooth(f, 170, 45)  # rack mostly complete by f204 grove_focus still
    head_pt = PAO_AT + np.array([-0.55, -0.1, 0.85])  # look west of head: Pao frame-right, grove frame-left beyond nose
    focus = head_pt * (1.0 - k) + GROVE_PT * k
    return dict(at=tuple(PAO_AT + np.array([2.7, 0.9, 1.45])), look=tuple(head_pt), lens=65.0, focus=tuple(focus), blur=0.9 - 0.55 * k)  # ENE of Pao on GROVE->PAO axis looking WSW past nose into grove


def dress(stage):
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-3.0, -19.0, 3.0), strength=160, colour="#c8d4e2", size=1.2, name="s063_key")  # cold key behind camera SE
    _pan = stage.panel(at=(-4.0, -20.0, 5.0), look=(-8.0, -16.5, 1.0), strength=800, colour="#b9c8dd", size=(7.0, 4.0), name="s063_grovelight")
    try:
        _pan.visible_camera = False
    except Exception:
        pass


def act(t):
    """Nose twitching, three hopeful sniffs (ears lift after the second), head turns to the grove, eyes widen, leans in."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=63), at=tuple(PAO_AT), heading=20.0, yaw=0.0)  # body SSE facing camera-right; head turns west to the grove below
    sniff = mf.bump(t, 1.6, 0.3) + mf.bump(t, 3.35, 0.3) + mf.bump(t, 5.1, 0.3)  # peaks on the three sniff cues
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * sniff
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 4.0 * math.sin(t * 14.0) * min(1.0, sniff) - 55.0 * fx.smooth(f, 111, 40)  # nose twitch; turns toward grove (west) by sniff three
    earlift = fx.smooth(f, 84, 24)
    pose["ears"] = ((-10.0 * earlift, 8.0 * earlift), (-10.0 * earlift, 8.0 * earlift))  # ears lift after sniff two
    pose["pupil"] = 1.0 + 0.3 * fx.smooth(f, 231, 20)  # baseline 1.0 (NEON: 0.0 = zombie eyes), widen at grove
    pose["mouth"] = 0.3 * mf.bump(f, 238, 20)  # small hungry sound
    lean = fx.smooth(f, 266, 30)
    pose["bow"] = pose.get("bow", 0.0) + 12.0 * lean
    if lean > 0.0:
        pose["at"] = tuple(PAO_AT + np.array([-0.35, -0.15, 0.0]) * lean)
    return pose


def tick(stage, t):
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
