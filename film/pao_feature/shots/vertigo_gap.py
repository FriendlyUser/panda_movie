"""Vertigo gap: high-angle over the ramp at the top flight, looking down through a wide plank gap to the valley floor; Pao leans over, whimpers, pulls back to the trunk and hugs his belly.

S075. 24mm from the ramp looking down through the gap (built ramp tops at
24.3m, so the drop stages at s~0.93, logged discrepancy), slow overhead drift,
fast pull-back on the recoil into a held face close-up."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 360
SET = "dome"
CUES = {"plank_gap": 1.000, "vertigo_drop": 5.000, "pao_pulls_back": 8.500, "breath_caught": 13.000}
STILLS = (1.00, 5.00, 8.50, 13.00,)

S_AT = domeset.ramp(0.93)
PAO0 = np.array(S_AT["at"], float)
HDG0 = S_AT["heading"]
TANG = np.array([math.sin(math.radians(HDG0)), -math.cos(math.radians(HDG0)), 0.0])
OUTW = np.array([PAO0[0], PAO0[1], 0.0])
OUTW = OUTW / np.linalg.norm(OUTW)
GAP = PAO0 + TANG * 0.55
GFLOOR = float(terrain.ground(GAP[0] + TANG[0] * 6.0, GAP[1] + TANG[1] * 6.0))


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
    """Overhead of the drop with a slow drift, fast pull-back on the recoil to his face."""
    f = t * 24.0
    drift = 0.10 * math.sin(f * 0.02) * (1.0 - fx.smooth(f, 200, 30))
    orb = np.array([math.sin(drift), -math.cos(drift) * 0.0, 0.0])
    at0 = PAO0 - TANG * 4.2 + np.array([0.0, 0.0, 3.8]) + orb * 0.8
    look0 = GAP + TANG * 4.0 + np.array([0.0, 0.0, -9.0])  # drop below, his leaning face in top of frame
    pull = fx.smooth(f, 165, 25)  # full face framing BY the f204 cue
    at1 = PAO0 + OUTW * 2.3 + np.array([0.0, 0.0, 1.9])  # wider pull-back: headroom, no trunk fill
    look1 = PAO0 + TANG * 0.35 + np.array([0.0, 0.0, 0.88])  # aimed at his bowed head at the lean
    at = at0 * (1.0 - pull) + at1 * pull + OUTW * (0.9 * math.sin(pull * math.pi))  # arc outward, never through the trunk
    look = look0 * (1.0 - pull) + look1 * pull
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    from .pebble_seed_jars import _box
    plankm = stage.paint("s075_plankm", "#5a4a3a", rough=1.0)
    _tang_ang = math.atan2(TANG[1], TANG[0])
    for i, off in enumerate((-0.58, 0.58)):  # crisp rectangular warped planks flanking the REAL hole (set planks hidden below)
        p = _box(stage, "s075_plank%d" % i, GAP + TANG * off + np.array([0.0, 0.0, 0.045]), (0.52, 1.9, 0.05), plankm)
        p.rotation_euler = ((0.05 if i else -0.04), 0.0, _tang_ang)
    kept["mote"] = fx.burst(3, 76, tuple(GAP + np.array([0.0, 0.0, 0.3])), speed=0.02, up=-0.2, spread=(0.15, 0.15, 0.05), life=(6.0, 8.0), size=(0.05, 0.09))
    for _o in list(stage.scene.objects):  # REAL hole: hide the set planks at the gap
        if "ramp_plank" in _o.name and _o.type == "MESH":
            _loc = _o.matrix_world.translation
            if math.hypot(_loc.x - GAP[0], _loc.y - GAP[1]) < 0.42 and abs(_loc.z - GAP[2]) < 1.2:
                stage.hide(_o, True)
    stage.lamp(at=tuple(GAP + TANG * 3.0 + np.array([0.0, 0.0, 5.0])), strength=260, colour="#9db8dd", size=2.5, name="s075_fill")  # Earthlight shaft down the drop
    kept["mote_mat"] = props._chalky(stage.paint("s075_motem", "#cfd8e2", rough=1.0), "#cfd8e2", see=0.4, soft=True)


def act(t):
    """Face leans over the gap, ears back, tummy fluttering, whimper; then pulls back to the trunk, hugs belly, breathes, looks up."""
    f = t * 24.0
    lean = fx.smooth(f, 120, 30) * (1.0 - fx.smooth(f, 204, 24))
    back = fx.smooth(f, 204, 24)
    at = PAO0 + TANG * (0.35 * lean) - OUTW * (0.35 * back)
    hdg_out = math.degrees(math.atan2(OUTW[0], -OUTW[1]))
    pose = dict(moves.alive(t, seed=75), at=tuple(at), heading=moves.turned(HDG0, hdg_out, back))  # turns to face out over the drop, spine to trunk
    pose["bow"] = 20.0 * lean
    pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * lean - 20.0 * fx.smooth(f, 300, 35)
    pose["crouch"] = pose.get("crouch", 0.0) + 1.3 * math.sin(f * 2.1) * lean + 5.0 * back  # tummy flutter over the gap
    pose["arm_l"] = mf.arm(15, 60, 25, 20)
    pose["arm_r"] = mf.arm(15, 60, 25, 20)
    if lean > 0.01:
        pose = moves.face(pose, "scared", 0.75 * lean)  # ears back, whimper
    hug = fx.smooth(f, 228, 25)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(25, 55, 45, 28), hug)  # hugs his belly to steady
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(25, 55, 45, 28), hug)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / (1.6 * (1.0 - hug) + 3.4 * hug))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.4)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    if f >= 60:  # one mote falls the whole long way and never lands (in frame)
        dtf = (t - 120 / 24.0) % 7.0
        places, there = fx.fly(kept["mote"], dtf, pull=2.2, floor=GFLOOR)
        if np.any(there):
            thing = props._motes(stage, "s075_mote", places[there], fx.fade(kept["mote"], dtf)[there] * fx.smooth(f, 110, 20), material=kept["mote_mat"], round_=True)
            stage.hide(thing, False)
