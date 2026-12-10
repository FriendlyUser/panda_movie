"""Meeting Pebble: the keeper who turns the last green into a future.

S006. 50 mm two-shot medium at the seed workshop (the valley_terrain WORKSHOP nook):
Pao low at frame left, chin on the table edge; Pebble the penguin Keeper seated on a
crate at frame right, her cyan shoulder band bright against the warm shade. Between
them a row of frosted glass jars and a soft gold lamp. Her tweezers work over a tiny
seed; he watches, ear-rising into frame; she seals a jar with a cyan ring, notices him,
smiles without a word, and offers him a sealed jar to hold: he sniffs it cross-eyed and
chuffs at the glass. She taps it once and hangs it with the others; the rack glows
faintly as he watches the seeds like a small museum of futures.

Pebble is the rigid Sculta Keeper rig driven by keepers.py (NEON ruling: only Pao uses
the Panda rig). The workshop is dressed here over the valley set's WORKSHOP nook:
table, crate, jar rack, lamp.
"""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import keepers, moves, props, world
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


FRAMES = 390
SET = "earth_valley"
CUES = {"tweezer_tick": 1.0, "pao_arrives": 3.25, "jar_seal": 8.25, "shared_smile": 9.5}
STILLS = (0.5, 1.0, 3.25, 5.5, 8.25, 9.5, 11.0, 13.0, 16.0)

G = terrain.ground
WS = terrain.WORKSHOP
TABLE = np.array([WS[0], WS[1], G(*WS) + 0.62])
PEBBLE_AT = (WS[0] + 1.15, WS[1] + 0.25, G(WS[0] + 1.15, WS[1] + 0.25) + 0.42)
PAO_STAND = np.array([WS[0] - 1.05, WS[1] - 0.55, G(WS[0] - 1.05, WS[1] - 0.55)])
CAM_A = np.array([WS[0] - 0.4, WS[1] - 4.4, G(WS[0] - 0.4, WS[1] - 4.4) + 1.15])
LOOK_A = TABLE + np.array([-0.15, 0.0, 0.35])
_ARC = CAM_A[:2] - LOOK_A[:2]
_ARC = _ARC / np.linalg.norm(_ARC)


def camera(t):
    """Locked on the jar row and Pebble's flippers to f149; then a gentle fifteen-degree
    arc right around the table, two metres, bringing Pao's face and the rack into one frame."""
    k = fx.smooth(t, 6.25, 12.0)
    ang = math.radians(15.0) * k
    ca, sa = math.cos(ang), math.sin(ang)
    off = np.array([ca * _ARC[0] - sa * _ARC[1], sa * _ARC[0] + ca * _ARC[1]])
    at = np.array([LOOK_A[0] + off[0] * 4.4, LOOK_A[1] + off[1] * 4.4, CAM_A[2] + 0.06 * k])
    return dict(at=tuple(at), look=tuple(LOOK_A + np.array([-0.5 * k, 0.0, -0.1 * k])), lens=50.0, blur=0.8)


def _box(stage, name, centre, size, material, turn_z=0.0):
    x, y, z = centre
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    cs = [(x + dx, y + dy, z + dz) for dx, dy, dz in
          ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
           (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz))]
    if turn_z:
        ca, sa = math.cos(turn_z), math.sin(turn_z)
        cs = [(x + (px - x) * ca - (py - y) * sa, y + (px - x) * sa + (py - y) * ca, pz) for px, py, pz in cs]
    tris = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1),
            (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 0, 4)]
    obj = stage.shape(name, np.array(cs, float), np.array(tris), material=material)
    return obj


def _jar(stage, name, at, seed_at):
    """A frosted glass jar: cylinder body (shape), seeds inside are separate small shapes."""
    g = []
    th = np.linspace(0, 2 * math.pi, 12, endpoint=False)
    corners = []
    for (r, z) in ((0.055, 0.0), (0.06, 0.02), (0.06, 0.16), (0.045, 0.20), (0.048, 0.23)):
        for a in th:
            corners.append((r * math.cos(a), r * math.sin(a), z))
    tris = []
    for j in range(4):
        for i in range(12):
            a = j * 12 + i
            b = j * 12 + (i + 1) % 12
            tris.append([a, b, b + 12])
            tris.append([a, b + 12, a + 12])
    jar = stage.shape(name, np.array(corners, float), np.array(tris), material=stage.glass(name + "_glass", "#e8f2ee", kind="thick"))
    jar.location = tuple(at)
    jar.visible_shadow = False
    return jar


