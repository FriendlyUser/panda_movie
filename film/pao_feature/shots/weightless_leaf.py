"""Weightlessness: a leaf becomes the brightest small thing in the cabin.

S021. 35 mm medium inside the cabin, porthole stars upper left, Pao buckled at centre.
A green bamboo leaf slips from his pouch and hangs in the air, drifts past his nose
(cross-eyed tracking, ears floating up); he unbuckles strap by strap, lifts off the
seat, pushes off into a slow delighted tumble, pats his floating belly twice more,
and catches the leaf between two paws at his chest beside the vial.
"""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 420
SET = "ark_cabin"
CUES = {"leaf_slips": 1.000, "buckle_open": 6.000, "slow_tumble": 9.000, "floating_pat": 13.000}
STILLS = (1.00, 4.00, 6.00, 9.00, 13.00, 17.40)

PAO_AT = (0.0, 1.05, 0.55)
CAM_A = np.array([0.35, -1.9, 1.45])
LOOK_A = np.array([-0.1, 1.2, 1.5])


def camera(t):
    """Locked as the leaf falls to f119; gentle arc drift f120-299 around the tumble;
    settles back to a calm medium f300+."""
    f = t * 24.0
    arc = fx.smooth(f, 120, 180) * (1.0 - fx.smooth(f, 300, 60))
    at = CAM_A + np.array([0.55 * math.sin(math.pi * arc) - 0.2 * arc, 0.25 * arc, 0.18 * math.sin(math.pi * arc)])
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=35.0, blur=0.5)


def _ball(stage, name, centre, radii, material):
    rings, segs = 6, 12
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


