"""Plan under alarms: insert square on Pebble's crayon plan pinned to the airlock locker - panda in bubble helmet clutching the shoot, dotted line to the pod, blue Earth, grey Moon; red wash, cyan ticks, corner rattling, helmet shadow sweeping out.

S096. Locked insert 50mm dead square (airlock set; plan built as crayon
shapes on the board, own red/cyan pulse lamps)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, pictures, props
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
    """Locked off, dead square on the plan (closer: art fills ~2/3 frame height)."""
    return dict(at=(1.55, -1.55, 1.70), look=tuple(BOARD), lens=50.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    try:
        pic = stage.picture("s096_plan", pictures.made("plan"), at=tuple(BOARD + np.array([0.0, -0.03, 0.0])), wide=0.95, glows=0.05)  # the real crayon plan (pictures.py), upright facing -y
        pic.visible_shadow = False
    except Exception:
        pic = None
    kept["planpic"] = pic
    kept["pic_rest"] = pic.rotation_euler.copy() if pic is not None else None
    kept["flap"] = None  # corner flutter rides the picture itself (rotation rattle in tick)
    caster = _ball(stage, "s096_caster", (1.15, 0.35, 2.55), (0.16, 0.10, 0.19), stage.paint("s096_castm", "#101216", rough=1.0))  # unseen helmet-shaped shadow caster
    try:
        caster.visible_camera = False
    except Exception:
        pass
    caster.visible_shadow = True
    kept["caster"] = caster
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
    except Exception:
        pass
    gust = 0.6 + 0.4 * math.sin(f * 0.22)
    _pic = kept.get("planpic")
    if _pic is not None and kept.get("pic_rest") is not None:  # absolute from cached rest (no cumulative drift)
        try:
            _r0 = kept["pic_rest"]
            _pic.rotation_euler = (_r0.x + 0.02 * gust * math.sin(f * 1.9), _r0.y, _r0.z + 0.012 * gust * math.cos(f * 1.6))
        except Exception:
            pass
    sw = fx.smooth(f, 252, 95)
    _cs = 0.001 if f < 252 else 1.0  # off-beam (no shadow) until the sweep cue
    kept["caster"].scale = (_cs, _cs, _cs)
    kept["caster"].location = (1.10 + 0.50 * sw, 0.35, 1.95 + 0.50 * sw)  # ON the redlamp->Earth ray: cast shadow sweeps Earth's side upward by f347