def dress(stage):
    _clear_corridor(stage, CAM_A, TABLE, wide=1.6, keep_r=1.4)
    kept = stage.kept
    wood = stage.paint("s006_wood", "#7a5a3c", rough=0.9)
    stage.mottle(wood, "#5e4630", scale=2.5, detail=5, bump=0.15, sharp=0.45)
    dark = stage.paint("s006_dark", "#4a3a28", rough=0.95)
    # Table, crate, jar rack with hanging frosted jars, gold lamp.
    _box(stage, "s006_table", TABLE + np.array([0.0, 0.0, -0.03]), (1.7, 0.7, 0.06), wood)
    for dx, dy in ((-0.75, -0.28), (0.75, -0.28), (-0.75, 0.28), (0.75, 0.28)):
        _box(stage, "s006_tleg", TABLE + np.array([dx, dy, -0.34]), (0.07, 0.07, 0.62), dark)
    crate_at = np.array([PEBBLE_AT[0], PEBBLE_AT[1], PEBBLE_AT[2] - 0.21])
    _box(stage, "s006_crate", crate_at, (0.52, 0.52, 0.42), wood, turn_z=0.2)
    stage.paint("pebble_navy", "#22304f", rough=0.9)
    stage.paint("pebble_white", "#eceae4", rough=0.9)
    stage.paint("pebble_orange", "#f2a633", rough=0.8)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    stage.paint("pebble_eye", "#0d0d0f", rough=0.35)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=-18.0)
    kept["pebble"] = pebble
    # The jar row: five frosted jars on the table, seeds inside; one empty for the sealing.
    kept["seeds"] = []
    seed_mat = stage.paint("s006_seed", "#8a5f3a", rough=0.6)
    for i in range(5):
        at = TABLE + np.array([-0.55 + 0.28 * i, 0.12, 0.0])
        _jar(stage, "s006_jar%d" % i, at + np.array([0.0, 0.0, 0.03]), at)
        for j in range(2):
            sd = stage.shape("s006_seed%d_%d" % (i, j), np.array([[0, 0, 0], [0.02, 0, 0], [0.01, 0.015, 0.012]], float),
                             np.array([[0, 1, 2]]), material=seed_mat)
            sd.location = tuple(at + np.array([0.01 * (j - 0.5), -0.01 * j, 0.05]))
            sd.visible_shadow = False
            kept["seeds"].append(sd)
    # The rack: a rail above the table's right end with the sealed jars hanging (dressed).
    rail_at = TABLE + np.array([0.55, 0.45, 0.85])
    _box(stage, "s006_rail", rail_at, (1.5, 0.05, 0.05), dark)
    kept["rack_jars"] = []
    for i in range(4):
        at = rail_at + np.array([-0.55 + 0.36 * i, 0.0, -0.28])
        jar = _jar(stage, "s006_rackjar%d" % i, at, at)
        ring = stage.shape("s006_ring%d" % i, np.array([(0.052 * math.cos(a), 0.052 * math.sin(a), z) for z in (0.17, 0.20) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], float),
                           np.array([[j, (j + 1) % 12, j + 12] for j in range(12)] + [[(j + 1) % 12, (j + 1) % 12 + 12, j + 12] for j in range(12)]), material=stage.glow("s006_ring%d" % i, world.CYAN, 1.2, lights=False))
        ring.location = tuple(at)
        ring.visible_shadow = False
        kept["rack_jars"].append((jar, ring, tuple(at)))
    # The jar Pebble seals during the shot, and the one she offers Pao.
    kept["seal_jar"] = _jar(stage, "s006_sealjar", TABLE + np.array([0.30, 0.05, 0.03]), TABLE)
    seal_ring_mat = stage.glow("s006_sealring", world.CYAN, 1.6, lights=False)
    seal_ring = stage.shape("s006_sealring", np.array([(0.052 * math.cos(a), 0.052 * math.sin(a), z) for z in (0.17, 0.20) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], float),
                            np.array([[i, (i + 1) % 12, i + 12] for i in range(12)] + [[(i + 1) % 12, (i + 1) % 12 + 12, i + 12] for i in range(12)]), material=seal_ring_mat)
    seal_ring.location = tuple(TABLE + np.array([0.30, 0.05, 0.03]))
    seal_ring.visible_shadow = False
    kept["seal_ring"] = seal_ring
    kept["seal_ring_off"] = (0.30, 0.05, -60.0)
    kept["offer_jar"] = _jar(stage, "s006_offerjar", TABLE + np.array([9.0, 9.0, -60.0]), TABLE)
    # Gold lamp: post + glowing shade + warm point light.
    lamp_at = TABLE + np.array([0.85, 0.42, 0.0])
    post = _box(stage, "s006_lamppost", lamp_at + np.array([0.0, 0.0, 0.22]), (0.05, 0.05, 0.44), dark)
    shade = stage.shape("s006_shade", np.array([[0.16, 0, 0], [0, 0.16, 0], [-0.16, 0, 0], [0, -0.16, 0], [0.05, 0, 0.14], [0, 0.05, 0.14], [-0.05, 0, 0.14], [0, -0.05, 0.14]], float),
                        np.array([[0, 1, 4], [1, 2, 5], [2, 3, 6], [3, 0, 7], [4, 5, 6], [4, 6, 7], [5, 1, 2], [5, 2, 6], [6, 2, 3], [6, 3, 7]]),
                        material=stage.glow("s006_shade_g", world.GOLD, 2.2, lights=False))
    shade.location = tuple(lamp_at + np.array([0.0, 0.0, 0.48]))
    shade.visible_shadow = False
    stage.lamp(at=tuple(lamp_at + np.array([0.0, 0.0, 0.44])), strength=26, colour=world.GOLD, size=0.12, name="s006_lamp")
    # Tweezers in Pebble's right flipper (rig part "tweezers" turns with head only via keepers;
    # here it is posed by moving the whole rig's flip via tick bob/lean; the tweezer tip works).
    kept["tweezer_seed"] = stage.shape("s006_tseed", np.array([[0, 0, 0], [0.018, 0, 0], [0.009, 0.014, 0.011]], float),
                                       np.array([[0, 1, 2]]), material=seed_mat)
    kept["tweezer_seed"].visible_shadow = False


