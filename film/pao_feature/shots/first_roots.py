"""The sapling goes in at the exact middle of the dome, and seasons race past.

S026. 24 mm wide from the first terrace at 1.5 m across the valley's middle: the young
seed-tree at (0,0,0) in a ring of soft soil, the 96 m shell behind, stone riverbeds
carving grey ribbons through the floor. The five keepers lower the root ball; seasons
sweep (green, gold summer/autumn, winter pale); the river cracks open in a white rush;
Pao runs to the edge and splashes both feet, laughing.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets import dome_terrain as terrain
from .pebble_seed_jars import _box


def _g(x, y):
    return float(terrain.ground(x, y))


G0 = _g(0.0, 0.0)  # valley floor at the socket: the terrain mesh stands ~0.3 m above z=0 here

FRAMES = 360
SET = "dome"
CUES = {"sapling_planted": 1.500, "roots_grip": 5.000, "river_rush": 9.000, "pao_splashes": 14.000}
STILLS = (1.50, 5.00, 9.00, 13.00, 14.90)

CAM_A = np.array([-4.5, -16.0, 2.6])
LOOK_A = np.array([1.0, 3.0, 2.4])


def _ball(stage, name, centre, radii, material):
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
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Locked wide for the seasons; gentle push toward Pao's feet at the river f300+."""
    k = fx.smooth(t, 12.5, 2.4)
    at = CAM_A + np.array([2.0 * k, 3.5 * k, -0.6 * k])
    look = LOOK_A + (np.array([0.3, -6.5, 1.0]) - LOOK_A) * k  # ends on Pao splashing at the river's south edge
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    # Living light for the golden age (the set is built in its dead palette).
    stage.sky("#b8cce8", 1.0)
    stage.sun(at=(0.35, -0.25, 0.85), strength=4.5, colour=world.SUNLIGHT, soft=1.2, name="s026_sun")
    _warmfloor = stage.paint("s026_warmfloor", "#8a7a5c", rough=1.0)
    kept["floor_mat"] = _warmfloor  # greened by the seasons in tick
    for _o in list(stage.scene.objects):
        if _o.type == "MESH":
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and "dome_silt" in _m.name:
                    _o.data.materials[_si] = _warmfloor
    stage.paint("grove_bone", "#5da34e", rough=0.8)
    stage.paint("grove_grey", "#4c7a3f", rough=0.85)
    # Hide every late-film set piece: our sapling grows here from a root ball, and the ramp,
    # cabins, bridges, bamboo and lit loft lantern are not built yet in the golden age.
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("great_tree", "tree_vines", "ramp", "spiral", "cabin", "stairs", "bridge", "bamboo", "grove", "hero_stalk", "loft_lantern", "dome_halo", "loft_", "fork_", "landing")):
            o.hide_render = o.hide_viewport = True
    # Soft soil ring + socket at the centre.
    _ball(stage, "s026_soil", (0.0, 0.0, G0 + 0.05), (2.6, 2.6, 0.35), stage.paint("s026_soilm", "#5d4c36", rough=1.0))
    # Root ball (lowers f0-59) + trunk + branches + leaf clusters (parented to trunk root).
    rootball = _ball(stage, "s026_rootball", (0.0, 0.0, G0 + 0.9), (0.55, 0.55, 0.45), stage.paint("s026_rootm", "#6b5638", rough=1.0))
    kept["rootball"] = rootball
    trunk_mat = stage.paint("s026_trunk", "#6e5a44", rough=0.9)
    _segs = 12
    _tv = []
    for _j in range(5):
        _r = 0.16 - 0.02 * _j
        for _i in range(_segs):
            _a = 2 * math.pi * _i / _segs
            _tv.append((_r * math.cos(_a), _r * math.sin(_a), 0.45 * _j))
    _tt = []
    for _j in range(4):
        for _i in range(_segs):
            _a, _b = _j * _segs + _i, _j * _segs + (_i + 1) % _segs
            _tt.append([_a, _b, _b + _segs]); _tt.append([_a, _b + _segs, _a + _segs])
    trunk = stage.shape("s026_trunk", np.array(_tv, float), np.array(_tt), material=trunk_mat)
    trunk.location = (0.0, 0.0, G0 + 0.45)
    kept["trunk"] = trunk
    leaf_mat = stage.paint("s026_leaf", "#5da34e", rough=0.8)
    kept["leaf_mat"] = leaf_mat
    kept["canopy"] = []
    for i, p in enumerate(((0.0, 0.0, 1.85), (0.45, 0.25, 1.65), (-0.4, -0.3, 1.7), (0.15, -0.45, 1.55), (-0.25, 0.4, 1.75))):
        c = _ball(stage, "s026_canopy%d" % i, tuple(np.array(p) + np.array([0.0, 0.0, G0 + 0.45])), (0.85, 0.85, 0.65), leaf_mat)  # anchored on the trunk top (local z 1.8)
        kept["canopy"].append((c, np.array(p, float)))
    # Falling leaves for the autumn beat (cycled in tick).
    kept["falling"] = []
    for i in range(10):
        lf = stage.shape("s026_fall%d" % i, np.array([[0, 0, 0], [0.09, 0.01, 0.12], [0.02, 0.02, 0.22], [-0.07, 0.01, 0.08]], float),
                         np.array([[0, 1, 2], [0, 2, 3]]), material=leaf_mat)
        lf.visible_shadow = False
        kept["falling"].append((lf, i))
    # The river: terrain-hugging subdivided strip south of the tree (camera side), z=ground+0.08
    # per vertex, with a brighter foam centreline strip above it.
    def _strip(name, y0, y1, lift, mat):
        xs = np.linspace(-14.0, 14.0, 15)
        verts = []
        for yy in (y0, y1):
            for xx in xs:
                verts.append((float(xx), yy, _g(float(xx), yy) + lift))
        tris = []
        for i in range(len(xs) - 1):
            tris.append([i, i + 1, i + 15]); tris.append([i + 1, i + 16, i + 15])
        o = stage.shape(name, np.array(verts, float), np.array(tris, int), material=mat)
        o.visible_shadow = False
        o.scale = (0.001, 1.0, 1.0)
        return o
    water = _strip("s026_river", -6.9, -5.1, 0.08, stage.glow("s026_waterm", "#bfd8f2", 0.45, lights=False))
    kept["river"] = water
    kept["foam"] = _strip("s026_foam", -6.25, -5.75, 0.13, stage.glow("s026_foamm", "#eef6ff", 0.7, lights=False))
    kept["spray"] = fx.burst(50, 19, (0.0, -6.0, _g(0.0, -6.0) + 0.35), speed=0.9, up=0.8, spread=(2.5, 0.5, 0.3),
                               size=(0.03, 0.09), life=(0.6, 1.4))
    kept["spray_mat"] = props._chalky(stage.paint("s026_spray", "#eef6ff", rough=1.0), "#eef6ff", see=0.55, soft=True)
    kept["splash"] = fx.burst(40, 19, (0.3, -6.2, _g(0.3, -6.2) + 0.25), speed=0.7, up=1.0, spread=(0.5, 0.3, 0.3),
                               size=(0.02, 0.06), life=(0.5, 1.0))  # Pao's feet at f332+
    # Watering can Pao staggers under, then drops at the river.
    can_mat = stage.paint("s026_can", "#7a8c9a", rough=0.5, metal=0.6)
    can = _ball(stage, "s026_can", (2.4, 1.6, _g(2.4, 1.6) + 0.3), (0.34, 0.30, 0.30), can_mat)
    can.scale = (0.8, 0.8, 0.65)
    _cs, _ts = props._tube([(0.22, 0.0, 0.10), (0.52, 0.0, 0.30)], 0.055, around=6)  # spout
    _spout = stage.shape("s026_spout", _cs, _ts, material=can_mat)
    _spout.parent = can
    _cs, _ts = props._tube([(-0.22, 0.0, 0.18), (0.0, 0.0, 0.42), (0.22, 0.0, 0.18)], 0.03, around=6)  # handle arc
    _handle = stage.shape("s026_handle", _cs, _ts, material=can_mat)
    _handle.parent = can
    kept["can"] = can
    # The five keepers around the socket, lowering together.
    for nm, col in (("twiga_gold", "#d9a84d"), ("twiga_head", "#e0b363"), ("twiga_spot", "#734d29"), ("twiga_dark", "#61442a"),
                    ("frankie_sage", "#7a8c6a"), ("frankie_head", "#8c9a7a"), ("frankie_steel", "#8c8f94"), ("frankie_dark", "#403e38"), ("frankie_wood", "#8c6842"),
                    ("kibo_charcoal", "#33353a"), ("kibo_pale", "#b8b4a8"), ("kibo_harness", "#bf7333"), ("kibo_steel", "#8c8f94"),
                    ("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212"),
                    ("pebble_navy", "#22304f"), ("pebble_white", "#eceae4"), ("pebble_orange", "#f2a633"), ("pebble_steel", "#8c8f94"), ("pebble_crayon", "#3a78ff"), ("pebble_eye", "#0d0d0f")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    kept["crew"] = {}
    for nm, at, hd in (("twiga", (-1.6, 1.4, _g(-1.6, 1.4)), 130.0), ("frankie", (1.5, 1.2, _g(1.5, 1.2)), -130.0),
                       ("kibo", (1.7, -1.3, _g(1.7, -1.3)), -105.0), ("ember", (-1.7, -1.2, _g(-1.7, -1.2)), 105.0),
                       ("pebble", (0.2, -1.9, _g(0.2, -1.9)), 178.0)):
        rig = keepers.bring(stage, nm)
        rig.place(at=at, heading=hd)
        kept["crew"][nm] = rig


def act(t):
    """Staggers in with the watering can, watches the seasons, runs to the river and
    splashes both feet, laughing at the camera."""
    f = t * 24.0
    run = fx.smooth(f, 300, 36)
    at = np.array([2.4, 1.6, _g(2.4, 1.6)]) * (1.0 - run) + np.array([0.3, -6.7, _g(0.3, -6.7)]) * run  # feet in the river's south edge, facing camera
    pose = dict(moves.alive(t, seed=26), at=tuple(at), heading=180.0 - 160.0 * run)
    stagger = (1.0 - run) * fx.smooth(f, 0, 20)
    pose["crouch"] = pose.get("crouch", 0.0) + 8.0 * stagger
    pose["arm_l"] = mf.arm(30.0 * stagger + 8.0, 34.0 * stagger + 20.0, 16.0, 14.0)
    pose["arm_r"] = mf.arm(30.0 * stagger + 8.0, 34.0 * stagger + 20.0, 16.0, 14.0)
    splash = fx.smooth(f, 336, 14)
    if splash > 0.01:
        pose["arm_l"] = mf.arm(45.0 * splash, 30.0 * splash + 8.0, 30.0, 14.0)
        pose["arm_r"] = mf.arm(45.0 * splash, 30.0 * splash + 8.0, 30.0, 14.0)
        pose["mouth"] = 0.7 * splash
        pose["head_nod"] = pose.get("head_nod", 0.0) - 10.0 * splash
    pose = moves.face(pose, "wonder", 0.4 * fx.smooth(f, 100, 40))
    return pose


def _season_colour(f):
    """Leaf colour through the seasons: spring green -> summer gold (f132-215) -> pale winter."""
    spring = (0.08, 0.55, 0.10)
    gold = (0.90, 0.52, 0.08)
    winter = (0.42, 0.48, 0.50)
    k1 = fx.smooth(f, 132, 60)
    k2 = fx.smooth(f, 200, 40)
    c = tuple(spring[i] * (1.0 - k1) + gold[i] * k1 for i in range(3))
    c = tuple(c[i] * (1.0 - k2) + winter[i] * k2 for i in range(3))
    return c


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Keepers lower the root ball f0-59, then straighten to watch.
    lower = 1.0 - fx.smooth(f, 0, 59)
    for nm, rig in kept["crew"].items():
        rig.tick(t, head_yaw=0.0, lean=14.0 * lower, bob=0.005 * math.sin(2 * math.pi * t / 3.4),
                 arm_r_swing=38.0 * lower, arm_l_swing=38.0 * lower)
    rootball = kept["rootball"]
    rootball.location = (0.0, 0.0, G0 + 0.30 + 0.55 * lower)
    # Sapling growth: trunk lengthens/thickens, canopy swells through the seasons.
    grow = fx.smooth(f, 40, 180)
    trunk = kept["trunk"]
    trunk.scale = (0.7 + 1.6 * grow, 0.7 + 1.6 * grow, 0.45 + 2.6 * grow)
    _sz = 0.45 + 2.6 * grow
    for c, off in kept["canopy"]:
        s = (0.35 + 0.75 * grow) * (1.0 - 0.45 * fx.smooth(f, 200, 40))  # winter: canopy thins
        c.scale = (s, s, s)
        c.location = (off[0] * (0.5 + 1.0 * grow), off[1] * (0.5 + 1.0 * grow), G0 + 0.45 + off[2] * _sz)
    # Seasonal leaf colour (Principled base colour lerp).
    lm = kept.get("leaf_mat")
    if lm is not None:
        try:
            bsdf = lm.node_tree.nodes.get("Principled BSDF")
            if bsdf is not None:
                c = _season_colour(f)
                bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
        except Exception:
            pass
    # Terraces green with spring/summer, pale again in winter.
    fm = kept.get("floor_mat")
    if fm is not None:
        try:
            fbsdf = fm.node_tree.nodes.get("Principled BSDF")
            if fbsdf is not None:
                sc = _season_colour(f)
                gk = 0.55 * fx.smooth(f, 60, 120) * (1.0 - fx.smooth(f, 216, 60)) + 0.25 * fx.smooth(f, 216, 60)
                brown = (0.27, 0.19, 0.10)
                fbsdf.inputs["Base Color"].default_value = tuple(brown[i] * (1.0 - gk) + sc[i] * gk for i in range(3)) + (1.0,)
        except Exception:
            pass
    # Falling autumn leaves f132-215 (and a few in winter).
    leaf_on = fx.smooth(f, 132, 30) * (1.0 - fx.smooth(f, 215, 30)) + 0.4 * fx.smooth(f, 216, 30) * (1.0 - fx.smooth(f, 280, 30))
    for lf, i in kept["falling"]:
        cyc = ((f * 0.9 + i * 37.0) % 90.0) / 90.0
        lf.location = (math.sin(i * 2.4) * (1.2 + cyc), math.cos(i * 1.9) * 1.2, G0 + 4.2 * grow * (1.0 - cyc) + 0.3)
        lf.rotation_euler = (f * 0.1 + i, 0.0, f * 0.07 + i * 2.0)
        lf.scale = (max(0.001, leaf_on),) * 3
    # River rushes f216+, spray hanging in the light.
    river = kept["river"]
    _rush = max(0.001, fx.smooth(f, 200, 40))  # visibly arriving by the f216 cue
    river.scale = (_rush, 1.0, 1.0)
    kept["foam"].scale = (_rush, 1.0, 1.0)
    river.hide_render = river.hide_viewport = f < 200  # no pre-rush sliver lying on the sand
    kept["foam"].hide_render = kept["foam"].hide_viewport = f < 200
    dt = (t - 216 / 24.0) % 1.4  # looping river spray: alive at every later beat
    if t >= 216 / 24.0:
        places, there = fx.fly(kept["spray"], dt, pull=fx.EARTH, floor=_g(0.0, -6.0) + 0.1)
        if np.any(there):
            thing = props._motes(stage, "s026_spray", places[there], fx.fade(kept["spray"], dt)[there],
                                 material=kept["spray_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s026_spray", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["spray_mat"])
            stage.hide(thing, True)
    # Splash droplets at Pao's feet, looping from f332.
    dts = (t - 332 / 24.0) % 1.2
    if t >= 332 / 24.0:
        places, there = fx.fly(kept["splash"], dts, pull=fx.EARTH, floor=_g(0.3, -6.2) + 0.05)
        if np.any(there):
            thing = props._motes(stage, "s026_splash", places[there], fx.fade(kept["splash"], dts)[there],
                                 material=kept["spray_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s026_splash", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["spray_mat"])
            stage.hide(thing, True)
    # Watering can rides with Pao (set down at the river f300+).
    can = kept["can"]
    run = fx.smooth(f, 300, 36)
    _gz0, _gz1 = _g(2.4, 1.6) + 0.3, _g(-0.55, -7.3) + 0.2
    can.location = (2.4 - 2.95 * run, 1.6 - 8.9 * run, _gz0 * (1.0 - run) + _gz1 * run)  # set down on the sand at Pao's left
    can.rotation_euler = (0.3 * (1.0 - run), 0.0, 0.2 * math.sin(f * 0.4) * (1.0 - run))
