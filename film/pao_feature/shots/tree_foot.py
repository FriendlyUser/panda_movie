"""Tree foot: Pao arrives huffing at the spiral ramp foot, paw on first timber, climbs, bark flake lands on his nose and he blows it away.

S073. Low wide 24mm at the ramp foot (dome set: full tree/ramp/valley for the
tilt-up; spiral_bridge set has no tree), slow tilt up the trunk to the lantern
speck and back. Heights follow the built ramp (0.55-24.3m)."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import dome as domeset

FRAMES = 390
SET = "dome"
CUES = {"paw_on_timber": 2.750, "bark_dust_falls": 4.500, "lantern_speck": 8.000, "bark_puff": 13.000}
STILLS = (2.75, 4.50, 8.00, 13.00,)

FOOT = domeset.ramp(0.0)
LANTERN = np.array(world.LANTERN, float)
PATH_IN = [(-9.2, -8.6, 0.0), (-7.4, -9.4, 0.0), (-5.79, -10.19, 0.58)]


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = [(0.0, 0.0, radii[2])]
    for j in range(1, rings):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    verts.append((0.0, 0.0, -radii[2]))
    bot = len(verts) - 1
    tris = []
    for i in range(segs):
        tris.append([0, 1 + (i + 1) % segs, 1 + i])
    for j in range(1, rings - 1):
        a0 = 1 + (j - 1) * segs
        b0 = 1 + j * segs
        for i in range(segs):
            ni = (i + 1) % segs
            tris.append([a0 + i, b0 + ni, b0 + i]); tris.append([a0 + i, a0 + ni, b0 + ni])
    lb = 1 + (rings - 2) * segs
    for i in range(segs):
        tris.append([bot, lb + i, lb + (i + 1) % segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def _ramp_at(s):
    r = domeset.ramp(max(0.0, min(1.0, s)))
    return np.array(r["at"], float), r["heading"]


def camera(t):
    """Slow tilt up the trunk to the lantern speck, then settling back down to him."""
    f = t * 24.0
    up = fx.smooth(f, 110, 82) * (1.0 - fx.smooth(f, 192, 60))  # bark-dust beat stays at the foot; lantern framing ON f192
    at = np.array([-1.5, -14.5, 1.6])  # SE of the foot, clear of the grove stalks
    look_lo = np.array([-4.4, -9.7, 1.9])  # follows him a few steps up the first flight
    look = look_lo * (1.0 - up) + LANTERN * up
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    _fp, _fh = _ramp_at(0.046)
    kept["flake_start"] = _fp + np.array([0.0, 0.0, 1.9])
    kept["flake"] = _ball(stage, "s073_flake", tuple(kept["flake_start"]), (0.09, 0.07, 0.015), stage.paint("s073_flakem", "#9a7a52", rough=1.0))
    kept["dust"] = fx.burst(20, 73, (-5.6, -9.8, 2.6), speed=0.06, up=-0.12, spread=(0.7, 0.7, 0.5), life=(2.5, 4.0), size=(0.03, 0.08))
    kept["dust_mat"] = props._chalky(stage.paint("s073_dustm", "#8a7a5f", rough=1.0), "#8a7a5f", see=0.5, soft=True)
    kept["puff"] = fx.burst(12, 74, (-5.4, -9.6, 1.3), speed=0.5, up=0.15, spread=(0.12, 0.12, 0.1), life=(0.5, 0.9), size=(0.04, 0.09))
    kept["puff_origin"] = np.array([-5.4, -9.6, 1.3])


def act(t):
    """Arrives huffing, paws on knees; paw on first timber; climbs swaying; pause, bark flake on nose, blown away, climbs on."""
    f = t * 24.0
    if f < 144:
        pose = moves.walk(PATH_IN, t, starts=0.0, speed=0.9, lively=0.9)
        pose.pop("far", None)
        walking = pose.pop("walking", 0.0)
        if walking < 1.0 and t > 0.4:
            arrived = dict(moves.alive(t, seed=73), at=tuple(FOOT["at"]), heading=FOOT["heading"])
            pose = acting.blend(pose, arrived, 1.0 - walking)
        huff = fx.smooth(f, 30, 20) * (1.0 - fx.smooth(f, 60, 20))
        pose["crouch"] = pose.get("crouch", 0.0) + 10.0 * huff
        pose["head_nod"] = pose.get("head_nod", 0.0) + 14.0 * huff
        pose["arm_l"] = mf.arm(20, 35, 15, 15)
        pose["arm_r"] = mf.arm(20, 35, 15, 15)
        reach = fx.smooth(f, 60, 25) * (1.0 - fx.smooth(f, 125, 20))
        pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(15, 62, 25, 22), reach)
        pose["crouch"] = pose.get("crouch", 0.0) + 4.0 * reach
        return pose
    s = fx.smooth(f, 144, 250) * 0.055
    at, heading = _ramp_at(s)
    pose = dict(moves.alive(t, seed=73), at=tuple(at), heading=heading)
    pose["crouch"] = pose.get("crouch", 0.0) + 5.0 + 3.0 * math.sin(f * 0.55)
    pose["rock"] = 3.0 * math.sin(f * 0.55)
    pose["arm_l"] = mf.arm(18, 48, 20, 20)
    pose["arm_r"] = mf.arm(18, 48, 20, 20)
    pause = fx.smooth(f, 252, 30) * (1.0 - fx.smooth(f, 330, 30))
    pose["head_nod"] = pose.get("head_nod", 0.0) - 14.0 * pause
    blow = mf.bump(f, 304, 16)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * blow
    pose["mouth"] = 0.45 * blow
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(45, 55, 25, 24), mf.bump(f, 292, 24))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.3 + 0.12 * math.sin(f * 0.4))
        domeset.door(stage, 1.0)
    except Exception:
        pass
    flake = kept["flake"]
    if f < 288:
        try:
            _nose0 = np.array(stage.socket("lips").translation, float)  # stage exposes lips/head, not nose
        except Exception:
            _nose0 = kept["flake_start"] - np.array([0.0, 0.0, 1.9]) + np.array([0.15, -0.1, 1.05])
        _k = fx.smooth(f, 200, 88)
        flake.location = tuple(kept["flake_start"] * (1.0 - _k) + (_nose0 + np.array([0.0, 0.0, 0.7])) * _k + np.array([0.03 * math.sin(f * 0.4), 0.0, 0.0]))
        flake.rotation_euler = (0.4 * math.sin(f * 0.3), 0.2 * math.cos(f * 0.23), 0.5)
    elif f < 330:
        try:
            nose = np.array(stage.socket("lips").translation, float) + np.array([0.0, 0.0, 0.10])
        except Exception:
            nose = np.array([-5.2, -10.0, 1.55])
        flake.location = tuple(nose + np.array([0.0, 0.0, 0.02]))
        flake.rotation_euler = (1.2, 0.0, 0.4)
    else:
        k = fx.smooth(f, 330, 30)
        try:
            _nb = np.array(stage.socket("lips").translation, float)
        except Exception:
            _nb = np.array([-5.2, -10.0, 1.55])
        flake.location = tuple(_nb + np.array([0.45 * k, -0.30 * k, 0.10 - 1.0 * k]))  # blown off from his lips
        flake.rotation_euler = (1.2 + 2.0 * k, 0.0, 0.4 + k)
    if f >= 100:
        dtf = (t - 108 / 24.0) % 3.0
        places, there = fx.fly(kept["dust"], dtf, pull=fx.EARTH, floor=0.4)
        if np.any(there):
            thing = props._motes(stage, "s073_dust", places[there], fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 104, 14), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
    if f >= 304:
        dtp = (t - 312 / 24.0) % 0.8
        places, there = fx.fly(kept["puff"], dtp, pull=0.3, floor=0.5)
        try:  # breath puff anchored at his actual nose on the ramp
            _nose1 = np.array(stage.socket("lips").translation, float) + np.array([0.0, 0.0, 0.08])
            places[there] = places[there] + (_nose1 - kept["puff_origin"])
        except Exception:
            pass
        if np.any(there):
            thing = props._motes(stage, "s073_puff", places[there], fx.fade(kept["puff"], dtp)[there] * mf.bump(f, 304, 20), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
