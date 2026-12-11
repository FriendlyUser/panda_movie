"""Crater pod beacon: over his helmet the moonlit slope drops to the crater where the
little escape pod waits - cyan band waking, hatch glowing warm, gold roof beacon blinking.

S111. Over-the-shoulder 85mm, deep focus beyond the soft foreground helmet; pod cheated
nearer/bigger via moon.pod_at as the set intends for a readable ship."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import moon as moonset

FRAMES = 270
SET = "moon"
CUES = {"beacon_ping": 1.250, "pod_reveal": 2.000, "cyan_band_wake": 4.000, "hatch_welcome_glow": 9.250}
STILLS = (0.50, 1.25, 2.00, 4.00, 5.55, 7.50, 9.25, 11.21)

PAO_AT = np.array([2.5, 2.8, moonset.deck(3.75)])
POD_AT = (12.0, 55.0, moonset._ground(12.0, 55.0))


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
    return dict(at=(1.9, 1.5, PAO_AT[2] + 1.8), look=(11.0, 52.0, POD_AT[2] + 2.2), lens=85.0, blur=0.5)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    moonset.pod_at(stage, at=POD_AT, heading=0.0, size=1.5)  # cheated nearer/bigger so it reads as a ship
    kept["bandmat"] = stage.glow("s111_band", world.CYAN, 0.0, lights=False)
    pts = [(POD_AT[0] + 1.72 * math.cos(a), POD_AT[1] + 1.72 * math.sin(a), POD_AT[2] + 2.5) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(pts, 0.07, around=8)
    stage.shape("s111_bandring", cs, ts, material=kept["bandmat"])
    kept["winmat"] = stage.glow("s111_windows", world.CYAN, 0.0, lights=False)
    for i, dx in enumerate((-0.8, 0.8)):
        _ball(stage, "s111_win%d" % i, (POD_AT[0] + dx, POD_AT[1] - 1.62, POD_AT[2] + 2.7), (0.17, 0.06, 0.17), kept["winmat"])


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=111), at=tuple(PAO_AT), heading=170.0)  # facing the pod over the slope
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])  # still, seed glowing against his chest
    pose["ears"] = ((14.0, 3.0), (14.0, 3.0))  # ears up, perfectly still
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.6)
    pose["mouth"] = 0.05
    pose["eyes"] = mf.lids(0.12, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.5)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    wake = fx.smooth(f, 90, 45)
    stage.glows(kept["bandmat"], 3.0 * wake)  # cyan band wakes and runs with light
    stage.glows(kept["winmat"], 2.2 * fx.smooth(f, 180, 45))  # windows glow cyan late
    moonset.pod_door(stage, 1.0, glows=fx.smooth(f, 180, 42))  # open hatch, warm welcome glow
    moonset.beacon(stage, t, k=wake, hue=world.GOLD)  # gold roof beacon blinking
