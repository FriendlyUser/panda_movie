"""Keeper bell silence: nudges the rusted bell, one dull clank, cups his ear, waits, chirps unanswered.

S061. Close-medium 45mm on bell + Pao's ear, lock-off then slow tilt bell->ear."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain
from .pebble_seed_jars import _box

FRAMES = 360
SET = "dome"
CUES = {"bell_clank": 2.000, "clank_echo": 3.250, "ear_cup": 4.500, "soft_chirp": 11.750}
STILLS = (2.00, 3.25, 4.50, 11.75,)

BANK = np.array([9.0, -29.5])
BG = terrain.ground(BANK[0], BANK[1])
POST = np.array([9.0, -29.5, BG])
PAO_AT = np.array([8.35, -30.2, BG])


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Lock-off on the bell, slow tilt to his waiting ear."""
    f = t * 24.0
    k = fx.smooth(f, 140, 80)
    look = np.array([9.3, -29.5, BG + 1.35]) * (1.0 - k) + np.array([8.5, -30.1, BG + 1.25]) * k
    return dict(at=(11.3, -32.6, BG + 1.7), look=tuple(look), lens=45.0, blur=0.5)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(11.0, -33.0, BG + 2.5), strength=150, colour="#c8d4e2", size=1.2, name="s061_key")  # cold key behind camera
    stage.lamp(at=(10.0, -31.0, BG + 2.0), strength=50, colour="#d8cbb2", size=0.8, name="s061_bellfill")
    _pan = stage.panel(at=(11.5, -33.0, BG + 6.0), look=(9.0, -29.8, BG + 0.9), strength=450, colour="#c8d4e2", size=(6.0, 3.5), name="s061_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    rustm = stage.paint("s061_rustm", "#6e5136", rough=0.95, metal=0.45)
    brassm = stage.paint("s061_brassm", "#8a6f3c", rough=0.85, metal=0.65)
    _box(stage, "s061_post", POST + np.array([0.0, 0.0, 0.85]), (0.13, 0.13, 1.7), rustm)
    _box(stage, "s061_arm", POST + np.array([0.18, 0.0, 1.56]), (0.72, 0.09, 0.09), rustm)
    hub = _ball(stage, "s061_bellhub", POST + np.array([0.48, 0.0, 1.52]), (0.045, 0.045, 0.045), rustm)
    bell = _ball(stage, "s061_bell", POST + np.array([0.48, 0.0, 1.36]), (0.17, 0.17, 0.16), brassm)
    bell.parent = hub
    bell.location = (0.0, 0.0, -0.16)
    rim_pts = [(0.17 * math.cos(a), 0.17 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 17)]
    cs, ts = props._tube(rim_pts, 0.025, around=6)
    rim = stage.shape("s061_bellrim", cs, ts, material=brassm)
    rim.parent = hub
    rim.location = (0.0, 0.0, -0.30)
    kept["bell_hub"] = hub
    bone_mat = stage.paint("s061_bonem", "#ddd6c4", rough=0.95)
    _ball(stage, "s061_knot", tuple(POST + np.array([0.07, 0.0, 1.32])), (0.055, 0.045, 0.04), bone_mat)  # ribbon still knotted below the bell


def act(t):
    """Nudges the bell, cups an ear waiting, ear swivels west then east, soft chirp, ear droops into silence."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=61), at=tuple(PAO_AT), heading=150.0, yaw=0.0)
    nudge = mf.bump(f, 14, 24)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(48, 42, 14, 18), nudge)  # nudges the rusted bell
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * nudge
    cup = fx.smooth(f, 101, 20) * (1.0 - fx.smooth(f, 235, 25))  # cups a round ear, waiting
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(62, 18, 34, 28), cup)  # bent<=30: model elbow limit
    pose["head_tilt"] = 12.0 * cup
    west = fx.smooth(f, 181, 15) * (1.0 - fx.smooth(f, 215, 15))  # ear swivels toward where Twiga might be
    east = fx.smooth(f, 221, 15) * (1.0 - fx.smooth(f, 256, 15))  # then toward Frankie
    pose["head_yaw"] = 38.0 * west - 40.0 * east
    pose["mouth"] = 0.5 * mf.bump(f, 265, 16)  # soft chirp for Kibo, Ember, Pebble (peak f273... cue f282: bump(274,16) peaks 282)
    pose["mouth"] = 0.5 * mf.bump(f, 274, 16)
    droop = fx.smooth(f, 301, 40)
    pose["ears"] = ((-8.0 * droop, -10.0 * droop), (-8.0 * droop, -10.0 * droop)) if droop > 0.01 else pose.get("ears", ((0.0, 0.0), (0.0, 0.0)))
    pose["head_nod"] = pose.get("head_nod", 0.0) + 12.0 * droop
    pose["crouch"] = pose.get("crouch", 0.0) + 6.0 * droop
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    if f >= 48:  # one dull clank swinging decayingly on its arm
        kept["bell_hub"].rotation_euler = (0.16 * math.sin((f - 48) * 0.45) * math.exp(-(f - 48) / 55.0), 0.0, 0.0)
