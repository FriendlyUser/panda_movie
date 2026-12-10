"""Six drawings on the plank wall: the keepers draw themselves into the family.

S030. 40 mm medium close on the loft's plank wall in afternoon light. Five drawings
already pinned; Pebble stands on a low stool at frame right finishing the last joined
hand of the sixth - the six of them hand in hand with tiny Pao at the end - holds it
to the light, blows a crumb off, climbs and pins it beside the others, smoothing the
corner. Pao's ears peek over the bottom edge; the lantern's gold touches the wall.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 360
SET = "loft"
CUES = {"last_hand_drawn": 1.250, "paper_lifted": 5.250, "pin_pressed": 9.000, "wall_complete": 14.250}
STILLS = (1.25, 5.25, 9.00, 14.25, 14.90)

CAM_A = np.array([-2.6, -1.6, 2.0])  # west + pulled back: wall centre-left, Pebble right, Pao peeking low-left
LOOK_A = np.array([2.2, 0.7, 1.15])
WALL_X = 2.45


def camera(t):
    """Locked off with a slow push toward the finished wall."""
    k = fx.smooth(t, 0.0, 14.5)
    at = CAM_A + np.array([0.55 * k, 0.25 * k, -0.05 * k])
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=40.0, blur=0.5)


def _figure(stage, name, cx, cz, h, material, flip=False):
    """A crayon stick figure (head circle + body/limb strokes) on the paper plane x=WALL_X."""
    parts = []
    circ = [(cx + 0.16 * math.cos(a), WALL_X - 0.02, cz + h + 0.16 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
    _cs, _ts = props._tube(circ, 0.018, around=5)
    parts.append(stage.shape(name + "_head", _cs, _ts, material=material))
    strokes = [((cx, WALL_X - 0.02, cz + h), (cx, WALL_X - 0.02, cz + 0.45 * h)),
               ((cx, WALL_X - 0.02, cz + 0.45 * h), (cx - 0.4 * h, WALL_X - 0.02, cz + 0.05 * h)),
               ((cx, WALL_X - 0.02, cz + 0.45 * h), (cx + 0.4 * h, WALL_X - 0.02, cz + 0.05 * h)),
               ((cx, WALL_X - 0.02, cz + 0.82 * h), (cx - 0.5 * h, WALL_X - 0.02, cz + 0.62 * h)),
               ((cx, WALL_X - 0.02, cz + 0.82 * h), (cx + 0.5 * h, WALL_X - 0.02, cz + 0.62 * h))]
    for j, (a, b) in enumerate(strokes):
        _cs, _ts = props._tube([a, b], 0.018, around=5)
        parts.append(stage.shape(name + "_s%d" % j, _cs, _ts, material=material))
    for p in parts:
        p.visible_shadow = False
        p.parent = None
    return parts


def dress(stage):
    kept = stage.kept
    # The fresh sheet Pebble holds (paper + keepers drawing), built at origin facing camera.
    paper_mat = stage.paint("s030_paper", "#d8c9a8", rough=0.95)
    paper = stage.shape("s030_paper", np.array([[-0.42, 0, -0.52], [0.42, 0, -0.52], [0.42, 0, 0.52], [-0.42, 0, 0.52]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=paper_mat)
    paper.visible_shadow = False
    kept["paper"] = paper
    ink = stage.paint("s030_ink", "#3a3f4a", rough=0.7)
    kept["paper_children"] = []
    for i, (cx, h) in enumerate(((-0.30, 0.52), (-0.18, 0.40), (-0.06, 0.44), (0.06, 0.30), (0.18, 0.36), (0.32, 0.20))):
        for p in _figure_on_paper(stage, "s030_fig%d" % i, cx, h, ink):
            p.parent = paper
            kept["paper_children"].append(p)
    # Stool at frame right.
    _box(stage, "s030_stool", np.array([1.55, 0.55, 0.22]), (0.55, 0.45, 0.44),
         stage.paint("s030_stoolm", "#8c6842", rough=0.9))
    # Pebble on the stool line, crayon in fist.
    for nm, col in (("pebble_navy", "#22304f"), ("pebble_white", "#eceae4"), ("pebble_orange", "#f2a633"), ("pebble_steel", "#8c8f94"), ("pebble_eye", "#0d0d0f")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_crayon", "#cc4033", rough=0.7)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=(1.55, 0.55, 0.44), heading=72.0)
    kept["pebble"] = pebble
    for _k, _o in pebble.things.items():
        if _k.split(".")[0] == "tweezers":
            _o.hide_render = _o.hide_viewport = True
    # Warm afternoon shaft + lantern gold at the wall edge.
    stage.lamp(at=(3.2, -0.6, 2.6), strength=30, colour="#ffd9a8", size=0.5, name="s030_shaft")
    stage.lamp(at=(2.2, -1.8, 2.0), strength=14, colour=world.GOLD, size=0.4, name="s030_gold")
    kept["pin"] = _ball_pin(stage)


def _ball_pin(stage):
    pin = stage.shape("s030_pin", np.array([(0.045 * math.cos(a), 0.045 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(0, 0, 0.05)], float),
                    np.array([[i, (i + 1) % 10, 10] for i in range(10)]),
                    material=stage.glow("s030_pinm", "#ffe9b0", 0.5, lights=False))
    pin.visible_shadow = False
    return pin


def _figure_on_paper(stage, name, cx, h, material):
    """Stick figure in PAPER-LOCAL coords (x across, z up), parented to the paper shape."""
    parts = []
    cy = -0.03
    circ = [(cx + 0.10 * math.cos(a), cy, 0.10 + h + 0.10 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
    _cs, _ts = props._tube(circ, 0.012, around=5)
    parts.append(stage.shape(name + "_head", _cs, _ts, material=material))
    strokes = [((cx, cy, 0.10 + h), (cx, cy, 0.10 + 0.45 * h)),
               ((cx, cy, 0.10 + 0.45 * h), (cx - 0.4 * h, cy, 0.10 + 0.05 * h)),
               ((cx, cy, 0.10 + 0.45 * h), (cx + 0.4 * h, cy, 0.10 + 0.05 * h)),
               ((cx, cy, 0.10 + 0.82 * h), (cx - 0.3 * h, cy, 0.10 + 0.62 * h)),
               ((cx, cy, 0.10 + 0.82 * h), (cx + 0.3 * h, cy, 0.10 + 0.62 * h))]
    for j, (a, b) in enumerate(strokes):
        _cs, _ts = props._tube([a, b], 0.012, around=5)
        parts.append(stage.shape(name + "_s%d" % j, _cs, _ts, material=material))
    return parts


def act(t):
    """Pao below the frame edge: only ears and crown peek up over the bottom."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=30), at=(0.3, 0.2, 0.0), heading=80.0)  # on-axis foreground: head/ears peek over the bottom edge, clear of Pebble's silhouette
    pose["head_nod"] = pose.get("head_nod", 0.0) - 24.0
    pose["eyes"] = mf.lids(0.1, 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    # Pebble: finishes the drawing (arm working f0-71), holds to light f72-155,
    # climbs and presses the sheet to the wall f156-239, steps down f324+.
    work = 1.0 - fx.smooth(f, 66, 14)
    climb = fx.smooth(f, 156, 44) * (1.0 - fx.smooth(f, 324, 24))
    pebble.place(at=(1.55, 0.55, 0.44 * climb), heading=72.0)  # floor while drawing, up on the stool to pin
    pebble.tick(t, head_yaw=10.0 * work * math.sin(2 * math.pi * t / 1.8),
                lean=6.0 * work - 4.0 * climb, bob=0.004 * math.sin(2 * math.pi * t / 3.0),
                arm_r_swing=42.0 * work + 52.0 * climb, arm_l_swing=18.0 * work + 30.0 * climb)
    # Paper: held low right, lifted to the light, pressed to the wall slot, pinned.
    paper = kept["paper"]
    hold = np.array([1.55, 0.05, 1.15])
    lift = np.array([1.35, -0.15, 1.55])
    wall = np.array([WALL_X - 0.06, 1.05, 1.45])
    k1 = fx.smooth(f, 72, 30)
    k2 = fx.smooth(f, 156, 60)
    pos = hold * (1.0 - k1) + lift * k1
    pos = pos * (1.0 - k2) + wall * k2
    paper.location = tuple(pos)
    paper.rotation_euler = (0.25 * (1.0 - k1) + 0.1 * k1 * (1.0 - k2), 0.0, math.radians(-90.0) * k2 - 0.2 * (1.0 - k2))  # -90: face west into the room on the wall
    # Pin glints as it presses home f216+.
    pin = kept["pin"]
    pin.location = tuple(pos + np.array([0.30, 0.05, 0.45]) * (1.0 - k2) + np.array([0.30, 0.05, 0.45]) * k2)
    pin.location = tuple(wall + np.array([0.05, 0.30, 0.48]))
    stage.glows(pin.data.materials[0], 0.5 + 2.0 * mf.bump(f, 342, 10)) if pin.data.materials else None
