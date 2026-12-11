"""Hop pop helmet seat: wriggle and squash, two tiny hops, POP - ears spring up inside
the dome; collar seats, pack settles, two latches snap; right paw still folded over the seed.

S100. Close-up 50mm centred on his face inside the half-seated helmet (airlock set)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 330
SET = "airlock"
CUES = {"helmet_pop": 3.75, "latch_click_one": 8.75, "latch_click_two": 11.25}
STILLS = (0.50, 2.50, 3.75, 5.00, 8.75, 11.25, 13.71)

PAO_AT = np.array([-0.5, 0.75, 0.0])


def _on(f):
    v = 0.62 + 0.02 * math.sin(f * 0.5)
    v = v + 0.08 * fx.smooth(f, 60, 29)
    if f > 90.0:
        v = 0.70 + 0.22 * fx.smooth(f, 90, 25)
    if f > 120.0:
        v += 0.08 * fx.smooth(f, 120, 40)
    return min(v, 1.0)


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
    return dict(at=(-0.02, -1.75, 1.32), look=(-0.5, 0.78, 1.08), lens=50.0, blur=0.30)  # mid in frame; jammed rim + face read pre-pop


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    steel = stage.paint("s100_steel", "#7d838c", rough=0.4, metal=0.85)
    kept["latch_l"] = _box(stage, "s100_latchl", (PAO_AT[0] - 0.31, PAO_AT[1] + 0.03, 0.84), (0.06, 0.10, 0.16), steel)
    kept["latch_r"] = _box(stage, "s100_latchr", (PAO_AT[0] + 0.31, PAO_AT[1] + 0.03, 0.84), (0.06, 0.10, 0.16), steel)
    kept["ring"] = _ball(stage, "s100_frostring", (PAO_AT[0], PAO_AT[1], 0.80), (0.30, 0.30, 0.035),
                         props._chalky(stage.paint("s100_frostrm", "#dff2fa", rough=0.9), "#dff2fa", see=0.75, soft=True))
    kept["fog"] = _ball(stage, "s100_fog", (0.0, 0.0, -60.0), (0.17, 0.04, 0.14),
                        props._chalky(stage.paint("s100_fogm", "#dfeaf2", rough=1.0), "#dfeaf2", see=0.22, soft=True))  # translucent, never opaque


def act(t):
    f = t * 24.0
    hopz = 0.07 * mf.bump(f, 62, 14) + 0.07 * mf.bump(f, 78, 14)
    at = PAO_AT + np.array([0.0, 0.0, hopz])
    pose = dict(moves.alive(t, seed=100), at=tuple(at), heading=8.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # still folded over the seed, bottom of frame
    flail = mf.arm(45.0 + 16.0 * math.sin(f * 0.6), -20.0, 14.0, 10.0, 0.0)
    touch = mf.arm(82.0, 18.0, 6.0, 10.0, 0.0)
    arm_l = mf.mix(flail, mf.arm(10.0, 8.0, 12.0, 10.0, 0.0), fx.smooth(f, 120, 60))
    arm_l = mf.mix(arm_l, touch, fx.smooth(f, 270, 30))
    pose["arm_l"] = arm_l
    pose["head_nod"] = pose.get("head_nod", 0.0) + 5.0 * mf.bump(f, 210, 10) + 5.0 * mf.bump(f, 270, 10)
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.3)
    if f < 90.0:
        pose["mouth"] = 0.35
    pose = props.squeeze(_on(f), pose)
    pose["eyes"] = mf.lids(0.05, 0.04) if _on(f) >= 0.99 else pose.get("eyes", mf.lids(0.05, 0.04))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)  # anchored to clamped right paw (left arm flails/touches)
    props.glow(stage, seed, 1.5)
    rig = kept["helmet_rig"]
    props.visor(stage, rig, k=0.0)  # O2 readout stays dark until S101
    props.wear(stage, rig, on=_on(f), t=t)
    if f < 150.0:  # pack settles only after the pop
        stage.hide(rig["pack"], True)
        stage.hide(rig["hose"], True)
    kept["latch_l"].scale = (1.0, 1.0, 1.0) if f >= 210.0 else (0.001, 0.001, 0.001)
    kept["latch_r"].scale = (1.0, 1.0, 1.0) if f >= 270.0 else (0.001, 0.001, 0.001)
    ring = kept["ring"]
    rs = fx.smooth(f, 150, 30)
    ring.scale = (max(rs, 0.001), max(rs, 0.001), 1.0)
    fog = kept["fog"]
    try:
        head = props._np(stage.socket("head"))
        fog.location = tuple((head @ np.array([0.0, -0.34, 0.05, 1.0]))[:3])  # between nose and glass, over the shut eyes
        fog.rotation_euler = tuple(head[:3, :3].transpose()[0]) if False else fold_rot(head)
    except Exception:
        pass
    fs = (0.55 + 0.45 * (mf.bump(f, 55, 40) + mf.bump(f, 75, 40))) * (1.0 - fx.smooth(f, 150, 80)) * fx.smooth(f, 95, 20)  # only after the helmet has SEATED over his face (pop f90-115)
    fog.scale = (max(fs, 0.001), max(fs, 0.001), max(fs, 0.001))


def fold_rot(head):
    from mathutils import Matrix as _Mx
    return tuple(_Mx(head[:3, :3].tolist()).to_euler())
