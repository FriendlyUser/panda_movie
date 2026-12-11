"""Panic stalk test: dashes stalk to stalk - first shatters, second snaps hollow, third rains dust - sinks to his knees.

S068. Restless wide 32mm quick pan/tilt following him between three test stalks
at the grove east edge, settling as he sinks."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 420
SET = "dome"
CUES = {"shard_shatter": 2.250, "hollow_snap": 6.750, "dust_rain": 11.500, "grove_realization": 14.000}
STILLS = (2.25, 6.75, 11.50, 14.00,)

S1 = np.array([-8.6, -17.8, terrain.ground(-8.6, -17.8)])  # within 2.1 m of CLEARING
S2 = np.array([-8.55, -19.35, terrain.ground(-8.55, -19.35)])  # offset off the SE camera->Pao sightline
S3 = np.array([-11.0, -17.7, terrain.ground(-11.0, -17.7)])
KEYS = [(0, (-9.3, -18.4)), (40, (-9.15, -18.35)), (90, (-9.15, -18.35)), (150, (-9.35, -19.45)), (180, (-9.35, -19.45)), (240, (-10.4, -18.3)), (290, (-10.4, -18.3)), (340, (-10.45, -18.25)), (420, (-10.45, -18.25))]


def _pos(f):
    """Pao's ground position along the panic keyframes (smoothstep between keys)."""
    for (f0, p0), (f1, p1) in zip(KEYS, KEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, max(1.0, f1 - f0))
            x = p0[0] * (1 - u) + p1[0] * u
            y = p0[1] * (1 - u) + p1[1] * u
            return np.array([x, y, terrain.ground(x, y)])
    return np.array([KEYS[-1][1][0], KEYS[-1][1][1], terrain.ground(KEYS[-1][1][0], KEYS[-1][1][1])])


def _stalk(stage, name, base, length, mat, ring_mat):
    top = base + np.array([0.0, 0.0, length])
    pts = [tuple((top - base) * (i / 10.0)) for i in range(11)]
    cs, ts = props._tube(pts, 0.055, around=8)
    o = stage.shape(name, cs, ts, material=mat)
    o.location = tuple(base)
    o.visible_shadow = False
    for k in range(1, 5):
        c = (top - base) * (k / 5.0)
        rp = [(c[0] + 0.068 * math.cos(a), c[1] + 0.068 * math.sin(a), c[2]) for a in np.linspace(0, 2 * math.pi, 10)]
        cs2, ts2 = props._tube(rp, 0.016, around=6)
        r = stage.shape(name + "_ring%d" % k, cs2, ts2, material=ring_mat)
        r.location = tuple(base)
        r.visible_shadow = False
        r.parent = o
        r.location = (0.0, 0.0, 0.0)
    return o


CAMKEYS = [(0, (-6.6, -21.4)), (90, (-6.8, -20.6)), (180, (-6.9, -21.3)), (290, (-7.2, -20.8)), (420, (-7.6, -21.0))]  # anchored in the proven SE corridor


def _campos(f):
    for (f0, p0), (f1, p1) in zip(CAMKEYS, CAMKEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, max(1.0, f1 - f0))
            x = p0[0] * (1 - u) + p1[0] * u
            y = p0[1] * (1 - u) + p1[1] * u
            return np.array([x, y, terrain.ground(x, y) + 1.25])
    x, y = CAMKEYS[-1][1]
    return np.array([x, y, terrain.ground(x, y) + 1.25])


