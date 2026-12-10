"""The water is failing, and the last life is stressed: Pao follows the trickle upstream to a wilting sprout, digs for water, and finds only dry crumbs.

S005. 35 mm medium wide, low near the stream bed: cracked mud plates in the foreground,
the thin trickle threading between them (the set's ribbon, here dressed narrower by a
second thin ribbon mesh), a small green sprout at centre-left. He enters from frame right
and travels left following the water upstream (right to left), noses the sprout gently,
digs a hollow with his paws and presses one paw flat on the cracked ground, then looks
off with ears up: a decision to go and find help.

The bead that stalls at a crack (f30) is a small glass sphere on the ribbon that swells,
trembles, and sinks. Cracked mud plates are low boxes dressed over the bed in dress().
"""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import valley_terrain as terrain

def _clear_corridor(stage, cam_at, target, wide=1.1, keep_r=0.0):
    """Hide set bamboo copies standing in the camera-to-target corridor (or within
    keep_r of the camera), so foreground stalks never fence the subject off.
    Copies share the prototype meshes, so the copies themselves are hidden."""
    ax, ay = float(cam_at[0]), float(cam_at[1])
    vx = float(target[0]) - ax
    vy = float(target[1]) - ay
    vv = vx * vx + vy * vy
    kept = stage.kept.get("set", {})
    for culm, blades in zip(kept.get("culms", []), kept.get("blades", [])):
        wx = float(culm.location.x) - ax
        wy = float(culm.location.y) - ay
        tt = 0.0 if vv <= 0 else max(0.0, min(1.0, (wx * vx + wy * vy) / vv))
        near = math.hypot(wx - tt * vx, wy - tt * vy) < wide
        if keep_r > 0 and math.hypot(wx, wy) < keep_r:
            near = True
        if near:
            stage.hide(culm)
            stage.hide(blades)


FRAMES = 330
SET = "earth_valley"
CUES = {"water_stall": 1.25, "pao_follows": 5.0, "sprout_tremble": 8.0, "dry_dig": 11.0}
STILLS = (0.5, 1.25, 3.0, 5.0, 7.0, 8.0, 9.5, 11.0, 12.5, 13.6)

G = terrain.ground
STREAM_PTS = terrain.STREAM
SPROUT = np.array([-1.0, 5.0, 0.0])
SPROUT[2] = G(SPROUT[0], SPROUT[1])
PATH = [(2.9, -1.2, G(2.9, -1.2)), (1.4, 0.6, G(1.4, 0.6)),
        (SPROUT[0] + 0.85, SPROUT[1] - 0.55, G(SPROUT[0] + 0.85, SPROUT[1] - 0.55))]
CAM_A = np.array([2.2, -2.2, G(2.2, -2.2) + 0.65])
LOOK_A = SPROUT + np.array([0.0, 0.0, 0.35])
_DIR = (LOOK_A - CAM_A)[:2]
_DIR = _DIR / np.linalg.norm(_DIR)
TRACK = np.array([-1.9, 2.2, 0.0])


def camera(t):
    """Locked low to f119; then tracking left with Pao, three metres, keeping him and
    the sprout in one frame as he reaches it."""
    k = fx.smooth(t, 5.0, 9.0)
    at = CAM_A + TRACK * k
    look = LOOK_A + TRACK * 0.85 * k
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.7)


def _ball(stage, name, material):
    """A unit sphere as a shape at the origin; place and scale it where it lives."""
    rings, segs = 8, 12
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs])
            tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.visible_shadow = False
    return obj


