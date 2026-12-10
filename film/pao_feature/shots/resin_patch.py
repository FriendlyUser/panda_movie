"""A brave temporary fix: resin over the star, the whistle choked to quiet.

S037. 24 mm wide-medium from the loft deck looking up. Kibo and Frankie hang in
harnesses high under the crown, small dark shapes against the glass, ropes
crossing the stars; Kibo spreads quick-set resin over the hairline star while
Frankie follows with a curing lamp; the resin ambers, the star dulls, the leak
whistle chokes off, vapour vents from the lamp. Pao watches from the deck edge.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets.moon import _pane as _socket_pane
from .pebble_seed_jars import _box

FRAMES = 300
SET = "dome"
CUES = {"harness_swing": 1.250, "lamp_cures": 5.000, "frost_halo": 9.000, "hairline_ticks": 12.000}
STILLS = (1.25, 5.00, 9.00, 12.00)

CORNERS, MID_MOON, OUT = _socket_pane()
SOCKET = np.array(MID_MOON) + np.array([0.0, 0.0, 48.0])
OUTV = np.array(OUT, float)
LOCAL = [tuple(np.array(c) - np.array(MID_MOON)) for c in CORNERS]
T1 = np.array([-0.7071, 0.7071, 0.0])
T2 = np.cross(OUTV, T1)
T2 = T2 / np.linalg.norm(T2)
IMPACT = SOCKET + (np.array(LOCAL[0]) + np.array(LOCAL[1]) + np.array(LOCAL[2])) / 3.0  # pane centroid, matches S036
CAM_A = np.array([8.5, -6.5, 42.2])  # east, lowered under the east limb, looking NW-up at the socket
LOOK_A = np.array([4.0, 4.0, 45.5])
LIP1 = np.array([1.5, 1.5, 47.6])
LIP2 = np.array([3.2, 0.2, 47.9])
KIBO_HOME = SOCKET - OUTV * 3.2 + T1 * -1.3
FRANKIE_HOME = SOCKET - OUTV * 3.4 + T1 * 1.4
PAO_AT = (6.9, 4.0, 43.15)  # on the east deck slab (built in dress), between camera and pane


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
    """Slowly tilting up with the ropes, ending close to the patch."""
    k = fx.smooth(t, 0.0, 12.0)
    at = CAM_A + np.array([-1.5 * k, 3.0 * k, 0.6 * k])  # push NW-up toward the patch, under the limb
    look = LOOK_A * (1.0 - k) + (SOCKET + T1 * -0.8) * k
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#0a1220", 1.0)
    stage.sun(at=(0.35, 0.4, 0.85), strength=1.4, colour="#bcd2ee", soft=1.2, name="s037_sun")
    stage.lamp(at=(0.0, 6.0, 46.0), strength=14, colour="#bcd2ee", size=1.2, name="s037_rim")  # cold rim on the hanging keepers
    _bark = stage.paint("s037_bark", "#5a4630", rough=0.95)
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("bridge", "tree_vines", "hero_stalk")):
            o.hide_render = o.hide_viewport = True
        if o.type == "MESH" and o.data is not None:
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "tree_bark" in m.name:
                    o.data.materials[si] = _bark
    # Porch deck slab under Pao, on a support post down to a limb.
    _box(stage, "s037_porchdeck", np.array([6.9, 4.0, 43.05]), (1.9, 1.5, 0.12), stage.paint("s037_deckm", "#8c6842", rough=0.95))
    cs, ts = props._tube([(6.9, 4.0, 43.0), (6.9, 4.0, 40.6)], 0.14, around=8)
    stage.shape("s037_porchpost", cs, ts, material=stage.paint("s037_deckm2", "#6a5138", rough=0.95))
    # The cracked pane + star (from S036, now faint under the work ahead) + frost ring.
    pane = stage.shape("s037_pane", np.array(LOCAL, float), np.array([[0, 1, 2]]),
                       material=stage.glow("s037_panem", "#b9d9f2", 0.22, lights=False))
    pane.location = tuple(SOCKET - OUTV * 0.05)
    pane.visible_shadow = False
    kept["hair_mat"] = stage.glow("s037_hairm", "#ffffff", 1.6, lights=False)
    kept["hair0_mat"] = stage.glow("s037_hair0m", "#ffffff", 1.6, lights=False)  # ray 0 alone ticks at f288
    kept["hair"] = []
    base = IMPACT - OUTV * 0.32
    for i in range(9):
        ang = i * math.pi / 4.5 + 0.35
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        reach = (1.25 + 0.45 * ((i * 37) % 3)) * 0.26 * (0.7 + 0.3 * ((i * 53) % 4) / 3.0)  # clamped like S036 (<=0.55 m)
        cs, ts = props._tube([tuple(base), tuple(base + dirv * reach)], 0.018, around=5)
        h = stage.shape("s037_hair%d" % i, cs, ts, material=kept["hair0_mat"] if i == 0 else kept["hair_mat"])
        h.visible_shadow = False
        kept["hair"].append(h)
    ring_pts = [tuple(base + (T1 * math.cos(a) + T2 * math.sin(a)) * (0.45 * (1.0 + 0.08 * math.sin(a * 3 + 1.3)))) for a in np.linspace(0, 2 * math.pi, 25)]  # r=0.45 like S036
    cs, ts = props._tube(ring_pts, 0.05, around=5)
    ring = stage.shape("s037_ring", cs, ts, material=props._chalky(stage.paint("s037_ringm", "#eef6ff", rough=1.0), "#eef6ff", see=0.45, soft=True))
    ring.visible_shadow = False
    # Mist thread from the leak (full at f0, chokes off as the resin seals f144-200).
    kept["mist_mat"] = stage.glow("s037_mistm", "#dfeaf6", 0.5, lights=False)
    kept["mist"] = stage.shape("s037_mist", np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                               np.array([[0, 1, 2]]), material=kept["mist_mat"])
    kept["mist"].visible_shadow = False
    # Resin patch disc: grows f60-144, clear then amber.
    patch = stage.shape("s037_patch", np.array([(0.50 * math.cos(a), 0.0, 0.50 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)] + [(0, 0, 0)], float),  # r=0.50: stays inside the pane
                        np.array([[16, j, (j + 1) % 16] for j in range(16)]),
                        material=stage.glow("s037_patchm", "#ffb347", 0.15, lights=False))
    try:  # align the disc flush to the pane basis (T1, OUTV, T2)
        from mathutils import Matrix
        _pm = Matrix.Identity(4)
        _pm.col[0][:3] = tuple(T1); _pm.col[1][:3] = tuple(OUTV); _pm.col[2][:3] = tuple(T2)
        _pm.translation = tuple(IMPACT - OUTV * 0.30)
        patch.matrix_world = _pm
    except Exception:
        patch.location = tuple(IMPACT - OUTV * 0.30)
    patch.visible_shadow = False
    patch.scale = (0.001, 0.001, 0.001)
    kept["patch"] = patch
    kept["patch_mat"] = patch.data.materials[0]
    # Ropes from the crown lip to each harness (rebuilt in tick).
    rope_mat = stage.paint("s037_ropem", "#a68a5c", rough=1.0)
    kept["rope_mat"] = rope_mat
    kept["ropes"] = []
    for i in range(2):
        r = stage.shape("s037_rope%d" % i, np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                        np.array([[0, 1, 2]]), material=rope_mat)
        r.visible_shadow = False
        kept["ropes"].append(r)
    # Resin cartridge (world prop following Kibo) + curing lamp (following Frankie).
    cart_mat = stage.paint("s037_cartm", "#c8ccd2", rough=0.4, metal=0.7)
    cart = stage.shape("s037_cart", np.array([(0.09 * math.cos(a), 0.09 * math.sin(a), z) for z in (0.0, 0.45) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], float),
                       np.array([[i, (i + 1) % 10, i + 10] for i in range(10)] + [[i, i + 10, (i + 1) % 10 + 10] for i in range(10)]), material=cart_mat)
    cart.visible_shadow = False
    kept["cart"] = cart
    lamp_box = _box(stage, "s037_curlamp", np.array([0.0, 0.0, 0.0]), (0.38, 0.26, 0.16), stage.paint("s037_lampm", "#3c4046", rough=0.5, metal=0.7))
    kept["curlamp"] = lamp_box
    kept["lamp_face_mat"] = stage.glow("s037_lampfacem", "#ffb347", 0.0, lights=False)
    kept["lamp_lamp"] = stage.lamp(at=tuple(IMPACT - OUTV * 2.0), strength=0, colour="#ffb347", size=0.5, name="s037_curelamp")
    kept["vent"] = fx.burst(26, 19, tuple(IMPACT - OUTV * 2.2), speed=0.5, up=0.4, spread=(0.4, 0.4, 0.4),
                             size=(0.10, 0.28), life=(0.8, 1.6))  # softer, larger vapour puffs
    kept["vent_mat"] = props._chalky(stage.paint("s037_ventm", "#eef2f8", rough=1.0), "#eef2f8", see=0.4, soft=True)
    # The two keepers in their harnesses.
    for nm, col in (("kibo_charcoal", "#33353a"), ("kibo_pale", "#b8b4a8"), ("kibo_harness", "#bf7333"), ("kibo_steel", "#8c8f94"),
                    ("frankie_sage", "#7a8c6a"), ("frankie_head", "#8c9a7a"), ("frankie_steel", "#8c8f94"), ("frankie_dark", "#403e38"), ("frankie_wood", "#8c6842")):
        stage.paint(nm, col, rough=0.85)
    kibo = keepers.bring(stage, "kibo")
    kibo.place(at=tuple(KIBO_HOME), heading=140.0)
    kept["kibo"] = kibo
    frankie = keepers.bring(stage, "frankie")
    frankie.place(at=tuple(FRANKIE_HOME), heading=135.0)
    kept["frankie"] = frankie


def act(t):
    """Pao at the loft deck edge, small against the glass, watching the patch go on."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=37), at=PAO_AT, heading=163.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 24.0
    pose["arm_r"] = mf.arm(38.0 * fx.smooth(f, 60, 30) + 6.0, 30.0, 14.0, 14.0)  # paw shading his eyes up?
    return pose


