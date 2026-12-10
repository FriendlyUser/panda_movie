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
CUES = {"paper_flat": 0.5, "crayon_fan": 1.25, "earth_drawn": 4.0, "nose_dip": 7.5, "crayon_sneeze": 11.0}
STILLS = (0.5, 1.25, 3.0, 4.5, 7.0, 8.5, 9.5, 11.0, 12.4)

CRATE_TOP = np.array([-4.0, -1.0, 0.95])
PEBBLE_AT = (-3.35, -0.35, 0.55)
PAO_STAND = CRATE_TOP + np.array([0.95, 0.25, -0.45])
CAM_A = CRATE_TOP + np.array([1.05, -2.5, 1.9])
LOOK_A = CRATE_TOP + np.array([0.0, 0.15, 0.02])


def camera(t):
    """Locked overhead to f149; then a small tilt and settle as the sneeze shakes the
    table, ending square on the surviving drawing."""
    shake = 0.02 * mf.bump(t * 24.0, 264, 10) * math.sin(2 * math.pi * t * 6.0)
    tilt = 0.06 * fx.smooth(t, 9.0, 1.5)
    at = CAM_A + np.array([shake, 0.0, shake * 0.5])
    look = LOOK_A + np.array([0.0, tilt, -tilt])
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.35)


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
                 CRATE_TOP + np.array([0.33, 0.10, 0.012])]
    stalk = stage.shape("s013_stalkdraw", np.array([[p[0] - 0.012, p[1], p[2]] for p in stalk_pts] +
                                                   [[p[0] + 0.012, p[1], p[2]] for p in stalk_pts], float),
                        np.array([[0, 3, 4], [0, 4, 1], [1, 4, 5], [1, 5, 2]]), material=green)
    stalk.visible_shadow = False
    sun = stage.shape("s013_sun", np.array([(0.09 * math.cos(a), 0.09 * math.sin(a), 0.0) for a in th] + [(0, 0, 0)], float),
                      np.array([[i, (i + 1) % 24, 24] for i in range(24)]), material=yellow)
    sun.location = tuple(CRATE_TOP + np.array([0.16, 0.22, 0.013]))
    sun.visible_shadow = False
    kept["drawing"] = [earth, patch, stalk, sun]
    kept["drawing_homes"] = [tuple(o.location) for o in kept["drawing"]]
    # Crayons fanned at frame right.
    crayon_cols = ("#3a6fd8", "#57a84b", "#e8b93b", "#ffb347", "#cfc8b4")
    kept["crayons"] = []
    for i, col in enumerate(crayon_cols):
        cm = stage.paint("s013_cray%d" % i, col, rough=0.7)
        cr = stage.shape("s013_cray%d" % i, np.array([[0, 0, 0], [0.016, 0, 0], [0.008, 0.17, 0.008], [-0.008, 0.17, 0.008]], float),
                         np.array([[0, 1, 2], [0, 2, 3]]), material=cm)
        cr.location = tuple(CRATE_TOP + np.array([0.62, -0.28 + 0.055 * i, 0.02]))
        cr.rotation_euler = (0.0, 0.0, math.radians(-62.0 + 9.0 * i))
        cr.visible_shadow = False
        kept["crayons"].append(cr)
    kept["crayon_homes"] = [tuple(c.location) for c in kept["crayons"]]
    kept["sneeze_burst"] = fx.burst(90, 70, tuple(CRATE_TOP + np.array([0.45, 0.05, 0.10])), speed=0.9, up=0.5,
                                     spread=0.18, size=(0.015, 0.05), life=(0.6, 1.6))
    # Faint amber dusting the sneeze leaves on the paper (scales in at f268 in tick).
    _ov = stage.shape("s013_dustov", np.array([(-0.55, -0.38, 0.0), (0.55, -0.38, 0.0), (0.55, 0.38, 0.0), (-0.55, 0.38, 0.0)], float),
                      np.array([[0, 1, 2], [0, 2, 3]]),
                      material=props._chalky(stage.paint("s013_dustov", "#e8b93b", rough=1.0), "#e8b93b", see=0.30, soft=True))
    _ov.location = tuple(CRATE_TOP + np.array([0.0, 0.0, 0.017]))
    _ov.visible_shadow = False
    _ov.scale = (0.001, 0.001, 1.0)
    kept["dustov"] = _ov
    kept["sneeze_mat"] = props._chalky(stage.paint("s013_sneeze", "#e8b93b", rough=1.0), "#e8b93b", see=0.45, soft=True)
    # Gold lamp in the corner.
    lamp_at = CRATE_TOP + np.array([-0.78, 0.48, 0.0])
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
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    stage.paint("pebble_eye", "#0d0d0f", rough=0.35)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=-50.0)
    for _k, _o in pebble.things.items():
        if _k.split(".")[0] == "tweezers":
            _o.hide_render = _o.hide_viewport = True  # tweezers clip Pao's chest in the sneeze beat
    kept["pebble"] = pebble


