"""Sensor pad awakens: his dusty paw shifts in the ash, uncovers the buried cyan sensor, a pulse darts up the root cable and the lantern blinks three times then holds.

S071. Close 50mm on the paw beside the stump (the Act II S041 payoff, staged at
Pao's dig spot for intra-sequence continuity), then a fast tilt following the
pulse up the giant trunk to the crown lantern point."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 360
SET = "dome"
CUES = {"sensor_tick": 4.500, "electric_pulse": 6.000, "lantern_blink_one": 9.750, "lantern_blink_two": 11.000, "lantern_holds": 13.250}
STILLS = (4.50, 6.00, 9.75, 11.00, 13.25,)

STUMP = np.array([-10.2, -19.0, terrain.ground(-10.2, -19.0)])
PAO_AT = np.array([-9.85, -18.1, terrain.ground(-9.85, -18.1)])
DIG = np.array([-9.48, -18.18, terrain.ground(-9.48, -18.18)])  # at palm_l socket with arm DOWN (z diag 0.42 vs pad top ~0.30)
LANTERN = np.array(world.LANTERN, float)
CABLE = [tuple(DIG + np.array([0.0, 0.0, 0.03])), (-6.8, -14.2, terrain.ground(-6.8, -14.2) + 0.025), (-4.2, -10.8, terrain.ground(-4.2, -10.8) + 0.025), (-1.9, -7.4, terrain.ground(-1.9, -7.4) + 0.025), (0.2, -4.8, terrain.ground(0.2, -4.8) + 0.15), (1.1, -4.3, 6.0), (1.8, -4.2, 13.0), (2.1, -4.1, 20.0), (1.9, -4.0, 27.0), (1.3, -3.9, 34.0), (0.7, -3.8, 40.0), tuple(LANTERN + np.array([0.0, 0.0, -0.4]))]


def _cable_pt(u):
    pts = np.array(CABLE, float)
    pos = max(0.0, min(1.0, u)) * (len(pts) - 1)
    i = min(int(pos), len(pts) - 2)
    return pts[i] * (1.0 - (pos - i)) + pts[i + 1] * (pos - i)


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = [(0.0, 0.0, radii[2])]  # single pole vertices: closed caps, no degenerate hole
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
    """Close on the paw, then a fast tilt up following the pulse to the crown point."""
    f = t * 24.0
    k = fx.smooth(f, 150, 95)
    at0 = DIG + np.array([1.3, -2.3, 0.8])
    at1 = DIG + np.array([3.1, -4.6, 1.2])  # nudged east: stalk-free sightline to the lantern
    at = at0 * (1.0 - k) + at1 * k
    look0 = DIG + np.array([0.0, 0.0, 0.18])
    mid = np.array([1.2, -4.2, 18.0])
    look = look0 * (1.0 - k) * (1.0 - k) + mid * (2.0 * (1.0 - k) * k) + LANTERN * (k * k)
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=150, colour="#c8d4e2", size=1.2, name="s071_key")
    _pan = stage.panel(at=(-6.4, -22.8, 6.0), look=(-9.4, -17.8, 1.0), strength=450, colour="#b9c8dd", size=(7.0, 4.0), name="s071_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    bonem = stage.paint("s071_bonem", "#cfc8b4", rough=0.9)
    _pts = [(0.0, 0.0, 0.0), (0.01, 0.0, 0.18), (0.02, 0.01, 0.38), (0.03, 0.01, 0.52)]
    _cs, _ts = props._tube(_pts, 0.15, around=10)
    _st = stage.shape("s071_stump", _cs, _ts, material=stage.paint("s071_stumpm", "#b3aa94", rough=0.95))
    _st.location = tuple(STUMP)
    _st.visible_shadow = False
    _rm = stage.paint("s071_stumprm", "#98907e", rough=0.95)
    for _k in (1, 2):  # ringed like the grove stumps, parented so they stay on
        _rp2 = [(0.165 * math.cos(a), 0.165 * math.sin(a), 0.14 + 0.17 * _k) for a in np.linspace(0, 2 * math.pi, 10)]
        _rc2, _rt2 = props._tube(_rp2, 0.015, around=6)
        _rg = stage.shape("s071_stumpring%d" % _k, _rc2, _rt2, material=_rm)
        _rg.visible_shadow = False
        _rg.parent = _st
        _rg.location = (0.0, 0.0, 0.0)
    _ball(stage, "s071_ashbed", tuple(PAO_AT + np.array([-0.2, 0.45, -0.06])), (1.15, 1.0, 0.18), stage.paint("s071_ashbedm", "#7e8288", rough=1.0))  # supine seat: no levitation gap
    sensor = stage.shape("s071_sensor", np.array([(0.20 * math.cos(a), 0.20 * math.sin(a), z) for z in (0.0, 0.05) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], float), np.array([[i, (i + 1) % 14, i + 14] for i in range(14)] + [[(i + 1) % 14, (i + 1) % 14 + 14, i + 14] for i in range(14)]), material=stage.paint("s071_sensorm", "#2a2e33", rough=0.5, metal=0.6))
    sensor.location = tuple(DIG + np.array([0.0, 0.0, 0.03]))
    sensor.visible_shadow = False
    kept["sensor"] = sensor
    ring_m = stage.glow("s071_ringm", world.CYAN, 0.15, lights=False)
    _rp = [(0.16 * math.cos(a), 0.16 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 19)]
    _rcs, _rts = props._tube(_rp, 0.018, around=6)  # real tube ring, no fan deform
    ring = stage.shape("s071_sring", _rcs, _rts, material=ring_m)
    ring.location = tuple(DIG + np.array([0.0, 0.0, 0.09]))
    ring.visible_shadow = False
    kept["sring"] = ring
    kept["ashcover"] = _ball(stage, "s071_ashcover", tuple(DIG + np.array([0.0, 0.0, 0.06])), (0.34, 0.32, 0.10), stage.paint("s071_ashm", "#8d8f94", rough=1.0))
    kept["sensor_lamp"] = stage.lamp(at=tuple(DIG + np.array([0.0, 0.0, 0.4])), strength=0, colour=world.CYAN, size=0.3, name="s071_sensorlamp")
    cs, ts = props._tube(CABLE, 0.03, around=6)
    cable = stage.shape("s071_cable", cs, ts, material=stage.paint("s071_cablem", "#3a3f45", rough=0.7))
    cable.visible_shadow = False
    kept["cable"] = cable
    kept["pulse"] = _ball(stage, "s071_pulse", tuple(_cable_pt(0.0)), (0.055, 0.055, 0.055), stage.glow("s071_pulsem", world.CYAN, 3.5, lights=False))
    kept["pulse"].scale = (0.001, 0.001, 0.001)
    kept["goldpt"] = _ball(stage, "s071_goldpt", tuple(LANTERN), (0.34, 0.34, 0.34), stage.glow("s071_goldm", world.GOLD, 3.0, lights=False))
    kept["goldpt"].scale = (0.001, 0.001, 0.001)


def act(t):
    """Lying in the ash from S070: his paw shifts, brushes the ash away, finds something hard, freezes over the waking pad."""
    f = t * 24.0
    pose = dict(mf.sitting(), **moves.alive(t, seed=71), at=tuple(PAO_AT))
    pose.pop("yaw", None)
    pose["heading"] = 155.0
    pose["tip"] = -88.0
    pose["pivot"] = 118.0
    pose["arm_l"] = mf.arm(18, 55, -18, 10)
    pose["arm_r"] = mf.arm(18, 55, -18, 10)
    brush = fx.smooth(f, 41, 20) * (1.0 - fx.smooth(f, 150, 14))  # paw HOLDS on the pad through the tick/pulse (f101-155)
    sweep = math.sin(f * 0.7) * brush
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(10, -70 + 12 * sweep, -15, 10), max(0.0, brush))  # supine NEGATIVE forward drops paw onto pad (diag-verified z)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * fx.smooth(f, 71, 24) - 18.0 * fx.smooth(f, 150, 40)
    pose["eyes"] = mf.lids(0.4 * (1.0 - fx.smooth(f, 71, 20)), 0.0)
    pose["pupil"] = 1.2
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 4.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    unk = fx.smooth(f, 71, 39)
    kept["ashcover"].scale = (max(0.05, 1.0 - 0.9 * unk), max(0.05, 1.0 - 0.9 * unk), max(0.05, 1.0 - 0.9 * unk))
    tickv = 0.15 + 3.2 * fx.smooth(f, 101, 10) * (0.7 + 0.3 * math.sin(f * 1.7))
    try:
        stage.glows("s071_ringm", tickv)
        stage.lit(kept["sensor_lamp"], 6.0 * fx.smooth(f, 101, 12))
    except Exception:
        pass
    pu = fx.smooth(f, 144, 76)
    if f >= 144 and f < 230:
        kept["pulse"].location = tuple(_cable_pt(pu))
        kept["pulse"].scale = (1.0, 1.0, 1.0)
    elif f >= 230:
        kept["pulse"].scale = (0.001, 0.001, 0.001)
    k = max(0.55 * mf.bump(f, 224, 20), 0.85 * mf.bump(f, 254, 20), mf.bump(f, 284, 20), fx.smooth(f, 306, 14))  # blink 0.55 -> 0.85 -> 1.0 hold
    try:
        domeset.lantern(stage, k, swing=1.5 * math.sin(2 * math.pi * t / 5.0) * k)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    gs = max(0.001, k)
    kept["goldpt"].scale = (gs, gs, gs)
