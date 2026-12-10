"""Riverbed silt: descends the terraces, foot cracks a curled silt plate, dust puff, sniff and sneeze, waddles on.

S059. Low wide 35mm tracking low with him to the empty stone riverbed (east bends),
settling as he stops on the bed."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 360
SET = "dome"
CUES = {"silt_crack": 4.000, "dust_puff": 5.500, "panda_sneeze": 11.000}
STILLS = (4.00, 5.50, 11.00,)

def _gz(p):
    return (p[0], p[1], terrain.ground(p[0], p[1]))

PATH1 = [_gz(p) for p in [(8.5, -38.5), (9.5, -38.1), (10.5, -37.8), (11.2, -37.6)]]  # dense ground-sampled descent to riverbed plate (river=1.0 verified)
PATH2 = [_gz(p) for p in [(11.2, -37.6), (12.6, -36.9), (13.5, -35.5)]]  # east along the bed
PLATE_AT = np.array([11.2, -37.6, terrain.ground(11.2, -37.6) + 0.03])


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Low tracking with him, settling as he stops on the bed."""
    f = t * 24.0
    wp = moves.walk(PATH1, t, starts=0.0, speed=0.78) if f < 281 else moves.walk(PATH2, t, starts=281 / 24.0, speed=0.5)
    pao = np.array(wp["at"], float)
    cx, cy = pao[0] + 2.8, pao[1] + 1.5
    return dict(at=(cx, cy, pao[2] + 2.2), look=tuple(pao + np.array([0.0, 0.2, 0.6])), lens=35.0, blur=0.45)  # NE river side elevated: clear of terrace walls, front-right profile


