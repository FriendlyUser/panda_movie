"""G-force, and Kibo's two saves.

S019. 50 mm close on Pao's face pressed back by acceleration, tray edge lower right with
Pebble's crayon box on it. The box slides and rattles, a cyan crayon spins off the edge;
Kibo's paw snaps out from frame right, hooks the box back, plucks the crayon from the
air; Pao peeks one eye open and gives a shaky grateful nod.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 210
SET = "ark_cabin"
CUES = {"g_force_push": 0.000, "box_slides": 2.000, "kibo_catch": 4.000, "crayon_caught": 6.000}
STILLS = (0.00, 2.00, 4.00, 6.00, 8.50)

PAO_AT = (0.0, 1.05, 0.55)
KIBO_AT = (1.10, 0.58, 0.30)
BOX_HOME = np.array([0.58, 0.38, 1.02])
CAM_A = np.array([0.75, -1.7, 1.55])
LOOK_A = np.array([0.05, 0.9, 1.25])


def camera(t):
    """Locked tight to f49; handheld shudder f50-149 matching the rocket; settles a
    little f150+ though never fully still."""
    f = t * 24.0
    shud = fx.smooth(f, 50, 20) * (1.0 - 0.65 * fx.smooth(f, 150, 30))
    dx = 0.035 * shud * math.sin(f * 5.3)
    dz = 0.03 * shud * math.sin(f * 7.1 + 1.0)
    return dict(at=(CAM_A[0] + dx, CAM_A[1], CAM_A[2] + dz), look=tuple(LOOK_A), lens=50.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    seat_mat = stage.paint("s019_seat", "#566774", rough=0.85)
    _box(stage, "s019_seatbase", np.array([0.0, 1.18, 0.32]), (0.66, 0.6, 0.55), seat_mat)
    _box(stage, "s019_seatback", np.array([0.0, 1.42, 0.95]), (0.66, 0.16, 1.05), seat_mat)
    # Tray table in front of Pao (lower right of frame).
    _box(stage, "s019_tray", np.array([0.38, 0.36, 0.95]), (0.95, 0.55, 0.05),
         stage.paint("s019_traym", "#6d737c", rough=0.5, metal=0.7))
    _box(stage, "s019_trayleg", np.array([0.38, 0.42, 0.55]), (0.08, 0.08, 0.8),
         stage.paint("s019_legm", "#5a6068", rough=0.55, metal=0.7))
    # Crayon box (built at origin, slid in tick) + crayons inside + the stray cyan one.
    box_mat = stage.paint("s019_crayonbox", "#8c6842", rough=0.85)
    cbox = stage.shape("s019_cbox", np.array([[-0.17, -0.12, 0], [0.17, -0.12, 0], [0.17, 0.12, 0], [-0.17, 0.12, 0],
                                              [-0.15, -0.10, 0.13], [0.15, -0.10, 0.13], [0.15, 0.10, 0.13], [-0.15, 0.10, 0.13]], float),
                       np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1],
                                 [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=box_mat)
    cbox.visible_shadow = False
    kept["cbox"] = cbox
    kept["crayons"] = []
    for i, col in enumerate(("#3a6fd8", "#57a84b", "#e8b93b", "#ffb347", "#cfc8b4")):
        cr = stage.shape("s019_cray%d" % i, np.array([[-0.012, -0.012, 0], [0.012, -0.012, 0], [0.012, 0.012, 0], [-0.012, 0.012, 0],
                                                      [-0.012, -0.012, 0.16], [0.012, -0.012, 0.16], [0.012, 0.012, 0.16], [-0.012, 0.012, 0.16]], float),
                         np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1],
                                   [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]),
                         material=stage.paint("s019_cray%d" % i, col, rough=0.7))
        cr.visible_shadow = False
        kept["crayons"].append(cr)
    stray = stage.shape("s019_stray", np.array([[-0.012, -0.012, 0], [0.012, -0.012, 0], [0.012, 0.012, 0], [-0.012, 0.012, 0],
                                                 [-0.012, -0.012, 0.16], [0.012, -0.012, 0.16], [0.012, 0.012, 0.16], [-0.012, 0.012, 0.16]], float),
                        np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1],
                                  [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]),
                        material=stage.paint("s019_straym", "#7fe8ff", rough=0.6))
    stray.visible_shadow = False
    kept["stray"] = stray
    # Kibo at frame right, mostly paw.
    stage.paint("kibo_charcoal", "#33353a", rough=0.9)
    stage.paint("kibo_pale", "#b8b4a8", rough=0.85)
    stage.paint("kibo_harness", "#bf7333", rough=0.8)
    stage.paint("kibo_steel", "#8c8f94", rough=0.35, metal=0.85)
    kibo = keepers.bring(stage, "kibo")
    kibo.place(at=KIBO_AT, heading=-55.0)
    kept["kibo"] = kibo
    # Pebble's crayon-on-tray neighbour: tray lip stop.
    _box(stage, "s019_lip", np.array([-0.08, 0.38, 1.02]), (0.05, 0.55, 0.14),
         stage.paint("s019_lipm", "#6d737c", rough=0.5, metal=0.7))


def act(t):
    """Face pressed by G: cheeks plump, eyes slits, ears pinned; one eye peeks open late
    with a shaky grateful nod."""
    f = t * 24.0
    base = moves.alive(t, seed=19)
    sit = dict(mf.sitting(), yaw=0.0)
    for k in ("crouch", "plump", "foot_l", "foot_r"):
        base[k] = sit[k]
    pose = dict(base, at=PAO_AT, heading=0.0)
    g = fx.smooth(f, 0, 20) * (1.0 - 0.35 * fx.smooth(f, 150, 30))
    pose["plump"] = pose.get("plump", 0.0) + 0.22 * g
    pose["head_nod"] = pose.get("head_nod", 0.0) - 16.0 * g + 5.0 * g * math.sin(2 * math.pi * t / 0.7)
    pose["crouch"] = pose.get("crouch", 0.0) + 6.0 * g
    pose["arm_l"] = mf.arm(20.0 * g + 6.0, 30.0 * g + 8.0, 14.0, 14.0)
    pose["arm_r"] = mf.arm(20.0 * g + 6.0, 30.0 * g + 8.0, 14.0, 14.0)
    peek = fx.smooth(f, 168, 16)
    pose["eyes"] = mf.lids(0.85 - 0.50 * peek, 0.15)  # upper lid DOWN = squeezed; peek opens it late
    if peek > 0.01:
        pose["head_nod"] = pose.get("head_nod", 0.0) + 5.0 * peek * math.sin(2 * math.pi * (f - 168) / 14.0)
    pose["mouth"] = 0.25 * g
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    kibo = kept["kibo"]
    catch1 = fx.smooth(f, 84, 4) * (1.0 - fx.smooth(f, 112, 10))
    catch2 = fx.smooth(f, 126, 4) * (1.0 - fx.smooth(f, 154, 10))
    kibo.tick(t, head_yaw=-24.0 * max(catch1, catch2), lean=6.0 * max(catch1, catch2),
              bob=0.006 * math.sin(2 * math.pi * t / 2.9),
              arm_r_swing=52.0 * catch1 + 44.0 * catch2, arm_l_swing=12.0 * catch1)  # positive = forward, reaching to the tray
    # Crayon box: rattles, slides left f42-83, hooked back by Kibo f84-110, then still.
    slide = fx.smooth(f, 42, 41)
    hook = fx.smooth(f, 84, 16)  # stays hooked back (no decay slide-back)
    rattle = 0.008 * math.sin(f * 2.7) * fx.smooth(f, 42, 10) * (1.0 - fx.smooth(f, 120, 16))
    bx = BOX_HOME[0] - 0.38 * slide + 0.20 * hook  # limited slide: box stays within paw reach
    bz = BOX_HOME[2] + abs(rattle)
    cbox = kept["cbox"]
    cbox.location = (bx, BOX_HOME[1], bz)
    cbox.rotation_euler = (0.0, 0.0, 0.06 * math.sin(f * 1.9) * (1.0 - hook))
    for i, cr in enumerate(kept["crayons"]):
        cr.location = (bx - 0.09 + 0.045 * i + 0.01 * math.sin(f * 3.1 + i * 2.0),
                       BOX_HOME[1] + 0.03 * math.sin(f * 2.3 + i),
                       bz + 0.05 + 0.006 * math.sin(f * 3.7 + i * 1.7))
        cr.rotation_euler = (0.0, 0.0, 0.4 * math.sin(f * 0.8 + i))
    # Stray cyan crayon: spins off the edge f83-126, caught and tucked back f126-154.
    stray = kept["stray"]
    edge = np.array([bx + 0.42, 0.12, bz + 0.28])  # spins off the RIGHT edge toward Kibo, camera-side
    paw = np.array([0.66, 0.22, 1.32])  # in the open gap clear of Kibo's torso: catch reads at f144
    home_in = np.array([bx - 0.06, BOX_HOME[1], bz + 0.05])  # left-of-centre slot, camera-lit at 8.50 s
    if f < 83:
        stray.location = tuple(home_in + np.array([0.02 * math.sin(f * 2.0), 0.0, 0.0]))
        stray.rotation_euler = (0.0, 0.0, 0.3)
    elif f < 126:
        k = (f - 83) / 43.0
        pos = edge * (1.0 - k) + paw * k + np.array([0.0, -0.18 * math.sin(math.pi * k), 0.35 * math.sin(math.pi * k)])  # arcs camera-side, clear of Kibo's torso
        stray.location = tuple(pos)
        stray.rotation_euler = (f * 0.35, 0.0, f * 0.22)
    else:
        k = fx.smooth(f, 144, 20)  # held at the paw through the f144 cue, then tucked back
        pos = paw * (1.0 - k) + home_in * k
        stray.location = tuple(pos)
        stray.rotation_euler = (0.0, 0.0, 0.3 * (1.0 - k))