def dress(stage):
    _clear_corridor(stage, CAM_A, SPROUT, wide=1.4, keep_r=1.2)
    _clear_corridor(stage, CAM_A, PATH[-1], wide=1.2)
    kept = stage.kept
    # Cracked mud plates: low irregular slabs over the stream bed near the sprout.
    mud_mat = stage.paint("s005_mud", "#8a7a5e", rough=1.0)
    stage.mottle(mud_mat, "#6e5f49", scale=3.0, detail=5, bump=0.25, sharp=0.5)
    rng = np.random.default_rng(41)
    plate = stage.shape("s005_plate", np.zeros((3, 3)), np.array([[0, 1, 2]]), material=mud_mat)
    plate.hide_render = plate.hide_viewport = True
    kept["plates"] = []
    for n in range(14):
        p = STREAM_PTS[40 + n * 12]
        side = (-1) ** n
        off = rng.uniform(0.55, 1.1) * side
        tang = STREAM_PTS[min(42 + n * 12, 239)] - STREAM_PTS[max(38 + n * 12, 0)]
        tang = tang / np.linalg.norm(tang)
        x, y = p[0] - tang[1] * off, p[1] + tang[0] * off
        z = G(x, y) + 0.015
        w, d = rng.uniform(0.28, 0.45), rng.uniform(0.22, 0.38)
        corners = np.array([[-w, -d, 0], [w, -d, 0.02], [w * 0.8, d, 0], [-w * 0.9, d, 0.03]], float)
        corners = corners @ np.array([[math.cos(0.6), -math.sin(0.6), 0], [math.sin(0.6), math.cos(0.6), 0], [0, 0, 1]]) + np.array([x, y, z])
        t = stage.shape("s005_plate%d" % n, corners, np.array([[0, 1, 2], [0, 2, 3]]), material=mud_mat)
        t.visible_shadow = False
        kept["plates"].append(t)
    stage.hide(plate, True)
    # The stalling bead on the trickle.
    bead_mat = stage.glass("s005_bead", "#cfe8f2", kind="thick")
    bead = _ball(stage, "s005_bead", bead_mat)
    kept["bead"] = bead
    kept["bead_home"] = np.array([1.5, 1.0, terrain.height(1.5, 1.0) + 0.10])
    # The wilting sprout: stem + two furled leaves (quads), trembles in tick.
    stem_mat = stage.paint("s005_stem", "#7a9a4a", rough=0.8)
    stem = stage.shape("s005_stem", np.array([[0, 0, 0], [0.025, 0, 0.22], [-0.025, 0, 0.22]], float),
                       np.array([[0, 1, 2]]), material=stem_mat)
    stem.location = tuple(SPROUT)
    kept["stem"] = stem
    leaf_mat = stage.paint("s005_sproutleaf", "#5da34e", rough=0.7)
    leaves = []
    for i, ang in enumerate((-0.7, 0.7)):
        lf = stage.shape("s005_sleaf%d" % i,
                         np.array([[0, 0, 0.10], [0.10 * math.sin(ang), 0.10 * math.cos(ang), 0.20],
                                   [0.16 * math.sin(ang), 0.16 * math.cos(ang), 0.13]], float),
                         np.array([[0, 1, 2]]), material=leaf_mat)
        lf.location = tuple(SPROUT)
        lf.visible_shadow = False
        leaves.append(lf)
    kept["sprout_leaves"] = leaves
    # Dry crumbs from the dig.
    kept["crumbs"] = fx.burst(34, 23, (SPROUT[0] + 0.55, SPROUT[1] - 0.4, SPROUT[2] + 0.08),
                               speed=0.5, up=0.25, spread=0.08, size=(0.01, 0.035), life=(0.6, 1.6))
    kept["crumb_mat"] = props._chalky(stage.paint("s005_crumb", "#9a8a68", rough=1.0), "#9a8a68", see=0.4, soft=True)