def dress(stage):
    kept = stage.kept
    seat_mat = stage.paint("s021_seat", "#566774", rough=0.85)
    _box(stage, "s021_seatbase", np.array([0.0, 1.18, 0.32]), (0.66, 0.6, 0.55), seat_mat)
    _box(stage, "s021_seatback", np.array([0.0, 1.42, 0.95]), (0.66, 0.16, 1.05), seat_mat)
    # Harness straps (rotate open at f144) + buckles.
    strap_mat = stage.paint("s021_strap", "#b86b2e", rough=0.8)
    kept["straps"] = []
    for i, cx in enumerate((-0.13, 0.13)):
        s = stage.shape("s021_strap%d" % i, np.array([[-0.035, 0, -0.22], [0.035, 0, -0.22], [0.035, 0, 0.22], [-0.035, 0, 0.22]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=strap_mat)
        s.location = (cx, 0.70, 1.02)
        s.rotation_euler = (0.15, 0.0, 0.5 if i == 0 else -0.5)
        s.visible_shadow = False
        kept["straps"].append((s, -1 if i == 0 else 1))
    kept["buckle"] = _box(stage, "s021_buckle", np.array([0.0, 0.66, 1.02]), (0.16, 0.05, 0.12),
                          stage.paint("s021_bucklem", "#9a9da2", rough=0.35, metal=0.85))
    kept["buckle"].visible_shadow = False
    # The bamboo leaf (built at origin, drifted in tick).
    leaf_mat = stage.glow("s021_leaf", "#7fe08a", 1.1, lights=False)
    leaf = stage.shape("s021_leaf", np.array([[0, 0, 0], [0.05, 0.01, 0.10], [0.035, 0.015, 0.20], [0, 0.02, 0.28], [-0.035, 0.015, 0.20], [-0.05, 0.01, 0.10], [0, 0.03, 0.14]], float),
                       np.array([[6, 0, 1], [6, 1, 2], [6, 2, 3], [6, 3, 4], [6, 4, 5], [6, 5, 0]]), material=leaf_mat)
    leaf.visible_shadow = False
    kept["leaf"] = leaf
    # Stars beyond the porthole (upper left of frame through the glass).
    star_mat = stage.glow("s021_star", "#dfeaff", 2.2, lights=False)
    rng = np.random.default_rng(21)
    for i in range(18):
        _ball(stage, "s021_star%d" % i,
              (rng.uniform(-1.6, 1.6), rng.uniform(3.2, 6.0), rng.uniform(1.2, 3.6)),
              (0.035, 0.035, 0.035), star_mat)
    # Soft cabin fill so the weightless drift reads.
    stage.lamp(at=(1.3, -1.0, 2.8), strength=22, colour="#ffe9c4", size=0.4, name="s021_fill")  # off the porthole axis
    kept["vial_mat"] = stage.glow("s021_vialglow", world.GREEN, 1.4, lights=False)
    from .pebble_seed_jars import _jar
    kept["vial"] = _jar(stage, "s021_vial", (0.1, 0.62, 0.92), (0.1, 0.62, 0.92))
    kept["vial"].scale = (0.7, 0.7, 0.7)
    kept["vial_seed"] = _ball(stage, "s021_vialseed", (0.1, 0.6, 0.95), (0.035, 0.035, 0.035), kept["vial_mat"])


def _leaf_path(f):
    """Leaf drift: slips at f24, hangs, crosses past the nose f60-131, wanders in the
    tumble current, gathered to the chest f372-419 (chest target handled in tick)."""
    slip = fx.smooth(f, 24, 30)
    p0 = np.array([0.18, 0.62, 0.85])
    p1 = np.array([-0.05, 0.42, 1.52])   # past the nose
    p2 = np.array([0.45, 0.35, 1.75])    # wandering upper right in the current
    k1 = fx.smooth(f, 24, 107)
    base = p0 * (1.0 - k1) + p1 * k1
    k2 = fx.smooth(f, 180, 120)
    base = base * (1.0 - k2) + p2 * k2
    sway = np.array([0.06 * math.sin(f * 0.045), 0.03 * math.sin(f * 0.07 + 1.0), 0.05 * math.sin(f * 0.055 + 2.0)])
    return base + sway * slip


def act(t):
    """Buckled and cross-eyed tracking; unbuckles, lifts off, slow tumble with silent
    laugh; belly pats; gathers the leaf to his chest."""
    f = t * 24.0
    free = fx.smooth(f, 132, 60)          # unbuckling f132-192
    lift = fx.smooth(f, 192, 24)          # lifts off the seat
    tumble = fx.smooth(f, 216, 84)        # head-over-heels f216-299
    pat = mf.bump(f, 312, 14) + mf.bump(f, 336, 14) + mf.bump(f, 360, 14)
    base = moves.alive(t, seed=21)
    sit = dict(mf.sitting(), yaw=0.0)
    sitpose = dict(base, at=PAO_AT, heading=0.0)
    for kk in ("crouch", "plump", "foot_l", "foot_r"):
        sitpose[kk] = sit[kk]
    pose = acting.blend(sitpose, dict(base, at=PAO_AT, heading=0.0), lift)
    # Seat release: rises 0.28 m, legs trail, pitch rolls with the tumble.
    pose["at"] = (PAO_AT[0] + 0.10 * math.sin(math.pi * tumble), PAO_AT[1] - 0.25 * lift,
                  PAO_AT[2] + 0.30 * lift + 0.06 * math.sin(2 * math.pi * t / 3.4) * lift)
    pose["heading"] = 360.0 * tumble  # full slow tumble: ends facing camera for pats + gather
    pose["head_nod"] = pose.get("head_nod", 0.0) - 55.0 * math.sin(math.pi * tumble) + 22.0 * fx.smooth(f, 372, 30)
    # Tracking the leaf cross-eyed before release.
    track = fx.smooth(f, 60, 30) * (1.0 - free)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 18.0 * track * math.sin(2 * math.pi * (f - 60) / 70.0)
    # Paws float out like a swimmer; belly pats; final gather.
    swim = free * (1.0 - fx.smooth(f, 372, 30))
    pose["arm_l"] = mf.arm(38.0 * swim + 6.0, 30.0 * swim + 8.0, 38.0 * swim, 14.0)
    pose["arm_r"] = mf.arm(38.0 * swim + 6.0, 30.0 * swim + 8.0, 38.0 * swim, 14.0)
    if pat > 0.01:  # paws ON the belly (mf.on_belly blend, as S003)
        for _side, _key in ((1, "arm_r"), (-1, "arm_l")):
            _want = mf.on_belly(_side, 0.0)
            _cur = pose[_key]
            pose[_key] = tuple(_cur[i] + (_want[i] - _cur[i]) * min(1.0, pat) for i in range(5))
        pose["plump"] = pose.get("plump", 0.0) + 0.10 * pat
        pose["mouth"] = max(pose.get("mouth", 0.0), 0.5 * pat)
    gather = fx.smooth(f, 372, 30)
    if gather > 0.01:  # cupping the leaf at his chest, beside the vial
        for _side, _key in ((1, "arm_r"), (-1, "arm_l")):
            _want = mf.on_belly(_side, 0.0)
            _cur = pose[_key]
            pose[_key] = tuple(_cur[i] + (_want[i] - _cur[i]) * gather for i in range(5))
    pose["eyes"] = mf.lids(0.15, 0.05)
    pose = moves.face(pose, "wonder", 0.5 * free)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Straps swing open and float at f144-200.
    open_k = fx.smooth(f, 144, 20)
    for s, side in kept["straps"]:
        s.rotation_euler = (0.15 - 0.8 * open_k, 0.3 * side * open_k, (0.5 if side < 0 else -0.5) * (1.0 - 1.6 * open_k))
        s.location = (side * 0.13 + side * 0.22 * open_k, 0.70 - 0.18 * open_k,
                      1.02 + 0.10 * math.sin(f * 0.09 + side) * open_k)
    kept["buckle"].scale = (max(0.001, 1.0 - open_k),) * 3
    # Leaf: path, then gathered to the chest beside the vial f372-419.
    leaf = kept["leaf"]
    pos = _leaf_path(f)
    gait = fx.smooth(f, 372, 40)
    if gait > 0.01 and stage.pao is not None:
        chest = props._np(stage.socket("chest"))[:3, 3] + np.array([0.08, -0.20, -0.06])  # low at the chest, beside the vial (not over the eye)
        pos = pos * (1.0 - gait) + chest * gait
    leaf.location = tuple(pos)
    leaf.rotation_euler = (0.4 * math.sin(f * 0.11), 0.3 * math.sin(f * 0.09 + 1.0), f * 0.03)
    # Vial rides the chest, ticking.
    if stage.pao is not None:
        chest = props._np(stage.socket("chest"))[:3, 3]
        kept["vial"].location = tuple(chest + np.array([0.14, -0.18, -0.04]))
        kept["vial"].rotation_euler = (0.3, 0.0, 0.2)
        kept["vial_seed"].location = tuple(chest + np.array([0.14, -0.20, 0.0]))
    stage.glows(kept["vial_mat"], 1.0 + 1.2 * math.exp(-3.0 * ((f % 15) / 15.0)))
