"""Juggling echo: the same joyful toss-and-catch skill, performed on petrified bamboo.

S066. Medium 35mm locked wide enough for the high throw; Pao centre, stalks soft
behind, space above his head. The stalk piece arcs palm-to-palm via sockets."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 270
SET = "dome"
CUES = {"catch_one": 1.000, "catch_two": 2.250, "high_throw": 5.250, "final_catch": 8.000, "harp_arpeggio": 9.250}
STILLS = (1.00, 2.25, 5.25, 8.00, 9.25,)

PAO_AT = np.array([-9.3, -18.4, terrain.ground(-9.3, -18.4)])


def _stalk_piece(stage, name, base, length, mat, ring_mat):
    pts = [(0.0, 0.0, -length * 0.5 + length * (i / 10.0)) for i in range(11)]  # centred on base: -L/2..+L/2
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
    return dict(at=tuple(PAO_AT + np.array([2.0, -2.8, 1.5])), look=tuple(PAO_AT + np.array([0.0, 0.0, 1.25])), lens=35.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=180, colour="#c8d4e2", size=1.2, name="s066_key")
    _pan = stage.panel(at=(-6.4, -22.8, 6.0), look=(-10.4, -18.8, 1.0), strength=500, colour="#b9c8dd", size=(7.0, 4.0), name="s066_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    bonem = stage.paint("s066_bonem", "#cfc8b4", rough=0.9)
    ringm = stage.paint("s066_ringm", "#a5a6a8", rough=0.95)
    kept["piece"] = _stalk_piece(stage, "s066_piece", PAO_AT + np.array([0.3, -0.25, 0.95]), 1.15, bonem, ringm)
    kept["cap"] = PAO_AT + np.array([0.3, -0.25, 0.95])


def _bez(a, b, apex_h, u):
    mid = (a + b) * 0.5 + np.array([0.0, 0.0, apex_h])
    return a * (1 - u) * (1 - u) + mid * (2 * (1 - u) * u) + b * (u * u)


def act(t):
    """Toss paw to paw, low toss under the arm, high spinning throw following it with his eyes, smooth double catch, happy bounce, hug the stalk."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=66), at=tuple(PAO_AT), heading=32.0, yaw=0.0)
    c1 = mf.bump(f, 18, 12); c2 = mf.bump(f, 48, 12)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(52, 30, 12, 20), c1)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(52, 30, 12, 20), c2)
    low = mf.bump(f, 68, 20)  # low toss under the arm
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(20, 55, 5, 25), low)
    wind = fx.smooth(f, 91, 20) * (1.0 - fx.smooth(f, 121, 15))
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(58, 35, 12, 22), wind)  # winds up for the high throw
    high = mf.bump(f, 114, 16)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(85, 25, 10, 18), high)  # releases
    catch = mf.bump(f, 180, 16)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(55, 45, 28, 26), catch)  # caught smoothly in both paws
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(55, 45, 28, 26), catch)
    pose["head_nod"] = -20.0 * mf.bump(f, 150, 40)  # eyes follow the high throw
    hug = fx.smooth(f, 211, 20)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(25, 55, 35, 28), hug)  # hugs the stalk to his chest (across INWARD)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(25, 55, 35, 28), hug)
    pose["eyes"] = mf.lids(0.0, 0.9 * mf.bump(f, 218, 20))  # happy curved eyes: lower-lid smile (mf.HAPPY)
    if f > 211:
        pose["crouch"] = pose.get("crouch", 0.0) + 6.0 * math.sin((f - 211) * 0.6) * math.exp(-(f - 211) / 40.0)  # little bounce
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
        pl = np.array(stage.socket("palm_l").translation, float)
        pr = np.array(stage.socket("palm_r").translation, float)
    except Exception:
        pl = PAO_AT + np.array([-0.3, -0.25, 0.95]); pr = PAO_AT + np.array([0.3, -0.25, 0.95])
    def arc(a, b, t0, t1, h):
        if f < t0:
            return a.copy()
        if f >= t1:
            return b.copy()
        return _bez(a, b, h, (f - t0) / float(t1 - t0))
    pos = None
    if f < 24:
        pos = arc(pr, pl, 0, 24, 0.55)
    elif f < 30:
        pos = pl.copy()
    elif f < 54:
        pos = arc(pl, pr, 30, 54, 0.55)
    elif f < 61:
        pos = pr.copy()
    elif f < 90:
        pos = arc(pr, pl, 61, 90, 0.22)  # low toss under the arm
    elif f < 121:
        pos = pr.copy() - np.array([0.0, 0.0, 0.18 * fx.smooth(f, 91, 30)])  # wind-up dip
    elif f < 181:
        pos = arc(pr, pr, 121, 181, 2.15)  # high spinning self-throw
        piece.rotation_euler = ((f - 121) * 0.22, 0.0, 0.3)
    elif f < 211:
        pos = (pl + pr) * 0.5 + np.array([0.0, 0.0, 0.12 * math.exp(-(f - 181) / 12.0)])
        piece.rotation_euler = (0.15, 1.45, 0.3)  # held across his chest, clear of face
    else:
        chest = PAO_AT + np.array([0.19, -0.30, 0.72])
        k = fx.smooth(f, 211, 20)
        pos = ((pl + pr) * 0.5) * (1.0 - k) + chest * k
        piece.rotation_euler = (0.12, 1.5, 0.12)
    if pos is not None:
        piece.location = tuple(pos)
