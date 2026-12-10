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

CAM_A = np.array([-1.5, -2.55, 1.95])  # INSIDE the loft (west wall at x=-2.5), widened: all six drawings fit
LOOK_A = np.array([2.35, -0.1, 1.18])  # aimed between keepers slot and bamboo drawing: all six fit
WALL_X = 2.45


def camera(t):
    """Locked off with a slow push toward the finished wall."""
    k = fx.smooth(t, 0.0, 14.5)
    at = CAM_A + np.array([0.15 * k, 0.55 * k, -0.05 * k])  # push along the wall: Pao's ears stay in frame at the end
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=35.0, blur=0.5)


def dress(stage):
    kept = stage.kept
    # Five drawings start on the wall; the sixth (keepers) is Pebble's sheet, pinned at f216+.
    for o in list(stage.scene.objects):
        if "loft_drawing_keepers" in o.name:
            o.hide_render = o.hide_viewport = True
    # Golden-age loft: no S042 seed capsule (it arrives five thousand years later), the broken
    # corner of the +x wall patched with intact planks, warm afternoon behind the gaps.
    try:
        from ..sets import loft as loftset
        loftset.capsule(stage, False)
    except Exception:
        pass
    # Warm afternoon exterior replaces the loft's night-blue air/lights for the golden age.
    stage.sky("#f2c894", 0.9)
    try:
        loftset._air(stage, hue="#f2c894", thick=0.08)
    except Exception:
        pass
    for _ln in ("LoftDoorBlue", "LoftEarth"):
        _lt = stage.thing(_ln)
        if _lt is not None and hasattr(_lt.data, "energy"):
            _lt.data.energy = 0.0
    for o in list(stage.scene.objects):
        if "loftdust" in o.name.lower():
            o.hide_render = o.hide_viewport = True
    # Close the ruined +x wall with matching VERTICAL planks and the +y back wall solid:
    # no jagged cutout, no night sky through the gaps.
    _patchm = stage.paint("s030_patchm", "#7a5c3e", rough=0.95)
    for _pi, _py in enumerate(np.arange(0.65, 3.05, 0.215)):
        _box(stage, "s030_vpatch%d" % _pi, np.array([2.58, float(_py), 1.375]), (0.06, 0.20, 2.75), _patchm)
    for _pi, _px in enumerate(np.arange(0.7, 2.75, 0.215)):
        _box(stage, "s030_bpatch%d" % _pi, np.array([float(_px), 3.05, 1.55]), (0.20, 0.06, 3.1), _patchm)
    _warmb = stage.shape("s030_warmback", np.array([[0.0, -3.2, 0.0], [0.0, 3.2, 0.0], [0.0, 3.2, 3.2], [0.0, -3.2, 3.2]], float),
                         np.array([[0, 1, 2], [0, 2, 3]]), material=stage.glow("s030_warmbackm", "#ffce96", 0.35, lights=False))
    _warmb.location = (2.85, 0.0, 0.0)
    _warmb.visible_shadow = False
    for o in list(stage.scene.objects):
        if "capsule" in o.name.lower():
            o.hide_render = o.hide_viewport = True  # belt and braces on top of capsule(stage, False)
    # The fresh sheet Pebble holds (paper + keepers drawing), built at origin facing camera.
    paper_mat = stage.paint("s030_paper", "#d8c9a8", rough=0.95)
    paper = stage.shape("s030_paper", np.array([[-0.42, 0, -0.52], [0.42, 0, -0.52], [0.42, 0, 0.52], [-0.42, 0, 0.52]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=paper_mat)
    paper.visible_shadow = False
    paper.scale = (0.78, 1.0, 0.78)  # matches the wall slot width
    kept["paper"] = paper
    ink = stage.paint("s030_ink", "#3a3f4a", rough=0.7)
    kept["paper_children"] = []
    for i, (cx, h) in enumerate(((-0.30, 0.52), (-0.18, 0.40), (-0.06, 0.44), (0.06, 0.30), (0.18, 0.36), (0.32, 0.20))):
        for p in _figure_on_paper(stage, "s030_fig%d" % i, cx, h, ink):
            p.parent = paper
            kept["paper_children"].append(p)
    _cs, _ts = props._tube([(-0.38, -0.03, -0.35), (0.38, -0.03, -0.35)], 0.006, around=5)
    _gline = stage.shape("s030_groundline", _cs, _ts, material=ink)
    _gline.parent = paper
    _gline.visible_shadow = False
    # Stool at frame right.
    _box(stage, "s030_stool", np.array([1.55, 1.45, 0.22]), (0.55, 0.45, 0.44),  # in front of the keepers slot (y=1.86)
         stage.paint("s030_stoolm", "#8c6842", rough=0.9))
    # Pebble on the stool line, crayon in fist.
    for nm, col in (("pebble_navy", "#22304f"), ("pebble_white", "#eceae4"), ("pebble_orange", "#f2a633"), ("pebble_steel", "#8c8f94"), ("pebble_eye", "#0d0d0f")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_crayon", "#cc4033", rough=0.7)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=(1.55, 1.45, 0.44), heading=72.0)
    kept["pebble"] = pebble
    for _k, _o in pebble.things.items():
        if _k.split(".")[0] == "tweezers":
            _o.hide_render = _o.hide_viewport = True
    # Warm afternoon shaft + lantern gold at the wall edge.
    stage.lamp(at=(0.8, -0.6, 2.4), strength=30, colour="#ffd9a8", size=0.5, name="s030_shaft")  # inside the room
    stage.lamp(at=(2.2, -1.8, 2.0), strength=14, colour=world.GOLD, size=0.4, name="s030_gold")
    kept["pin"] = _ball_pin(stage)


def _ball_pin(stage):
    pin = stage.shape("s030_pin", np.array([(0.014 * math.cos(a), 0.014 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(0, 0, 0.02)], float),
                    np.array([[i, (i + 1) % 10, 10] for i in range(10)]),
                    material=stage.glow("s030_pinm", "#ffe9b0", 0.5, lights=False))
    pin.visible_shadow = False
    return pin


def _figure_on_paper(stage, name, cx, h, material):
    """Stick figure in PAPER-LOCAL coords (x across, z up), parented to the paper shape."""
    parts = []
    cy = -0.03
    base = -0.34
    hh = 0.24 + 0.72 * h         # tallest keeper 0.61, small panda 0.38 (paper local z is +-0.52)
    hr = 0.055                   # head radius: heads touch at spacing 0.12 but never overlap
    reach = 0.06                 # hands meet the neighbour's at the midpoint: the joined hands
    circ = [(cx + hr * math.cos(a), cy, base + hh - hr + hr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
    _cs, _ts = props._tube(circ, 0.006, around=5)
    parts.append(stage.shape(name + "_head", _cs, _ts, material=material))
    hip = base + 0.42 * hh
    shoulder = base + hh - 2 * hr - 0.02
    hand_z = base + 0.62 * hh
    strokes = [((cx, cy, shoulder), (cx, cy, hip)),
               ((cx, cy, hip), (cx - 0.045, cy, base)),
               ((cx, cy, hip), (cx + 0.045, cy, base)),
               ((cx, cy, shoulder), (cx - reach, cy, hand_z)),
               ((cx, cy, shoulder), (cx + reach, cy, hand_z))]
    for j, (a, b) in enumerate(strokes):
        _cs, _ts = props._tube([a, b], 0.006, around=5)
        parts.append(stage.shape(name + "_s%d" % j, _cs, _ts, material=material))
    return parts


def act(t):
    """Pao below the frame edge: only ears and crown peek up over the bottom."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=30), at=(1.09, -0.38, 0.0), heading=110.0)  # ~3.2 m from the start camera on the view axis: head/ears over the bottom edge all shot (middle in frame early), clear of Pebble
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
    _step = fx.smooth(f, 324, 24)  # steps clear to the side so the finished sheet reads at wall_complete
    pebble.place(at=(1.55 - 1.3 * _step, 1.45 - 1.1 * _step, 0.44 * (1.0 - _step)), heading=72.0)  # ON the stool from the first frame (spec), steps off+clear at f324
    pebble.tick(t, head_yaw=10.0 * work * math.sin(2 * math.pi * t / 1.8),
                lean=6.0 * work - 4.0 * climb, bob=0.004 * math.sin(2 * math.pi * t / 3.0),
                arm_r_swing=42.0 * work + 52.0 * climb, arm_l_swing=18.0 * work + 30.0 * climb)
    # Paper: held low right, lifted to the light, pressed to the wall slot, pinned.
    paper = kept["paper"]
    hold = np.array([2.05, 1.58, 1.25])  # clear in front of Pebble's beak/crayon (stool height regression fix)
    lift = np.array([1.95, 1.55, 1.50])
    wall = np.array([WALL_X - 0.06, 1.86, 1.13])  # the keepers slot (loft.DRAWINGS: y=1.86, z=1.13)
    k1 = fx.smooth(f, 72, 30)
    k2 = fx.smooth(f, 156, 60)
    pos = hold * (1.0 - k1) + lift * k1
    pos = pos * (1.0 - k2) + wall * k2
    paper.location = tuple(pos)
    paper.rotation_euler = (0.25 * (1.0 - k1) + 0.1 * k1 * (1.0 - k2), 0.0, math.radians(-90.0) * k2 - 0.2 * (1.0 - k2))  # -90: face west into the room on the wall
    # Pin glints as it presses home f216+.
    pin = kept["pin"]
    pin.location = tuple(pos + np.array([-0.05, 0.0, 0.40]))  # travels with the sheet; ends centred at its top edge
    pin.hide_render = pin.hide_viewport = f < 190  # no pin before she presses it home
    stage.glows(pin.data.materials[0], 0.5 + 2.0 * mf.bump(f, 342, 10)) if pin.data.materials else None
