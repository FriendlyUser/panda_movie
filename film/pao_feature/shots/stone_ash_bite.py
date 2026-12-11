"""Stone ash bite: savours the stalk, ONE GREAT BITE, it pours to heavy dark ash between his claws, chalk spit, disbelief.

S067. Slow push-in 50mm medium to close on the bite; ash is dark #5c5d61 sand
pouring to his feet; eyes pop, pupils tiny; spits chalk; blinks in disbelief."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 360
SET = "dome"
CUES = {"great_bite": 5.000, "ash_pour": 7.500, "chalk_spit": 11.000, "disbelief_blink": 12.500}
STILLS = (5.00, 7.50, 11.00, 12.50,)

PAO_AT = np.array([-9.3, -18.4, terrain.ground(-9.3, -18.4)])


def _stalk_piece(stage, name, base, length, mat, ring_mat):
    pts = [(0.0, 0.0, -length * 0.5 + length * (i / 10.0)) for i in range(11)]  # centred on base
    cs, ts = props._tube(pts, 0.055, around=8)
    o = stage.shape(name, cs, ts, material=mat)
    o.location = tuple(base)
    o.visible_shadow = False
    for k in range(1, 4):
        c = np.array([0.0, 0.0, -length * 0.5 + length * (k / 4.0)])
        rp = [(c[0] + 0.068 * math.cos(a), c[1] + 0.068 * math.sin(a), c[2]) for a in np.linspace(0, 2 * math.pi, 10)]
        cs2, ts2 = props._tube(rp, 0.016, around=6)
        r = stage.shape(name + "_ring%d" % k, cs2, ts2, material=ring_mat)
        r.location = tuple(base)
        r.visible_shadow = False
        r.parent = o
        r.location = (0.0, 0.0, 0.0)
    return o


def camera(t):
    """Slow continuous push-in 50mm tightening on the bite."""
    f = t * 24.0
    k = fx.smooth(f, 0, 340)
    at = PAO_AT + np.array([2.2, -2.6, 1.4]) * (1.0 - k) + np.array([1.5, -2.0, 1.3]) * k
    return dict(at=tuple(at), look=tuple(PAO_AT + np.array([0.1, -0.1, 1.05])), lens=50.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=180, colour="#c8d4e2", size=1.2, name="s067_key")
    _pan = stage.panel(at=(-6.4, -22.8, 6.0), look=(-9.4, -18.6, 1.0), strength=500, colour="#b9c8dd", size=(7.0, 4.0), name="s067_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    bonem = stage.paint("s067_bonem", "#cfc8b4", rough=0.9)
    ringm = stage.paint("s067_ringm", "#a5a6a8", rough=0.95)
    kept["piece"] = _stalk_piece(stage, "s067_piece", PAO_AT + np.array([0.25, -0.3, 0.95]), 0.85, bonem, ringm)
    kept["ash"] = fx.burst(26, 67, tuple(PAO_AT + np.array([0.30, -0.45, 0.82])), speed=0.08, up=-0.3, spread=(0.16, 0.13, 0.08), life=(1.2, 2.0), size=(0.02, 0.055))
    kept["ash_mat"] = stage.paint("s067_ashm", "#5c5d61", rough=1.0)
    kept["chalk"] = fx.burst(16, 68, tuple(PAO_AT + np.array([0.25, -0.35, 1.15])), speed=0.45, up=0.3, spread=(0.15, 0.15, 0.12), life=(0.7, 1.2), size=(0.05, 0.11))
    kept["chalk_mat"] = props._chalky(stage.paint("s067_chalkm", "#d8d4c8", rough=1.0), "#d8d4c8", see=0.5, soft=True)


def act(t):
    """Holds stalk low under wide-open mouth, savours eyes half-shut, deep sniff, ONE GREAT BITE, eyes pop tiny pupils, spits chalk, blinks in disbelief at empty paws."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=67), at=tuple(PAO_AT), heading=32.0, yaw=0.0)
    pose["mouth"] = 0.75 * fx.smooth(f, 0, 30) * (1.0 - fx.smooth(f, 132, 18))  # wide-open, closing after the bite
    savour = mf.bump(f, 60, 40)
    pose["eyes"] = mf.lids(0.45 * savour, 0.0)  # eyes half shut savouring
    pose["head_nod"] = -8.0 * mf.bump(f, 95, 24)  # deep sniff of anticipation (nose up)
    bite = mf.bump(f, 112, 18)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * bite  # CRUMP down on it
    pose["mouth"] = max(pose["mouth"], 0.9 * bite)
    pose["arm_l"] = mf.arm(30, 65, 55, 28)  # both paws cupped front-centre at chest/mouth (bent capped at checker limit 30)
    pose["arm_r"] = mf.arm(30, 65, 55, 28)
    if f >= 211:
        pose["eyes"] = mf.lids(0.02, 0.0)  # eyes pop wide
        pose["pupil"] = 0.55  # pupils go tiny
    spit = mf.bump(f, 256, 16)
    pose["mouth"] = max(pose.get("mouth", 0.0), 0.7 * spit)  # spits grey chalk dust
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * spit
    if f >= 285:
        pose["eyes"] = mf.lids(0.02 + 0.85 * mf.bump(f, 292, 16), 0.0)  # disbelief blink (do not overwrite savour/pop states)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * fx.smooth(f, 331, 25)  # looks at empty paws
    pose["arm_l"] = mf.arm(15, 30, 15, 18) if f >= 211 else pose["arm_l"]
    pose["arm_r"] = mf.arm(15, 30, 15, 18) if f >= 211 else pose["arm_r"]
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    piece = kept["piece"]
    try:
        lips = np.array(stage.socket("lips").translation, float)
    except Exception:
        lips = PAO_AT + np.array([0.25, -0.3, 1.15])
    pk = fx.smooth(f, 120, 30)  # bite at f120: stalk crumbles to ash in his claws
    if f < 120:
        piece.location = tuple(lips + np.array([0.17, -0.27, -0.03]))
        piece.rotation_euler = (0.15, 1.5, 0.1)  # centred horizontal at his teeth
        piece.scale = (1.0, 1.0, 1.0)
    else:
        ground_pt = PAO_AT + np.array([0.25, -0.35, 0.04])
        piece.location = tuple((lips + np.array([0.17, -0.27, -0.03])) * (1.0 - pk) + ground_pt * pk)
        piece.rotation_euler = (0.15 * (1.0 - pk) + 0.4 * pk, 1.5, 0.1)
        s = max(0.08, 1.0 - 0.8 * pk)  # turns to stone ash pile
        piece.scale = (s, s, max(0.08, 1.0 - 0.55 * pk))
    if f >= 160:  # ash pours like dry sand from claws to feet
        dtf = (t - 7.5 + 0.15) % 1.8
        places, there = fx.fly(kept["ash"], dtf, pull=fx.EARTH, floor=terrain.ground(PAO_AT[0], PAO_AT[1]))
        if np.any(there):
            thing = props._motes(stage, "s067_ash", places[there],
                                 fx.fade(kept["ash"], dtf)[there] * fx.smooth(f, 165, 15) * (1.0 - fx.smooth(f, 250, 30)),
                                 material=kept["ash_mat"], round_=True)
            stage.hide(thing, False)
    if f >= 250:  # chalk spit puff
        dtc = (t - 264 / 24.0) % 1.2
        places, there = fx.fly(kept["chalk"], dtc, pull=0.5, floor=terrain.ground(PAO_AT[0], PAO_AT[1]) + 0.2)
        if np.any(there):  # spit emits forward from the lips socket
            places[there] = places[there] + (lips + np.array([0.08, -0.14, 0.0]) - (PAO_AT + np.array([0.25, -0.35, 1.15])))
        if np.any(there):
            thing = props._motes(stage, "s067_chalk", places[there],
                                 fx.fade(kept["chalk"], dtc)[there] * fx.smooth(f, 256, 10),
                                 material=kept["chalk_mat"], round_=True)
            stage.hide(thing, False)