def act(t):
    """Nose slides in from frame right (f132); watches the drawing; big sneeze at f204:
    head whips, ears fly, whole body jolts; then peeks at the surviving drawing."""
    f = t * 24.0
    slide = fx.smooth(f, 132, 48)
    base = PAO_STAND + np.array([1.5 * (1.0 - slide), -0.25 * (1.0 - slide), 0.0])
    pose = dict(moves.alive(t, seed=13), at=tuple(base), heading=-65.0)
    pose = moves.look_at(pose, tuple(CRATE_TOP + np.array([0.1, 0.1, 0.05])), head=0.5)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * slide
    # Drawing reveal: Earth f60-f96, then bamboo+sun strokes f96-f131 (scale in tick via kept scales).
    pose["eyes"] = mf.lids(0.4 * slide, 0.05)
    # The sneeze: inhale swell, whip, ears fly, mouth gapes.
    inhale = mf.bump(f, 248, 14)
    sneeze = mf.bump(f, 264, 16)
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
    peek = fx.smooth(f, 276, 16)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 6.0 * peek
    pose["eyes"] = mf.lids(max(pose.get("eyes", ((0.3, 0), (0.3, 0)))[0][0] * (1.0 - peek), 0.25 * peek), 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    # Pebble's paw works: drawing strokes (lean bob) until the sneeze, then she steadies.
    work = 1.0 - fx.smooth(f, 256, 8)
    _shield = fx.smooth(f, 256, 8) * (1.0 - fx.smooth(f, 292, 10))
    pebble.tick(t, head_yaw=6.0 * work * math.sin(2 * math.pi * t * 1.4),
                lean=5.0 * work + 1.0, bob=0.005 * math.sin(2 * math.pi * t / 2.2),
                arm_l_swing=45.0 * _shield, arm_r_swing=20.0 * _shield)
    _ov = kept.get("dustov")
    if _ov is not None:
        _k = max(0.001, fx.smooth(f, 268, 20))
        _ov.scale = (_k, _k, 1.0)
    # Paper, drawing and crayons jump together at the sneeze (f264) from stored homes.
    paper = kept["paper"]
    home = np.array(kept["paper_home"])
    jump = mf.bump(f, 264, 8)
    off = np.array([0.03 * jump, 0.02 * jump, 0.05 * jump])
    paper.location = tuple(home + off)
    # Drawing reveal: Earth in f60-f96, bamboo+sun strokes f96-f131 (pure functions of f).
    _ke = max(0.001, fx.smooth(f, 60, 36))
    _kr = max(0.001, fx.smooth(f, 96, 35))
    _centre = CRATE_TOP + np.array([0.31, 0.01, 0.012])
    for _j, (obj, dhome) in enumerate(zip(kept["drawing"], kept.get("drawing_homes", []))):
        _k = _ke if _j < 2 else _kr
        obj.scale = (_k, _k, 1.0)
        if _j == 2:  # stalk verts are world-baked: shrink toward its centre via location
            obj.location = tuple(np.array(dhome) + off + _centre * (1.0 - _k))
        else:
            obj.location = tuple(np.array(dhome) + off)
    scatter = fx.smooth(f, 264, 12)
    fan = 0.12 * (1.0 - fx.smooth(f, 30, 20))
    for i, cr in enumerate(kept["crayons"]):
        ch = np.array(kept["crayon_homes"][i])
        cr.location = tuple(ch + off + np.array([fan + 0.05 * scatter * math.sin(i * 2.3), 0.04 * scatter * math.cos(i * 1.9), 0.0]))
    # Amber crayon-dust bloom at the sneeze.
    dt = t - 264 / 24.0
    burst = kept.get("sneeze_burst")
    if burst is not None:
        places, there = fx.fly(burst, dt, pull=fx.EARTH, floor=CRATE_TOP[2])
        if np.any(there):
            thing = props._motes(stage, "s013_sneeze", places[there], fx.fade(burst, dt)[there],
                                 material=kept["sneeze_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s013_sneeze", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["sneeze_mat"])
            stage.hide(thing, True)
