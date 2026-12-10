"""The sapling goes aboard: glass cylinder, cable, clamps and a dim green hum.

S014. 35 mm wide, low: the crane arm crosses the top of frame, the glass cylinder
descends at centre with the young sapling glowing green inside, roots wrapped in a moss
ball, and the greenhouse bay's dark mouth waits below. Locked on the empty cradle, then
a tilt up following the cable as the cylinder enters, swaying a hand's width while Pao
and Pebble below guide it with raised paws, their faces lit green through the glass; it
settles into the cradle, clamps sigh shut, leaves tremble then steady, and the green
glow brightens gently filling the bay as everyone goes still.

The bay is the ark_yard cryo bay dressed as the greenhouse mouth; the cylinder and
sapling are shape-built here (glass tube, stem, leaves, moss ball).
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 360
SET = "ark_yard"
CUES = {"cradle_opens": 0.500, "cable_tightens": 3.000, "cylinder_descends": 8.000, "clamps_close": 12.000}
STILLS = (0.50, 3.00, 8.00, 12.00, 14.50)

CRADLE = np.array([-4.45, 2.0, 0.55])
PAO_AT = (-5.45, 1.35, 0.5)
PEBBLE_AT = (-3.45, 1.35, 0.5)
CYL_TOP = np.array([-4.45, 2.0, 2.95])
CYL_SEAT = CRADLE + np.array([0.0, 0.0, 0.55])
CAM_A = np.array([-4.35, -4.7, 1.45])
LOOK_A = CRADLE + np.array([0.0, 0.0, 1.15])


def camera(t):
    """Locked on the empty cradle to f89; tilt up following the cable to f269; tilt
    back down as it seats, ending on the pair of small keepers beside it."""
    up = fx.smooth(t, 3.0, 8.75)
    down = fx.smooth(t, 10.4, 3.6)
    k = up * (1.0 - down)
    at = CAM_A + np.array([0.0, 0.5 * k, 0.25 * k])
    look = LOOK_A + np.array([0.0, 0.4 * k, 2.0 * k])
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.5)


def _tube(stage, name, centre, radii, material, segs=14, rings=5):
    corners = []
    for j in range(rings):
        z = centre[2] + radii * (j / (rings - 1) - 0.5)
        for i in range(segs):
            a = 2 * math.pi * i / segs
            corners.append((centre[0] + radii * math.cos(a), centre[1] + radii * math.sin(a), z))
    tris = []
    for j in range(rings - 1):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs])
            tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(corners, float), np.array(tris), material=material)
    obj.visible_shadow = False
    return obj


def dress(stage):
    kept = stage.kept
    for _o in list(stage.scene.objects):
        if "pod_lid" in _o.name or "pod_strip" in _o.name:
            _o.hide_render = _o.hide_viewport = True  # bay mouth reads as frame + cradle, not the set drum
    wood = stage.paint("s014_wood", "#7a5c3d", rough=0.9)
    steel = stage.paint("s014_steel", "#6d737c", rough=0.5, metal=0.75)
    # Crane arm across the top of frame + cable (tube rebuilt in tick by scaling? cable is a thin cylinder shape moved in tick).
    _box(stage, "s014_crane", np.array([-4.45, 2.0, 4.6]), (7.5, 0.35, 0.35), steel)
    _box(stage, "s014_cradlepad", CRADLE + np.array([0.0, 0.0, -0.12]), (1.7, 0.9, 0.35), stage.paint("s014_pad", "#3a3d42", rough=0.8))
    _back = stage.shape("s014_backing", np.array([[-1.7, 0, 0.0], [1.7, 0, 0.0], [1.7, 0, 2.9], [-1.7, 0, 2.9]], float),
                          np.array([[0, 1, 2], [0, 2, 3]]), material=stage.paint("s014_back", "#2c2f36", rough=0.95))
    _back.location = tuple(CRADLE + np.array([0.0, 1.15, -0.1]))
    cable_mat = stage.paint("s014_cable", "#3a3a3a", rough=0.6, metal=0.6)
    cable = stage.shape("s014_cable", np.array([[-0.03, -0.03, 0], [0.03, -0.03, 0], [0.03, 0.03, 0], [-0.03, 0.03, 0],
                                                [-0.03, -0.03, 1.0], [0.03, -0.03, 1.0], [0.03, 0.03, 1.0], [-0.03, 0.03, 1.0]], float),
                        np.array([[0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]]),
                        material=cable_mat)
    cable.visible_shadow = False
    kept["cable"] = cable
    # Padded clamps on the cradle (open wide, close at f288).
    clamp_mat = stage.paint("s014_clamp", "#8a6a4a", rough=0.9)
    kept["clamps"] = []
    for i, side in enumerate((-1, 1)):
        clamp = _box(stage, "s014_clamp%d" % i, (0.0, 0.0, 0.0), (0.18, 0.7, 0.5), clamp_mat)  # verts at origin; tick places (no double translation)
        kept["clamps"].append((clamp, side))
    # Glass cylinder + sapling: stem, leaves, moss ball, green glow disc.
    glass_mat = stage.glass("s014_cylglass", "#cfe6ff", kind="thin")
    # Tall glass cylinder (r 0.38, h 1.35) with steel caps - built part by part, parented to cyl.
    _segs = 18
    _cv = []
    for _j in range(2):
        for _i in range(_segs):
            _a = 2 * math.pi * _i / _segs
            _cv.append((0.38 * math.cos(_a), 0.38 * math.sin(_a), 1.35 * _j))
    _ct = []
    for _i in range(_segs):
        _a2, _b2 = _i, (_i + 1) % _segs
        _ct.append([_a2, _b2, _b2 + _segs]); _ct.append([_a2, _b2 + _segs, _a2 + _segs])
    cyl = stage.shape("s014_cylinder", np.array(_cv, float), np.array(_ct), material=glass_mat)
    cyl.visible_shadow = False
    _capbot = stage.shape("s014_capbot", np.array([(0.42 * math.cos(a), 0.42 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, _segs, endpoint=False)] + [(0, 0, 0.0)], float),
                          np.array([[i, (i + 1) % _segs, _segs] for i in range(_segs)]), material=steel)
    _capbot.location = (0.0, 0.0, 0.02)
    _capbot.parent = cyl
    _captop = stage.shape("s014_captop", np.array([(0.42 * math.cos(a), 0.42 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, _segs, endpoint=False)] + [(0, 0, 0.10)], float),
                          np.array([[i, (i + 1) % _segs, _segs] for i in range(_segs)]), material=steel)
    _captop.location = (0.0, 0.0, 1.33)
    _captop.parent = cyl
    kept["cyl"] = cyl
    leaf_mat = stage.glow("s014_sapleaf", world.GREEN, 1.1, lights=False)
    stem_mat = stage.paint("s014_stem", "#5da34e", rough=0.7)
    moss_mat = stage.paint("s014_moss", "#7a6540", rough=1.0)
    parts = {}
    parts["stem"] = stage.shape("s014_stem", np.array([[0, 0, -0.55], [0.03, 0, 0.45], [-0.03, 0, 0.45]], float),
                                np.array([[0, 1, 2]]), material=stem_mat)
    parts["stem"].visible_shadow = False
    moss = stage.shape("s014_moss", np.array([(0.20 * math.cos(a), 0.20 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(0, 0, -0.15)], float),
                       np.array([[i, (i + 1) % 10, 10] for i in range(10)]), material=moss_mat)
    moss.visible_shadow = False
    parts["moss"] = moss
    leaves = []
    for i in range(5):
        ang = i * 2 * math.pi / 5.0
        lf = stage.shape("s014_sapleaf%d" % i,
                         np.array([[0, 0, 0.25], [0.34 * math.cos(ang), 0.34 * math.sin(ang), 0.55],
                                   [0.16 * math.cos(ang + 0.5), 0.16 * math.sin(ang + 0.5), 0.42]], float),
                         np.array([[0, 1, 2]]), material=leaf_mat)
        lf.visible_shadow = False
        leaves.append(lf)
    parts["leaves"] = leaves
    glow_disc = stage.shape("s014_glowdisc", np.array([(0.38 * math.cos(a), 0.38 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)] + [(0, 0, 0)], float),
                            np.array([[i, (i + 1) % 12, 12] for i in range(12)]),
                            material=stage.glow("s014_glow", world.GREEN, 0.8, lights=False))
    glow_disc.visible_shadow = False
    glow_disc.scale = (0.001, 0.001, 0.001)  # saucer disc retired: interior lamp + emissive leaves carry the glow
    parts["glow"] = glow_disc
    kept["sapling"] = parts
    # Refrigerant mist puffs curling off the cradle metal.
    kept["mist_mat"] = props._chalky(stage.paint("s014_mist", "#e8f2ee", rough=1.0), "#e8f2ee", see=0.22, soft=True)
    kept["mist"] = fx.burst(40, 29, tuple(CRADLE + np.array([0.0, 0.0, 0.4])), speed=0.25, up=0.35,
                            spread=0.5, size=(0.03, 0.09), life=(1.2, 2.6))
    # Pebble guiding at right of cradle.
    stage.paint("pebble_navy", "#22304f", rough=0.9)
    stage.paint("pebble_white", "#eceae4", rough=0.9)
    stage.paint("pebble_orange", "#f2a633", rough=0.8)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    stage.paint("pebble_eye", "#0d0d0f", rough=0.35)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=-35.0)
    kept["pebble"] = pebble
    # Green fill light inside the bay, strengthening at the seat.
    stage.lamp(at=tuple(CRADLE + np.array([0.0, 0.0, 1.6])), strength=0, colour=world.GREEN, size=0.5, name="s014_greenlight")
    kept["greenlight"] = stage.thing("s014_greenlight")


def act(t):
    """Guides the cylinder down with raised paws, faces lit green; stills at the seat."""
    f = t * 24.0
    guide = fx.smooth(f, 168, 60) * (1.0 - fx.smooth(f, 264, 24))
    pose = dict(moves.alive(t, seed=14), at=tuple(PAO_AT), heading=35.0)
    pose["arm_l"] = mf.arm(12.0 + 95.0 * guide, 38.0 * guide + 10.0, 8.0, 10.0)
    pose["arm_r"] = mf.arm(12.0 + 95.0 * guide, 38.0 * guide + 10.0, 8.0, 10.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 18.0 * guide
    pose["crouch"] = pose.get("crouch", 0.0) - 3.0 * guide
    pose = moves.face(pose, "wonder", 0.45 * fx.smooth(f, 264, 30))
    pose["eyes"] = mf.lids(max(0.2 * guide, moves.blinks(t)), 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    guide = fx.smooth(f, 168, 60) * (1.0 - fx.smooth(f, 264, 24))
    pebble.tick(t, head_yaw=-16.0 * guide, lean=5.0 * guide, bob=0.005 * math.sin(2 * math.pi * t / 3.0),
                arm_r_swing=30.0 * guide, arm_l_swing=30.0 * guide)
    # Cylinder descends f72-f264 with a hand's-width sway; seats at f264.
    descend = fx.smooth(f, 72, 192)
    sway = 0.10 * math.sin(2 * math.pi * (t - 3.0) / 3.1) * (1.0 - descend)
    pos = CYL_TOP * (1.0 - descend) + CYL_SEAT * descend + np.array([sway, 0.0, 0.0])
    cyl = kept["cyl"]
    cyl.location = tuple(pos)
    sap = kept["sapling"]
    for key in ("stem", "moss", "glow"):
        obj = sap[key]
        obj.location = tuple(pos + np.array([0.0, 0.0, 0.35]))
    tremble = mf.bump(f, 264, 24)
    for lf in sap["leaves"]:
        lf.location = tuple(pos + np.array([0.0, 0.0, 0.35]))
        lf.rotation_euler = (math.radians(3.0) * tremble * math.sin(2 * math.pi * 4.0 * t), 0.0, 0.0)
    # Cable from crane arm (z 8.4) down to the cylinder top.
    cable = kept["cable"]
    top_z = 4.4
    bot_z = pos[2] + 1.42
    cable.location = (float(pos[0]), float(pos[1]), float(bot_z))
    cable.scale = (1.0, 1.0, max(0.01, top_z - bot_z))
    # Clamps close at f288.
    close = fx.smooth(f, 288, 18)
    for clamp, side in kept["clamps"]:
        clamp.location = (float(CRADLE[0] + side * (0.52 - 0.12 * close)), float(CRADLE[1]), float(CRADLE[2] + 0.55))
    # Refrigerant mist curls off the cradle until seated.
    mist_k = 1.0 - fx.smooth(f, 264, 30)
    dt = t % 2.8  # modulo-wrap into the burst life cycle so mist keeps curling (was: dead after 2.6 s)
    places, there = fx.fly(kept["mist"], dt - 0.0, pull=0.15, floor=CRADLE[2])
    if np.any(there) and mist_k > 0.01:
        thing = props._motes(stage, "s014_mist", places[there], fx.fade(kept["mist"], dt)[there] * mist_k,
                             material=kept["mist_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s014_mist", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                            np.array([[0, 1, 2]]), material=kept["mist_mat"])
        stage.hide(thing, True)
    # Green light fills the bay as it seats.
    lamp = kept.get("greenlight")
    if lamp is not None:
        lamp.data.energy = 26.0 * fx.smooth(f, 264, 30)