def act(t):
    """Pao: ears rising into frame left at f78, chin on the table edge watching the
    tweezers; at the offer (f246) he sniffs the jar cross-eyed and chuffs."""
    f = t * 24.0
    arrive = fx.smooth(f, 72, 24)
    rise = fx.smooth(f, 86, 30) * (1.0 - 0.55 * fx.smooth(f, 246, 10))
    base = PAO_STAND + np.array([0.0, 0.0, -0.55 + 0.55 * rise])
    pose = dict(moves.alive(t, seed=7), at=tuple(base), heading=38.0)
    pose["crouch"] = pose.get("crouch", 0.0) + 22.0 * (1.0 - rise)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * (1.0 - rise)
    pose["eyes"] = mf.lids(max(0.3 * (1.0 - arrive), moves.blinks(t)), 0.05)
    # Tracking the tweezers: head yaw wanders with the work, then locks to Pebble at the smile.
    gaze = fx.smooth(f, 90, 20)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 9.0 * gaze * math.sin(2 * math.pi * t / 2.7)
    pose["head_yaw"] += -14.0 * fx.smooth(f, 222, 16)
    # The sniff and chuff at the offered jar (f246-f329 when sealed offer holds).
    offer = fx.smooth(f, 240, 10) * (1.0 - fx.smooth(f, 330, 14))
    if offer > 0.01:
        pose["head_nod"] = pose.get("head_nod", 0.0) + 12.0 * offer
        pose["mouth"] = pose.get("mouth", 0.0) + 0.40 * mf.bump(f, 300, 14) * offer
        pose["look"] = (2.4 * offer, -1.8 * offer)
        pose["eyes"] = mf.lids(0.35 * offer, 0.05)
        pose["breath"] = pose.get("breath", 0.0) + 0.5 * offer * math.sin(2 * math.pi * t / 0.8)
    pose = moves.face(pose, "wonder", 0.55 * fx.smooth(f, 300, 30))
    pose["crouch"] += 4.0 * mf.bump(f, 300, 10)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    # Tweezers work: two ticks a second over the seed until the seal at f198.
    work = 1.0 - fx.smooth(f, 196, 8)
    nod = 10.0 * work * math.sin(2 * math.pi * t * 2.0) + 6.0 * fx.smooth(f, 198, 10)
    smile_turn = fx.smooth(f, 222, 12)
    pebble.tick(t, head_yaw=-14.0 * smile_turn + 5.0 * work * math.sin(2 * math.pi * t * 2.0),
                lean=4.0 * work + 1.5 * smile_turn, bob=0.004 * math.sin(2 * math.pi * t / 3.1))
    # The seed in the tweezers: above the seal jar, drops in at the seal cue.
    seed = kept["tweezer_seed"]
    p = np.array(PEBBLE_AT) + np.array([-0.42, -0.28, 0.62])
    drop = fx.smooth(f, 196, 6)
    seed.location = tuple(p * (1.0 - drop) + (TABLE + np.array([0.30, 0.05, 0.10])) * drop)
    seed.scale = (1.0, 1.0, 1.0) if f < 210 else (0.001, 0.001, 0.001)
    # The seal jar glows its cyan ring at f198 and is hung on the rack by f330.
    seal = kept["seal_jar"]
    hang = fx.smooth(f, 320, 18)
    src = TABLE + np.array([0.30, 0.05, 0.03])
    dst = rail_at_target = TABLE + np.array([0.55 + 0.72, 0.45, 0.85 - 0.28])
    seal.location = tuple(src * (1.0 - hang) + dst * hang)
    # The offered jar: held toward Pao from f246 to f329.
    offer_jar = kept["offer_jar"]
    offer = fx.smooth(f, 240, 10) * (1.0 - fx.smooth(f, 330, 14))
    if offer > 0.01:
        offer_jar.location = tuple(PAO_STAND + np.array([0.55, 0.35, 1.05]))
        offer_jar.scale = (1.0, 1.0, 1.0)
    else:
        offer_jar.scale = (0.001, 0.001, 0.001)