"""Belly haul: eyes shut, ears pinned, paws over paws on the rope, hind leg up, belly hauled across bowing slats, last heave rolls onto the loft deck timber in spilling gold.

S079. Close low 35mm side-on from the south, pushing with the haul then rising
as he rolls onto the porch deck (dome hero bridge far end)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset

FRAMES = 420
SET = "dome"
CUES = {"eyes_shut": 1.000, "belly_haul": 6.500, "slat_gives": 8.500, "rolls_to_deck": 12.500, "panting_gold": 16.500}
STILLS = (1.00, 6.50, 8.50, 12.50, 16.50,)

BR_B = np.array(domeset.bridge(1.0)["at"], float)
PORCH = BR_B + np.array([-0.8, 0.0, 0.05])  # WEST onto the porch timber (sign fix)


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


def _pos(f):
    """Haul along the bridge (s 0.62->0.97), last heave + roll onto the porch."""
    if f < 228:
        s = 0.62 + 0.35 * fx.smooth(f, 0, 228)
        r = domeset.bridge(s)
        return np.array(r["at"], float), r["heading"]
    u = fx.smooth(f, 228, 95)
    r = domeset.bridge(0.97)
    a = np.array(r["at"], float)
    at = a * (1 - u) + PORCH * u
    return at, -88.5


def camera(t):
    """Low close side-on, pushing with the haul, rising as he rolls onto the deck."""
    f = t * 24.0
    pao, _h = _pos(f)
    settle = fx.smooth(f, 324, 60)
    cam = pao + np.array([0.6, -3.1, 0.85]) + np.array([1.2, 3.4, 1.1]) * fx.smooth(f, 250, 60) + np.array([0.0, 0.0, 0.5]) * settle  # genuinely INSIDE the porch rail; settle lifts only
    look = pao + np.array([0.0, 0.0, 0.45])
    return dict(at=tuple(cam), look=tuple(look), lens=35.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    p70, _h = _at70 = (np.array(domeset.bridge(0.88)["at"], float), -88.5)  # slat BEHIND him (+x east, s smaller) at f204
    from .pebble_seed_jars import _box
    slat = _box(stage, "s079_slat", (0.0, 0.0, 0.0), (0.30, 1.15, 0.04), stage.paint("s079_slatm", "#54402e", rough=1.0))  # _box bakes centre: build at origin
    slat.location = tuple(p70 + np.array([0.0, 0.0, -0.02]))
    kept["slat"] = slat
    kept["slat_home"] = np.array(slat.location)
    kept["dust"] = fx.burst(16, 80, tuple(PORCH + np.array([0.0, 0.0, 0.4])), speed=0.35, up=0.3, spread=(0.5, 0.4, 0.3), life=(1.0, 2.0), size=(0.04, 0.10))
    kept["dust_mat"] = props._chalky(stage.paint("s079_dustm", "#c8b088", rough=1.0), "#c8b088", see=0.5, soft=True)
    stage.lamp(at=tuple(BR_B + np.array([0.4, 0.6, 1.8])), strength=90, colour="#ffb347", size=0.5, name="s079_gold")


def act(t):
    """Eyes shut haul over paws, hind leg kicks up, belly drags, roll to deck, panting in gold, sits up like a tired king."""
    f = t * 24.0
    at, heading = _pos(f)
    haul = 1.0  # already hauling from the S078 hang at f0
    roll = fx.smooth(f, 250, 73)
    sit = fx.smooth(f, 371, 49)
    pose = dict(moves.alive(t, seed=79), at=tuple(at), heading=heading)
    pose["eyes"] = mf.lids(0.85 * (1.0 - roll) + 0.1 * roll, 0.0)  # squeezed shut, cracking open in the gold
    pose["ears"] = ((16, 18), (16, 18))  # pinned back
    pose["bow"] = 45.0 * haul * (1.0 - roll) + 10.0 * (1.0 - haul)  # belly-down haul, not upright walk
    pose["crouch"] = pose.get("crouch", 0.0) + 16.0 * haul * (1.0 - roll)
    cyc1 = 0.5 + 0.5 * math.sin(f * 0.55)
    cyc2 = 0.5 + 0.5 * math.sin(f * 0.55 + 2.2)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(60, 50, 20, 24), cyc1 * (1.0 - roll) + roll * 0.4)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(60, 50, 20, 24), cyc2 * (1.0 - roll))
    legup = mf.bump(f, 80, 60)
    fr = list(pose.get("foot_r", (0.0, 0.0, 0.0, 0.0, 0.0)))
    fr[2] = 20.0 * legup
    pose["foot_r"] = tuple(fr)
    pose["tip"] = 26.0 * haul * (1.0 - roll) - 85.0 * roll * (1.0 - sit)  # pitched forward hauling, then onto his back
    pose["pivot"] = 118.0 * roll * (1.0 - sit)
    spread = fx.smooth(f, 270, 40) * (1.0 - sit)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(15, 55, 45, 12), spread)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(15, 55, 45, 12), spread)
    hook = (1.0 - fx.smooth(f, 360, 30)) * roll  # one paw still hooked on the rope end
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(85, 30, 15, 24), max(0.0, hook))
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / (1.5 * (1.0 - roll) + 3.0 * roll))  # effort -> panting
    pose["mouth"] = 0.35 * fx.smooth(f, 300, 40) * (1.0 - sit)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.95)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    give = fx.smooth(f, 204, 16)  # the slat behind him gives with a bitter snap
    kept["slat"].rotation_euler = (0.9 * give, 0.0, 0.7 * give)
    kept["slat"].location = tuple(kept["slat_home"] + np.array([-0.3 * give, 0.0, -0.5 * give]))
    if f >= 300:  # dust shakes off the deck timber as he rolls in
        dtf = (t - 300 / 24.0) % 1.6
        places, there = fx.fly(kept["dust"], dtf, pull=fx.EARTH, floor=PORCH[2])
        if np.any(there):
            thing = props._motes(stage, "s079_dust", places[there], fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 298, 14), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
