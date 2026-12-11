"""Lowest moment: grey ash everywhere, the tummy rumbles and he does NOT pat it, he flops heavily backward into the ash and blinks dull.

S070. Medium 40mm locked off, Pao small and low beside the stump (dome grove
east edge), dusty paws foreground, dead canopy above. Dissolve in from S069."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 330
SET = "dome"
CUES = {"hollow_rumble": 2.000, "ash_flop": 6.250, "dull_blink": 12.000}
STILLS = (2.00, 6.25, 12.00,)

STUMP = np.array([-10.2, -19.0, terrain.ground(-10.2, -19.0)])
PAO_AT = np.array([-9.55, -18.5, terrain.ground(-9.55, -18.5)])
FLOP_AT = np.array([-9.85, -18.1, terrain.ground(-9.85, -18.1)])


def _ball(stage, name, centre, radii, material, segs=16):
    rings = 8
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
    """Locked off, static, letting him be small in the frame."""
    return dict(at=(-6.8, -21.8, PAO_AT[2] + 1.9), look=tuple(PAO_AT + np.array([-0.2, 0.3, 0.35])), lens=40.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=150, colour="#c8d4e2", size=1.2, name="s070_key")
    _pan = stage.panel(at=(-6.4, -22.8, 6.0), look=(-9.9, -18.8, 1.0), strength=450, colour="#b9c8dd", size=(7.0, 4.0), name="s070_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    bonem = stage.paint("s070_bonem", "#cfc8b4", rough=0.9)
    _pts = [(0.0, 0.0, 0.0), (0.01, 0.0, 0.18), (0.02, 0.01, 0.38), (0.03, 0.01, 0.52)]
    _cs, _ts = props._tube(_pts, 0.15, around=10)
    _st = stage.shape("s070_stump", _cs, _ts, material=stage.paint("s070_stumpm", "#b3aa94", rough=0.95))
    _st.location = tuple(STUMP)
    _st.visible_shadow = False
    _rm = stage.paint("s070_stumprm", "#98907e", rough=0.95)
    for _k in (1, 2):  # ringed like the grove stumps, parented so they stay on
        _rp2 = [(0.165 * math.cos(a), 0.165 * math.sin(a), 0.14 + 0.17 * _k) for a in np.linspace(0, 2 * math.pi, 10)]
        _rc2, _rt2 = props._tube(_rp2, 0.015, around=6)
        _rg = stage.shape("s070_stumpring%d" % _k, _rc2, _rt2, material=_rm)
        _rg.visible_shadow = False
        _rg.parent = _st
        _rg.location = (0.0, 0.0, 0.0)
    ashm = stage.paint("s070_ashm", "#7e8288", rough=1.0)
    kept["ashbed"] = _ball(stage, "s070_ashbed", tuple(FLOP_AT + np.array([0.0, 0.0, -0.10])), (1.30, 1.15, 0.20), ashm, segs=32)  # wide soft drift, he seats INTO it
    _ball(stage, "s070_ashbed2", tuple(FLOP_AT + np.array([-0.7, 0.5, -0.08])), (0.70, 0.60, 0.16), ashm, segs=32)
    kept["puff"] = fx.burst(24, 70, tuple(FLOP_AT + np.array([0.0, 0.0, 0.25])), speed=0.4, up=0.35, spread=(0.5, 0.45, 0.25), life=(1.0, 2.0), size=(0.08, 0.20))
    kept["puff_mat"] = props._chalky(stage.paint("s070_puffm", "#a3a5a8", rough=1.0), "#a3a5a8", see=0.5, soft=True)


def act(t):
    """Slumps, the small hollow rumble he does NOT pat, stares at dusty paws, flops heavily backward into the ash, stares up, dull slow blink."""
    f = t * 24.0
    pose = dict(mf.sitting(), **moves.alive(t, seed=70), at=tuple(PAO_AT))
    pose.pop("yaw", None)
    pose["heading"] = 25.0  # 3/4 front: refused pat + paw-stare must read
    slump = fx.smooth(f, 0, 40)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * slump
    pose["bow"] = pose.get("bow", 0.0) + 7.0 * slump
    pose["arm_l"] = mf.arm(4, 20, 0, 8)
    pose["arm_r"] = mf.arm(4, 20, 0, 8)
    rumble = mf.bump(f, 48, 48)
    pose["crouch"] = pose.get("crouch", 0.0) + 2.0 * math.sin(f * 1.4) * rumble
    pose["mouth"] = 0.18 * rumble
    pose["head_nod"] = pose.get("head_nod", 0.0) + 3.0 * rumble
    stare = fx.smooth(f, 101, 25) * (1.0 - fx.smooth(f, 141, 20))
    pose["head_nod"] = pose.get("head_nod", 0.0) + 9.0 * stare
    flop = fx.smooth(f, 125, 34)  # landing + puff ON the f150 cue
    pose["heading"] = moves.turned(25.0, 85.0, flop)  # flops side-on: face clear of feet for the dull read
    pose["tip"] = -88.0 * flop
    pose["pivot"] = 118.0 * flop
    at = PAO_AT * (1.0 - flop) + FLOP_AT * flop
    pose["at"] = tuple(at)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(18, 55, -18, 10), flop)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(18, 55, -18, 10), flop)
    canopy = fx.smooth(f, 231, 25)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 4.0 * canopy
    pose["head_yaw"] = -35.0 * canopy  # face turns TOWARD camera for the dull-blink read (sign per NEON)
    dull = fx.smooth(f, 271, 30)
    pose["eyes"] = mf.lids(0.55 * dull + 0.18 * math.sin(f * 0.22) * dull, 0.0)
    pose["pupil"] = 0.85
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 4.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    if f >= 142:  # puff bursts ON the f150 cue
        dtf = (t - 142 / 24.0) % 1.8
        places, there = fx.fly(kept["puff"], dtf, pull=fx.EARTH, floor=FLOP_AT[2] + 0.05)
        if np.any(there):
            thing = props._motes(stage, "s070_puff", places[there], fx.fade(kept["puff"], dtf)[there] * fx.smooth(f, 142, 6) * (1.0 - fx.smooth(f, 270, 30)), material=kept["puff_mat"], round_=True)
            stage.hide(thing, False)
