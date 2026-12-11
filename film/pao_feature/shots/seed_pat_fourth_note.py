"""Seed pat, fourth note: the paw that hovered over his belly rises instead to the
capsule - lift, pat, PAT - glow flaring green on his palm, head bowing, eyes closing
in a smile as the theme finally resolves.

S109. Close-up 60mm on chest and seed, helmet glass above; tiny push-in on second pat."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 360
SET = "moon"
CUES = {"paw_pause": 1.250, "paw_lifts_clear": 5.000, "seed_pat_one": 6.500, "seed_pat_two_fourth_note": 10.000, "c_add9_home_chord": 10.250}
STILLS = (0.50, 1.25, 5.00, 6.50, 8.50, 10.00, 12.50, 14.96)

PAO_AT = np.array([2.5, 2.8, moonset.deck(3.75)])
HOVER = mf.arm(25.0, 35.0, 20.0, 10.0, 0.0)   # paw hanging toward belly (S108 end)
HIGH = mf.arm(38.0, 48.0, 22.0, 12.0, 0.0)    # lifted clear of the glass
PAT = mf.arm(2.0, 52.0, 20.0, 12.0, 0.0)      # palm flat on the capsule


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
    push = fx.smooth(f, 240, 60)
    at = np.array([2.45, 0.55 - 0.18 * push, PAO_AT[2] + 0.92])
    look = np.array([2.5, 2.78, PAO_AT[2] + 0.86 + 0.06 * fx.smooth(f, 60, 120) - 0.04 * push])
    return dict(at=tuple(at), look=tuple(look), lens=60.0, blur=0.42)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["earth"] = _ball(stage, "s109_earth", (0.0, 0.0, -60.0), (0.18, 0.028, 0.18),
                          props._chalky(stage.paint("s109_earthm", "#3a78ff", rough=0.6), "#3a78ff", glow=0.4, see=0.25, soft=True))


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=109), at=tuple(PAO_AT), heading=350.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # seed paw never moves
    arm_l = mf.mix(HOVER, HIGH, fx.smooth(f, 60, 60))            # rises cleanly to chest height
    arm_l = mf.mix(arm_l, PAT, fx.smooth(f, 150, 6))             # pat one lands f156
    arm_l = mf.mix(arm_l, HIGH, fx.smooth(f, 205, 18))           # lifts clear again
    arm_l = mf.mix(arm_l, PAT, fx.smooth(f, 234, 6))             # PAT two lands f240
    arm_l = mf.mix(arm_l, mf.arm(*props.ARMS["chest"]["arm_l"]), fx.smooth(f, 300, 45))  # settles into the hug
    pose["arm_l"] = arm_l
    bow = 6.0 * fx.smooth(f, 156, 12) + 6.0 * fx.smooth(f, 240, 12) - 3.0 * fx.smooth(f, 310, 40)
    pose["head_nod"] = pose.get("head_nod", 0.0) + bow
    pose["bow"] = pose.get("bow", 0.0) + 0.5 * bow
    close = fx.smooth(f, 300, 40)
    pose["eyes"] = mf.lids(0.55 * close + 0.08, 0.03)  # eyes closing from below in a smile
    if close > 0.01:
        pose = moves.face(pose, "tender", 0.5 * close)
    pose["mouth"] = 0.0
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)
    flare = 1.4 + 1.3 * mf.bump(f, 156, 34) + 1.7 * mf.bump(f, 240, 40)  # green wash flares on each pat
    props.glow(stage, seed, flare)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    try:
        head = props._np(stage.socket("head"))
        from mathutils import Matrix as _Mx
        kept["earth"].location = tuple((head @ np.array([0.0, -0.32, 0.08, 1.0]))[:3])
        kept["earth"].rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
        kept["earth"].scale = (0.8, 0.8, 0.8)
    except Exception:
        pass
