"""The drawings are born: brown paper, crayons, and one sneeze over a masterpiece.

S013. 50 mm medium close high over the crate top, the brown paper filling the lower
two-thirds like a stage, Pebble's paws and Pao's nose the players. Her paw lays the
paper flat, crayons roll into a fan, the gold lamp hums in the corner. She draws a blue
circle with a green patch inside it (Earth), then a bamboo stalk under a yellow sun,
lines sure and quick. Pao's nose slides in from the right; at f204 he sneezes over the
drawing; paper and crayons jump; the table shakes small and settles square on the
surviving drawing.

The drawings are drawn here by code (simple shapes on the paper quad): blue ring,
green patch, stalk lines, yellow sun disc. The sneeze shake is a small camera/table jolt.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets import valley_terrain as terrain

FRAMES = 300
SET = "ark_yard"
CUES = {"paper_flat": 0.0, "crayon_fan": 1.25, "earth_drawn": 4.0, "sneeze": 8.5}
STILLS = (0.5, 1.25, 3.0, 4.5, 7.0, 8.5, 9.5, 11.0, 12.4)

CRATE_TOP = np.array([-4.0, -1.0, 0.95])
PEBBLE_AT = (-3.45, -0.55, 0.55)
PAO_STAND = np.array([-4.9, -1.35, 0.5])
CAM_A = CRATE_TOP + np.array([0.9, -2.6, 2.0])
LOOK_A = CRATE_TOP + np.array([0.0, 0.3, -0.1])


def camera(t):
    """Locked overhead to f149; then a small tilt and settle as the sneeze shakes the
    table, ending square on the surviving drawing."""
    shake = 0.02 * mf.bump(t * 24.0, 204, 10) * math.sin(2 * math.pi * t * 6.0)
    tilt = 0.06 * fx.smooth(t, 9.0, 1.5)
    at = CAM_A + np.array([shake, 0.0, shake * 0.5])
    look = LOOK_A + np.array([0.0, tilt, -tilt])
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.5)


def _quad(stage, name, corners, material):
    obj = stage.shape(name, np.array(corners, float), np.array([[0, 1, 2], [0, 2, 3]]), material=material)
    obj.visible_shadow = False
    return obj


def dress(stage):
    kept = stage.kept
    # Crate table with brown paper on top.
    wood = stage.paint("s013_wood", "#7a5c3d", rough=0.9)
    stage.mottle(wood, "#5e4630", scale=2.5, detail=5, bump=0.15, sharp=0.45)
    _box = stage.shape("s013_crate", np.array([[-0.8, -0.55, 0], [0.8, -0.55, 0], [0.8, 0.55, 0], [-0.8, 0.55, 0],
                                               [-0.8, -0.55, 0.92], [0.8, -0.55, 0.92], [0.8, 0.55, 0.92], [-0.8, 0.55, 0.92]], float),
                       np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1],
                                 [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=wood)
    _box.location = (CRATE_TOP[0], CRATE_TOP[1], CRATE_TOP[2] - 0.92)
    paper_mat = stage.paint("s013_paper", "#8a6a45", rough=0.95)
    paper = _quad(stage, "s013_paper", [(-0.55, -0.38, 0.005), (0.55, -0.38, 0.005), (0.55, 0.38, 0.005), (-0.55, 0.38, 0.005)], paper_mat)
    paper.location = tuple(CRATE_TOP)
    kept["paper"] = paper
    kept["paper_home"] = tuple(CRATE_TOP)
    # The drawing, drawn by code: blue ring + green patch (Earth), stalk, yellow sun.
    blue = stage.paint("s013_blue", "#3a6fd8", rough=0.7)
    green = stage.paint("s013_green", "#57a84b", rough=0.7)
    yellow = stage.paint("s013_sun", "#e8b93b", rough=0.7)
    ring = []
    th = np.linspace(0, 2 * math.pi, 24, endpoint=False)
    for a in th:
        ring.append((0.20 * math.cos(a), 0.16 * math.sin(a), 0.0))
    earth = stage.shape("s013_earth", np.array(ring + [(0, 0, 0)], float),
                        np.array([[i, (i + 1) % 24, 24] for i in range(24)]), material=blue)
    earth.location = tuple(CRATE_TOP + np.array([-0.25, 0.05, 0.012]))
    earth.visible_shadow = False
    patch = stage.shape("s013_patch", np.array([[-0.07, -0.04, 0], [0.09, -0.02, 0], [0.05, 0.07, 0], [-0.04, 0.06, 0]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=green)
    patch.location = tuple(CRATE_TOP + np.array([-0.20, 0.03, 0.014]))
    patch.visible_shadow = False
    stalk_pts = [CRATE_TOP + np.array([0.28, -0.18, 0.012]), CRATE_TOP + np.array([0.30, 0.02, 0.012]),
                 CRATE_TOP + np.array([0.34, 0.20, 0.012])]
    stalk = stage.shape("s013_stalkdraw", np.array([[p[0] - 0.012, p[1], p[2]] for p in stalk_pts] +
                                                   [[p[0] + 0.012, p[1], p[2]] for p in stalk_pts], float),
                        np.array([[0, 3, 4], [0, 4, 1], [1, 4, 5], [1, 5, 2]]), material=green)
    stalk.visible_shadow = False
    sun = stage.shape("s013_sun", np.array([(0.11 * math.cos(a), 0.11 * math.sin(a), 0.0) for a in th] + [(0, 0, 0)], float),
                      np.array([[i, (i + 1) % 24, 24] for i in range(24)]), material=yellow)
    sun.location = tuple(CRATE_TOP + np.array([0.42, 0.22, 0.013]))
    sun.visible_shadow = False
    kept["drawing"] = [earth, patch, stalk, sun]
    # Crayons fanned at frame right.
    crayon_cols = ("#3a6fd8", "#57a84b", "#e8b93b", "#cc4033", "#7a4a8c")
    kept["crayons"] = []
    for i, col in enumerate(crayon_cols):
        cm = stage.paint("s013_cray%d" % i, col, rough=0.7)
        cr = stage.shape("s013_cray%d" % i, np.array([[0, 0, 0], [0.016, 0, 0], [0.008, 0.17, 0.008], [-0.008, 0.17, 0.008]], float),
                         np.array([[0, 1, 2], [0, 2, 3]]), material=cm)
        cr.location = tuple(CRATE_TOP + np.array([0.62, -0.28 + 0.055 * i, 0.02]))
        cr.rotation_euler = (math.radians(88.0), 0.0, math.radians(-18.0 + 7.0 * i))
        cr.visible_shadow = False
        kept["crayons"].append(cr)
    # Gold lamp in the corner.
    lamp_at = CRATE_TOP + np.array([0.72, 0.42, 0.0])
    post = stage.shape("s013_lamppost", np.array([[0, 0, 0], [0.04, 0, 0], [0.02, 0, 0.34], [-0.02, 0, 0.34]], float),
                       np.array([[0, 1, 2], [0, 2, 3]]), material=stage.paint("s013_dark", "#4a3a28", rough=0.9))
    post.location = tuple(lamp_at)
    shade = stage.shape("s013_shade", np.array([[0.13, 0, 0], [0, 0.13, 0], [-0.13, 0, 0], [0, -0.13, 0], [0.04, 0, 0.11], [0, 0.04, 0.11], [-0.04, 0, 0.11], [0, -0.04, 0.11]], float),
                        np.array([[0, 1, 4], [1, 2, 5], [2, 3, 6], [3, 0, 7], [4, 5, 6], [4, 6, 7]]),
                        material=stage.glow("s013_shade_g", world.GOLD, 2.2, lights=False))
    shade.location = tuple(lamp_at + np.array([0.0, 0.0, 0.36]))
    shade.visible_shadow = False
    stage.lamp(at=tuple(lamp_at + np.array([0.0, 0.0, 0.32])), strength=20, colour=world.GOLD, size=0.12, name="s013_lamp")
    # Pebble at the crate, paw working.
    stage.paint("pebble_navy", "#22304f", rough=0.9)
    stage.paint("pebble_white", "#eceae4", rough=0.9)
    stage.paint("pebble_orange", "#f2a633", rough=0.8)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("pebble_crayon", "#cc4033", rough=0.7)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=185.0)
    kept["pebble"] = pebble


def act(t):
    """Nose slides in from frame right (f132); watches the drawing; big sneeze at f204:
    head whips, ears fly, whole body jolts; then peeks at the surviving drawing."""
    f = t * 24.0
    slide = fx.smooth(f, 126, 26)
    base = PAO_STAND + np.array([1.5 * (1.0 - slide), 0.0, 0.0])
    pose = dict(moves.alive(t, seed=13), at=tuple(base), heading=120.0 - 45.0 * slide)
    pose = moves.look_at(pose, tuple(CRATE_TOP + np.array([0.1, 0.1, 0.05])), head=0.5)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * slide
    pose["eyes"] = mf.lids(0.4 * slide, 0.05)
    # The sneeze: inhale swell, whip, ears fly, mouth gapes.
    inhale = mf.bump(f, 196, 12)
    sneeze = mf.bump(f, 208, 14)
    if inhale > 0.01:
        pose["breath"] = pose.get("breath", 0.0) + 0.9 * inhale
        pose["plump"] = pose.get("plump", 0.0) + 0.10 * inhale
        pose["head_nod"] = pose.get("head_nod", 0.0) - 8.0 * inhale
    if sneeze > 0.01:
        pose["head_nod"] = pose.get("head_nod", 0.0) + 22.0 * sneeze
        pose["mouth"] = max(pose.get("mouth", 0.0), 0.85 * sneeze)
        pose["ears"] = tuple((e[0] - 26.0 * sneeze, e[1] - 18.0 * sneeze) for e in pose.get("ears", ((0, 0), (0, 0))))
        pose["squash"] = pose.get("squash", 0.0) - 0.05 * sneeze
        pose["eyes"] = mf.lids(1.0, 0.0)
    peek = fx.smooth(f, 224, 16)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 6.0 * peek
    pose["eyes"] = mf.lids(max(pose.get("eyes", ((0.3, 0), (0.3, 0)))[0][0] * (1.0 - peek), 0.25 * peek), 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    # Pebble's paw works: drawing strokes (lean bob) until the sneeze, then she steadies.
    work = 1.0 - fx.smooth(f, 204, 8)
    pebble.tick(t, head_yaw=6.0 * work * math.sin(2 * math.pi * t * 1.4),
                lean=5.0 * work + 1.0, bob=0.005 * math.sin(2 * math.pi * t / 2.2))
    # Paper and crayons jump at the sneeze (f204) and settle.
    paper = kept["paper"]
    home = np.array(kept["paper_home"])
    jump = mf.bump(f, 206, 6)
    paper.location = tuple(home + np.array([0.03 * jump, 0.02 * jump, 0.05 * jump]))
    for obj in kept["drawing"]:
        obj.location = tuple(np.array(obj.location) + np.array([0.0, 0.0, 0.0])) if False else obj.location
    for cr in kept["crayons"]:
        cr.location = tuple(np.array(cr.location) + np.array([0.0, 0.0, 0.0]))
    # Crayons scatter slightly after the sneeze.
    scatter = fx.smooth(f, 206, 12)
    for i, cr in enumerate(kept["crayons"]):
        base = cr.location
        cr.location = (base[0] + 0.05 * scatter * math.sin(i * 2.3), base[1] + 0.04 * scatter * math.cos(i * 1.9), base[2])
