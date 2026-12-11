"""Button and inner shutter: slap the amber button, kneel at the floor grate; the two
steel leaves slide shut over the dying gold lantern far below, teeth meshing sealed.

S102. Medium wide 32mm inside the chamber, lock-off then tilt down with him (airlock set)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 360
SET = "airlock"
CUES = {"button_clunk": 2.5, "shutter_starts": 5.25, "lantern_gutters_final": 11.75, "inner_shutter_seals": 12.5}
STILLS = (0.50, 2.50, 3.75, 5.25, 7.50, 11.75, 14.96)

GRATE_C = np.array([0.0, 0.85, 0.0])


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
    down = fx.smooth(f, 120, 60)
    look = np.array([0.35, 0.7, 0.75]) * (1.0 - down) + np.array([0.15, 0.9, 0.4]) * down
    return dict(at=(-1.6, -2.2, 2.05), look=tuple(look), lens=32.0, blur=0.30)  # grate top reads, button right


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["btnmat"] = stage.glow("airlock_button", world.GOLD, 1.2, lights=False)
    cs, ts = props._tube([(1.2, 0.5, 0.02), (1.2, 0.5, 1.12)], 0.045, around=10)  # visible post under the button
    stage.shape("s102_post", cs, ts, material=stage.paint("s102_postm", "#7a8087", rough=0.4, metal=0.85))
    steel = stage.paint("s102_steel", "#7a8087", rough=0.42, metal=0.85)
    stage.lamp(at=(-1.0, -1.5, 3.0), strength=45, colour="#ffe2b8", size=0.5, name="s102_fill")
    rim = stage.paint("s102_rim", "#3a3e44", rough=0.5, metal=0.7)
    _box(stage, "s102_pit", (GRATE_C[0], GRATE_C[1], 0.045), (1.56, 1.16, 0.02),
         stage.paint("s102_pitm", "#0b0c0e", rough=1.0))
    for sgn in (-1, 1):
        _box(stage, "s102_rimx%d" % sgn, (GRATE_C[0] + sgn * 0.82, GRATE_C[1], 0.055), (0.08, 1.28, 0.05), rim)
        _box(stage, "s102_rimy%d" % sgn, (GRATE_C[0], GRATE_C[1] + sgn * 0.62, 0.055), (1.72, 0.08, 0.05), rim)
    kept["leaves"] = []
    for sgn in (-1, 1):
        leaf = _box(stage, "s102_leaf%d" % sgn, (GRATE_C[0] + sgn * 0.86, GRATE_C[1], 0.068), (0.84, 1.16, 0.028), steel)
        kept["leaves"].append(leaf)
        for j in range(3):
            tooth = _box(stage, "s102_tooth%d_%d" % (sgn, j), (0.0, 0.0, 0.0), (0.07, 0.10, 0.03), steel)
            tooth.location = (-sgn * 0.45, -0.36 + 0.36 * j, 0.0)
            tooth.parent = leaf
    kept["lantmat"] = stage.glow("s102_lantglow", "#ffb347", 2.2, lights=False)
    kept["lant"] = _ball(stage, "s102_lant", (GRATE_C[0], GRATE_C[1], 0.06), (0.07, 0.07, 0.025), kept["lantmat"])  # small ember in the gap, not a disc
    kept["lantlamp"] = stage.lamp(at=(GRATE_C[0], GRATE_C[1], 0.3), strength=5, colour="#ffb347", size=0.2, name="s102_lantlamp")
    kept["dustbits"] = []
    dustm = stage.paint("s102_dustm", "#9aa0a6", rough=1.0)
    for i in range(8):
        kept["dustbits"].append(_box(stage, "s102_dust%d" % i, (0.0, 0.0, 0.0), (0.035, 0.035, 0.035), dustm))


def act(t):
    f = t * 24.0
    kneel = fx.smooth(f, 120, 45)
    hug = fx.smooth(f, 300, 30)
    at = np.array([0.62, 0.45, 0.0]) * (1.0 - kneel) + np.array([0.52, 0.22, 0.0]) * kneel  # offset right of camera-to-pit ray: shutter gap + ember read beside him
    heading = moves.turned(0.0, 95.0, fx.smooth(f, 0, 55))
    heading = moves.turned(heading, 145.0, fx.smooth(f, 120, 45))  # kneel heading NEON: 145, body off the sightline
    pose = dict(moves.alive(t, seed=102), at=tuple(at), heading=heading)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # seed paw stays clamped
    wind = mf.arm(30.0, -10.0, 24.0, 10.0, 0.0)
    slap = mf.arm(78.0, 12.0, 6.0, 10.0, 0.0)
    arm_l = mf.mix(mf.arm(10.0, 8.0, 12.0, 10.0, 0.0), wind, fx.smooth(f, 44, 14))
    arm_l = mf.mix(arm_l, slap, fx.smooth(f, 56, 6))  # strike lands f60 = button_clunk cue
    arm_l = mf.mix(arm_l, mf.arm(*props.ARMS["chest"]["arm_l"]), fx.smooth(f, 84, 24))
    pose["arm_l"] = arm_l
    pose["bow"] = pose.get("bow", 0.0) + 34.0 * kneel * (1.0 - hug)  # leaning over the pit from its edge
    pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * kneel * (1.0 - hug) + 4.0 * mf.bump(f, 60, 9)
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.4)
    pose["mouth"] = 0.14
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)  # seed anchored to clamped paw during the slap
    props.glow(stage, seed, 1.4)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    pressed = fx.smooth(f, 60, 3)  # dim exactly on the slap/cue
    stage.glows(kept["btnmat"], 1.2 + (0.25 - 1.2) * pressed)
    close = fx.smooth(f, 126, 174)
    for leaf, sgn in zip(kept["leaves"], (-1, 1)):
        leaf.location = (GRATE_C[0] + sgn * (0.86 - 0.84 * close), GRATE_C[1], 0.068)
    gut = (1.0 - fx.smooth(f, 180, 102)) * (0.65 + 0.35 * math.sin(f * 2.3) * math.sin(f * 0.37))
    stage.glows(kept["lantmat"], 1.4 * max(gut, 0.0))
    try:
        kept["lantlamp"].data.energy = 1.4 * max(gut, 0.0)
    except Exception:
        pass
    ls = max(0.001, 1.0 - fx.smooth(f, 274, 22))
    kept["lant"].scale = (ls, ls, ls)
    for i, bit in enumerate(kept["dustbits"]):
        u = (f - 85.0 - i * 4.0) / 40.0
        if 0.0 <= u <= 1.0:
            bit.location = (-0.5 + 0.13 * i + 0.05 * math.sin(i * 7.0), 0.85 + 0.08 * math.sin(i * 3.0), 1.1 - 1.05 * u)
            bit.scale = (1.0, 1.0, 1.0)
        else:
            bit.scale = (0.001, 0.001, 0.001)
