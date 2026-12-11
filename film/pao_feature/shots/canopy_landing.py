"""Canopy landing: Pao arrives huffing at the fork platform, wind whistles through the cracked pane, the rope bridge sags ahead to the gold pool; he squares up, pats his belly for luck, steps to the bridge lip.

S076. Medium 28mm, slow push from his shoulder across the landing to bridge
and gold (dome set fork z=24.3: spec z=41 logged as discrepancy; cracked pane
is the shell top ring, staged frame-right background)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import dome as domeset

FRAMES = 330
SET = "dome"
CUES = {"wind_whistles": 2.000, "pane_glimpsed": 5.000, "bridge_sways": 7.000, "gold_pool": 9.000}
STILLS = (2.00, 5.00, 7.00, 9.00,)

FORK = domeset.ramp(1.0)
FORK_AT = np.array(FORK["at"], float)
BR_A = np.array(domeset.bridge(0.0)["at"], float)
BR_B = np.array(domeset.bridge(1.0)["at"], float)
LIP = BR_A + np.array([0.55, -0.15, 0.0])


def _hdg(a, b):
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def _pos(f):
    """Walk: ramp top -> fork centre (huffing pause) -> bridge lip."""
    r97 = domeset.ramp(0.97)
    p97 = np.array(r97["at"], float)
    if f < 48:
        u = fx.smooth(f, 0, 48)
        at = p97 * (1 - u) + FORK_AT * u
        return at, _hdg(at, BR_A)
    if f < 240:
        return FORK_AT.copy(), _hdg(FORK_AT, BR_A)
    u = fx.smooth(f, 240, 90)
    at = FORK_AT * (1 - u) + LIP * u
    return at, _hdg(at, BR_A)


def camera(t):
    """Slow push from his shoulder across the landing to bridge and gold."""
    f = t * 24.0
    pao, _h = _pos(f)
    k = fx.smooth(f, 0, 300)
    th = math.radians(-47.0 + 57.0 * k)  # shoulder arc: orbit at constant radius, never through Pao (ends ese of him, head in frame)
    rr = 3.26 * (1.0 - 0.05 * k)
    at = pao + np.array([rr * math.cos(th), rr * math.sin(th), 1.5 + 0.55 * fx.smooth(f, 150, 80)])  # lifts clear of the fork strut late
    look0 = pao + np.array([0.0, 0.0, 1.0])
    look1 = BR_B + np.array([0.0, 0.0, 0.8])
    kl = fx.smooth(f, 0, 430)  # look lags harder: head/shoulders stay in frame at f216
    look = look0 * (1.0 - kl) + look1 * kl
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    # warm gold pool spilling from the far porch window end of the bridge
    kept["goldpt"] = None
    kept["wind"] = fx.burst(18, 77, tuple(FORK_AT + np.array([2.5, 0.5, 1.6])), speed=0.1, up=0.0, spread=(0.4, 0.8, 0.5), life=(1.2, 2.0), size=(0.008, 0.018))
    kept["wind_mat"] = props._chalky(stage.paint("s076_windm", "#d7e2ee", rough=1.0), "#d7e2ee", see=0.4, soft=True)
    stage.lamp(at=tuple(BR_B + np.array([0.0, 0.0, 1.4])), strength=60, colour="#ffb347", size=0.4, name="s076_porchgold")
    stage.lamp(at=tuple(FORK_AT + np.array([2.2, -2.2, 3.0])), strength=120, colour="#d8e2f0", size=1.0, name="s076_rim")  # rim fill on Pao
    _pc = np.array([-13.0, 17.0, 31.5])  # on the dome glass, lower into the f120 frame-right
    _pu = np.array([0.7, -0.7, 0.0]); _pu = _pu / np.linalg.norm(_pu)
    _pm = stage.glow("s076_panem", "#aebfd4", 0.35, lights=False)  # subtle icy frost, not neon
    for _k in range(8):
        _a = _k * math.pi / 4.0 + 0.3
        _dir = _pu * math.cos(_a) + np.array([0.0, 0.0, 1.0]) * math.sin(_a)
        _cs2, _ts2 = props._tube([tuple(_pc), tuple(_pc + _dir * 1.1)], 0.012, around=5)  # confined to ONE pane triangle
        _ln = stage.shape("s076_pane%d" % _k, _cs2, _ts2, material=_pm)
        _ln.visible_shadow = False
    _ring = [tuple(_pc + _pu * (0.55 * math.cos(a)) + np.array([0.0, 0.0, 0.55 * math.sin(a)])) for a in np.linspace(0, 2 * math.pi, 17)]
    _rcs, _rts = props._tube(_ring, 0.012, around=5)
    _rg2 = stage.shape("s076_panering", _rcs, _rts, material=_pm)
    _rg2.visible_shadow = False


def act(t):
    """Arrives huffing bent over knees; wind squint at the bridge; squares shoulders, pats tummy for luck, steps to the lip."""
    f = t * 24.0
    at, heading = _pos(f)
    pose = dict(moves.alive(t, seed=76), at=tuple(at), heading=heading)
    huff = fx.smooth(f, 0, 30) * (1.0 - fx.smooth(f, 60, 40))
    pose["crouch"] = pose.get("crouch", 0.0) + 9.0 * huff + 3.0 * (1.0 - fx.smooth(f, 48, 60))
    pose["head_nod"] = pose.get("head_nod", 0.0) + 12.0 * huff
    pose["arm_l"] = mf.arm(20, 38, 12, 14)
    pose["arm_r"] = mf.arm(20, 38, 12, 14)
    shield = fx.smooth(f, 48, 20) * (1.0 - fx.smooth(f, 180, 30))
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(70, 35, 20, 26), shield)  # paw up against the wind, squinting
    pose["eyes"] = mf.lids(0.55 * shield, 0.0)
    pose["head_yaw"] = 20.0 * math.sin(f * 0.05) * shield
    square = fx.smooth(f, 240, 30)
    pose["plump"] = pose.get("plump", 0.0) + 0.05 * square  # puffs up a little, shoulders squared
    pat = mf.bump(f, 252, 20)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(30, 45, 30, 20), pat)  # one pat on the tummy for luck
    walk2 = fx.smooth(f, 240, 90)
    pose["crouch"] = pose.get("crouch", 0.0) + 3.0 * math.sin(f * 0.8) * walk2 * (1.0 - walk2)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 10.0 * fx.smooth(f, 240, 40)  # chin up at the crossing
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.55 + 0.15 * math.sin(f * 0.3))
        domeset.door(stage, 1.0)
    except Exception:
        pass
    if f >= 48:  # wind streaming sideways off the cracked pane side (+x toward -x)
        dtf = (t - 48 / 24.0) % 1.6
        places, there = fx.fly(kept["wind"], dtf, pull=0.4, floor=FORK_AT[2] + 0.2)
        if np.any(there):
            pp = places[there].copy()
            pp[:, 0] -= dtf * 2.2  # sideways gust
            thing = props._motes(stage, "s076_wind", pp, fx.fade(kept["wind"], dtf)[there] * fx.smooth(f, 48, 20) * 0.55, material=kept["wind_mat"], round_=True)
            stage.hide(thing, False)
