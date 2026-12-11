"""One-pawed stair climb: seed clamped at his chest, other paw on the rail, fights the
decompression wind up the airlock steps; DOME AIR gauge falls 18 -> 10 top right.

S097. Low wide 24mm from the foot of the steps looking up; gold lantern glow far below
through the treads; torn papers cross the frame (airlock set)."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 300
SET = "airlock"
CUES = {"wind_roar": 0.0, "gauge_18": 1.25, "gauge_14": 5.0, "gauge_10": 10.0}
STILLS = (0.00, 1.25, 5.00, 7.50, 10.00, 12.08)

KEYS = [(0.0, (0.5, -2.95, 0.0)), (45.0, (0.5, -2.45, 0.09)), (90.0, (0.5, -2.02, 0.29)),
        (150.0, (0.5, -1.58, 0.42)), (210.0, (0.5, -1.32, 0.53)), (245.0, (0.5, -1.25, 0.53)),
        (299.0, (0.5, -1.18, 0.53))]  # x=+0.5 under his reaching arm_l; ends ON the top-tread lip
GAUGE_AT = np.array([1.75, 1.88, 2.75])  # back wall above the locker, facing the camera


def _path(f):
    for (f0, p0), (f1, p1) in zip(KEYS, KEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, f1 - f0)
            return np.array(p0, float) * (1.0 - u) + np.array(p1, float) * u
    return np.array(KEYS[-1][1], float)


def _gauge_value(f):
    return 18.0 - 4.0 * fx.smooth(f, 30, 90) - 2.0 * fx.smooth(f, 120, 60) - 2.0 * fx.smooth(f, 180, 60)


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
    at = np.array([-1.15 + 0.03 * math.sin(f * 0.33), -5.6, 1.02 + 0.02 * math.sin(f * 0.41)])
    look = np.array([0.1, -0.95, 0.95 + 0.5 * fx.smooth(f, 0, 299)])  # deck surface beyond steps reads at the end
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    stage.glow("airlock_button", world.GOLD, 0.25, lights=False)  # dim: not this shot's beat
    steel = stage.paint("s097_steel", "#5a5f66", rough=0.4, metal=0.85)
    cs, ts = props._tube([(1.05, -2.8, 0.78), (1.05, -1.9, 1.06), (1.05, -1.12, 1.34)], 0.035, around=8)  # rail on the side arm_l actually reaches (world +X at heading 180)
    stage.shape("s097_rail", cs, ts, material=steel)
    for i, (py, pz) in enumerate(((-2.8, 0.78), (-1.12, 1.34))):
        cs, ts = props._tube([(1.05, py, 0.05), (1.05, py, pz)], 0.028, around=8)
        stage.shape("s097_post%d" % i, cs, ts, material=steel)
    _ball(stage, "s097_gaugerim", tuple(GAUGE_AT + np.array([0.0, 0.04, 0.0])), (0.36, 0.05, 0.36), steel)
    _ball(stage, "s097_gaugeface", tuple(GAUGE_AT), (0.32, 0.045, 0.32),
          stage.paint("s097_gaugem", "#e0e1dc", rough=0.3))
    hub = _ball(stage, "s097_gaugehub", tuple(GAUGE_AT + np.array([0.0, -0.06, 0.0])), (0.045, 0.03, 0.045),
                stage.paint("s097_hubm", "#26282c", rough=0.5))
    hub.visible_shadow = False
    kept["needle"] = _box(stage, "s097_needle", (0.0, 0.0, 0.0), (0.015, 0.03, 0.24),
                          stage.paint("s097_needlem", "#c8302a", rough=0.4))
    kept["redlamp"] = stage.lamp(at=(0.0, -0.2, 3.05), strength=20, colour="#ff2a20", size=0.4, name="s097_red")
    kept["lantmat"] = stage.glow("s097_lantglow", world.GOLD, 1.8, lights=False)
    _ball(stage, "s097_lant", (0.0, -2.5, 0.07), (0.055, 0.055, 0.04), kept["lantmat"])
    stage.lamp(at=(1.5, -3.5, 3.4), strength=70, colour="#dfe8ff", size=0.6, name="s097_fill")  # work-light fill on his back
    kept["papers"] = []
    paperm = stage.paint("s097_paper", "#e6dfca", rough=0.9, glow="#fff2d8", glows=0.4)
    for i in range(5):
        kept["papers"].append(_box(stage, "s097_paper%d" % i, (0.0, 0.0, 0.0), (0.12, 0.008, 0.16), paperm))
    kept["tassel"] = _box(stage, "s097_tassel", (0.0, 0.0, 0.0), (0.05, 0.28, 0.05),
                          stage.paint("s097_tasselm", "#cfd4da", rough=0.9))


def act(t):
    f = t * 24.0
    at = _path(f)
    climb = 1.0 - fx.smooth(f, 262, 18)
    gust = mf.bump(f, 90, 62)
    at = at + np.array([0.07 * math.sin(f * 0.5) * gust, 0.0, 0.025 * math.sin(f * 1.15) * climb])
    pose = dict(moves.alive(t, seed=97), at=tuple(at), heading=180.0)
    pose.update(acting.waddle(f * 0.34))
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # right paw clamped over the seed
    pose["arm_l"] = mf.arm(15.0 + 10.0 * gust, 48.0 + 9.0 * gust, 18.0, 10.0, 0.0)  # left paw reaching to the rail at x=-1.05 (Pao at x=-0.5)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) - 6.0 - 14.0 * fx.smooth(f, 20, 40)  # eyes on the gauge
    pose["head_nod"] = pose.get("head_nod", 0.0) - 14.0 + 4.0 * math.sin(f * 0.9) * climb
    pose["head_tilt"] = pose.get("head_tilt", 0.0) + 9.0 * gust
    pose["ears"] = ((-28.0, 6.0), (-28.0, 6.0))  # flattened under the roar
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 0.85)  # panting
    pose["mouth"] = 0.30 + 0.18 * math.sin(f * 0.9)
    pose = moves.face(pose, "scared", 0.30)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)  # one-paw carry: seed anchored to clamped right paw
    props.glow(stage, seed, 1.4)
    v = _gauge_value(f)
    a = math.radians(55.0 - (18.0 - v) * (110.0 / 18.0))
    kept["needle"].location = tuple(GAUGE_AT + np.array([math.sin(a) * 0.11, -0.055, math.cos(a) * 0.11]))
    kept["needle"].rotation_euler = (0.0, a, 0.0)
    try:
        kept["redlamp"].data.energy = 16.0 + 13.0 * (0.5 + 0.5 * math.sin(f * 0.42))
    except Exception:
        pass
    stage.glows(kept["lantmat"], 1.5 + 0.5 * math.sin(f * 1.7) * math.sin(f * 0.23))
    for i, p in enumerate(kept["papers"]):
        u = ((f + i * 37.0) % 170.0) / 170.0
        p.location = (-0.6 + 0.3 * i + 0.45 * math.sin(u * 9.0 + i), 1.0 - 4.2 * u, 1.8 - 1.5 * u + 0.25 * math.sin(u * 12.0 + i * 2.0))  # stays inside the mouth
        p.rotation_euler = (u * 21.0 + i, u * 13.0, u * 17.0 + i * 0.7)
        s = max(0.02, fx.smooth(u, 0.0, 0.06) * (1.0 - fx.smooth(u, 0.94, 1.0)))
        p.scale = (s, s, s)
    tas = kept["tassel"]
    if 150.0 <= f <= 174.0:
        u = (f - 150.0) / 24.0
        tas.location = (0.85 - 1.75 * u, -0.55 - 0.9 * u, 1.62 - 0.35 * u + 0.15 * math.sin(u * 9.0))
        tas.rotation_euler = (u * 14.0, 0.4, u * 20.0)
        tas.scale = (1.0, 1.0, 1.0)
    else:
        tas.scale = (0.001, 0.001, 0.001)
