"""Keeper bell silence: nudges the rusted bell, one dull clank, cups his ear, waits, chirps unanswered.

S061. Close-medium 45mm on bell + Pao's ear, lock-off then slow tilt bell->ear."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain
from ..sets.moon import _pane as _socket_pane
from .pebble_seed_jars import _box

FRAMES = 360
SET = "dome"
CUES = {"bell_clank": 2.000, "clank_echo": 3.250, "ear_cup": 4.500, "soft_chirp": 11.750}
STILLS = (2.00, 3.25, 4.50, 11.75,)

BANK = np.array([9.0, -29.5])
BG = terrain.ground(BANK[0], BANK[1])
POST = np.array([9.0, -29.5, BG])
PAO_AT = np.array([8.45, -30.35, terrain.ground(8.45, -30.35)])  # ~0.85m SW of post: muzzle clear, bell within reach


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
    look = np.array([9.45, -29.5, BG + 1.35]) * (1.0 - k) + np.array([8.85, -29.85, BG + 1.25]) * k
    return dict(at=(11.6, -33.4, BG + 1.9), look=tuple(look), lens=45.0, blur=0.5)  # pulled back: full head+ear+bell in frame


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
    prof = [(0.02, 0.17), (0.085, 0.13), (0.125, 0.05), (0.16, -0.04), (0.20, -0.13), (0.215, -0.17)]  # flared bell (shared S060 shape)
    verts = [(rr * math.cos(a), rr * math.sin(a), zz) for (rr, zz) in prof for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    tris = []
    for j in range(len(prof) - 1):
        for i in range(14):
            a0 = j * 14 + i; b0 = j * 14 + (i + 1) % 14
            tris.append([a0, b0, b0 + 14]); tris.append([a0, b0 + 14, a0 + 14])
    bell = stage.shape("s061_bell", np.array(verts, float), np.array(tris), material=brassm)
    bell.parent = hub
    bell.location = (0.0, 0.0, -0.16)
    kept["bell_hub"] = hub
    bone_mat = stage.paint("s061_bonem", "#ddd6c4", rough=0.95)
    _ball(stage, "s061_knot", tuple(POST + np.array([0.07, 0.0, 1.32])), (0.055, 0.045, 0.04), bone_mat)  # ribbon still knotted below the bell
    _corners, _mid, _out = _socket_pane()
    _impact = np.array(_mid) + np.array([0.0, 0.0, 48.0]) + (np.array(_corners[0]) - np.array(_mid) + np.array(_corners[1]) - np.array(_mid) + np.array(_corners[2]) - np.array(_mid)) / 3.0
    _knot = POST + np.array([0.07, 0.0, 1.32])
    _pdir = _impact - _knot; _pdir = _pdir / np.linalg.norm(_pdir)
    _ctrl = _knot + np.array([0.62, 0.55, 0.62])  # clear above/east of bell (matches S060 route)
    _end = _knot + _pdir * 2.2
    _rpts = [tuple(_knot * (1 - u) * (1 - u) + _ctrl * (2 * (1 - u) * u) + _end * (u * u)) for u in np.linspace(0, 1, 9)]
    _rpts = [np.array(p, float) for p in _rpts]
    _verts = []  # flat strip matching S060 across the dissolve (not a round tube)
    for _i, _p in enumerate(_rpts):
        _q = _rpts[min(_i + 1, len(_rpts) - 1)] - _rpts[max(_i - 1, 0)]
        _side = np.cross(_q, np.array([0.0, 0.0, 1.0])); _n = np.linalg.norm(_side)
        _side = _side / _n if _n > 1e-6 else np.array([1.0, 0.0, 0.0])
        _verts.append(tuple(_p - _side * 0.035)); _verts.append(tuple(_p + _side * 0.035))
    _tris = []
    for _i in range(len(_rpts) - 1):
        _a0 = _i * 2; _tris.append([_a0, _a0 + 1, _a0 + 2]); _tris.append([_a0 + 1, _a0 + 3, _a0 + 2])
    _rib = stage.shape("s061_ribbon", np.array(_verts, float), np.array(_tris), material=bone_mat)
    _rib.visible_shadow = False


def act(t):
    """Nudges the bell, cups an ear waiting, ear swivels west then east, soft chirp, ear droops into silence."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=61), at=tuple(PAO_AT), heading=125.0, yaw=0.0)  # 3/4 face to SE camera, ear + chirp mouth readable
    nudge = mf.bump(f, 14, 24)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(55, 48, 16, 20), nudge)  # camera-side arm_l nudges bell (NEON rig-side fix)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * nudge
    cup = mf.bump(f, 88, 40)  # ear-cup peaks ON the f108 cue still
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(125, -15, 20, 28), cup)  # paw lifted beside ear (NEON: high raised, deep bend within checker limit 30)
    pose["head_tilt"] = 12.0 * cup
    west = fx.smooth(f, 181, 15) * (1.0 - fx.smooth(f, 215, 15))  # ear swivels toward where Twiga might be
    east = fx.smooth(f, 221, 15) * (1.0 - fx.smooth(f, 256, 15))  # then toward Frankie
    pose["head_yaw"] = 38.0 * west - 40.0 * east
    pose["mouth"] = 0.4 * mf.bump(f, 274, 16)  # soft chirp peaking on f282 cue  # soft chirp for Kibo, Ember, Pebble (peak f273... cue f282: bump(274,16) peaks 282)
    pass  # chirp mouth set above (single assignment)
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
    if f >= 44:  # clank swing already displaced at the f48 cue still
        _sw = 0.16 * math.sin((f - 44) * 0.45) * math.exp(-(f - 44) / 55.0)
        kept["bell_hub"].rotation_euler = (0.35 * _sw, _sw, 0.0)  # lateral (Y) swing across frame + slight X
