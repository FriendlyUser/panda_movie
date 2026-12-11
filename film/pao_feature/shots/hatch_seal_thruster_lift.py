"""Hatch seal, thruster lift: oval hatch swings shut flush, ramp retracts, cyan pressure
bar solid; silent vapour ring blooms ballistic dust outward; little ship lifts vertically
off its legs above dark Dome-04 into black sky and distant blue Earth.

S117. Exterior wide 28mm on crater floor, slow tilt up following the rise (moon set,
pod cheated at (14,58) size2.2 for continuity with S114)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import moon as moonset
from .pebble_seed_jars import _box

FRAMES = 330
SET = "moon"
CUES = {"hatch_seals": 2.500, "thruster_vapour_bloom": 5.000, "vertical_liftoff": 7.500, "dome04_falls_away": 12.500}
STILLS = (0.50, 2.50, 4.00, 5.00, 6.25, 7.50, 10.00, 12.50, 13.71)

POD2 = np.array([14.0, 58.0, moonset._ground(14.0, 58.0)])
G = float(POD2[2])


def _rise(f):
    return 42.0 * fx.smooth(f, 180, 149)  # peak slope under the one-frame travel limit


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
    rise = _rise(f)
    at = np.array([24.0, 42.0, G + 4.0 + rise * 0.3])  # OUTSIDE the dome SE of pod: hull front + hatch seal read, no rib cage
    look = POD2 + np.array([0.0, 0.0, 4.0 + rise * 0.8])
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.28)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    steel = stage.paint("s117_rampm", "#6d7278", rough=0.45, metal=0.7)
    ramp = _box(stage, "s117_ramp", (0.0, 0.0, 0.0), (1.15, 3.6, 0.12), steel)
    kept["ramp"] = ramp
    kept["barmat"] = stage.glow("s117_pressurebar", world.CYAN, 0.0, lights=False)
    kept["bar"] = _ball(stage, "s117_bar", (0.0, 0.0, -80.0), (0.55, 0.12, 0.16), kept["barmat"])
    kept["vapmat"] = props._chalky(stage.paint("s117_vapm", "#dfe9f4", rough=1.0), "#dfe9f4", glow=0.3, see=0.5, soft=True)
    kept["vap"] = []  # smooth ellipsoid puffs (motes octahedra read as hard diamonds at this size)
    for i in range(18):
        _jr = 0.8 + 0.45 * abs(math.sin(i * 9.7))
        kept["vap"].append(_ball(stage, "s117_vappuff%d" % i, (0.0, 0.0, -80.0), (0.55 * _jr, 0.55 * _jr, 0.24 * _jr), kept["vapmat"]))
    kept["gritmat"] = props._chalky(stage.paint("s117_gritm", "#b8bcc1", rough=1.0), "#b8bcc1", see=0.85, soft=True)


def act(t):
    f = t * 24.0
    at = POD2 + np.array([0.0, 0.0, _rise(f) + 1.0])  # Pao sealed inside, riding the pod up
    pose = dict(moves.alive(t, seed=117), at=tuple(at), heading=0.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.6)
    pose["mouth"] = 0.08
    pose["eyes"] = mf.lids(0.10, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.2)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)
    rise = _rise(f)
    podpos = POD2 + np.array([0.0, 0.0, rise])
    moonset.pod_at(stage, at=tuple(podpos), heading=0.0, size=2.2)
    seal = fx.smooth(f, 60, 59)
    moonset.pod_door(stage, 1.0 - seal, glows=1.0 - seal)  # hatch swings shut and locks flush
    moonset.pod_lamp(stage, t, k=1.0)
    # ramp retracts flat against the hull as it seals, then rides up folded
    kept["ramp"].location = tuple(podpos + np.array([0.0, -3.55, 1.55]))
    kept["ramp"].rotation_euler = (math.radians(57.0 - 49.0 * seal), 0.0, 0.0)
    # exterior cyan cabin-pressure bar: blinks while sealing, solid when pressurised
    kept["bar"].location = tuple(podpos + np.array([0.0, -2.55, 4.6]))
    kept["bar"].rotation_euler = (0.0, 0.0, 0.0)
    stage.glows(kept["barmat"], (1.2 + 2.2 * fx.pulse(t, every=0.5, on=0.5, soft=0.1)) * fx.smooth(f, 60, 10) if f < 120 else 2.6 * fx.smooth(f, 60, 10))
    # thruster vapour ring + ballistic grit, f120+
    pts, szs, gpts, gszs = [], [], [], []
    if f >= 120.0:
        u = fx.smooth(f, 120, 80)
        for i, puff in enumerate(kept["vap"]):
            ang = i * 2.39996
            rr = 2.0 + 8.0 * u + 0.8 * math.sin(i * 7.0)
            puff.location = (podpos[0] + rr * math.cos(ang), podpos[1] + rr * math.sin(ang), G + 0.4 + 1.1 * u + 0.3 * math.sin(i * 3.3))
            _ps = 0.7 + 1.3 * u
            puff.scale = (_ps, _ps, _ps)
        age = (f - 120.0) / 24.0
        for i in range(26):
            ang = i * 2.39996 + 0.4
            spd = 3.0 + (i % 5)
            gx = POD2[0] + math.cos(ang) * spd * age
            gy = POD2[1] + math.sin(ang) * spd * age
            gz = G + 0.3 + 2.2 * age - 0.5 * fx.MOON * age * age
            if gz > G:
                gpts.append((gx, gy, gz))
                gszs.append(0.09)
    if f < 120.0 or f >= 215.0:
        for puff in kept["vap"]:
            puff.scale = (0.001, 0.001, 0.001)
    if gpts:
        props._motes(stage, "s117_grit", np.array(gpts, float), np.array(gszs, float), material=kept["gritmat"], round_=True)
