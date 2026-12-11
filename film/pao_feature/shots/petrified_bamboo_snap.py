"""Petrified bamboo snap: hurries in, skids to the centre stump, grips the leaning stalk, SNAP, tap hollow, dust falls, shrugs, readies the toss.

S065. Medium 35mm three-quarter front slightly low among pale stalks (dome grove
east edge); locked wide then small push at the snap. Broken top piece becomes
socket-tracked to his paw after the snap."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 300
SET = "dome"
CUES = {"stalk_snap": 5.250, "hollow_tap": 7.500, "dust_fall": 9.250}
STILLS = (5.25, 7.50, 9.25,)

STUMP = np.array([-10.2, -19.0, terrain.ground(-10.2, -19.0)])
PAO_END = np.array([-9.3, -18.4, terrain.ground(-9.3, -18.4)])
PATH1 = [(x, y, terrain.ground(x, y)) for x, y in [(-5.9, -17.3), (-7.9, -18.0), (-9.3, -18.4)]]


def _stalk(stage, name, base, top, mat, ring_mat, radius=0.055):
    """Ringed petrified stalk: tapered tube local to base (object at base)."""
    pts = [tuple((top - base) * (i / 10.0)) for i in range(11)]
    cs, ts = props._tube(pts, radius, around=8)
    o = stage.shape(name, cs, ts, material=mat)
    o.location = tuple(base)
    o.visible_shadow = False
    for k in range(1, 5):
        c = (top - base) * (k / 5.0)
        rp = [(c[0] + (radius + 0.013) * math.cos(a), c[1] + (radius + 0.013) * math.sin(a), c[2]) for a in np.linspace(0, 2 * math.pi, 10)]
        cs2, ts2 = props._tube(rp, 0.016, around=6)
        r = stage.shape(name + "_ring%d" % k, cs2, ts2, material=ring_mat)
        r.visible_shadow = False
        r.parent = o
        r.location = (0.0, 0.0, 0.0)
    return o


def camera(t):
    """Locked wide for his entrance, small push as he snaps the stalk."""
    f = t * 24.0
    k = fx.smooth(f, 90, 60)
    at = np.array([-6.7, -22.6, PAO_END[2] + 1.5]) * (1.0 - k) + np.array([-7.2, -21.9, PAO_END[2] + 1.35]) * k
    return dict(at=tuple(at), look=tuple(PAO_END + np.array([0.0, 0.0, 0.85])), lens=35.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=180, colour="#c8d4e2", size=1.2, name="s065_key")
    _pan = stage.panel(at=(-6.4, -22.8, 6.0), look=(-10.4, -18.8, 1.0), strength=500, colour="#b9c8dd", size=(7.0, 4.0), name="s065_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    bonem = stage.paint("s065_bonem", "#cfc8b4", rough=0.9)
    ringm = stage.paint("s065_ringm", "#a5a6a8", rough=0.95)
    _stalk(stage, "s065_stump", STUMP, STUMP + np.array([0.05, 0.03, 0.55]), bonem, ringm, radius=0.09)
    lean_base = PAO_END + np.array([-0.55, 0.25, 0.0])  # within arm reach ahead of his heading-245 facing
    lean_top = lean_base + np.array([-0.45, 0.35, 2.3])
    mid = lean_base + (lean_top - lean_base) * 0.52
    _stalk(stage, "s065_leanlow", lean_base, mid, bonem, ringm)
    kept["stalk_top"] = _stalk(stage, "s065_leantop", mid, lean_top, bonem, ringm)
    kept["top_home"] = np.array(mid)
    kept["top_mat"] = bonem
    kept["dust"] = fx.burst(18, 65, tuple(mid + np.array([0.0, 0.0, 0.4])), speed=0.15, up=-0.3, spread=(0.25, 0.25, 0.35), life=(1.4, 2.4), size=(0.06, 0.14))
    kept["dust_origin"] = np.array(mid + np.array([0.0, 0.0, 0.4]))
    kept["dust_mat"] = props._chalky(stage.paint("s065_dustm", "#cfc8b8", rough=1.0), "#cfc8b8", see=0.5, soft=True)


def act(t):
    """Hurries in, skids to a stop, grips the leaning stalk, SNAPS it free, turns triumphant, taps it hollow, dust falls, shrugs, readies the toss."""
    f = t * 24.0
    pose = moves.walk(PATH1, t, starts=0.0, speed=1.35, lively=1.2)
    pose.pop("far", None)
    walking = pose.pop("walking", 0.0)
    if walking < 1.0 and t > 0.5:
        arrived = dict(moves.alive(t, seed=65), at=tuple(PAO_END), heading=moves.turned(245.0, 32.0, fx.smooth(f, 141, 30)), yaw=0.0)
        pose = acting.blend(pose, arrived, 1.0 - walking)
    grip = fx.smooth(f, 91, 25)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(35, 60, 30, 24), grip * (1.0 - fx.smooth(f, 150, 30)))
    triumph = fx.smooth(f, 126, 25)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(70, 30, 15, 25), triumph)
    tap = mf.bump(f, 168, 42)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(45, 40, 10, 24), tap * 0.8)  # taps it hollow and dry
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(45, 60, 45, 26), tap)  # left paw across to the held stalk
    pose["head_yaw"] = 14.0 * mf.bump(f, 150, 40)  # turns to us with it, triumphant
    shrug = fx.smooth(f, 251, 15) * (1.0 - fx.smooth(f, 275, 15))
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(30, 10, -25, 15), shrug)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(-20, 30, 10, 20), fx.smooth(f, 281, 18))  # readies the toss
    pose["mouth"] = 0.35 * mf.bump(f, 150, 40)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    pk = fx.smooth(f, 126, 14)  # SNAP: top piece breaks free into his paw
    top = kept["stalk_top"]
    if pk > 0.0:
        try:
            palm = np.array(stage.socket("palm_r").translation, float)
        except Exception:
            palm = PAO_END + np.array([0.3, -0.2, 0.9])
        home = kept["top_home"]
        top.location = tuple(home * (1.0 - pk) + palm * pk)
        top.rotation_euler = (0.0, 0.0, 0.0)
    tap = mf.bump(f, 168, 42)
    if pk > 0.0:
        top.rotation_euler = (0.18 * math.sin(f * 0.8) * tap, 0.0, 0.5 * pk)  # held diagonal, taps wobble it
    if f >= 200:  # chalky dust falls from the broken stalk
        dtf = (t - 222 / 24.0) % 1.8
        places, there = fx.fly(kept["dust"], dtf, pull=fx.EARTH, floor=terrain.ground(-10.6, -19.4))
        try:  # dust falls from the HELD stalk (palm_r), not the old break point
            _palm = np.array(stage.socket("palm_r").translation, float)
            places[there] = places[there] + (_palm - kept["dust_origin"])
        except Exception:
            pass
        if np.any(there):
            thing = props._motes(stage, "s065_dust", places[there],
                                 fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 214, 16) * (1.0 - fx.smooth(f, 280, 20)),
                                 material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