def _sway_pos(home, t, phase):
    s1 = math.sin(2 * math.pi * t / 3.4 + phase)
    s2 = math.sin(2 * math.pi * t / 2.3 + phase * 1.7)
    return home + T1 * (0.30 * s1) + np.array([0.0, 0.0, 0.16 * s2])


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    swing_in = fx.smooth(f, 0, 59)  # swinging out from the maintenance lip f0-59
    kibo_pos = _sway_pos(KIBO_HOME, t, 0.0) * swing_in + (KIBO_HOME + np.array([-2.5, -2.5, 0.6])) * (1.0 - swing_in)
    frank_pos = _sway_pos(FRANKIE_HOME, t, 1.3) * swing_in + (FRANKIE_HOME + np.array([2.0, -3.0, 0.4])) * (1.0 - swing_in)
    kept["kibo"].place(at=tuple(kibo_pos), heading=140.0)
    kept["frankie"].place(at=tuple(frank_pos), heading=135.0)
    # Ropes from the lip to each harness top.
    for i, (lip, pos) in enumerate(((LIP1, kibo_pos), (LIP2, frank_pos))):
        top = pos + np.array([0.0, 0.0, 1.85])
        cs, ts = props._tube([tuple(lip), tuple((lip + top) / 2 + np.array([0.0, 0.0, -0.25])), tuple(top)], 0.035, around=6)
        stage.shape("s037_rope%d" % i, cs, ts, material=kept["rope_mat"])
    # Kibo works the resin f60-143; Frankie follows with the curing lamp f90+.
    reach = fx.smooth(f, 60, 40)
    cart_pos = (kibo_pos + OUTV * 1.1 + np.array([0.0, 0.0, 0.9])) * (1.0 - reach) + (IMPACT - OUTV * 1.1 + T1 * 0.5) * reach
    kept["cart"].location = tuple(cart_pos)
    kept["cart"].rotation_euler = (math.radians(65.0), 0.0, math.radians(20.0))
    lk = fx.smooth(f, 90, 40)
    fl_pos = frank_pos + OUTV * 1.0 + np.array([0.0, 0.0, 1.1])
    fl_pos = fl_pos * (1.0 - lk) + (IMPACT - OUTV * 1.6 + T1 * -0.6) * lk
    kept["curlamp"].location = tuple(fl_pos)
    kept["curlamp"].rotation_euler = (-0.9, 0.0, 0.4)
    lamp_k = fx.smooth(f, 120, 60)
    kept["lamp_lamp"].location = tuple(fl_pos + OUTV * 0.6)
    kept["lamp_lamp"].data.energy = 55.0 * lamp_k
    stage.glows(kept.get("patch_mat"), 0.35 + 0.75 * fx.smooth(f, 120, 60)) if kept.get("patch_mat") is not None else None  # translucent amber, not opaque disc
    # Kibo spreads (arm working), Frankie steadies the lamp.
    kept["kibo"].tick(t, head_yaw=10.0 * math.sin(f * 0.4) * reach, lean=10.0 * reach - 4.0,
                      bob=0.006 * math.sin(f * 0.5), arm_r_swing=52.0 * reach + 18.0 * math.sin(f * 0.9) * reach,
                      arm_l_swing=22.0)
    kept["frankie"].tick(t, head_yaw=-8.0, lean=6.0 + 6.0 * lk, bob=0.005 * math.sin(f * 0.45 + 1.0),
                         arm_r_swing=44.0 * lk + 12.0, arm_l_swing=30.0 * lk + 10.0)
    # Resin patch grows and ambers f60-227; star dulls under it; whistle chokes off.
    pk = fx.smooth(f, 60, 84)
    kept["patch"].scale = (max(0.001, pk), 1.0, max(0.001, pk))  # basis set in dress; scale only
    stage.glows(kept["hair_mat"], 1.6 * (1.0 - 0.8 * fx.smooth(f, 144, 80)))
    stage.glows(kept["hair0_mat"], 1.6 * (1.0 - 0.8 * fx.smooth(f, 144, 80)))  # ray 0 dulls too, before its f288 tick
    mk = 1.0 - fx.smooth(f, 144, 56)
    if mk > 0.02:
        base = IMPACT - OUTV * 0.32
        pts = []
        for j in range(13):
            u = j / 12.0 * mk
            wob = 0.10 * math.sin(f * 0.35 + u * 9.0) * u
            pts.append(tuple(base - OUTV * (1.7 * u) + T1 * (wob + 0.35 * u * u) + T2 * (0.12 * math.cos(u * 7.0) * u)))
        cs, ts = props._tube(pts, 0.035, around=5)
        stage.shape("s037_mist", cs, ts, material=kept["mist_mat"])
    else:
        stage.hide(kept["mist"], True)
    # One hairline ticks under the cured patch at f288: a brief bright flicker.
    tickfl = mf.bump(f, 282, 12)
    if tickfl > 0.02:
        stage.glows(kept["hair0_mat"], 0.4 + 3.2 * tickfl)  # only ray 0 ticks under the cured patch
    # Lamp exhaust vents white vapour f228+ (looping).
    if t >= 228 / 24.0:
        dtv = (t - 228 / 24.0) % 1.6
        kept["vent"].places if False else None
        places, there = fx.fly(kept["vent"], dtv, pull=-0.15, floor=40.0)
        if np.any(there):
            thing = props._motes(stage, "s037_vent", places[there] + np.array([0.0, 0.0, 0.0]), fx.fade(kept["vent"], dtv)[there],
                                 material=kept["vent_mat"], round_=True)
            stage.hide(thing, False)
