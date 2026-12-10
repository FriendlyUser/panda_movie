"""Death reaches the last valley in the gentlest possible form: one yellow leaf.

S004. 40 mm medium close on Pao sitting among the stalks, canopy in the top third. He
chews the last of his stalk as the leaves stir and settle; a dry amber gust combs through
from frame left, curling leaf edges and threading dust through the light; one high leaf
yellows from the tip inward, shivers, lets go, and spirals down in slow wide arcs onto
his nose. He goes cross-eyed and holds perfectly still; then huffs, the leaf flips away,
his ears droop, and he looks up at the thinning canopy, worried for the first time.

The gust's leaf-flutter is carried by a burst of small leaf motes sweeping left to right
through the grove air (the set's instanced blades are static); the one falling leaf is a
small flattened sphere yellowing by material swap at let-go. Sitting from mf.sitting(),
as S003's flop left him.
"""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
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


FRAMES = 270
SET = "earth_valley"
CUES = {"gust_comb": 2.25, "leaf_let_go": 5.0, "nose_landing": 7.5, "worried_huff": 10.0}
STILLS = (0.5, 2.25, 4.0, 5.0, 6.2, 7.5, 8.5, 10.0, 10.8, 11.2)

G = terrain.ground
STAND = np.array([-3.4, -0.6, G(-3.4, -0.6)])
FACES = 20.0
CAM = np.array([-1.1, -5.4, G(-1.1, -5.4) + 0.95])
LOOK_A = STAND + np.array([0.0, 0.0, 0.95])
LOOK_UP = STAND + np.array([0.0, 0.2, 1.55])
_DIR = (LOOK_A - CAM)[:2]
_DIR = _DIR / np.linalg.norm(_DIR)


def camera(t):
    """Locked to f89; tilts up twelve degrees to follow the falling leaf to f179; then
    tilts back down to his nose, ending close on the cross-eyed face."""
    up = fx.smooth(t, 3.75, 3.5) * (1.0 - fx.smooth(t, 7.5, 2.3))
    look = LOOK_A * (1.0 - up) + LOOK_UP * up
    close = fx.smooth(t, 9.6, 1.6)
    at = CAM + np.array([_DIR[0] * 1.1 * close, _DIR[1] * 1.1 * close, -0.08 * close])
    return dict(at=tuple(at), look=tuple(look), lens=40.0,
                focus=float(np.linalg.norm(STAND + np.array([0.0, 0.0, 0.75]) - at)), blur=0.6)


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


def _leaf_pos(t):
    """The falling leaf: held high at the canopy until let-go (f120), then spiralling
    down in slow wide arcs onto his nose at f180, where it clings."""
    h = math.radians(FACES)
    fwd = np.array([-math.sin(h), -math.cos(h), 0.0])
    nose = STAND + fwd * 0.30 + np.array([0.0, 0.0, 0.86])
    u = max(0.0, min(1.0, (t - CUES["leaf_let_go"]) / (CUES["nose_landing"] - CUES["leaf_let_go"])))
    start = STAND + np.array([0.4, 1.6, 3.1])
    eased = u * u * (3.0 - 2.0 * u)
    pos = start * (1.0 - eased) + nose * eased
    sway = (1.0 - u) * 0.45
    pos = pos + np.array([sway * math.sin(2 * math.pi * 1.4 * (t - CUES["leaf_let_go"])),
                          sway * 0.7 * math.cos(2 * math.pi * 1.1 * (t - CUES["leaf_let_go"])), 0.0])
    return pos, u


def act(t):
    """Sitting, chewing the last of his stalk; still as the leaf lands on his nose,
    cross-eyed; huffs it away; ears droop; worried look up at the canopy."""
    sit = dict(mf.sitting(), yaw=0.0)
    pose = dict(moves.alive(t, seed=4), **{k: sit[k] for k in ("crouch", "plump", "foot_l", "foot_r")})
    pose.update(at=tuple(STAND), heading=FACES)
    f = t * 24.0
    # Chewing the last of the stalk to f119: jaw working, eyes half shut in content.
    chew = 1.0 - fx.smooth(f, 100, 19)
    if chew > 0.01:
        pose["mouth"] = 0.16 + 0.13 * chew * (0.5 + 0.5 * math.sin(2 * math.pi * (f - 6) / 12.0))
        pose["head_nod"] = pose.get("head_nod", 0.0) + 2.5 * chew * math.sin(2 * math.pi * (f - 6) / 12.0)
        pose["eyes"] = mf.lids(0.55 * chew + 0.25 * (1.0 - chew), 0.0)
        pose["plump"] = pose.get("plump", 0.0) + 0.03 * chew
    # The leaves stir (f0-f53) and settle: a small head lift toward the canopy sound.
    stir = mf.bump(f, 30, 46)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 4.0 * stir
    pose["ears"] = tuple((max(e[0], 0.5 * stir * 10), e[1]) for e in pose.get("ears", ((0, 0), (0, 0))))
    # Follow the falling leaf up (f120-f179), then freeze cross-eyed on his nose.
    follow = fx.smooth(f, 118, 12) * (1.0 - fx.smooth(f, 176, 6))
    if f < 178:
        pose = moves.look_at(pose, tuple(_leaf_pos(t)[0]), head=0.55)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 14.0 * follow
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 4.0 * follow
    landed = fx.smooth(f, 178, 4) * (1.0 - fx.smooth(f, 232, 6))
    if landed > 0.01:
        # Cross-eyed at the leaf on his nose, perfectly still: he sets his own pose.
        pose.update(head_nod=8.0, head_yaw=0.0, look=(2.6, -2.2), pupil=0.8,
                    eyes=mf.lids(0.12, 0.0), mouth=0.03, rock=0.0, breath=0.25)
        pose["eyes"] = acting.blend(dict(eyes=pose["eyes"]), dict(eyes=mf.lids(0.12, 0.0)), landed)["eyes"]
    # The huff at f234 (cue 240): leaf flips away, ears droop, worried look up.
    huff = mf.bump(f, CUES["worried_huff"] * 24 - 3, 9)
    worried = fx.smooth(f, 240, 16)
    if huff > 0.01:
        pose["mouth"] = max(pose.get("mouth", 0.0), 0.55 * huff)
        pose["head_nod"] = pose.get("head_nod", 0.0) + 7.0 * huff
        pose["squash"] = pose.get("squash", 0.0) + 0.04 * huff
    pose = moves.face(pose, "sad", worried * 0.8)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 22.0 * worried   # up at the thinning canopy
    pose["look"] = (pose.get("look", (0.0, 0.0))[0], 3.0 * worried)
    pose["ears"] = tuple((e[0] + 15.0 * worried, e[1] + 10.0 * worried) for e in pose.get("ears", ((0, 0), (0, 0))))
    return pose


