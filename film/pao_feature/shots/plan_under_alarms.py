"""Plan under alarms: insert square on Pebble's crayon plan pinned to the airlock locker - panda in bubble helmet clutching the shoot, dotted line to the pod, blue Earth, grey Moon; red wash, cyan ticks, corner rattling, helmet shadow sweeping out.

S096. Locked insert 50mm dead square (airlock set; plan built as crayon
shapes on the board, own red/cyan pulse lamps)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import airlock as airlockset

FRAMES = 420
SET = "airlock"
CUES = {"red_washes": 1.000, "cyan_ticks": 4.000, "corner_rattles": 7.500, "helmet_shadow": 12.500, "shoot_shines": 16.500}
STILLS = (1.00, 4.00, 7.50, 12.50, 16.50,)

BOARD = np.array([1.55, 1.132, 1.70])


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
    """Locked off, dead square on the plan."""
    return dict(at=(1.55, -2.55, 1.70), look=tuple(BOARD), lens=50.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    _y = BOARD[1] - 0.02
    bluem = stage.paint("s096_bluem", "#3a78ff", rough=0.95)
    greym = stage.paint("s096_greym", "#9aa0a6", rough=0.95)
    whitem = stage.paint("s096_whitem", "#e8e2d2", rough=0.95)
    blackm = stage.paint("s096_blackm", "#1c1e24", rough=0.95)
    greenm = stage.glow("s096_greenm", "#3dff7a", 0.9, lights=False)
    goldm = stage.glow("s096_goldm", "#ffb347", 1.2, lights=False)
    _ball(stage, "s096_earth", (1.78, _y, 2.02), (0.30, 0.012, 0.30), bluem)
    _ball(stage, "s096_moon", (1.55, _y, 1.22), (0.42, 0.012, 0.13), greym)
    _ball(stage, "s096_pandahead", (1.34, _y, 1.94), (0.115, 0.012, 0.115), whitem)
    _ball(stage, "s096_earel", (1.25, _y, 2.04), (0.035, 0.012, 0.035), blackm)
    _ball(stage, "s096_earer", (1.43, _y, 2.04), (0.035, 0.012, 0.035), blackm)
    _ball(stage, "s096_epel", (1.30, _y - 0.004, 1.96), (0.022, 0.012, 0.028), blackm)
    _ball(stage, "s096_eper", (1.38, _y - 0.004, 1.96), (0.022, 0.012, 0.028), blackm)
    _ring = [(1.34 + 0.155 * math.cos(a), _y - 0.006, 1.94 + 0.155 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    _rcs, _rts = props._tube(_ring, 0.012, around=6)
    _helm = stage.shape("s096_helmetring", _rcs, _rts, material=stage.paint("s096_helmm", "#cfd8e2", rough=0.6))
    _helm.visible_shadow = False
    _curl = [(1.46 + 0.030 * math.cos(a), _y - 0.006, 1.84 + 0.030 * math.sin(a)) for a in np.linspace(0, 4.4, 14)]
    _ccs, _cts = props._tube(_curl, 0.009, around=6)
    kept["shoot"] = stage.shape("s096_shoot", _ccs, _cts, material=greenm)
    kept["shoot"].visible_shadow = False
    for i in range(7):  # dotted line panda -> pod
        u = i / 6.0
        _ball(stage, "s096_dot%d" % i, (1.47 - 0.06 * u, _y - 0.004, 1.88 - 0.42 * u), (0.014, 0.010, 0.014), blackm)
    _ball(stage, "s096_pod", (1.41, _y, 1.42), (0.075, 0.014, 0.10), greym)
    kept["beacon"] = _ball(stage, "s096_beacon", (1.41, _y - 0.008, 1.54), (0.014, 0.010, 0.014), goldm)
    for i, (sx, sz) in enumerate(((1.15, 2.25), (1.95, 2.3), (1.28, 1.45), (1.85, 1.55), (1.2, 1.75), (1.95, 1.85))):
        _ball(stage, "s096_star%d" % i, (sx, _y - 0.002, sz), (0.016, 0.010, 0.016), stage.paint("s096_starm", "#e8d98a", rough=0.9))
    # loose bottom corner flap that rattles in the draft
    flap = _ball(stage, "s096_flap", (1.20, _y - 0.01, 1.14), (0.065, 0.008, 0.055), whitem)
    kept["flap"] = flap
    # helmet shadow that sweeps across the Earth's side and leaves upward
    kept["shadow"] = _ball(stage, "s096_helmshadow", (1.15, _y - 0.03, 2.1), (0.16, 0.006, 0.19), stage.paint("s096_shadowm", "#0c0e12", rough=1.0))
    kept["redlamp"] = stage.lamp(at=(0.4, -1.2, 3.0), strength=0, colour="#ff2a1a", size=0.6, name="s096_red")
    kept["cyanlamp"] = stage.lamp(at=(2.6, -1.2, 2.2), strength=0, colour="#39e6ff", size=0.5, name="s096_cyan")


def act(t):
    return None  # insert shot: no Panda in frame


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        red_pulse = 0.5 + 0.5 * math.sin(2 * math.pi * f / 48.0)
        cyan_tick = 0.25 + 0.75 * (mf.bump(f, 92, 14) + mf.bump(f, 140, 14) + mf.bump(f, 188, 14) + mf.bump(f, 236, 14) + mf.bump(f, 284, 14) + mf.bump(f, 332, 14) + mf.bump(f, 380, 14))
        stage.lit(kept["redlamp"], 260.0 * red_pulse)
        stage.lit(kept["cyanlamp"], 140.0 * cyan_tick)
        stage.glows("s096_goldm", 0.8 + 2.2 * red_pulse)
        stage.glows("s096_greenm", 0.6 + 1.1 * fx.smooth(f, 380, 30))  # shoot shines at the end
    except Exception:
        pass
    gust = 0.6 + 0.4 * math.sin(f * 0.22)
    kept["flap"].rotation_euler = (0.35 * gust * math.sin(f * 1.9), 0.0, 0.15 * gust * math.cos(f * 1.6))  # loose corner rattles fiercely
    sw = fx.smooth(f, 252, 95)
    kept["shadow"].location = (1.15 + 1.05 * sw, BOARD[1] - 0.03, 2.1 - 0.55 * sw)  # sweeps off upward out of frame
    kept["shadow"].scale = (1.0, 1.0, 1.0 - 0.3 * sw)
