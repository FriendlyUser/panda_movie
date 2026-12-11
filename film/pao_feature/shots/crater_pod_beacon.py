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

_GATE = moonset.PLACES["gate"]  # at the railing gate on the pod sightline (bearing 5deg, r5.7)
PAO_AT = np.array(_GATE["at"], float)
_pb = moonset.bearing(5.0, 186.0)
POD_AT = (_pb[0], _pb[1], moonset._ground(_pb[0], _pb[1]))  # TRUE pod place (visible over rim); scaled up to read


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
    return dict(at=(-0.78, 2.58, PAO_AT[2] + 1.9), look=(16.2, 185.3, POD_AT[2] + 4.0), lens=35.0, blur=0.5)  # behind-left of gate helmet: pod centre clear of posts  # lens09


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    moonset.pod_at(stage, at=POD_AT, heading=0.0, size=6.0)  # true place, 6x cheat: resolves as a ship at 186m
    kept["bandmat"] = stage.glow("s111_band", world.CYAN, 0.0, lights=False)
    pts = [(POD_AT[0] + 6.4 * math.cos(a), POD_AT[1] + 6.4 * math.sin(a), POD_AT[2] + 10.2) for a in np.linspace(0, 2 * math.pi, 25)]  # hugging the 6x hull skin (6*_hull(1.7)~6.35)
    cs, ts = props._tube(pts, 0.35, around=8)
    stage.shape("s111_bandring", cs, ts, material=kept["bandmat"])
    kept["winmat"] = stage.glow("s111_windows", world.CYAN, 0.0, lights=False)
    for i, dx in enumerate((-3.4, 3.4)):
        _ball(stage, "s111_win%d" % i, (POD_AT[0] + dx, POD_AT[1] - 6.3, POD_AT[2] + 10.2), (0.7, 0.25, 0.7), kept["winmat"])  # on the band line


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=111), at=tuple(PAO_AT), heading=_GATE["heading"])  # at the gate facing the pod over the slope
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
    moonset.pod_at(stage, at=POD_AT, heading=0.0, size=6.0)  # re-assert cheat every frame
    wake = fx.smooth(f, 90, 45)
    stage.glows(kept["bandmat"], 3.0 * wake)  # cyan band wakes and runs with light
    stage.glows(kept["winmat"], 2.2 * fx.smooth(f, 180, 45))  # windows glow cyan late
    moonset.pod_door(stage, 1.0, glows=fx.smooth(f, 180, 42))  # open hatch, warm welcome glow
    moonset.pod_lamp(stage, t, k=wake)  # exact 30f gold beat + size^2 light wash (not beacon())
    moonset.plumes(stage, t, pane=0.0)
