"""Meeting Twiga: the Ark's glass skin, and the destination hanging over them.

S011. 35 mm medium wide, low, to sell Twiga's height: her long legs at frame left, a
triangular geodesic pane of glass held between her hooves, and high in the upper right,
faint behind the glass, Earth's pale Moon in the afternoon dust. The pane is the frame
inside the frame. The cyan level's bubble trembles, centres; a glint runs the glass
edge; the Moon sits in the pane's reflection and her ear flicks toward it. Pao pads in
and sits between her hooves, looking up and up; she folds her neck all the way down
until her muzzle is beside his ear, and they look at the Moon together through the glass.

Twiga is the rigid Sculta Keeper rig (head turns about its neck pivot via keepers.py);
the neck fold is a whole-rig lean toward Pao at the end beat. The pane is a glass
triangle with a cyan level on its edge; the Moon is a pale disc behind it.
"""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import keepers, moves, props, world

FRAMES = 330
SET = "ark_yard"
CUES = {"level_tremble": 0.25, "bubble_center": 4.0, "moon_glint": 7.0, "pao_looks_up": 9.0}
STILLS = (0.25, 2.0, 4.0, 7.0, 9.0, 11.0, 12.5, 13.7)

TWIGA_AT = (-7.3, 2.8, 0.5)
PANE_AT = np.array([-6.45, 1.35, 2.02])
PAO_SIT = np.array([-6.7, 1.95, 0.5])
PAO_ENTER = np.array([-1.2, 3.0, 0.5])
CAM_A = np.array([-1.4, -4.1, 1.25])
LOOK_A = np.array([-5.8, 2.0, 2.0])


def camera(t):
    """Locked low to f109; then a tilt up of fifteen degrees following her neck as she
    checks the level, ending with the Moon in the pane and her head above it."""
    k = fx.smooth(t, 4.6, 9.0)
    look = LOOK_A + np.array([0.2 * k, 0.3 * k, 0.55 * k])
    return dict(at=tuple(CAM_A), look=tuple(look), lens=35.0, blur=0.6)