def _flake_disc(stage, name, centre, radii, mat, half=False, rot=0.0):
    a0 = math.pi / 2 if half else 0.0
    angs = np.linspace(a0, a0 + math.pi, 6) if half else np.linspace(0, 2 * math.pi, 9, endpoint=False)
    verts = [(0.0, 0.0, 0.03)] + [(radii[0] * math.cos(a), radii[1] * math.sin(a), 0.0) for a in angs]
    tris = [[0, 1 + i, 1 + (i + 1) % len(angs)] for i in range(len(angs))]
    o = stage.shape(name, np.array(verts, float), np.array(tris), material=mat)
    o.location = centre
    o.rotation_euler = (0.0, 0.0, rot)
    o.visible_shadow = False
    return o


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(8.0, -42.0, 4.0), strength=220, colour="#b9c8dd", size=1.2, name="s059_key")  # cold twilight key from behind camera (east riverbed is unlit by build)
    stage.lamp(at=(10.0, -28.0, 4.0), strength=120, colour="#8ea7c8", size=1.0, name="s059_rim")
    _pan = stage.panel(at=(10.0, -40.0, 9.0), look=(9.0, -37.0, terrain.ground(9.0, -37.0)), strength=700, colour="#b9c8dd", size=(9.0, 5.0), name="s059_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    siltm = stage.paint("s059_siltm", "#8d8f94", rough=1.0)
    # Hero plate: two flat polygonal half-flakes that crack apart at f96 (no pole-artifact saucers)
    kept["plate_l"] = _flake_disc(stage, "s059_platel", tuple(PLATE_AT + np.array([-0.02, 0.0, 0.01])), (0.32, 0.28), siltm, half=True, rot=math.pi / 2)
    kept["plate_r"] = _flake_disc(stage, "s059_plater", tuple(PLATE_AT + np.array([0.02, 0.0, 0.01])), (0.32, 0.28), siltm, half=True, rot=-math.pi / 2)
    kept["plate_home"] = [np.array(kept["plate_l"].location), np.array(kept["plate_r"].location)]
    for i, (px, py, rz) in enumerate(((9.8, -38.2, 0.4), (12.4, -37.2, 1.2), (13.1, -36.4, 2.1), (11.8, -36.6, 2.8))):
        _flake_disc(stage, "s059_plate%d" % i, (px, py, terrain.ground(px, py) + 0.02), (0.30, 0.26), siltm, half=False, rot=rz)
    kept["puff"] = fx.burst(20, 59, tuple(PLATE_AT + np.array([0.0, 0.0, 0.15])), speed=0.3, up=0.5, spread=(0.25, 0.25, 0.1), life=(0.8, 1.6), size=(0.08, 0.18))
    kept["puff_mat"] = props._chalky(stage.paint("s059_puffm", "#b9b4aa", rough=1.0), "#b9b4aa", see=0.5, soft=True)
    kept["bellydust"] = fx.burst(16, 60, (11.2, -37.6, terrain.ground(11.2, -37.6) + 0.75), speed=0.12, up=0.1, spread=(0.3, 0.3, 0.3), life=(0.8, 1.4), size=(0.06, 0.14))
    kept["belly_mat"] = props._chalky(stage.paint("s059_bellym", "#cfd8e2", rough=1.0), "#cfd8e2", see=0.5, soft=True)


def act(t):
    """Descends carefully, foot cracks the plate, freezes looking down, lifts foot as it crumbles, sniffs, sneezes, dust on belly, waddles on."""
    f = t * 24.0
    if f < 281:
        pose = moves.walk(PATH1, t, starts=0.0, speed=0.78)
        pose.pop("far", None)
        walking = pose.pop("walking", 0.0)
        pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * mf.bump(f, 180, 40)  # freezes looking down at the plate
        pose["crouch"] = pose.get("crouch", 0.0) + 6.0 * mf.bump(f, 180, 40)
        if walking < 1.0 and t > 8.5:
            arrived = dict(moves.alive(t, seed=59), at=tuple(PATH1[-1]), heading=pose.get("heading", 90.0))
            pose = acting.blend(pose, arrived, 1.0 - walking)
            sniff = mf.bump(f, 238, 26)
            pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * sniff  # sniffs the dust
            sneeze = mf.bump(f, 258, 14)
            pose["head_nod"] = pose.get("head_nod", 0.0) + 20.0 * sneeze + 10.0 * math.sin((f - 258) * 1.1) * sneeze
            pose["mouth"] = 0.6 * sneeze
            pose["crouch"] = pose.get("crouch", 0.0) + 10.0 * sneeze
        return pose
    alive0 = dict(moves.alive(t, seed=59), at=tuple(PATH2[0]), heading=90.0)
    pose = moves.walk(PATH2, t, starts=281 / 24.0, speed=0.5)
    pose.pop("far", None)
    pose.pop("walking", None)
    return acting.blend(alive0, pose, fx.smooth(f, 281, 14))


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    ck = fx.smooth(f, 96, 20)  # foot cracks the plate: halves tip apart and crumble flat
    for half, sgn in ((kept["plate_l"], -1), (kept["plate_r"], 1)):
        home = kept["plate_home"][0] if sgn < 0 else kept["plate_home"][1]
        half.location = tuple(home + np.array([sgn * 0.10 * ck, 0.02 * ck, -0.015 * ck]))
        half.rotation_euler = (0.0, sgn * 0.38 * ck, math.pi / 2 if sgn < 0 else -math.pi / 2)
    if f >= 128:  # fine dry dust puffs round his toes, then dust settles on his white belly after the sneeze
        dtf = (t - 5.1) % 2.2  # puff already airborne at the f132 cue
        places, there = fx.fly(kept["puff"], dtf, pull=fx.EARTH, floor=terrain.ground(11.2, -37.6))
        if np.any(there):
            thing = props._motes(stage, "s059_puff", places[there],
                                 fx.fade(kept["puff"], dtf)[there] * fx.smooth(f, 118, 14) * (1.0 - fx.smooth(f, 220, 50)),  # puff ramped before the f132 cue
                                 material=kept["puff_mat"], round_=True)
            stage.hide(thing, False)
    if f >= 248:
        dtb = (t - 248 / 24.0) % 1.4
        places, there = fx.fly(kept["bellydust"], dtb, pull=0.35, floor=terrain.ground(11.2, -37.6) + 0.35)
        if np.any(there):
            thing = props._motes(stage, "s059_bellydust", places[there],
                                 fx.fade(kept["bellydust"], dtb)[there] * fx.smooth(f, 244, 10) * (1.0 - fx.smooth(f, 330, 25)),  # dust already settled on belly BY f264
                                 material=kept["belly_mat"], round_=True)
            stage.hide(thing, False)