def dress(stage):
    kept = stage.kept
    # The falling leaf: green until let-go, yellowed after (material swapped in tick).
    leaf_g = stage.paint("s004_leaf_g", "#57a84b", rough=0.7)
    leaf_y = stage.paint("s004_leaf_y", "#c9a13b", rough=0.8)
    leaf = _ball(stage, "s004_leaf", leaf_g)
    leaf.scale = (0.17, 0.06, 0.014)
    kept["leaf"] = leaf
    kept["leaf_mats"] = (leaf_g, leaf_y)
    # Gust dust threads and leaf flutter motes, swept left to right from the gust cue.
    kept["gust"] = fx.burst(260, 17, (STAND[0] - 3.0, STAND[1] + 1.0, STAND[2] + 2.0),
                            speed=1.0, up=0.5, spread=(0.4, 2.5, 1.8), size=(0.01, 0.05), life=(1.6, 3.2))
    kept["gust_mat"] = props._chalky(stage.paint("s004_gust", "#c9a86a", rough=1.0), "#c9a86a", see=0.35, soft=True)
    shape, faces = None, None
    # Amber shaft light slanting with the gust, strengthening through f54-f119.
    stage.shaft("s004_gustlight", at=(STAND[0] - 4.0, STAND[1] + 2.5, STAND[2] + 5.0),
                look=(STAND[0] + 1.0, STAND[1] - 1.5, STAND[2] + 0.3), wide=1.6, strength=0.12)
    _clear_corridor(stage, CAM, STAND, wide=1.2, keep_r=1.4)


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    gust = fx.smooth(f, 54, 30) * (1.0 - fx.smooth(f, 150, 40))
    # Dust threads crossing the light during the gust.
    _dt = t - CUES["gust_comb"]
    places, there = fx.fly(kept["gust"], _dt, pull=0.9,
                           floor=STAND[2] + 0.05)
    drift = np.array([1.6 * gust * max(0.0, _dt), 0.0, 0.0])
    if np.any(there):
        thing = props._motes(stage, "s004_gust", places[there] + drift,
                             fx.fade(kept["gust"], _dt)[there] * (0.4 + 0.6 * gust),
                             material=kept["gust_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s004_gust", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                            np.array([[0, 1, 2]]), material=kept["gust_mat"])
        stage.hide(thing, True)
    # The leaf: held, yellowing, spiralling down, clinging, then flipped away.
    leaf = kept["leaf"]
    pos, u = _leaf_pos(t)
    yellowing = fx.smooth(f, 108, 12)
    leaf.data.materials[0] = kept["leaf_mats"][1] if yellowing > 0.5 else kept["leaf_mats"][0]
    if f < CUES["worried_huff"] * 24 - 2:
        leaf.location = tuple(pos + np.array([0.0, 0.0, -0.85 * u * u * (1.0 - u)]))
        if f >= CUES["nose_landing"] * 24:
            leaf.location = tuple(pos)
        leaf.rotation_euler = (u * 9.0, 0.4 * math.sin(2 * math.pi * u * 3), u * 7.0)
        leaf.scale = (0.17, 0.06, 0.014)
    else:
        # The huff flips it off to the right and down.
        v = max(0.0, (f - (CUES["worried_huff"] * 24 - 2))) / 24.0
        leaf.location = tuple(pos + np.array([0.55 * v, 0.30 * v, 0.35 * v - 2.2 * v * v]))
        leaf.rotation_euler = (v * 14.0, 0.0, v * 9.0)
        leaf.scale = (0.17, 0.06, 0.014)
