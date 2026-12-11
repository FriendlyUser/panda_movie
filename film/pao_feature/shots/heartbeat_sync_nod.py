"""Heartbeat sync nod: eyes move between Earth high-right and the pod's gold blink
low-left; heartbeat locks to the beacon, one calm resolute nod, then feet to the rim,
deep springy crouch, held breath as the frame dissolves toward the leap.

S112. Close-up 50mm on his face in the helmet, then tilt down to feet at the rim (moon set)."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import moon as moonset

FRAMES = 270
SET = "moon"
CUES = {"beacon_ping_close": 2.500, "heartbeat_locks_30": 3.000, "resolute_nod": 4.500, "crouch_spring": 8.750}
STILLS = (0.50, 2.50, 3.00, 4.50, 7.50, 8.75, 10.00, 11.21)

START_AT = np.array([2.5, 2.8, moonset.deck(3.75)])
_rim = moonset.bearing(12.0, 6.7)
RIM_AT = np.array([_rim[0], _rim[1], moonset.deck(6.7)])


def _pos(f):
    k = fx.smooth(f, 135, 44)
    return START_AT * (1.0 - k) + RIM_AT * k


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
    pos = _pos(f)
    off = np.array([0.0, -2.45, 1.12]) * (1.0 - fx.smooth(f, 135, 44)) + np.array([2.0, -1.7, 1.25]) * fx.smooth(f, 135, 44)  # swing to his front-right as he turns to the rim
    at = pos + off
    down = fx.smooth(f, 180, 60)
    look = (pos + np.array([0.0, 0.0, 1.02])) * (1.0 - down) + (pos + np.array([0.3, 0.35, 0.12])) * down
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.36)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["goldmat"] = stage.glow("s112_gold", world.GOLD, 0.0, lights=False)
    kept["gold"] = _ball(stage, "s112_goldball", (0.0, 0.0, -60.0), (0.045, 0.02, 0.045), kept["goldmat"])
    kept["earth"] = _ball(stage, "s112_earth", (0.0, 0.0, -60.0), (0.075, 0.018, 0.075),
                          props._chalky(stage.paint("s112_earthm", "#3a78ff", rough=0.6), "#3a78ff", glow=0.45, see=0.35, soft=True))


def act(t):
    f = t * 24.0
    pos = _pos(f)
    walk = fx.smooth(f, 135, 44)
    heading = moves.turned(352.0, 168.0, walk)
    pose = dict(moves.alive(t, seed=112), at=tuple(pos), heading=heading)
    dist = 4.05 * walk
    pose.update(acting.waddle(dist))
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # seed hugged at his chest
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    gaze = 13.0 * math.sin(f * 2.0 * math.pi / 110.0) * (1.0 - fx.smooth(f, 150, 40))  # eyes: Earth up-right, pod down-left
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + gaze
    pose["head_nod"] = pose.get("head_nod", 0.0) + 7.0 * mf.bump(f, 108, 26)  # one calm resolute nod
    pose["head_nod"] += 1.3 * math.sin(f * 2.0 * math.pi / 30.0) * fx.smooth(f, 72, 12)  # heartbeat locks 30f
    crouch = fx.smooth(f, 180, 45)
    pose["crouch"] = pose.get("crouch", 0.0) + 26.0 * crouch  # deep springy crouch, knees loading at the rim
    pose["bow"] = pose.get("bow", 0.0) + 10.0 * crouch
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4) * (1.0 - 0.7 * fx.smooth(f, 210, 30))  # held breath
    pose["mouth"] = 0.05
    pose["eyes"] = mf.lids(0.10, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.5)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)
    moonset.beacon(stage, t, k=1.0, hue=world.GOLD)  # the pod's gold blink, 30-frame beat
    blink = fx.pulse(t, every=1.25, on=0.22, soft=0.06)  # its reflection low-left in the visor
    stage.glows(kept["goldmat"], 0.5 + 3.0 * blink)
    try:
        head = props._np(stage.socket("head"))
        from mathutils import Matrix as _Mx
        kept["gold"].location = tuple((head @ np.array([-0.13, -0.31, -0.10, 1.0]))[:3])
        kept["gold"].rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
        kept["earth"].location = tuple((head @ np.array([0.07, -0.305, 0.09, 1.0]))[:3])
        kept["earth"].rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
    except Exception:
        pass
