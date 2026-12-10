"""The valley is lost and the journey begins: the horn, the crawler, and the green swallowed by dust.

S008. 28 mm wide from behind Pao and Pebble at the grove edge: their backs small in the
lower left, the green valley breathing beyond them, the dusty ridge line rising at frame
right. Locked while the valley holds; Pebble's paw rests on Pao's shoulder as the horn
calls (three falling notes, f78) and both heads turn. The transport crawler crests the
ridge at frame right (f168), amber lamps blooming through haze, and slows; Pao clutches
the glowing vial at his chest; together they turn and look back at the grove as dust
rolls down the slope swallowing the green (f348+). One last leaf glints at the cloud's
edge. At the end they walk toward the crawler, backs to us, and the green goes dim.

The crawler is props/crawler.sculta brought whole (its empty moves it); dust banks are
soft puffs rolling down the slope; the vial pulses at Pao's chest on the 96 bpm beat.
"""
import math

import numpy as np

from kit import acting, fx, sets
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets import valley_terrain as terrain
from .pebble_seed_jars import _jar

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


FRAMES = 450
SET = "earth_valley"
CUES = {"horn_call": 3.25, "crawler_crest": 7.0, "last_look_back": 12.5, "green_swallowed": 16.5}
STILLS = (0.5, 3.25, 5.0, 7.0, 10.0, 12.5, 15.0, 16.5, 18.0, 18.7)

G = terrain.ground
STAND = np.array([WS_PAO := (2.2, -1.2)][0] if False else (2.2, -1.2, G(2.2, -1.2)))
PEBBLE_AT = (3.05, -0.55, G(3.05, -0.55))
CAM_A = np.array([0.0, -7.8, G(0.0, -7.8) + 1.7])
LOOK_A = np.array([1.2, 1.5, G(1.2, 1.5) + 1.0])
RIDGE = np.array([13.0, 6.0, G(13.0, 6.0)])


def camera(t):
    """Locked to f119; crane up two metres as the dust rises (f120-f359); hold at the
    top while the green goes soft under the haze."""
    k = fx.smooth(t, 5.0, 10.0)
    at = CAM_A + np.array([0.0, 0.4 * k, 2.0 * k])
    look = LOOK_A + np.array([0.8 * k, 0.6 * k, 0.3 * k])
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.6)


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


def _puff(stage, name, centre, radii, material):
    """A flattened soft sphere at centre: a dust bank with no card edges."""
    rings, segs = 7, 14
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
            tris.append([a, b, b + segs])
            tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def dress(stage):
    _clear_corridor(stage, CAM_A, LOOK_A, wide=1.8, keep_r=1.5)
    kept = stage.kept
    # Pebble beside Pao, backs three-quarter to camera.
    stage.paint("pebble_navy", "#22304f", rough=0.9)
    stage.paint("pebble_white", "#eceae4", rough=0.9)
    stage.paint("pebble_orange", "#f2a633", rough=0.8)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    stage.paint("pebble_eye", "#0d0d0f", rough=0.35)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=150.0)
    kept["pebble"] = pebble
    # The crawler on the ridge, lamps lit.
    crawler = stage.bring(sets.made("pao_feature/props/crawler.sculta"), name="crawler")
    stage.paint("crawler_hull", "#615747", rough=0.6, metal=0.5)
    stage.mottle("crawler_hull", "#4c4438", scale=2.0, detail=5, bump=0.2, sharp=0.5)
    stage.paint("crawler_dark", "#242220", rough=0.7, metal=0.4)
    stage.glow("crawler_lamp", "#ffb347", 3.5, lights=False)
    stage.glass("crawler_glass", "#bfd9e8", kind="thin")
    kept["crawler"] = crawler
    kept["crawler_lamps"] = [crawler[k] for k in ("lamp_l", "lamp_r", "beacon") if k in crawler]
    # The vial at Pao's chest (pulsing in tick).
    kept["vial"] = _jar(stage, "s008_vial", tuple(STAND + np.array([0.0, 0.0, -60.0])), tuple(STAND))
    kept["vial"].scale = (0.8, 0.8, 0.8)
    seed_glow = stage.glow("s008_seedglow", world.GREEN, 2.0, lights=False)
    kept["vial_seed_mat"] = seed_glow
    vseed = stage.shape("s008_vseed", np.array([[0, 0, 0], [0.02, 0, 0], [0.01, 0.015, 0.012]], float),
                        np.array([[0, 1, 2]]), material=seed_glow)
    vseed.scale = (0.8, 0.8, 0.8)
    vseed.visible_shadow = False
    kept["vseed"] = vseed
    # Dust banks: soft puffs that roll down from the ridge (tick).
    kept["banks"] = []
    for i, (bx, by, bz, sx) in enumerate(((9.0, 2.0, 2.2, 5.0), (6.0, 5.0, 1.6, 4.0), (3.0, 3.0, 1.2, 3.2))):
        mat = props._chalky(stage.paint("s008_dust%d" % i, "#c9a86a", rough=1.0), "#c9a86a", see=0.30 + 0.06 * i, soft=True)
        kept["banks"].append(_puff(stage, "s008_bank%d" % i, (bx, by, G(bx, by) + bz), (sx, sx * 0.6, 1.0 + 0.3 * i), mat))
    kept["bank_homes"] = [tuple(b.location) for b in kept["banks"]]
    # One last glinting leaf at the cloud's edge.
    leaf_mat = stage.glow("s008_lastleaf", "#8fd45a", 1.2, lights=False)
    leaf = stage.shape("s008_lastleaf", np.array([[-0.09, 0, 0], [0.09, 0, 0], [0.02, 0.18, 0.02], [-0.02, 0.18, 0.02]], float),
                       np.array([[0, 1, 2], [0, 2, 3]]), material=leaf_mat)
    leaf.location = (2.6, 1.2, G(2.6, 1.2) + 1.1)
    leaf.visible_shadow = False
    kept["last_leaf"] = leaf