def camera(t):
    """Anchored SE corridor camera panning/tilting to track him, settling as he sinks."""
    f = t * 24.0
    pao = _pos(f)
    return dict(at=tuple(_campos(f)), look=tuple(pao + np.array([0.0, 0.1, 0.95])), lens=32.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=180, colour="#c8d4e2", size=1.2, name="s068_key")
    _pan = stage.panel(at=(-6.4, -22.8, 6.0), look=(-10.9, -18.8, 1.0), strength=500, colour="#b9c8dd", size=(7.0, 4.0), name="s068_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    bonem = stage.paint("s068_bonem", "#cfc8b4", rough=0.9)
    ringm = stage.paint("s068_ringm", "#a5a6a8", rough=0.95)
    kept["stalk1"] = _stalk(stage, "s068_stalk1", S1, 2.5, bonem, ringm)
    mid2 = S2 + np.array([0.0, 0.0, 1.3])
    kept["stalk2low"] = _stalk(stage, "s068_stalk2low", S2, 1.3, bonem, ringm)
    kept["stalk2top"] = _stalk(stage, "s068_stalk2top", mid2, 1.2, bonem, ringm)
    kept["stalk3"] = _stalk(stage, "s068_stalk3", S3, 2.6, bonem, ringm)
    kept["shards"] = fx.burst(26, 68, tuple(S1 + np.array([0.0, 0.0, 1.6])), speed=0.7, up=0.4, spread=(0.2, 0.2, 0.3), life=(0.9, 1.8), size=(0.05, 0.12))
    kept["shard_mat"] = stage.paint("s068_shardm", "#ddd8c8", rough=0.9)
    kept["rain"] = fx.burst(22, 69, tuple(S3 + np.array([0.0, 0.0, 2.2])), speed=0.1, up=-0.2, spread=(0.3, 0.3, 0.5), life=(1.6, 2.6), size=(0.06, 0.14))
    kept["rain_mat"] = props._chalky(stage.paint("s068_rainm", "#b9b4aa", rough=1.0), "#b9b4aa", see=0.5, soft=True)


def act(t):
    """Dash-tap-shatter, dash-tug-snap, dash-shake-dust, spin at the whole grove, breath quickens, sinks to his knees."""
    f = t * 24.0
    pos = _pos(f)
    # heading: toward next key while moving, toward the stalk while testing (3/4-front/profile to SE camera)
    def _hdg(a, b):
        return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))
    heading = None
    for _tf, _stk in ((90, S1), (180, S2), (290, S3)):
        if abs(f - _tf) <= 45:
            heading = _hdg(pos[:2], _stk[:2])
            break
    if heading is None:
        nxt = KEYS[-1][1]
        for (f0, p0), (f1, p1) in zip(KEYS, KEYS[1:]):
            if f < f1:
                nxt = p1; break
        heading = _hdg(pos[:2], nxt) if math.dist(pos[:2], nxt) > 0.05 else 45.0
    if 291 <= f <= 340:
        heading = heading + 360.0 * fx.smooth(f, 291, 39)  # BODY spin at the whole grove, ends profile to camera
    pose = dict(moves.alive(t, seed=68), at=tuple(pos), heading=heading, yaw=0.0)
    moving = 1.0
    for (f0, p0), (f1, p1) in zip(KEYS, KEYS[1:]):
        u = fx.smooth(f, f0, max(1.0, f1 - f0))
        if f0 < f < f1 and (p0 != p1):
            moving = 1.0
            break
    else:
        moving = 0.0
    if moving:
        pose["crouch"] = pose.get("crouch", 0.0) + 4.0 * abs(math.sin(f * 0.9))
        pose["rock"] = 5.0 * math.sin(f * 0.9)
    tap1 = mf.bump(f, 46, 16)
    pose["arm_r"] = mf.arm(45, 60, 30, 24) if tap1 > 0.3 else pose.get("arm_r", mf.arm(8, 10, 0, 10))
    recoil = mf.bump(f, 92, 24)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * recoil - 10.0 * recoil
    pose["crouch"] = pose.get("crouch", 0.0) + 8.0 * recoil
    tug = mf.bump(f, 158, 20)
    pose["arm_l"] = mf.arm(45, 60, 35, 26) if tug > 0.3 else pose.get("arm_l", mf.arm(8, 10, 0, 10))
    shake = mf.bump(f, 268, 24)
    pose["arm_r"] = mf.arm(80, 40, 20, 20) if shake > 0.3 else pose.get("arm_r", mf.arm(8, 10, 0, 10))
    pose["head_yaw"] = 25.0 * math.sin(f * 0.35) * fx.smooth(f, 291, 30) * (1.0 - fx.smooth(f, 330, 15))  # scans the grove during the body spin
    sink = fx.smooth(f, 371, 48)
    pose["crouch"] = pose.get("crouch", 0.0) + 18.0 * sink + (6.0 * math.sin(f * 0.5) * fx.smooth(f, 331, 30))
    pose["head_nod"] = pose.get("head_nod", 0.0) + 14.0 * sink
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / (3.2 - 1.6 * fx.smooth(f, 291, 60)))  # breath quickens
    if sink > 0.0:
        pose["at"] = tuple(pos + np.array([0.0, 0.0, -0.28 * sink]))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    sh = fx.smooth(f, 46, 12)  # leads the f54 cue: break underway, shards read ON the cue
    s1 = kept["stalk1"]
    s1.scale = (1.0, 1.0, max(0.06, 1.0 - 0.94 * sh))
    s1.rotation_euler = (0.5 * sh, 0.3 * sh, 0.0)
    if f >= 48:
        dtf = (t - 54 / 24.0) % 1.6
        places, there = fx.fly(kept["shards"], dtf, pull=fx.EARTH, floor=terrain.ground(S1[0], S1[1]))
        if np.any(there):
            thing = props._motes(stage, "s068_shards", places[there],
                                 fx.fade(kept["shards"], dtf)[there] * fx.smooth(f, 50, 8),
                                 material=kept["shard_mat"], round_=True)
            stage.hide(thing, False)
    sn = fx.smooth(f, 154, 16)  # leads the f162 cue: top falling as the cue lands
    top2 = kept["stalk2top"]
    top2.location = tuple(np.array([S2[0], S2[1], S2[2] + 1.3]) + np.array([0.9, -0.4, -1.15]) * sn)
    top2.rotation_euler = (0.0, 0.0, -1.35 * sn)
    if f >= 258:  # grey dust rains from the shaken third stalk
        dtr = (t - 276 / 24.0) % 2.2
        places, there = fx.fly(kept["rain"], dtr, pull=fx.EARTH, floor=terrain.ground(S3[0], S3[1]) + 0.3)
        if np.any(there):
            thing = props._motes(stage, "s068_rain", places[there],
                                 fx.fade(kept["rain"], dtr)[there] * fx.smooth(f, 262, 14),
                                 material=kept["rain_mat"], round_=True)
            stage.hide(thing, False)
