"""The plan, drawn by hand: helmet, shoot, dotted line, pod, Earth -- pinned by the locker.

S044. 60 mm extreme close-up locked overhead on a sheet of brown paper on the
locker top. Pebble's hand and crayon at frame right draw the first round line
(the panda's helmet), then the leaping panda with a green shoot, the dotted line
unspooling to the little grey pod with its gold beacon, and the big blue Earth
filled in with broad strokes. The pin presses home beside the locker handle.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props, world
from .pebble_seed_jars import _box

FRAMES = 300
SET = "loft"
CUES = {"first_line": 1.000, "dotted_line": 5.000, "earth_filled_blue": 9.000, "pin_pressed": 12.000}
STILLS = (1.00, 5.00, 9.00, 12.00)

PAPER_C = np.array([0.8, 0.35, 1.075])
CAM_A = np.array([0.75, -0.55, 2.35])
LOOK_A = np.array([0.8, 0.30, 1.05])


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def _stroke(stage, name, pts_uv, centre_uv, material, r=0.012):
    """A crayon tube in paper-local (u,v) coords, built around its own centre for scale-in reveals."""
    cu, cv = centre_uv
    pts = [(u, v, 0.0) for u, v in pts_uv]  # pts_uv are already local to centre_uv (circles centred origin)
    cs, ts = props._tube(pts, r, around=6)
    o = stage.shape(name, cs, ts, material=material)
    o.location = tuple(PAPER_C + np.array([cu, cv, 0.012]))
    o.visible_shadow = False
    o.scale = (0.001, 0.001, 1.0)
    return o


def camera(t):
    """Locked off overhead; the drawing grows under the hand."""
    return dict(at=tuple(CAM_A), look=tuple(LOOK_A), lens=60.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    stage.lamp(at=(0.2, -0.8, 2.2), strength=24, colour="#ffd9a8", size=0.7, name="s044_key")
    steel = stage.paint("s044_steel", "#6a7076", rough=0.5, metal=0.7)
    # Locker with the brown sheet on top + handle at the frame edge.
    _box(stage, "s044_locker", np.array([0.8, 0.35, 0.52]), (1.5, 1.1, 1.04), stage.paint("s044_lockerm", "#5d646c", rough=0.55, metal=0.7))
    _box(stage, "s044_paper", PAPER_C - np.array([0.0, 0.0, 0.006]), (0.92, 0.66, 0.012), stage.paint("s044_paperm", "#c8a476", rough=0.95))  # brighter paper
    handle_pts = [(0.8 + 0.14 * math.cos(a), -0.02 + 0.10 * math.sin(a), 1.07) for a in np.linspace(0, 2 * math.pi, 13)]  # flat pull on locker top south of paper  # flat pull on the locker top, frame bottom edge  # centred on the locker (x=0.8)
    cs, ts = props._tube(handle_pts, 0.02, around=6)
    stage.shape("s044_handle", cs, ts, material=steel)
    ink = stage.paint("s044_inkm", "#2c3e6e", rough=0.8)
    blue = stage.paint("s044_bluem", "#3a78ff", rough=0.8)
    green = stage.paint("s044_greenm", "#4c8a3f", rough=0.8)
    kept["stages"] = []  # (objects, start_frame, dur)
    # 1. The panda's round helmet.
    circ = [(0.13 * math.cos(a), 0.13 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
    o = _stroke(stage, "s044_helmet", circ, (-0.24, 0.16), ink)  # circ is origin-centred: centre_uv is its placement, not a subtraction
    kept["stages"].append(([o], 10, 61))
    # 2. The panda's body angled gently forward (mid-leap), head circle + ears.
    body = [(0.17 * math.cos(a), 0.11 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
    ob = _stroke(stage, "s044_body", body, (-0.20, -0.14), ink)
    ob.rotation_euler = (0.0, 0.0, -0.35)
    head = [(0.085 * math.cos(a), 0.085 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)]
    oh = _stroke(stage, "s044_head", head, (-0.24, 0.13), ink)  # face inside the helmet ring
    ears = [_ball(stage, "s044_ear%d" % i, tuple(PAPER_C + np.array([ex, ey, 0.012])), (0.032, 0.032, 0.014), ink) for i, (ex, ey) in enumerate(((-0.31, 0.20), (-0.17, 0.20)))]  # at the head's top corners, inside the helmet
    for e in ears:
        e.scale = (0.001, 0.001, 1.0)
    kept["ears"] = ears
    kept["stages"].append(([ob, oh], 72, 48))
    # 3. Green shoot in its paw.
    stem = _stroke(stage, "s044_shoot", [(-0.04, -0.06), (0.0, 0.01), (0.04, 0.07)], (-0.06, 0.02), green, r=0.010)  # local points around its centre
    leaves = [_ball(stage, "s044_shootleaf%d" % i, tuple(PAPER_C + np.array([lx, ly, 0.014])), (0.045, 0.022, 0.010), green)
              for i, (lx, ly) in enumerate(((-0.045, 0.10), (-0.005, 0.075)))]
    for lf in leaves:
        lf.scale = (0.001, 0.001, 1.0)
    kept["leaves"] = leaves
    kept["stages"].append(([stem], 110, 40))
    # 4. Dotted line unspooling to the pod (sequential dots).
    kept["dots"] = []
    for i in range(12):
        u = i / 11.0
        du = -0.05 + 0.33 * u
        dv = -0.07 - 0.11 * u + 0.05 * math.sin(u * math.pi)
        d = _ball(stage, "s044_dot%d" % i, tuple(PAPER_C + np.array([du, dv, 0.012])), (0.020, 0.020, 0.010), ink)
        d.scale = (0.001, 0.001, 1.0)
        kept["dots"].append((d, 120 + 6 * i))
    # 5. The little grey pod + gold beacon.
    rect = [(-0.11, -0.075), (0.11, -0.075), (0.11, 0.075), (-0.11, 0.075), (-0.11, -0.075)]
    pod_pts = rect  # local to the pod centre (0.33,-0.18)
    op = _stroke(stage, "s044_pod", pod_pts, (0.33, -0.18), ink)
    beacon = _ball(stage, "s044_beacon", tuple(PAPER_C + np.array([0.33, -0.075, 0.016])), (0.030, 0.030, 0.014),
                   stage.glow("s044_beaconm", "#ffc259", 0.7, lights=False))
    beacon.scale = (0.001, 0.001, 1.0)
    kept["beacon"] = beacon
    kept["stages"].append(([op], 156, 44))
    # 6. Big blue Earth: circle + broad blue fill strokes.
    ec = [(0.19 * math.cos(a), 0.19 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    oe = _stroke(stage, "s044_earth", ec, (0.18, 0.16), ink)
    kept["stages"].append(([oe], 180, 30))
    kept["fills"] = []
    for i, fv in enumerate((-0.10, -0.03, 0.04, 0.11)):
        half = 0.19 * math.sqrt(max(0.05, 1.0 - (fv / 0.19) ** 2)) * 0.72  # fills stay inside the Earth circle
        fo = _stroke(stage, "s044_fill%d" % i, [(-half, 0.0), (half, 0.02)], (0.18, 0.16 + fv), blue, r=0.020)  # local chord pts around its centre
        kept["fills"].append((fo, 186 + 13 * i))
    # Drawing pin at the paper's NW corner (pressed home f240-299).
    pin = _ball(stage, "s044_pin", tuple(PAPER_C + np.array([-0.38, 0.24, 0.030])), (0.032, 0.032, 0.022),
                stage.glow("s044_pinm", "#e8e4da", 0.3, lights=False))
    pin.scale = (0.001, 0.001, 1.0)
    kept["pin"] = pin
    # Pebble's hand (mitten blob) + blue crayon at frame right, following the drawing.
    kept["hand"] = _ball(stage, "s044_hand", (1.35, -0.05, 1.12), (0.07, 0.09, 0.035), stage.paint("s044_handm", "#3a4a68", rough=0.85))
    crayon = stage.shape("s044_crayon", np.array([(0.02 * math.cos(a), 0.02 * math.sin(a), z) for z in (0.0, 0.24) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], float),
                         np.array([[i, (i + 1) % 8, i + 8] for i in range(8)] + [[(i + 1) % 8, (i + 1) % 8 + 8, i + 8] for i in range(8)]),
                         material=stage.paint("s044_crayonm", "#3a78ff", rough=0.7))
    crayon.visible_shadow = False
    kept["crayon"] = crayon
    kept["hotspots"] = [np.array([-0.22, 0.12]), np.array([-0.20, -0.09]), np.array([-0.06, 0.02]), np.array([0.10, -0.12]), np.array([0.33, -0.18]), np.array([0.18, 0.16])]


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    for objs, start, dur in kept["stages"]:
        s = max(0.001, fx.smooth(f, start, dur))
        for o in objs:
            o.scale = (s, s, 1.0)
    for e in kept.get("ears", []):
        s = max(0.001, fx.smooth(f, 84, 20))
        e.scale = (s, s, 1.0)
    for lf in kept.get("leaves", []):
        s = max(0.001, fx.smooth(f, 126, 22))
        lf.scale = (s, s, 1.0)
    for d, ds in kept.get("dots", []):
        s = max(0.001, fx.smooth(f, ds, 8))
        d.scale = (s, s, 1.0)
    bs = max(0.001, fx.smooth(f, 188, 16))
    kept["beacon"].scale = (bs, bs, 1.0)
    for fo, fs in kept.get("fills", []):
        s = max(0.001, fx.smooth(f, fs, 20))
        fo.scale = (s, 1.0, 1.0)
    # Pin appears f240, presses home f280-299.
    ps = max(0.001, fx.smooth(f, 240, 20))
    kept["pin"].scale = (ps, ps, 1.0)
    kept["pin"].location = tuple(PAPER_C + np.array([-0.38, 0.24, 0.030 - 0.014 * fx.smooth(f, 280, 16)]))
    # Crayon tip follows the drawing's current hotspot (with a scribble wobble); the mitten hand trails it.
    hs = kept["hotspots"]
    _keys = [(0, hs[0]), (72, hs[1]), (120, hs[2]), (180, hs[3]), (204, hs[4]), (240, hs[5]), (285, hs[5]), (300, np.array([-0.38, 0.24]))]
    tip = hs[0].copy()
    for i in range(len(_keys) - 1):
        a, pa = _keys[i]
        b, pb = _keys[i + 1]
        if a <= f <= b:
            tip = pa * (1.0 - (f - a) / max(1.0, b - a)) + pb * ((f - a) / max(1.0, b - a))
            break
    wob = 0.015 * math.sin(f * 0.9)
    tip_world = PAPER_C + np.array([tip[0] + wob, tip[1] + 0.01 * math.cos(f * 0.7), 0.045])
    crayon = kept["crayon"]
    crayon.location = tuple(tip_world)
    crayon.rotation_euler = (0.85, 0.0, 0.45 + 0.08 * math.sin(f * 0.6))
    kept["hand"].location = tuple(tip_world + np.array([0.17, -0.06, 0.045]))
    kept["hand"].rotation_euler = (2.6, 0.0, 0.5 * math.sin(f * 0.4))  # pole pinch turned down/back, always