def dress(stage):
    kept = stage.kept
    for _o in list(stage.scene.objects):
        if "pod_lid" in _o.name or "pod_strip" in _o.name or "ring" in _o.name or "tanks" in _o.name or "pod_frame" in _o.name or "pod_cradle" in _o.name or "rack" in _o.name or "capsule" in _o.name:
            _o.hide_render = _o.hide_viewport = True  # empty bay frame + clear sky behind the pane
    stage.paint("twiga_gold", "#d9a84d", rough=0.85)
    stage.paint("twiga_head", "#e0b363", rough=0.85)
    stage.paint("twiga_spot", "#734d29", rough=0.9)
    stage.paint("twiga_dark", "#61442a", rough=0.9)
    twiga = keepers.bring(stage, "twiga")
    twiga.place(at=TWIGA_AT, heading=55.0)
    kept["twiga"] = twiga
    # The triangular pane between her front hooves, and the cyan level on its edge.
    pane_mat = stage.glass("s011_pane", "#cfe6ff", kind="thin")
    pane = stage.shape("s011_pane", np.array([[-0.85, 0, -0.6], [0.85, 0, -0.6], [0.0, 0, 1.15]], float),
                       np.array([[0, 1, 2]]), material=pane_mat)
    pane.location = tuple(PANE_AT)
    pane.rotation_euler = (0.10, 0.0, math.radians(43.0))
    pane.visible_shadow = False
    kept["pane"] = pane
    # Steel edge frame so the glass triangle reads against the dust.
    _fm = stage.paint("s011_frame", "#5a6068", rough=0.5, metal=0.7)
    _tri = [(-0.85, 0, -0.6), (0.85, 0, -0.6), (0.0, 0, 1.15)]
    for _i in range(3):
        _p1, _p2 = np.array(_tri[_i]), np.array(_tri[(_i + 1) % 3])
        _cs, _ts = props._tube([tuple(_p1), tuple((_p1 + _p2) / 2), tuple(_p2)], 0.028, around=6)
        _edge = stage.shape("s011_paneedge%d" % _i, _cs, _ts, material=_fm)
        _edge.location = tuple(PANE_AT)
        _edge.rotation_euler = (0.10, 0.0, math.radians(43.0))
        _edge.visible_shadow = False
    level_mat = stage.glow("s011_level", world.CYAN, 1.3, lights=False)
    level = stage.shape("s011_level", np.array([[-0.42, 0, 0], [0.42, 0, 0], [0.42, 0.015, 0.05], [-0.42, 0.015, 0.05]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=level_mat)
    level.location = tuple(PANE_AT + np.array([0.05, 0.02, -0.57]))
    level.rotation_euler = (0.10, 0.0, math.radians(43.0))
    level.visible_shadow = False
    kept["level"] = level
    # The bubble: a tiny bright sphere sliding in the level window, centring at f96.
    bub_mat = stage.glow("s011_bubble", "#bffcff", 2.2, lights=False)
    th = np.linspace(0, 2 * math.pi, 10, endpoint=False)
    verts = [(0.022 * math.cos(a), 0.022 * math.sin(a), 0.0) for a in th] + [(0, 0, 0.022)]
    tris = [[i, (i + 1) % 10, 10] for i in range(10)]
    bubble = stage.shape("s011_bubble", np.array(verts, float), np.array(tris), material=bub_mat)
    bubble.visible_shadow = False
    kept["bubble"] = bubble
    # The pale Moon: one soft 36-seg chalky disc placed on the camera->pane ray, high in the glass.
    moon_mat = props._chalky(stage.paint("s011_moon", "#dfe8f2", rough=1.0), "#dfe8f2", see=0.85, soft=True)
    _th36 = np.linspace(0, 2 * math.pi, 36, endpoint=False)
    _c = [(0.85 * math.cos(a), 0.85 * math.sin(a), 0.0) for a in _th36]
    moon = stage.shape("s011_moon", np.array(_c + [(0, 0, 0)], float),
                       np.array([[i, (i + 1) % 36, 36] for i in range(36)]), material=moon_mat)
    _ray = PANE_AT - CAM_A
    _ray = _ray / float(np.linalg.norm(_ray))
    moon.location = tuple(PANE_AT + _ray * 6.5 + np.array([0.3, -0.2, 1.6]))
    moon.rotation_euler = (math.radians(80.0), 0.0, math.radians(35.0))
    moon.visible_shadow = False
    kept["moon"] = moon
    # Breathing fog on the pane where Pao sits under it.
    fog_mat = props._chalky(stage.paint("s011_fog", "#eef2e2", rough=1.0), "#eef2e2", see=0.18, soft=True)
    fog = stage.shape("s011_fog", np.array([[-0.14, 0, 0], [0.14, 0, 0], [0.05, 0, 0.16], [-0.05, 0, 0.16]], float),
                      np.array([[0, 1, 2], [0, 2, 3]]), material=fog_mat)
    fog.location = tuple(PANE_AT + np.array([-0.18, -0.06, -0.55]))
    fog.visible_shadow = False
    kept["fog"] = fog


def act(t):
    """Pads in from frame right (f198), sits between her hooves, and looks up and up,
    head tipping further back the higher he looks."""
    f = t * 24.0
    sit = dict(mf.sitting(), yaw=0.0)
    # Off-frame right until f198, then pads in (waddle(t) live, not frozen) and settles.
    glide = fx.smooth(f, 198, 60)
    _at = PAO_ENTER * (1.0 - glide) + PAO_SIT * glide
    walk = dict(acting.waddle(t), at=tuple(_at), heading=-96.0 + 98.0 * glide)
    walk.pop("far", None)
    walk.pop("walking", None)
    if glide < 0.8:
        return walk
    pose = dict(moves.alive(t, seed=11), **{k: sit[k] for k in ("crouch", "plump", "foot_l", "foot_r")})
    pose.update(at=tuple(PAO_SIT), heading=2.0)
    pose = acting.blend(walk, pose, fx.smooth(f, 246, 14))
    up = fx.smooth(f, 216, 40)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 26.0 * up
    pose["look"] = (0.0, 2.4 * up)
    pose["mouth"] = 0.16 * up
    pose["eyes"] = mf.lids(0.85 * (1.0 - up), 0.05)
    pose = moves.face(pose, "wonder", 0.6 * up)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    twiga = kept["twiga"]
    # Neck folds down to Pao's height at the end (f264+): whole-rig lean + head down.
    fold = fx.smooth(f, 264, 30)
    check = fx.smooth(f, 60, 30) * (1.0 - fx.smooth(f, 160, 20))
    ear_flick = mf.bump(f, 168, 10)
    twiga.tick(t, head_yaw=8.0 * check * math.sin(2 * math.pi * t / 5.0) - 18.0 * fold,
               lean=18.0 * fold, bob=0.006 * math.sin(2 * math.pi * t / 4.0), neck_fold=115.0 * fold)
    # Bubble: trembles, centres at f96, holds.
    bubble = kept["bubble"]
    tremble = 0.05 * math.sin(2 * math.pi * 6.0 * t) * (1.0 - fx.smooth(f, 80, 16))
    centre = fx.smooth(f, 66, 30)
    off = (1.0 - centre) * 0.16 + tremble
    _lvl = kept["level"]
    bubble.location = tuple(np.array(_lvl.location) + np.array([0.73, 0.68, 0.0]) * off + np.array([0.0, -0.05, 0.03]))
    # Fog blooms where Pao breathes under the pane late in the shot.
    fog = kept["fog"]
    vis = fx.smooth(f, 216, 30)
    fog.scale = (0.6 + 0.4 * vis, 0.6 + 0.4 * vis, 0.6 + 0.4 * vis)