def act(t):
    """Waddling in head-low following the stream; nosing the sprout; digging with both
    paws; paw flat on the cracked ground; ears up, decision settling."""
    if t < 10.0:
        pose = moves.walk(PATH, t, starts=2.75, speed=0.72)
        pose.pop("far", None)
        walking = pose.pop("walking", 0.0)
    else:
        pose = dict(moves.alive(t, seed=6), at=PATH[-1], heading=-52.0)
        walking = 0.0
    arrivals = fx.smooth(t, 8.2, 0.8)
    if t > 2.75 and (walking < 1.0 or arrivals > 0.0):
        arrived = dict(moves.alive(t, seed=6), at=PATH[-1], heading=-52.0)
        pose = acting.blend(pose, arrived, max(arrivals, 1.0 - walking))
    elif t <= 2.75:
        pose = dict(moves.alive(t, seed=6), at=PATH[0], heading=-100.0)
    f = t * 24.0
    # Head low following the water, then down to the sprout.
    low = fx.smooth(t, 3.0, 1.5) * (1.0 - fx.smooth(t, 9.5, 1.0))
    nose = fx.smooth(f, 150, 30) * (1.0 - fx.smooth(f, 236, 14))
    pose = moves.look_at(pose, tuple(SPROUT + np.array([0.0, 0.0, 0.12])), head=0.4)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 13.0 * low + 9.0 * nose
    pose["eyes"] = mf.lids(max(0.35 * low, moves.blinks(t)), 0.05)
    pose = moves.face(pose, "sad", 0.55 * fx.smooth(f, 240, 20))
    # The dig: both paws working at the ground, f240-f299.
    dig = fx.smooth(f, 238, 8) * (1.0 - fx.smooth(f, 296, 10))
    if dig > 0.01:
        work = math.sin(2 * math.pi * (f - 240) / 13.0)
        pose["arm_l"] = mf.arm(-48.0 - 10.0 * work, 68.0, 6.0, 16.0)
        pose["arm_r"] = mf.arm(-48.0 + 10.0 * work, 68.0, 6.0, 16.0)
        pose["crouch"] = pose.get("crouch", 0.0) + 7.0 * dig
        pose["bow"] = pose.get("bow", 0.0) + 9.0 * dig
        pose["head_nod"] = pose.get("head_nod", 0.0) + 8.0 * dig
    # Paw flat on the cracked ground at the end of the dig, held.
    press = fx.smooth(f, 296, 10) * (1.0 - fx.smooth(f, 326, 4))
    if press > 0.01:
        pose["arm_r"] = acting.blend(dict(arm_r=pose.get("arm_r", mf.arm(0, 0, 0, 0))),
                                     dict(arm_r=mf.arm(-30.0, 72.0, 10.0, 4.0)), press)["arm_r"]
        pose["crouch"] = pose.get("crouch", 0.0) + 5.0 * press
    # The decision: ears up, gaze off to the distance (frame left, upstream is left).
    decide = fx.smooth(f, 300, 18)
    if decide > 0.01:
        pose["ears"] = tuple((max(e[0], -6.0 * decide), e[1]) for e in pose.get("ears", ((0, 0), (0, 0))))
        pose["head_yaw"] = pose.get("head_yaw", 0.0) - 18.0 * decide
        pose["head_nod"] = pose.get("head_nod", 0.0) - 6.0 * decide
        pose = moves.face(pose, "resolve", decide * 0.8)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # The bead: swells to its stall at f30, trembles, sinks by f110.
    bead = kept["bead"]
    home = kept["bead_home"]
    swell = mf.ramp(t, 0.0, CUES["water_stall"])
    sink = fx.smooth(f, 66, 44)
    s = max(0.001, (0.035 + 0.030 * swell) * (1.0 - sink))
    tremble = 0.006 * math.sin(2 * math.pi * 7.0 * t) * fx.smooth(f, 30, 20) * (1.0 - sink)
    bead.location = tuple(home + np.array([tremble, 0.0, -0.06 * sink]))
    bead.scale = (s, s, s * 0.8)
    # The sprout trembles against his nose when he noses it (f192), wilting throughout.
    trem = mf.bump(f, 192, 26)
    wilt = 1.0 - 0.10 * fx.smooth(t, 0.0, 13.75)
    for lf in kept["sprout_leaves"]:
        lf.rotation_euler = (math.radians(6.0) * trem * math.sin(2 * math.pi * 3.0 * t), 0.0,
                             math.radians(-14.0) * (1.0 - wilt))
    stem = kept["stem"]
    stem.rotation_euler = (math.radians(4.0) * trem * math.sin(2 * math.pi * 3.0 * t + 0.7), 0.0, 0.0)
    # Dry crumbs from the dig.
    dt = t - CUES["dry_dig"]
    places, there = fx.fly(kept["crumbs"], dt, pull=fx.EARTH, floor=SPROUT[2] + 0.02)
    if np.any(there):
        thing = props._motes(stage, "s005_crumb", places[there], fx.fade(kept["crumbs"], dt)[there],
                             material=kept["crumb_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s005_crumb", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                            np.array([[0, 1, 2]]), material=kept["crumb_mat"])
        stage.hide(thing, True)