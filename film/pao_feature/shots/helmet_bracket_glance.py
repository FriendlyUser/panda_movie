"""Helmet bracket glance: lands on the deck, steadies at the locker, reads the plan
drawing, follows the dotted line to the ring bracket and crosses to the PAO helmet.

S098. Medium wide 35mm at his height, deep focus; locker (frame right in set geometry)
with the plan pinned inside, bubble helmet hanging in its bracket (airlock set)."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props, world
from .. import pictures

FRAMES = 330
SET = "airlock"
CUES = {"plan_flutter": 2.5, "helmet_lamp_wakes": 7.5, "ring_bracket_creak": 12.5}
STILLS = (0.50, 2.50, 5.00, 7.50, 10.00, 13.71)

BRACKET_C = np.array([-1.8, 1.78, 2.25])
PLAN_AT = np.array([1.55, 1.12, 1.72])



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
    sway = 0.01 * math.sin(f * 0.21) * (1.0 - fx.smooth(f, 150, 60))
    return dict(at=(0.3 + sway, -4.6, 1.55), look=(0.0, 1.25, 1.3), lens=32.0, blur=0.06)  # wide enough: plan + helmet + Pao share frame


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    stage.glow("airlock_button", world.GOLD, 0.08, lights=False)  # button dim here: not this shot's beat
    kept["helmet_rig"] = props.helmet(stage)
    rig = kept["helmet_rig"]
    for key in ("pack", "hose"):
        stage.hide(rig[key], True)
    pic = stage.picture("s098_plan", pictures.made("plan"), tuple(PLAN_AT), wide=0.85)
    kept["planpic"] = pic
    kept["pic_rest"] = pic.rotation_euler.copy() if pic is not None else None
    kept["cyamat"] = stage.glow("s098_cyanlamp", world.CYAN, 0.0, lights=False)
    kept["cyanball"] = _ball(stage, "s098_cyanball", (0.0, 0.0, -60.0), (0.05, 0.05, 0.05), kept["cyamat"])
    kept["cyanlamp"] = stage.lamp(at=(-1.8, 1.45, 1.95), strength=0.0, colour=world.CYAN, size=0.2, name="s098_cyan")
    stage.lamp(at=(0.0, -2.2, 2.7), strength=40, colour="#e8eefc", size=0.5, name="s098_fill")


def act(t):
    f = t * 24.0
    cross = fx.smooth(f, 220, 59)
    at = np.array([0.95, 1.05, 0.0]) * (1.0 - cross) + np.array([-1.35, 1.3, 0.0]) * cross
    at = at + np.array([0.0, 0.0, 0.05 * mf.bump(f, 0, 18)])  # landing settle
    heading = moves.turned(95.0, 240.0, fx.smooth(f, 108, 48))
    heading = moves.turned(heading, 258.0, cross)
    heading = moves.turned(heading, 205.0, fx.smooth(f, 280, 30))  # three-quarter to camera at the reach
    pose = dict(moves.alive(t, seed=98), at=tuple(at), heading=heading)
    walked = 2.31 * cross
    pose.update(acting.waddle(walked))
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # right paw pressed to the seed throughout
    reach = fx.smooth(f, 280, 24)
    if reach > 0.01:
        _r2 = mf.mix(mf.arm(*props.ARMS["up"]["arm_l"]), mf.arm(70.0, -25.0, 10.0, 10.0, 0.0), 0.55)
        pose["arm_l"] = mf.mix(mf.arm(8.0, 10.0, 12.0, 10.0, 0.0), _r2, reach)  # left paw stretches up toward the rim
    else:
        pose["arm_l"] = mf.arm(8.0, 10.0, 12.0, 10.0, 0.0)
    glance = fx.smooth(f, 50, 30) * (1.0 - fx.smooth(f, 100, 25))
    follow = fx.smooth(f, 105, 45) * (1.0 - fx.smooth(f, 215, 30))
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 20.0 * glance - 30.0 * follow + 8.0 * reach
    pose["head_nod"] = pose.get("head_nod", 0.0) - 16.0 * glance - 22.0 * follow - 20.0 * reach
    pose["head_tilt"] = pose.get("head_tilt", 0.0) + 10.0 * reach * (1.0 - fx.smooth(f, 310, 18))
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.6)
    pose["mouth"] = 0.18 + 0.12 * math.sin(2.0 * math.pi * t / 1.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.3)
    from mathutils import Matrix as _Mx, Euler as _Eu
    rig = kept["helmet_rig"]
    rock = 0.035 * math.sin(t * 1.9) * (1.0 - 0.6 * fx.smooth(f, 220, 80))
    m = _Mx.Translation(tuple(BRACKET_C)) @ _Eu((rock, 0.0, 0.5 * rock)).to_matrix().to_4x4()
    rig["helmet"].matrix_world = m
    for key in ("pack", "hose"):
        stage.hide(rig[key], True)
    wake = fx.smooth(f, 180, 25)
    stage.glows(kept["cyamat"], 2.4 * wake * (0.55 + 0.45 * math.sin(t * 4.2)))
    try:
        kept["cyanlamp"].data.energy = 5.0 * wake
        kept["cyanlamp"].location = tuple(BRACKET_C + np.array([0.0, -0.33, -0.3]))
    except Exception:
        pass
    kept["cyanball"].location = tuple(BRACKET_C + np.array([0.0, -0.1, -0.31]))
    kept["cyanball"].visible_shadow = False
    pic = kept.get("planpic")
    if pic is not None and kept.get("pic_rest") is not None:
        r0 = kept["pic_rest"]
        fl = 0.5 + 0.5 * math.sin(t * 3.1)
        pic.rotation_euler = (r0.x + 0.035 * fl, r0.y, r0.z + 0.02 * math.sin(t * 2.3))
