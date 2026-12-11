"""First step that floats: the ordinary push is six times too strong; he coasts clean
off the lift through the wide-open AIRLOCK 00 iris, turns gently, and glides out over
Dome-04's crown toward the hard stars.

S104. Medium wide 35mm from just outside the iris on the real moon set (moon.iris wide
open, lift up in the well), looking down into the hatch then tilting up with him;
three-quarter to camera so face and seed glow lead the float."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 480
SET = "moon"
CUES = {"foot_leaves_deck": 1.25, "step_never_lands": 3.75, "weightless_rise": 8.75, "iris_starlight": 13.75}
STILLS = (0.50, 1.25, 3.75, 8.75, 10.00, 13.75, 16.67, 19.96)

ZKEYS = [(0.0, 0.0), (60.0, 0.04), (119.0, 0.72), (180.0, 1.18), (239.0, 1.72),
         (300.0, 2.32), (359.0, 2.92), (419.0, 3.38), (479.0, 3.28)]


def _rise_z(f):
    for (f0, z0), (f1, z1) in zip(ZKEYS, ZKEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, f1 - f0)
            return z0 * (1.0 - u) + z1 * u
    return ZKEYS[-1][1]


def _at(f):
    drift = fx.smooth(f, 180, 300)
    return np.array([0.5 * drift, 0.7 * drift, _rise_z(f) + 0.38])  # feet start on the lift (moon LIFT top 0.38)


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
    head = _at(f) + np.array([0.0, 0.0, 1.05])
    follow = fx.smooth(f, 60, 240)
    look = np.array([0.0, 0.0, 0.9]) * (1.0 - follow) + head * follow
    return dict(at=(3.4, -3.8, 3.6), look=tuple(look), lens=35.0, blur=0.32)  # outside the iris, looking down into the well, tilting up with him


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    moonset.lift(stage, 1.0)  # lift up in the well, floor at hatch frame top
    dustm = props._chalky(stage.paint("s104_dustm", "#c9ccd2", rough=1.0), "#c9ccd2", see=0.7, soft=True)
    kept["dust"] = []
    for i in range(6):
        kept["dust"].append(_ball(stage, "s104_dust%d" % i, (0.0, 0.0, -60.0), (0.045, 0.045, 0.045), dustm))
    kept["frostbits"] = []
    for i in range(8):
        kept["frostbits"].append(_ball(stage, "s104_frost%d" % i, (0.0, 0.0, -60.0), (0.04, 0.04, 0.04), dustm))


def act(t):
    f = t * 24.0
    heading = moves.turned(20.0, 90.0, fx.smooth(f, 240, 60))  # starts 3/4 to camera, gentle turn as he rises
    pose = dict(moves.alive(t, seed=104), at=tuple(_at(f)), heading=heading)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # clutching the green glow to his chest
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    push = 1.0 - fx.smooth(f, 60, 60)
    pose["foot_l"] = (0.0, 26.0 * push, -30.0 * push, 40.0 * push, 0.0)  # trailing foot still pushing at f0
    pose["head_nod"] = pose.get("head_nod", 0.0) - 6.0 - 14.0 * fx.smooth(f, 300, 120)
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4)
    pose["mouth"] = 0.08
    pose["eyes"] = mf.lids(0.10, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.6)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)  # AIRLOCK 00 wide open: clean 1.4m hole, nothing to clip
    for i, d in enumerate(kept["dust"]):
        u = (f - 62.0 - i * 6.0) / 55.0
        if 0.0 <= u <= 1.0:  # dislodged dust arcs and drops straight back into the well
            d.location = (-0.35 + 0.14 * i, -0.2 + 0.09 * (i % 3), 0.35 - 1.1 * u)
            d.scale = (1.0 - 0.4 * u,) * 3
        else:
            d.scale = (0.001, 0.001, 0.001)
    for i, d in enumerate(kept["frostbits"]):
        u = ((f + i * 23.0) % 200.0) / 200.0
        if f < 330.0:  # frost shedding around the hatch rim
            ang = i * 2.1
            d.location = (0.9 * math.cos(ang), 0.9 * math.sin(ang), 0.5 - 0.85 * u)
            d.scale = (1.0, 1.0, 1.0)
        else:
            d.scale = (0.001, 0.001, 0.001)
