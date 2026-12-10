"""PAO, in his own name: Frankie stencils the collar, fixes the tab, clamps the helmet.

S043. 50 mm at the top of the loft steps under the iris of Airlock 00, the hatch
overhead a dark ring. A round bubble-helmet sits on a work stand, white collar
bright; Frankie leans over it dabbing white paint through the stencil letters
P-A-O, fixes the easy-pull rim tab with two tiny screws, then lifts the helmet
to the ring bracket beneath the blinking cyan lamp as the clamp shuts and cyan
light runs round the collar.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 300
SET = "loft"
CUES = {"stencil_dabs": 1.250, "letters_complete": 3.750, "tab_fixed": 5.250, "bracket_clamps": 12.000}
STILLS = (1.25, 3.75, 5.25, 12.00)

CAM_A = np.array([-2.1, -2.8, 2.3])  # pulled back SW: Frankie + helmet + bracket in one medium frame
LOOK_A = np.array([0.6, 0.8, 1.35])
STAND_TOP = np.array([0.6, 0.8, 1.25])
BRACKET = np.array([1.9, 1.0, 1.55])
FRANKIE_AT = (1.15, 1.55, 0.0)  # far/north side of the helmet: never between camera and bracket

LETTERS = {
    "P": [((-0.45, -1.0), (-0.45, 1.0)), ((-0.45, 1.0), (0.30, 1.0)), ((0.30, 1.0), (0.30, 0.15)), ((0.30, 0.15), (-0.45, 0.15))],
    "A": [((-0.50, -1.0), (0.0, 1.0)), ((0.0, 1.0), (0.50, -1.0)), ((-0.28, -0.25), (0.28, -0.25))],
    "O": None,  # closed octagon below
}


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


def camera(t):
    """Slightly high looking down on the collar, settling up to the bracket."""
    f = t * 24.0
    k = fx.smooth(f, 144, 90)
    at = CAM_A + np.array([0.4 * k, 0.5 * k, -0.5 * k])
    look = LOOK_A * (1.0 - k) + np.array([1.4, 1.0, 1.6]) * k
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.4)


def _letter(stage, name, segs, centre, material, parent):
    objs = []
    for j, (a, b) in enumerate(segs):
        pa = (a[0] * 0.045, -0.44, a[1] * 0.055)
        pb = (b[0] * 0.045, -0.44, b[1] * 0.055)
        cs, ts = props._tube([pa, pb], 0.016, around=6)
        o = stage.shape("%s_s%d" % (name, j), cs, ts, material=material)
        o.parent = parent
        o.location = centre
        o.visible_shadow = False
        objs.append(o)
    return objs


def dress(stage):
    kept = stage.kept
    stage.lamp(at=(-0.5, -1.0, 2.3), strength=12, colour="#ffd9a8", size=0.6, name="s043_key")
    for o in list(stage.scene.objects):
        if "loftdust" in o.name.lower():
            o.hide_render = o.hide_viewport = True
    # Steps up to the airlock: stacked treads west of the stand.
    stepm = stage.paint("s043_stepm", "#7a5c3e", rough=0.95)
    _box(stage, "s043_step0", np.array([-1.2, -1.2, 0.15]), (1.6, 0.9, 0.3), stepm)
    _box(stage, "s043_step1", np.array([-1.2, -0.7, 0.45]), (1.6, 0.9, 0.3), stepm)
    # Iris hatch overhead: dark ring + dark disc.
    iris_pts = [(0.09 * 10 * math.cos(a) * 0.1, 0.0, 0.0) for a in []]  # placeholder removed below
    ring_pts = [(0.3 + 0.95 * math.cos(a), 0.8 + 0.95 * math.sin(a), 2.58) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(ring_pts, 0.12, around=8)
    stage.shape("s043_irisring", cs, ts, material=stage.paint("s043_irism", "#3c4046", rough=0.5, metal=0.8))
    disc = stage.shape("s043_irisdisc", np.array([(0.88 * math.cos(a), 0.88 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 18)] + [(0, 0, 0)], float),
                       np.array([[18, i, (i + 1) % 18] for i in range(18)]), material=stage.paint("s043_irisdm", "#0a0c0e", rough=1.0))
    disc.location = (0.3, 0.8, 2.58)
    disc.visible_shadow = False
    # Work stand + bubble helmet + white collar + stencil letters + rim tab (all parented to the bubble).
    _box(stage, "s043_standpost", np.array([0.6, 0.8, 0.55]), (0.14, 0.14, 1.1), stage.paint("s043_standm", "#565e66", rough=0.45, metal=0.7))
    _box(stage, "s043_standbase", np.array([0.6, 0.8, 0.05]), (0.7, 0.7, 0.1), stage.paint("s043_standm2", "#565e66", rough=0.45, metal=0.7) if False else stage.paint("s043_standm", "#565e66", rough=0.45, metal=0.7))
    bubble = _ball(stage, "s043_bubble", tuple(STAND_TOP), (0.42, 0.42, 0.42), stage.glass("s043_bubblem", "#cfe6ff", kind="thin"))
    kept["bubble"] = bubble
    white = stage.paint("s043_whitem", "#f2efe8", rough=0.55)
    collar_pts = [(0.34 * math.cos(a), 0.34 * math.sin(a), -0.28) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(collar_pts, 0.09, around=8)
    collar = stage.shape("s043_collar", cs, ts, material=white)
    collar.parent = bubble
    collar.visible_shadow = False
    band_pts = [(0.345 * math.cos(a), 0.345 * math.sin(a), -0.28) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(band_pts, 0.055, around=8)
    band = stage.shape("s043_darkband", cs, ts, material=stage.paint("s043_bandm", "#22304f", rough=0.7))  # dark band: white letters read on it
    band.parent = bubble
    band.visible_shadow = False
    kept["letters"] = {}
    for li, (ch, cx) in enumerate((("P", -0.19), ("A", 0.0), ("O", 0.19))):
        if ch == "O":
            pts = [(0.045 * math.cos(a), -0.44, 0.055 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
            cs, ts = props._tube(pts, 0.016, around=6)
            o = stage.shape("s043_letterO", cs, ts, material=white)
            o.parent = bubble
            o.location = (cx, 0.0, -0.28)
            o.visible_shadow = False
            kept["letters"][ch] = [o]
        else:
            kept["letters"][ch] = _letter(stage, "s043_letter" + ch, LETTERS[ch], (cx, 0.0, -0.28), white, bubble)
    # Easy-pull rim tab + two tiny screws on the collar's east side.
    tab = _box(stage, "s043_rimtab", np.array([0.40, 0.0, -0.28]), (0.16, 0.06, 0.10), stage.paint("s043_tabm", "#c23a28", rough=0.8))
    tab.parent = bubble
    tab.location = (-0.37, -0.24, -0.28)  # front-west, visible to camera
    tab.visible_shadow = False
    tab.scale = (0.001, 0.001, 0.001)
    kept["tab"] = tab
    # Cyan light strip that runs round the collar at the clamp.
    kept["collarlight_mat"] = stage.glow("s043_collightm", world.CYAN, 0.0, lights=False)
    cl_pts = [(0.436 * math.cos(a), 0.436 * math.sin(a), -0.28) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(cl_pts, 0.018, around=6)
    cl = stage.shape("s043_collight", cs, ts, material=kept["collarlight_mat"])
    cl.parent = bubble
    cl.visible_shadow = False
    # Ring bracket on the east wall + clamp arm + cyan indicator lamp.
    _box(stage, "s043_bracketplate", np.array([2.25, 1.0, 1.55]), (0.12, 1.1, 1.1), stage.paint("s043_brackm", "#565e66", rough=0.45, metal=0.7))
    br_pts = [(2.02, 1.0 + 0.46 * math.cos(a), 1.55 + 0.46 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(br_pts, 0.06, around=8)
    stage.shape("s043_bracketring", cs, ts, material=stage.paint("s043_brackm2", "#565e66", rough=0.45, metal=0.7))
    clamp = _box(stage, "s043_clamp", np.array([0.0, 0.0, 0.30]), (0.10, 0.55, 0.60), stage.paint("s043_clampm", "#7d838c", rough=0.4, metal=0.8))
    clamp.location = (1.95, 1.0, 2.05)
    clamp.rotation_euler = (0.0, -0.9, 0.0)
    kept["clamp"] = clamp
    _box(stage, "s043_lampmount", np.array([2.2, 1.0, 2.2]), (0.10, 0.16, 0.30), stage.paint("s043_lampmm", "#3c4046", rough=0.5, metal=0.7))
    kept["lamp_mat"] = stage.glow("s043_lampm", world.CYAN, 0.6, lights=False)
    _ball(stage, "s043_lampbulb", (2.12, 1.0, 2.22), (0.07, 0.07, 0.07), kept["lamp_mat"])
    kept["cyan_lamp"] = stage.lamp(at=(1.9, 1.0, 2.2), strength=0, colour=world.CYAN, size=0.3, name="s043_cyanlamp")
    # Frankie leaning over the helmet, brush in hand.
    for nm, col in (("frankie_sage", "#7a8c6a"), ("frankie_head", "#8c9a7a"), ("frankie_steel", "#8c8f94"), ("frankie_dark", "#403e38"), ("frankie_wood", "#8c6842")):
        stage.paint(nm, col, rough=0.85)
    frankie = keepers.bring(stage, "frankie")
    frankie.place(at=FRANKIE_AT, heading=324.0)
    kept["frankie"] = frankie


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Letters appear P-A-O f60-143 (scale in, dabbed).
    for li, ch in enumerate(("P", "A", "O")):
        s = max(0.001, fx.smooth(f, 60 + 28 * li, 26))
        for o in kept["letters"][ch]:
            o.scale = (s, 1.0, s)
    kept["tab"].scale = (max(0.001, fx.smooth(f, 126, 16)),) * 3
    # Frankie dabs through the stencil f0-143, then lifts and carries the helmet f144-227.
    carry = fx.smooth(f, 144, 60)
    fpos = np.array(FRANKIE_AT) * (1.0 - carry) + np.array([1.35, 1.7, 0.0]) * carry  # north of the bracket: helmet/clamp/lamp stay clear of his body
    kept["frankie"].place(at=tuple(fpos), heading=324.0 - 55.0 * carry)
    dab = math.sin(f * 0.8) * (1.0 - carry)
    kept["frankie"].tick(t, head_yaw=10.0 * math.sin(f * 0.25), lean=16.0 * (1.0 - carry) + 6.0 * carry,
                         bob=0.006 * math.sin(f * 0.4) + 0.01 * carry * abs(math.sin(t * 2.2)),
                         arm_r_swing=30.0 + 16.0 * dab + 38.0 * carry, arm_l_swing=14.0 + 30.0 * carry)
    # Helmet lifts from the stand to the bracket f144-227.
    bubble = kept["bubble"]
    bubble.location = tuple(STAND_TOP * (1.0 - carry) + (BRACKET + np.array([-0.35, 0.0, 0.0])) * carry)
    bubble.rotation_euler = (0.0, 0.0, 0.18 * carry * math.sin(f * 0.35))
    # Cyan lamp blinks twice as the helmet arrives, then steadies; clamp shuts f228-265; collar light runs round.
    blink = mf.bump(f, 160, 14) + mf.bump(f, 196, 14)
    steady = fx.smooth(f, 228, 30)
    stage.glows(kept["lamp_mat"], 0.6 + 3.2 * blink + 1.4 * steady)
    kept["cyan_lamp"].data.energy = 14.0 * blink + 8.0 * steady
    kept["clamp"].rotation_euler = (0.0, -0.9 + 0.75 * fx.smooth(f, 228, 37), 0.0)
    stage.glows(kept["collarlight_mat"], 3.0 * fx.smooth(f, 228, 52))
