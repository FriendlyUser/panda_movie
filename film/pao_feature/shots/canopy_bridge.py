"""The bridge is earned: one plank short of safe.

S028. 28 mm high and slightly wide from the half-built loft deck at 43 m: planks, rope
and tool lashings foreground, canopy chasm below, Kibo crouched at the far anchor of a
fresh rope bridge. She pulls the last knot tight with teeth and paws, thumps a plank
true, waves Pao across; mid-span an unlashed new plank slips and plunges; he windmills,
crosses half-running, and Kibo catches his paw - forehead bump, laughing.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 300
SET = "dome"
CUES = {"knot_pulled": 1.000, "kibo_waves": 4.500, "plank_falls": 8.500, "safe_landing": 12.000}
STILLS = (1.00, 4.50, 8.50, 12.40)

NEAR = np.array([6.0, 0.0, 30.0])
FAR = np.array([17.0, 1.5, 33.0])
CAM_A = np.array([5.0, -8.0, 33.0])  # close on the bridge span: Pao large, Kibo at far anchor in frame
LOOK_A = np.array([12.0, 1.0, 31.0])


def _bridge_pt(u):
    p = NEAR * (1.0 - u) + FAR * u
    p[2] -= 0.9 * math.sin(math.pi * u)
    return p


def camera(t):
    """Gently swaying with the deck; tilt down to the chasm when the plank falls,
    then back up to Pao at the far side."""
    f = t * 24.0
    dip = fx.smooth(f, 180, 24) * (1.0 - fx.smooth(f, 250, 30))
    at = CAM_A + np.array([0.18 * math.sin(t * 0.6), 0.10 * math.sin(t * 0.8 + 1.0), 0.10 * math.sin(t * 0.5)])
    look = LOOK_A + np.array([0.0, 0.0, -1.5 * dip])
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    stage.sky("#b8cce8", 1.0)
    stage.sun(at=(0.35, -0.25, 0.85), strength=4.0, colour=world.SUNLIGHT, soft=1.2, name="s028_sun")
    stage.paint("tree_bark", "#7a6248", rough=0.95)
    # Near platform: deck planks + rope coils + a wrench, foreground bottom.
    plank_mat = stage.paint("s028_plank", "#9a7a52", rough=0.9)
    for i in range(5):
        _box(stage, "s028_deck%d" % i, np.array([3.4 + 0.62 * i, -2.6, 29.55]), (0.55, 2.2, 0.12), plank_mat)
    rope_mat = stage.paint("s028_rope", "#a68a5c", rough=1.0)
    for i, p in enumerate(((4.2, -2.2, 29.75), (5.6, -3.1, 29.75))):
        _cs, _ts = props._tube([(p[0] + 0.38 * math.cos(a), p[1] + 0.38 * math.sin(a), p[2]) for a in np.linspace(0, 2 * math.pi, 17)], 0.07, around=6)
        stage.shape("s028_coil%d" % i, _cs, _ts, material=rope_mat)
    _box(stage, "s028_wrench", np.array([5.1, -2.0, 29.68]), (0.3, 0.07, 0.04),
         stage.paint("s028_wrenchm", "#9a9da2", rough=0.35, metal=0.85))
    # Bridge ropes (two sagging hand lines) + planks along the sag curve.
    for side in (-0.55, 0.55):
        pts = [tuple(_bridge_pt(u / 12.0) + np.array([0.0, side, 0.95])) for u in range(13)]
        _cs, _ts = props._tube(pts, 0.045, around=6)
        stage.shape("s028_rope%d" % int(side * 10), _cs, _ts, material=rope_mat)
        pts2 = [tuple(_bridge_pt(u / 12.0) + np.array([0.0, side, -0.12])) for u in range(13)]
        _cs, _ts = props._tube(pts2, 0.04, around=6)
        stage.shape("s028_ropeb%d" % int(side * 10), _cs, _ts, material=rope_mat)
    kept["planks"] = []
    for i in range(11):
        u = 0.06 + 0.088 * i
        pl = _box(stage, "s028_plank%d" % i, (0.0, 0.0, 0.0), (0.62, 1.25, 0.09), plank_mat) if False else None
        # _box bakes centre: build at origin then place via location (no double translation)
        pl = stage.shape("s028_plank%d" % i, np.array([[-0.31, -0.62, -0.045], [0.31, -0.62, -0.045], [0.31, 0.62, -0.045], [-0.31, 0.62, -0.045], [-0.31, -0.62, 0.045], [0.31, -0.62, 0.045], [0.31, 0.62, 0.045], [-0.31, 0.62, 0.045]], float),
                         np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=plank_mat)
        p = _bridge_pt(u)
        pl.location = tuple(p)
        pl.rotation_euler = (0.0, math.atan2(FAR[2] - NEAR[2], FAR[0] - NEAR[0]) - 0.55 * math.cos(math.pi * u), 0.0)
        pl.visible_shadow = False
        kept["planks"].append((pl, u, tuple(p), pl.rotation_euler.y))
    # Kibo crouched at the far anchor.
    for nm, col in (("kibo_charcoal", "#33353a"), ("kibo_pale", "#b8b4a8"), ("kibo_harness", "#bf7333"), ("kibo_steel", "#8c8f94")):
        stage.paint(nm, col, rough=0.85)
    kibo = keepers.bring(stage, "kibo")
    kibo.place(at=(17.3, 1.2, 32.6), heading=-80.0)
    kept["kibo"] = kibo
    # Canopy tops far below (dark green masses in the chasm).
    leaf_mat = stage.paint("s028_canopy", "#4c7a3f", rough=1.0)
    kept["canopy"] = []
    for i, p in enumerate(((12.0, -4.0, 18.0), (8.0, 5.0, 16.0), (18.0, -3.0, 20.0))):
        c = stage.shape("s028_canopy%d" % i, np.array([(3.5 * math.cos(a), 3.0 * math.sin(a) * math.sin(ph), 2.2 * math.cos(ph)) for ph in (0.5, 1.2, 1.9) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], float),
                        np.array([[0, 1, 2]]), material=leaf_mat)
        c.location = p
        c.visible_shadow = False
        kept["canopy"].append(c)


def act(t):
    """Waits on the near platform, steps out windmilling as the plank slips, then
    half-runs the rest; forehead bump at the far side."""
    f = t * 24.0
    cross = fx.smooth(f, 144, 130)
    p = _bridge_pt(0.04 + 0.94 * cross)
    pose = dict(moves.alive(t, seed=28), at=tuple(p + np.array([0.0, 0.0, 0.05])), heading=82.0)
    wind = fx.smooth(f, 144, 16) * (1.0 - fx.smooth(f, 228, 20))
    if wind > 0.01:
        alt = math.sin(2 * math.pi * (f - 144) / 13.0)
        pose["arm_l"] = mf.arm(70.0 * wind + 40.0 * alt * wind + 6.0, 40.0 * wind + 10.0, 24.0, 14.0)
        pose["arm_r"] = mf.arm(70.0 * wind - 40.0 * alt * wind + 6.0, 40.0 * wind + 10.0, 24.0, 14.0)
        pose["crouch"] = pose.get("crouch", 0.0) + 8.0 * wind
        pose["head_nod"] = pose.get("head_nod", 0.0) + 12.0 * math.sin(2 * math.pi * (f - 144) / 26.0) * wind
    bump = mf.bump(f, 288, 14)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * bump
    pose["mouth"] = max(pose.get("mouth", 0.0), 0.6 * mf.bump(f, 292, 18))
    pose["eyes"] = mf.lids(0.15, 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Kibo: knot-pulling head-down f0-59, plank thump + wave f60-143, catch + bump f228+.
    knot = fx.smooth(f, 0, 12) * (1.0 - fx.smooth(f, 54, 12))
    wave = fx.smooth(f, 100, 14) * (1.0 - fx.smooth(f, 228, 16))
    catch_k = fx.smooth(f, 228, 18)
    kibo = kept["kibo"]
    kibo.tick(t, head_yaw=14.0 * knot * math.sin(f * 1.1) - 18.0 * catch_k, lean=16.0 * knot - 6.0 * catch_k + 8.0 * mf.bump(f, 288, 12),
              bob=0.006 * math.sin(2 * math.pi * t / 2.8),
              arm_r_swing=48.0 * knot + 30.0 * wave + 62.0 * catch_k, arm_l_swing=34.0 * knot + 18.0 * wave)
    # Planks ride the sway; #5 is unlashed and plunges at f204.
    sway = 0.10 * math.sin(2 * math.pi * t / 2.6)
    for i, (pl, u, home, ry) in enumerate(kept["planks"]):
        if i == 5 and f > 204:
            k = (f - 204) / 70.0
            pl.location = (home[0] + 0.8 * k, home[1] + 0.4 * k, home[2] - 16.0 * k * k)
            pl.rotation_euler = (k * 2.2, ry + k * 1.4, k * 0.8)
        else:
            pl.location = (home[0], home[1], home[2] + sway * math.sin(math.pi * u))
            pl.rotation_euler = (0.0, ry, 0.05 * sway * math.sin(math.pi * u))
