"""Desperate digging: drops to his knees beside the centre stump and digs furiously with both paws until he stops, chest heaving, paws trembling.

S069. Medium close 40mm low at the stump (dome grove east edge, same dig spot
the sequence has occupied); slow push-in holding paws and face in the dust.
Arms grey with ash dust clouds as he digs harder."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 390
SET = "dome"
CUES = {"dig_one": 2.000, "dig_two": 4.000, "claw_scrape": 7.500, "dig_harder": 12.500, "paws_tremble": 15.500}
STILLS = (2.00, 4.00, 7.50, 12.50, 15.50)

STUMP = np.array([-10.2, -19.0, terrain.ground(-10.2, -19.0)])
PAO_AT = np.array([-9.55, -18.5, terrain.ground(-9.55, -18.5)])
DIG = np.array([-9.0, -18.45, terrain.ground(-9.0, -18.45)])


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
    """Slow push-in, low, holding his paws and face in the dust."""
    f = t * 24.0
    k = fx.smooth(f, 0, 390)
    at = np.array([-6.8, -22.2, PAO_AT[2] + 1.05]) * (1.0 - k) + np.array([-7.5, -21.4, PAO_AT[2] + 0.9]) * k
    look = DIG + np.array([0.0, 0.0, 0.45])
    return dict(at=tuple(at), look=tuple(look), lens=40.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=180, colour="#c8d4e2", size=1.2, name="s069_key")
    _pan = stage.panel(at=(-6.4, -22.8, 6.0), look=(-9.9, -18.8, 1.0), strength=500, colour="#b9c8dd", size=(7.0, 4.0), name="s069_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    bonem = stage.paint("s069_bonem", "#cfc8b4", rough=0.9)
    _pts = [(0.0, 0.0, 0.0), (0.01, 0.0, 0.18), (0.02, 0.01, 0.38), (0.03, 0.01, 0.52)]
    _cs, _ts = props._tube(_pts, 0.15, around=10)
    _st = stage.shape("s069_stump", _cs, _ts, material=stage.paint("s069_stumpm", "#b3aa94", rough=0.95))
    _st.location = tuple(STUMP)
    _st.visible_shadow = False
    _rm = stage.paint("s069_stumprm", "#98907e", rough=0.95)
    for _k in (1, 2):  # ringed like the grove stumps, parented so they stay on
        _rp2 = [(0.165 * math.cos(a), 0.165 * math.sin(a), 0.14 + 0.17 * _k) for a in np.linspace(0, 2 * math.pi, 10)]
        _rc2, _rt2 = props._tube(_rp2, 0.015, around=6)
        _rg = stage.shape("s069_stumpring%d" % _k, _rc2, _rt2, material=_rm)
        _rg.visible_shadow = False
        _rg.parent = _st
        _rg.location = (0.0, 0.0, 0.0)
    _hm = stage.paint("s069_holem", "#2e2a24", rough=1.0)
    for _i, (_dx, _dy, _r) in enumerate(((-0.12, 0.05, 0.20), (0.10, -0.06, 0.17), (0.0, 0.14, 0.15))):  # irregular layered hole, no pole-pinch disc
        _ob = _ball(stage, "s069_hole%d" % _i, tuple(DIG + np.array([_dx, _dy, 0.015])), (_r, _r * 0.85, 0.045), _hm)
        _ob.rotation_euler = (0.0, 0.0, 0.0)  # caps fixed in _ball: no rotation needed
    _mm = stage.paint("s069_moundm", "#6a655a", rough=1.0)
    kept["mound"] = _ball(stage, "s069_mound", tuple(DIG + np.array([0.38, 0.12, 0.045])), (0.30, 0.28, 0.10), _mm)
    kept["mound"].rotation_euler = (0.0, 0.0, 0.0)
    for _i, (_dx, _dy, _r) in enumerate(((0.18, 0.22, 0.15), (0.52, -0.05, 0.13), (0.30, -0.12, 0.12))):  # scattered dirt lumps round the dig pile
        _ob = _ball(stage, "s069_moundb%d" % _i, tuple(DIG + np.array([_dx, _dy, 0.04])), (_r, _r * 0.9, 0.07), _mm)
        _ob.rotation_euler = (0.0, 0.0, 0.0)
    kept["dust"] = fx.burst(30, 69, tuple(DIG + np.array([0.0, 0.0, 0.25])), speed=0.55, up=0.8, spread=(0.3, 0.3, 0.4), life=(0.9, 1.9), size=(0.07, 0.18))
    kept["dust_mat"] = props._chalky(stage.paint("s069_dustm", "#9a968e", rough=1.0), "#9a968e", see=0.5, soft=True)
    kept["cloud"] = fx.burst(36, 70, tuple(PAO_AT + np.array([0.1, 0.15, 0.7])), speed=0.12, up=0.15, spread=(0.35, 0.3, 0.4), life=(1.8, 3.0), size=(0.12, 0.26))


def act(t):
    """Drops to his knees, digs both paws alternating, scrapes stone, listens, digs harder, stops trembling."""
    f = t * 24.0
    pose = dict(mf.sitting(), **moves.alive(t, seed=69), at=tuple(PAO_AT))
    pose.pop("yaw", None)
    pose["heading"] = 100.0
    drop = fx.smooth(f, 0, 40)
    dig1 = fx.smooth(f, 41, 10) * (1.0 - fx.smooth(f, 241, 12))
    harder = fx.smooth(f, 281, 12) * (1.0 - fx.smooth(f, 361, 10))
    amp = dig1 + 1.4 * harder
    cyc = math.sin(f * 0.85)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(-12, 68, 30, 28), min(1.0, amp * (0.75 + 0.25 * cyc)))  # claws DOWN into the hole (bent capped at checker limit 30)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(-12, 68, 30, 28), min(1.0, amp * (0.75 - 0.25 * cyc)))
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(-8, 75, 35, 28), min(1.0, amp) * (0.5 + 0.5 * cyc))
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(-8, 75, 35, 28), min(1.0, amp) * (0.5 - 0.5 * cyc))
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * min(1.0, amp) + 8.0 * drop
    pose["bow"] = pose.get("bow", 0.0) + 26.0 * min(1.0, amp)  # torso leaned over the hole
    pose["crouch"] = pose.get("crouch", 0.0) + 5.0 * min(1.0, amp) * (0.6 + 0.4 * cyc)
    listen = fx.smooth(f, 241, 12) * (1.0 - fx.smooth(f, 281, 12))
    pose["head_tilt"] = 13.0 * listen
    pose["head_yaw"] = 18.0 * listen
    pose["head_nod"] = pose.get("head_nod", 0.0) - 10.0 * listen
    tremble = fx.smooth(f, 361, 14)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(10, 55, 25, 24), tremble)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(10, 55, 25, 24), tremble)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.2) * (1.0 - tremble) + (0.5 + 0.5 * math.sin(f * 1.9)) * tremble
    if tremble > 0.0:
        pose["head_nod"] = pose.get("head_nod", 0.0) + 3.0 * math.sin(f * 2.6) * tremble
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    mg = 0.25 + 0.75 * fx.smooth(f, 41, 320)
    kept["mound"].scale = (mg, mg, mg)
    env = fx.smooth(f, 41, 12) * (1.0 - fx.smooth(f, 361, 12))
    listen = fx.smooth(f, 241, 12) * (1.0 - fx.smooth(f, 281, 12))
    env *= (1.0 - 0.92 * listen)
    harder = fx.smooth(f, 281, 12)
    if f >= 41 and env > 0.01:
        dtf = (t - 48 / 24.0) % 1.5
        places, there = fx.fly(kept["dust"], dtf, pull=fx.EARTH, floor=DIG[2] + 0.05)
        if np.any(there):
            thing = props._motes(stage, "s069_dust", places[there], fx.fade(kept["dust"], dtf)[there] * env * (1.0 + 0.7 * harder), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
    if f >= 290:  # dust clouds swallow his shoulders from the harder dig on
        dtc = (t - 290 / 24.0) % 2.4
        places, there = fx.fly(kept["cloud"], dtc, pull=0.1, floor=PAO_AT[2] + 0.1)
        if np.any(there):
            thing = props._motes(stage, "s069_cloud", places[there], fx.fade(kept["cloud"], dtc)[there] * fx.smooth(f, 290, 30), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