def act(t):
    """Backs to us. At the horn (f78) both heads turn right toward the ridge; Pao
    clutches the vial; Pebble's flipper rests on his shoulder; together they look back
    at the grove (f300); finally they walk toward the crawler, backs to us."""
    f = t * 24.0
    walk_off = fx.smooth(f, 420, 24)
    base = STAND + np.array([2.6 * walk_off, 2.2 * walk_off, 0.0])
    base[2] = G(base[0], base[1])
    pose = dict(moves.alive(t, seed=9), at=tuple(base), heading=140.0 - 110.0 * walk_off)
    if walk_off > 0.01:
        w = moves.walk([(STAND[0], STAND[1], STAND[2]), (base[0], base[1], base[2])], t,
                       starts=f(420) if False else 17.5, speed=0.55)
        w.pop("far", None)
        w.pop("walking", None)
        pose = acting.blend(pose, w, walk_off)
    horn = fx.smooth(f, 74, 10) * (1.0 - fx.smooth(f, 170, 20))
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 26.0 * horn
    pose["ears"] = tuple((max(e[0], -4.0 * horn), e[1]) for e in pose.get("ears", ((0, 0), (0, 0))))
    clutch = fx.smooth(f, 168, 16)
    pose["arm_l"] = mf.arm(10.0, 34.0 * clutch + 12.0, 30.0 * clutch + 8.0, 14.0)
    pose["arm_r"] = mf.arm(10.0, 34.0 * clutch + 12.0, 30.0 * clutch + 8.0, 14.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 7.0 * clutch
    look_back = fx.smooth(f, 296, 14) * (1.0 - fx.smooth(f, 412, 14))
    pose["head_yaw"] = pose.get("head_yaw", 0.0) - 30.0 * look_back
    pose["head_nod"] = pose.get("head_nod", 0.0) + 5.0 * look_back
    pose = moves.face(pose, "sad", 0.4 * fx.smooth(f, 300, 30))
    pose = moves.face(pose, "resolve", 0.5 * fx.smooth(f, 420, 20))
    pose["eyes"] = mf.lids(max(0.25 * clutch, moves.blinks(t)), 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Pebble mirrors the horn turn and rests her flipper side toward Pao at the look-back.
    horn = fx.smooth(f, 74, 10) * (1.0 - fx.smooth(f, 170, 20))
    look_back = fx.smooth(f, 296, 14) * (1.0 - fx.smooth(f, 412, 14))
    walk_off = fx.smooth(f, 420, 24)
    pebble = kept["pebble"]
    pebble.place(at=(PEBBLE_AT[0] + 2.6 * walk_off, PEBBLE_AT[1] + 2.2 * walk_off, PEBBLE_AT[2]),
                 heading=150.0)
    pebble.tick(t, head_yaw=24.0 * horn - 26.0 * look_back, lean=3.0 * fx.smooth(f, 258, 20),
                bob=0.004 * math.sin(2 * math.pi * t / 3.3))
    # The crawler crests at f168 and slows to a stop by f257, facing down-left.
    crest = fx.smooth(f, 168, 40) * (1.0 - 0.75 * fx.smooth(f, 220, 37))
    crawler = kept["crawler"]
    root = crawler.get("")
    if root is not None:
        x = RIDGE[0] - 6.5 * crest
        y = RIDGE[1] - 2.5 * crest
        root.location = (x, y, G(x, y) + 0.05)
        root.rotation_euler = (0.0, 0.0, math.radians(205.0))
    # Lamps bloom through the haze as it crests.
    glow_k = fx.smooth(f, 150, 30)
    for lamp in kept["crawler_lamps"]:
        if lamp and lamp.data and lamp.data.materials:
            m = lamp.data.materials[0]
            node = m.node_tree.nodes.get("Glow")
            if node:
                node.inputs["Strength"].default_value = 3.5 * glow_k
    # Dust banks roll down the slope from f348, swallowing the grove.
    roll = fx.smooth(f, 348, 60)
    for i, bank in enumerate(kept["banks"]):
        home = kept["bank_homes"][i]
        bank.location = (home[0] - 4.5 * roll * (1.0 - 0.2 * i), home[1] - 2.5 * roll, home[2] - 0.8 * roll)
        bank.scale = (1.0 + 0.5 * roll, 1.0 + 0.5 * roll, 1.0 + 0.3 * roll)
    # The vial pulses at his chest on the 96 bpm beat; the last leaf glints then dims.
    if stage.pao is not None:
        chest = props._np(stage.socket("chest"))[:3, 3] + np.array([0.0, -0.30, -0.02])
        kept["vial"].location = tuple(chest)
        kept["vseed"].location = tuple(chest + np.array([0.0, 0.0, 0.02]))
    pulse = 0.75 + 0.45 * math.exp(-3.0 * (f % 15) / 15.0)
    stage.glows(kept["vial_seed_mat"], 2.0 * pulse)
    leaf_k = fx.smooth(f, 348, 20) * (1.0 - fx.smooth(f, 396, 24))
    kept["last_leaf"].scale = (max(0.001, leaf_k),) * 3