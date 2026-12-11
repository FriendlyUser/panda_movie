"""Twin cradle seed setdown: kneeling between seat and cradle, he lowers the seed for
the first time since S090 into Pebble's twin cradle; clasps snap, paw lingers, lifts.

S115. Medium close-up 40-50mm push-in inside the open pod (escape_pod_interior set)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 330
SET = "escape_pod_interior"
CUES = {"cabin_lamp_wakes": 1.000, "cradle_power_glow": 5.000, "seed_seated": 10.000, "clasp_one_click": 10.500, "clasp_two_click": 11.000}
STILLS = (0.50, 1.00, 5.00, 7.50, 10.00, 10.50, 11.00, 13.71)

PAO_AT = np.array([0.15, 0.0, -0.17])  # kneeling between seat (right) and cradle (back-centre)
CRADLE_POS = np.array([0.0, 0.9, 0.55])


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
    push = fx.smooth(f, 0, 300)
    at = np.array([0.15, -2.0, 1.6]) * (1.0 - push) + np.array([0.3, -1.5, 1.45]) * push  # centre gap between seat backs: Pao + cradle clean
    return dict(at=tuple(at), look=(0.0, 0.65, 0.8), lens=40.0 + 10.0 * push, blur=0.34)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["cradlemat"] = stage.glow("s115_cradlecyan", world.CYAN, 0.2, lights=False)
    pts = [(0.30 * math.cos(a), 0.9 + 0.30 * math.sin(a), 0.53) for a in np.linspace(0, 2 * math.pi, 21)]
    cs, ts = props._tube(pts, 0.035, around=8)
    stage.shape("s115_cradlering", cs, ts, material=kept["cradlemat"])
    _ball(stage, "s115_leaf", (-0.3, 0.42, 0.53), (0.055, 0.02, 0.032),
          props._chalky(stage.paint("s115_leafm", "#3fae5a", rough=0.8), "#3fae5a", glow=0.3, see=0.9))  # Pebble's painted bamboo leaf mark
    kept["clasps"] = []
    steel = stage.paint("s115_claspmm", "#8a9097", rough=0.4, metal=0.85)
    for i, dx in enumerate((-0.17, 0.17)):
        kept["clasps"].append(_box(stage, "s115_clasp%d" % i, (dx, 0.9, 0.64), (0.07, 0.09, 0.13), steel))
    _ball(stage, "s115_hatchdark", (-1.35, 1.62, 1.5), (0.72, 0.05, 0.72),
          stage.paint("s115_hatchm", "#020306", rough=1.0))  # open hatch to black stars
    kept["lamp"] = stage.lamp(at=(0.0, 0.3, 2.5), strength=0.0, colour="#ffe2b8", size=0.4, name="s115_warm")


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=115), at=tuple(PAO_AT), heading=95.0)  # profile: cradle at his left, seat right
    lower = fx.smooth(f, 180, 60)
    cup = mf.arm(-18.0, 55.0, 22.0, 12.0, 0.0)
    pose["arm_r"] = mf.mix(mf.arm(*props.ARMS["chest"]["arm_r"]), cup, lower)
    pose["arm_l"] = mf.mix(mf.arm(*props.ARMS["chest"]["arm_l"]), cup, lower)
    pose["bow"] = pose.get("bow", 0.0) + 16.0 * lower
    pose["head_nod"] = pose.get("head_nod", 0.0) - 8.0 * fx.smooth(f, 120, 40) + 8.0 * lower
    pose["eyes"] = mf.lids(0.35 * fx.smooth(f, 270, 40) + 0.08, 0.03)  # eyes soften recognising the mark, then release
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.6)
    if f > 240.0:
        pose["mouth"] = 0.05 + 0.1 * math.sin(2.0 * math.pi * (t - 10.0) / 1.8) * math.exp(-(f - 240.0) / 60.0)  # long relieved exhale
    else:
        pose["mouth"] = 0.06
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)
    props.glow(stage, seed, 1.5)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    try:
        kept["lamp"].data.energy = 26.0 * fx.smooth(f, 0, 47)
    except Exception:
        pass
    stage.glows(kept["cradlemat"], 0.2 + 2.4 * fx.smooth(f, 120, 30))  # cradle powers as he recognises it
    if f >= 180.0:  # lower the seed from his paw into the twin cradle, seat it home
        from mathutils import Matrix as _Mx, Quaternion as _Q
        root = seed["capsule"]
        u = fx.smooth(f, 180, 60)
        seat = _Mx.Translation(tuple(CRADLE_POS))
        cur = root.matrix_world.copy()
        root.matrix_world = cur
        if u > 0.0:
            pos = (np.array(cur.translation) * (1.0 - u) + CRADLE_POS * u)
            q = cur.to_quaternion().slerp(_Q((1.0, 0.0, 0.0, 0.0)), u)
            root.matrix_world = _Mx.Translation(tuple(pos)) @ q.to_matrix().to_4x4()
    if f >= 240.0:  # seated: stays home whatever the paws do
        from mathutils import Matrix as _Mx2
        seed["capsule"].matrix_world = _Mx2.Translation(tuple(CRADLE_POS))
    kept["clasps"][0].scale = (1.0, 1.0, 1.0) if f >= 252.0 else (0.001, 0.001, 0.001)
    kept["clasps"][1].scale = (1.0, 1.0, 1.0) if f >= 264.0 else (0.001, 0.001, 0.001)
