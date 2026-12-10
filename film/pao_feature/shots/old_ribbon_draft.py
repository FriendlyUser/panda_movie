"""Old ribbon: bleached ribbon still knotted to the bell post, draft pulls it taut toward the crack.

S060. Medium 40mm slow arc around the picnic bank (east river bend), tilt up
following the ribbon as the draft strengthens toward glass_up8_0."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain
from ..sets.moon import _pane as _socket_pane
from .pebble_seed_jars import _box

FRAMES = 390
SET = "dome"
CUES = {"ribbon_found": 2.750, "draft_stirs": 7.000, "ribbon_taut": 12.500}
STILLS = (2.75, 7.00, 12.50,)

CORNERS, MID_MOON, OUT = _socket_pane()
SOCKET = np.array(MID_MOON) + np.array([0.0, 0.0, 48.0])
OUTV = np.array(OUT, float)
LOCAL = [tuple(np.array(c) - np.array(MID_MOON)) for c in CORNERS]
IMPACT = SOCKET + (np.array(LOCAL[0]) + np.array(LOCAL[1]) + np.array(LOCAL[2])) / 3.0

BANK = np.array([9.0, -29.5])
BG = terrain.ground(BANK[0], BANK[1])
POST = np.array([9.0, -29.5, BG])
KNOT = POST + np.array([0.07, 0.0, 1.32])
PALM_PT = np.array([8.75, -29.85, BG + 1.0])
PATH = [(10.8, -33.5), (9.6, -31.8), (8.55, -30.35)]
PATH = [(x, y, terrain.ground(x, y)) for x, y in PATH]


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


def _bell_post(stage, prefix):
    """Rusted brass keeper bell post + bell (hub for swing in S061). Returns hub object."""
    rustm = stage.paint(prefix + "_rustm", "#6e5136", rough=0.95, metal=0.45)
    brassm = stage.paint(prefix + "_brassm", "#8a6f3c", rough=0.85, metal=0.65)
    _box(stage, prefix + "_post", POST + np.array([0.0, 0.0, 0.85]), (0.13, 0.13, 1.7), rustm)
    _box(stage, prefix + "_arm", POST + np.array([0.18, 0.0, 1.56]), (0.72, 0.09, 0.09), rustm)
    hub = _ball(stage, prefix + "_bellhub", POST + np.array([0.48, 0.0, 1.52]), (0.045, 0.045, 0.045), rustm)
    prof = [(0.02, 0.17), (0.085, 0.13), (0.125, 0.05), (0.16, -0.04), (0.20, -0.13), (0.215, -0.17)]  # flared bell profile (NEON: not a mushroom ball)
    verts = [(rr * math.cos(a), rr * math.sin(a), zz) for (rr, zz) in prof for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    tris = []
    for j in range(len(prof) - 1):
        for i in range(14):
            a0 = j * 14 + i; b0 = j * 14 + (i + 1) % 14
            tris.append([a0, b0, b0 + 14]); tris.append([a0, b0 + 14, a0 + 14])
    bell = stage.shape(prefix + "_bell", np.array(verts, float), np.array(tris), material=brassm)
    bell.parent = hub
    bell.location = (0.0, 0.0, -0.16)
    return hub


def camera(t):
    """Slow arc around the bank, then tilt up toward the crack as the ribbon lifts."""
    f = t * 24.0
    k = fx.smooth(f, 0, 389)
    at = np.array([12.2, -33.8, BG + 1.6]) * (1.0 - k) + np.array([12.2, -32.6, BG + 1.8]) * k  # arc ends further south: bell stays right of knot at f300 (NEON)
    lk = fx.smooth(f, 240, 120)
    bank3 = np.array([8.9, -31.0, BG + 0.8])  # includes Pao approach in frame at ribbon_found
    look = bank3 * (1.0 - lk) + (bank3 + (IMPACT - KNOT) * 0.03) * lk  # late tilt-up along ribbon, head stays in frame
    return dict(at=tuple(at), look=tuple(look), lens=40.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(12.0, -34.0, BG + 3.0), strength=180, colour="#c8d4e2", size=1.2, name="s060_key")  # cold key behind camera SE
    stage.lamp(at=(10.5, -31.0, BG + 2.0), strength=60, colour="#d8cbb2", size=0.8, name="s060_bellfill")  # sepia warmth on bell/ribbon
    _pan = stage.panel(at=(13.0, -34.0, BG + 7.0), look=(9.0, -30.0, BG + 0.8), strength=550, colour="#c8d4e2", size=(7.0, 4.0), name="s060_skykey")
    try:
        _pan.visible_camera = False
    except Exception:
        pass
    kept["bell_hub"] = _bell_post(stage, "s060")
    bone_mat = stage.paint("s060_bonem", "#ddd6c4", rough=0.95)
    kept["ribbon_mat"] = bone_mat
    _ball(stage, "s060_knot", tuple(KNOT), (0.055, 0.045, 0.04), bone_mat)
    kept["dust"] = fx.burst(16, 60, tuple(POST + np.array([0.3, -0.3, 0.3])), speed=0.12, up=0.15, spread=(0.4, 0.4, 0.2), life=(1.2, 2.2))
    kept["dust_mat"] = props._chalky(stage.paint("s060_dustm", "#cfc8b8", rough=1.0), "#cfc8b8", see=0.5, soft=True)


def act(t):
    """Arrives, finds the ribbon on the post, lifts its tail tenderly, draft takes it taut toward the crack, steps back."""
    f = t * 24.0
    pose = moves.walk(PATH, t, starts=0.0, speed=0.85)
    pose.pop("far", None)
    walking = pose.pop("walking", 0.0)
    if walking < 1.0 and t > 0.5:
        arrived = dict(moves.alive(t, seed=60), at=tuple(PATH[-1]), heading=152.0, yaw=0.0)
        pose = acting.blend(pose, arrived, 1.0 - walking)
    hold = fx.smooth(f, 81, 25) * (1.0 - fx.smooth(f, 185, 30))  # palm hold extends past f175: tail lifts off his raised palm
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(38, 48, 12, 20), hold)  # arm_l = camera-side at heading152 (NEON rig-side fix)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 14.0 * mf.bump(f, 100, 30) - 16.0 * fx.smooth(f, 241, 30)  # looks down at ribbon, then follows it up-right
    pose["head_yaw"] = 18.0 * fx.smooth(f, 241, 30)
    back = fx.smooth(f, 331, 40)
    if back > 0.0 and "at" in pose:
        pose["at"] = tuple(np.array(pose["at"], float) + np.array([-0.15, -0.45, 0.0]) * back)  # steps back as it streams
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    draftk = fx.smooth(f, 161, 80)
    holdk = fx.smooth(f, 81, 30) * (1.0 - fx.smooth(f, 185, 30))
    pdir = IMPACT - KNOT
    pdir = pdir / np.linalg.norm(pdir)
    try:
        palm_pt = np.array(stage.socket("palm_l").translation, float)  # camera-side palm (NEON rig-side fix)
    except Exception:
        palm_pt = PALM_PT
    down_end = KNOT + np.array([0.18, -0.08, -0.82])
    end = down_end * (1.0 - holdk) + palm_pt * holdk
    end = end * (1.0 - draftk) + (KNOT + pdir * 1.6) * draftk
    sag = (1.0 - draftk)
    ctrl_rest = KNOT + np.array([0.18, -0.08, -0.3])
    ctrl_draft = KNOT + np.array([0.62, 0.55, 0.62])  # clear ABOVE/EAST of bell from camera POV, then north
    ctrl = ctrl_rest * (1.0 - draftk) + ctrl_draft * draftk  # affine-safe: Bezier weights always sum to 1
    pts = []
    for i in range(9):
        u = i / 8.0
        p = KNOT * (1 - u) * (1 - u) + ctrl * (2 * (1 - u) * u) + end * (u * u)
        p = p + np.array([0.0, 0.0, -0.28 * sag * math.sin(u * math.pi) * (1 - u)])
        p = p + np.array([0.0, 0.0, 0.06 * math.sin(f * 0.7 + u * 6.0) * (0.3 + draftk)])
        pts.append(p)
    verts = []  # flat fluttering strip (not a round tube)
    for i, p in enumerate(pts):
        q = pts[min(i + 1, 8)] - pts[max(i - 1, 0)]
        side = np.cross(q, np.array([0.0, 0.0, 1.0]))
        n = np.linalg.norm(side)
        side = side / n if n > 1e-6 else np.array([1.0, 0.0, 0.0])
        verts.append(tuple(p - side * 0.035)); verts.append(tuple(p + side * 0.035))
    tris = []
    for i in range(8):
        a0 = i * 2; tris.append([a0, a0 + 1, a0 + 2]); tris.append([a0 + 1, a0 + 3, a0 + 2])
    stage.shape("s060_ribbon", np.array(verts, float), np.array(tris), material=kept["ribbon_mat"])
    if f >= 160:
        dtf = (t - 168 / 24.0) % 1.8
        places, there = fx.fly(kept["dust"], dtf, pull=fx.EARTH, floor=BG)
        if np.any(there):
            thing = props._motes(stage, "s060_dust", places[there],
                                 fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 161, 20),
                                 material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
