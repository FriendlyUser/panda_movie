"""Visor readout breath: extreme close-up from inside the visor; cold cyan readout wakes
under his chin, fog clears in a widening circle, wind muffles, heartbeat twice fast.

S101. ECU 60mm, shallow focus, slow creep toward his eyes (airlock set)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 390
SET = "airlock"
CUES = {"visor_readout_wakes": 2.5, "oxygen_hiss": 5.0, "wind_lowpass_muffle": 7.5, "heartbeat_fast_15": 10.0}
STILLS = (0.50, 2.50, 5.00, 7.50, 10.00, 13.75, 16.21)

PAO_AT = np.array([-0.4, 0.85, 0.0])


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


def camera(t):
    f = t * 24.0
    creep = fx.smooth(f, 60, 240)
    at = np.array([-0.4, -1.20 + 0.25 * creep, 1.12 - 0.02 * creep])
    look = np.array([-0.4, 0.85, 0.92])  # mid (at+0.6) stays in frame through the creep (checker seen)
    return dict(at=tuple(at), look=tuple(look), lens=60.0, blur=0.55)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["fog"] = _ball(stage, "s101_fog", (0.0, 0.0, -60.0), (0.15, 0.04, 0.13),
                        stage.paint("s101_fogm", "#e8f2f8", rough=1.0, glow="#dfeaf2", glows=0.14))
    kept["barmat"] = stage.glow("s101_bar", "#53e9ff", 0.0, lights=False)
    kept["bars"] = []
    for i in range(5):
        kept["bars"].append(_box(stage, "s101_bar%d" % i, (0.0, 0.0, 0.0), (0.038, 0.016, 1.0), kept["barmat"]))  # centre at origin: _box bakes centre into verts
    kept["alarmmat"] = stage.glow("s101_alarm", "#ff3524", 0.6, lights=False)
    _ball(stage, "s101_alarmball", (-0.4, 1.92, 2.45), (0.09, 0.05, 0.09), kept["alarmmat"])


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=101), at=tuple(PAO_AT), heading=0.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # paw still on the seed
    touch = mf.arm(80.0, 32.0, 6.0, 10.0, 0.0)  # paw flat centre-visor
    pose["arm_l"] = mf.mix(mf.arm(10.0, 8.0, 12.0, 10.0, 0.0), touch, fx.smooth(f, 300, 40))
    beat = math.sin(f * 2.0 * math.pi / 15.0) * fx.smooth(f, 240, 20)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 1.6 * beat + 2.0 * math.sin(f * 0.05) * (1.0 - fx.smooth(f, 180, 60))
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 5.0 * math.sin(f * 0.03) * (1.0 - fx.smooth(f, 240, 60))
    lids = 0.30 - 0.20 * fx.smooth(f, 300, 60)
    blink = mf.bump(f, 150, 7) + mf.bump(f, 260, 7)
    pose["eyes"] = mf.lids(min(1.0, lids + 0.5 * blink), 0.03)
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.05)
    pose["mouth"] = 0.05 + 0.04 * math.sin(2.0 * math.pi * t / 1.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.4)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    wake = fx.smooth(f, 60, 25)
    beat = 0.75 + 0.25 * math.sin(f * 2.0 * math.pi / 15.0) * fx.smooth(f, 240, 20)
    stage.glows(kept["barmat"], 1.7 * wake * beat)
    muffle = 1.0 - 0.6 * fx.smooth(f, 180, 40)
    stage.glows(kept["alarmmat"], (0.7 + 0.5 * math.sin(f * 0.3)) * muffle)
    try:
        head = props._np(stage.socket("head"))
        fog = kept["fog"]
        fog.location = tuple((head @ np.array([0.0, -0.30, 0.02, 1.0]))[:3])  # between nose and glass
        from mathutils import Matrix as _Mx
        fog.rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
        fs = 1.0 - 0.85 * fx.smooth(f, 120, 65)
        fs *= 0.92 + 0.08 * math.sin(2.0 * math.pi * t / 1.05)
        fog.scale = (fs, fs, fs)
        for i, bar in enumerate(kept["bars"]):
            hmax = 0.075 + 0.022 * i
            h = max(0.012, hmax * fx.smooth(f, 60 + i * 9, 45) * (0.9 + 0.1 * math.sin(f * 0.7 + i * 1.7)))
            off = np.array([-0.14 + 0.07 * i, -0.30, -0.24 + h / 2.0, 1.0])  # spread across the chin, inside the glass
            bar.location = tuple((head @ off)[:3])
            bar.rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
            bar.scale = (1.0, 1.0, h)
    except Exception:
        pass
