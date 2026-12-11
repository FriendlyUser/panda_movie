"""Frost melt echo: macro on the held capsule glass at the S086 25-degree tilt; frost thick, breath fogs it, twelve-frame melt from the centre, seed shoot uncurls, his face comes faint on the glass.

S087. Locked macro 50mm tracking the held capsule (socket midpoint), focus on
glass throughout (loft set; carry "up")."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf
import kit.panda as _P

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 360
SET = "loft"
CUES = {"frost_glints": 1.000, "breath_rolls": 4.000, "frost_melts": 5.250, "shoot_uncurls": 8.500}
STILLS = (1.00, 4.00, 5.25, 8.50,)

PAO_AT = np.array([1.98, 1.5, 0.0])
HDG = -58.0
FWD = np.array([math.sin(math.radians(HDG)), -math.cos(math.radians(HDG)), 0.0])
RIGHT = np.array([math.cos(math.radians(HDG)), math.sin(math.radians(HDG)), 0.0])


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


def _held_pos(t):
    pose = act(t)
    core = {k: v for k, v in pose.items() if k not in acting.EXTRA and k not in ("at", "heading", "yaw")}
    model = mf.Model(core)
    sock = _P.sockets(model)
    mid = (np.array(sock["palm_l"], float) + np.array(sock["palm_r"], float)) / 2.0
    M = acting.placed(pose)
    return M[:3, :3] @ mid + M[:3, 3]


def camera(t):
    """Locked macro at the 25-degree tilt, tracking the held glass."""
    f = t * 24.0
    cap = _held_pos(t) + np.array([0.0, 0.0, 0.06])
    drift = 0.012 * math.sin(f * 0.05)
    at = cap + FWD * 0.34 + np.array([0.0, 0.0, 0.15]) + RIGHT * drift
    return dict(at=tuple(at), look=tuple(cap), lens=50.0, blur=0.55, roll=math.radians(20.0))  # 25deg jar tilt read via frame roll


def dress(stage):
    kept = stage.kept
    try:
        props.shoot(stage, stage.kept["set"]["capsule"])  # studio shoot (stem/node/curl), hangs from capsule
    except Exception:
        pass
    kept["greenlamp"] = stage.lamp(at=(1.67, 1.31, 0.85), strength=0, colour="#3dff7a", size=0.1, name="s087_green")
    kept["vapour"] = fx.burst(12, 88, (1.62, 1.26, 0.80), speed=0.06, up=0.06, spread=(0.04, 0.04, 0.04), life=(1.2, 2.0), size=(0.005, 0.016))  # fine soft mist, not macro diamonds
    kept["vapour_mat"] = props._chalky(stage.paint("s087_vapm", "#e4f0f6", rough=1.0), "#e4f0f6", see=0.3, soft=True)


def act(t):
    """Holds the capsule up at the tilt, breath building, then still as the frost melts and his face comes in."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=87), at=tuple(PAO_AT), heading=HDG)
    pose.update(props.ARMS["up"])
    pose["head_nod"] = pose.get("head_nod", 0.0) + 8.0 * fx.smooth(f, 40, 60) - 4.0 * fx.smooth(f, 250, 60)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.2)
    pose["mouth"] = 0.35
    pose["eyes"] = mf.lids(0.25 * fx.smooth(f, 200, 80), 0.0)
    trem = 0.8 * math.sin(f * 1.5) * (1.0 - fx.smooth(f, 132, 40))
    pose["arm_l"] = mf.arm(*(tuple(a + (trem if i == 1 else 0.0) for i, a in enumerate(props.ARMS["up"]["arm_l"]))))
    pose["arm_r"] = mf.arm(*(tuple(a + (trem if i == 1 else 0.0) for i, a in enumerate(props.ARMS["up"]["arm_r"]))))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.9, swing=0.8 * math.sin(2 * math.pi * t / 4.6))
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "up", t)
        props.glow(stage, seed, 2.6)
    except Exception:
        pass
    try:
        pl = np.array(stage.socket("palm_l").translation, float)
        pr = np.array(stage.socket("palm_r").translation, float)
        cap = (pl + pr) / 2.0 + np.array([0.0, 0.0, 0.06])
    except Exception:
        cap = np.array([1.67, 1.31, 0.72])
    glass = cap + FWD * 0.105
    melt = fx.smooth(f, 120, 12)  # exactly twelve frames, ragged edge from his breath (props.frost)
    try:
        _seed = stage.kept["set"]["capsule"]
        props.frost(stage, _seed, k=1.0 - 0.85 * melt)
        props.readout(stage, _seed, k=0.45 + 0.55 * (0.5 + 0.5 * math.sin(f * 0.22)) * fx.smooth(f, 132, 60))
        props.glow(stage, _seed, 1.4 + 1.2 * melt)
        _uncurl = 0.55 + 0.60 * fx.smooth(f, 132, 115)
        for _th in _seed.get("shoot", []):
            _th.scale = (_uncurl, _uncurl, _uncurl)
        stage.lit(kept["greenlamp"], 4.0 + 16.0 * fx.smooth(f, 126, 90))
    except Exception:
        pass
    if f >= 60:  # breath vapour: SMALL soft wisps hugging the glass (never macro diamonds)
        dtf = (t - 96 / 24.0) % 2.0
        places, there = fx.fly(kept["vapour"], dtf, pull=0.25, floor=cap[2] - 0.05)
        if np.any(there):
            pp = places[there].copy()
            pp = pp + (glass - np.array([1.62, 1.26, 0.80])) * 0.55 + np.array([0.0, 0.0, 0.03])
            thing = props._motes(stage, "s087_vapour", pp, fx.fade(kept["vapour"], dtf)[there] * fx.smooth(f, 60, 30) * 0.35, material=kept["vapour_mat"], round_=True)
            stage.hide(thing, False)
