"""The grove again, and Pao the clown of the golden age.

S027. 35 mm medium-wide in the bamboo grove, stalks framing the edges, Pao fully round
at centre with three bamboo stalks: bow, juggle peak with crossed eyes, Ember and
Frankie clapping silently on the stone bench behind, the catch, the wobble, the bonk.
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


CX, CY = terrain.CLEARING  # staged in the grove clearing: real (repainted) stalks behind Pao
GZ = _g(CX, CY)

FRAMES = 360
SET = "dome"
CUES = {"grove_sighs": 2.000, "juggle_peaks": 6.250, "silent_clap": 9.500, "bonk": 14.500}
STILLS = (2.00, 6.25, 9.50, 13.00, 14.50)

PAO_AT = (CX, CY, GZ)
CAM_A = np.array([CX + 1.2, CY - 5.2, GZ + 2.4])  # full Pao + bench behind, ramp/tree hidden in dress
LOOK_A = np.array([CX, CY + 0.8, GZ + 1.2])


def _stalk(stage, name, centre, length, material, r=0.045):
    segs = 10
    verts = []
    for j in range(6):
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append((r * math.cos(a), r * math.sin(a), length * j / 5.0 - length / 2.0))  # centred: centre is the pivot
    tris = []
    for j in range(5):
        for i in range(segs):
            a, b = j * segs + i, j * segs + (i + 1) % segs
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    return obj


def camera(t):
    """Handheld light float; one small push as the juggle peaks."""
    f = t * 24.0
    push = fx.smooth(f, 180, 83)
    at = CAM_A + np.array([0.10 * math.sin(t * 0.9), 0.85 * push + 0.06 * math.sin(t * 1.3), 0.08 * math.sin(t * 1.7)])
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=35.0, blur=0.5)


def dress(stage):
    kept = stage.kept
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("ramp", "great_tree", "tree_vines", "spiral", "cabin", "bridge", "stairs", "loft_lantern", "dome_halo", "hero_stalk")):
            o.hide_render = o.hide_viewport = True  # grove shot: no ramp band / trunk blocking the camera
    # Clear set-grove stalks from the camera-to-bench sightline corridor (none bisecting Pao/Frankie).
    for o in list(stage.scene.objects):
        if o.name.startswith("bamboo"):
            _loc = o.location
            if CX - 2.2 < _loc[0] < CX + 2.2 and CY - 5.5 < _loc[1] < CY + 4.2:
                o.hide_render = o.hide_viewport = True
    # Living light + green repaint of the dead grove.
    stage.sky("#b8cce8", 1.0)
    stage.sun(at=(0.35, -0.25, 0.85), strength=4.2, colour=world.SUNLIGHT, soft=1.2, name="s027_sun")
    _gb = stage.paint("s027_grovebone", "#5da34e", rough=0.8)
    _gg = stage.paint("s027_grovegrey", "#4c7a3f", rough=0.85)
    for _o in list(stage.scene.objects):
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and "grove_bone" in _m.name:
                    _o.data.materials[_si] = _gb
                elif _m is not None and "grove_grey" in _m.name:
                    _o.data.materials[_si] = _gg
    _wf = stage.paint("s027_warmfloor", "#6f7a48", rough=1.0)  # mossy green floor in the grove
    for _o in list(stage.scene.objects):
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and "dome_silt" in _m.name:
                    _o.data.materials[_si] = _wf
    # Foreground bamboo curtain framing the shot (own stalks with leaf tufts).
    stalk_mat = stage.paint("s027_stalk", "#4c8a3f", rough=0.7)
    leaf_mat = stage.paint("s027_leaf", "#57a84b", rough=0.85)
    kept["curtain"] = []
    rng = np.random.default_rng(27)
    for i, x in enumerate((CX - 2.6, CX - 2.1, CX + 2.3, CX + 2.8, CX - 3.1, CX + 3.4)):
        s = _stalk(stage, "s027_curtain%d" % i, (x, CY + 1.8 + 0.4 * rng.random(), GZ + 2.75), 5.5, stalk_mat)
        kept["curtain"].append(s)
        tuft = stage.shape("s027_tuft%d" % i, np.array([[0, 0, 0], [0.5, 0.1, 0.7], [0.1, 0.15, 1.1], [-0.45, 0.05, 0.6]], float),
                           np.array([[0, 1, 2], [0, 2, 3]]), material=leaf_mat)
        tuft.location = (0.0, 0.0, 2.55)  # LOCAL to the (centred) stalk: near its top
        tuft.parent = s
        tuft.visible_shadow = False
    # Stone bench mid-background with Ember + Frankie (silent clap).
    _box(stage, "s027_bench", np.array([CX - 0.4, CY + 3.4, GZ + 0.30]), (2.4, 0.55, 0.6), stage.paint("s027_stone", "#8a857a", rough=0.95))
    for nm, col in (("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212"),
                    ("frankie_sage", "#7a8c6a"), ("frankie_head", "#8c9a7a"), ("frankie_steel", "#8c8f94"), ("frankie_dark", "#403e38"), ("frankie_wood", "#8c6842")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    ember = keepers.bring(stage, "ember")
    ember.place(at=(CX - 1.15, CY + 3.35, GZ + 0.35), heading=2.0)  # facing south: Pao + camera  # seated on the bench (legs sunk into it)
    kept["ember"] = ember
    frankie = keepers.bring(stage, "frankie")
    frankie.place(at=(CX + 0.35, CY + 3.35, GZ - 0.1), heading=356.0)
    kept["frankie"] = frankie
    # Three juggle stalks (arc in tick).
    kept["stalks"] = [_stalk(stage, "s027_juggle%d" % i, (CX, CY, GZ + 1.0), 1.5, stalk_mat, r=0.028) for i in range(3)]
    for s in kept["stalks"]:
        s.visible_shadow = False
    # Bonk puff.
    kept["bonk"] = fx.burst(24, 33, (CX, CY, GZ + 1.15), speed=0.5, up=0.3, spread=0.25,
                             size=(0.02, 0.06), life=(0.5, 1.2))
    kept["bonk_mat"] = props._chalky(stage.paint("s027_bonkm", "#d8cbb0", rough=1.0), "#d8cbb0", see=0.5, soft=True)
    # Drifting leaves.
    kept["leaves"] = []
    for i in range(8):
        lf = stage.shape("s027_leaf%d" % i, np.array([[0, 0, 0], [0.09, 0.01, 0.14], [0.02, 0.02, 0.26], [-0.07, 0.01, 0.09]], float),
                         np.array([[0, 1, 2], [0, 2, 3]]), material=leaf_mat)
        lf.visible_shadow = False
        kept["leaves"].append((lf, i))


def act(t):
    """Bustles in with stalks under one arm, deep bow, juggles cross-eyed, catches with
    a flourish, wobbles, bonk grin."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=27), at=PAO_AT, heading=0.0)
    bow = mf.bump(f, 84, 20)
    pose["crouch"] = pose.get("crouch", 0.0) + 16.0 * bow
    pose["head_nod"] = pose.get("head_nod", 0.0) + 26.0 * bow
    juggle = fx.smooth(f, 96, 24) * (1.0 - fx.smooth(f, 264, 24))
    if juggle > 0.01:
        alt = math.sin(2 * math.pi * (f - 96) / 21.0)
        pose["arm_l"] = mf.arm(62.0 * juggle + 20.0 * alt * juggle + 6.0, 34.0 * juggle + 10.0, 16.0, 14.0)
        pose["arm_r"] = mf.arm(62.0 * juggle - 20.0 * alt * juggle + 6.0, 34.0 * juggle + 10.0, 16.0, 14.0)
        pose["head_yaw"] = pose.get("head_yaw", 0.0) + 20.0 * alt * juggle
        pose["mouth"] = 0.35
    catch = fx.smooth(f, 264, 20)
    if catch > 0.01:
        pose["arm_l"] = mf.arm(38.0 * catch + 6.0, 42.0 * catch + 10.0, 14.0, 14.0)
        pose["arm_r"] = mf.arm(38.0 * catch + 6.0, 42.0 * catch + 10.0, 14.0, 14.0)
    bonk = mf.bump(f, 348, 12)
    wob = fx.smooth(f, 348, 8) * math.exp(-0.10 * max(0.0, f - 348)) * math.sin((f - 348) * 0.9) if f > 348 else 0.0
    pose["crouch"] = pose.get("crouch", 0.0) + 10.0 * bonk + 6.0 * wob
    pose["head_nod"] = pose.get("head_nod", 0.0) + 14.0 * bonk + 8.0 * wob
    pose["mouth"] = max(pose.get("mouth", 0.0), 0.8 * fx.smooth(f, 348, 8))
    pose["eyes"] = mf.lids(0.25, 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Curtain stalks sway like a brush through wet paint.
    for i, s in enumerate(kept["curtain"]):
        s.rotation_euler = (0.03 * math.sin(2 * math.pi * t / 6.0 + i * 1.3), 0.0, 0.04 * math.sin(2 * math.pi * t / 7.5 + i))
    # Silent clap: small alternating arm swings f168+ (no sound, just motion).
    clap = fx.smooth(f, 168, 24) * (1.0 - fx.smooth(f, 300, 30))
    for nm in ("ember", "frankie"):
        rig = kept[nm]
        sw = math.sin(2 * math.pi * (f - 168) / 11.0) * clap
        rig.tick(t, head_yaw=6.0 * math.sin(2 * math.pi * t / 5.0), lean=4.0,
                 bob=0.004 * math.sin(2 * math.pi * t / 3.6),
                 arm_r_swing=26.0 + 14.0 * sw, arm_l_swing=26.0 - 14.0 * sw)
    # Juggle arcs: three stalks cycling parabolas, settling to the paws at the catch,
    # one bonking the crown at f348.
    for i, s in enumerate(kept["stalks"]):
        ph = ((f - 96) / 63.0 + i / 3.0) % 1.0 if f >= 96 else i / 3.0
        air = fx.smooth(f, 96, 20) * (1.0 - fx.smooth(f, 264, 24))
        bx = math.sin(2 * math.pi * ph) * 0.55
        bz = 1.15 + 1.5 * 4.0 * ph * (1.0 - ph) * air + 0.25 * (1.0 - air)
        home = np.array([CX - 0.35 + 0.35 * i, CY - 0.30, GZ + 0.55])  # held at paw/waist height, angled under one arm
        pos = np.array([CX + bx, CY - 0.35, GZ + bz]) * air + home * (1.0 - air)
        if i == 2 and f > 336:  # the bonk stalk drops onto his crown
            k = fx.smooth(f, 336, 12)
            pos = pos * (1.0 - k) + np.array([CX + 0.05, CY - 0.05, GZ + 1.15]) * k  # crown contact
        s.location = tuple(pos)  # stalk verts are centred: no offset hack
        s.rotation_euler = (math.radians(55.0) * (1.0 - air), f * 0.30 * air, math.radians(35.0) * (1.0 - air))  # spin broadside to camera
    # Bonk dust puff at f348 (dt >= 0 so it renders on the bonk frame itself).
    dt = t - 348 / 24.0
    if dt >= 0:
        places, there = fx.fly(kept["bonk"], dt, pull=fx.EARTH, floor=GZ + 0.9)
        if np.any(there):
            thing = props._motes(stage, "s027_bonk", places[there], fx.fade(kept["bonk"], dt)[there],
                                 material=kept["bonk_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s027_bonk", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["bonk_mat"])
            stage.hide(thing, True)
    # Drifting leaves.
    for lf, i in kept["leaves"]:
        cyc = ((f * 0.5 + i * 47.0) % 240.0) / 240.0
        lf.location = (CX + math.sin(i * 2.1) * (1.5 + cyc) + 0.4 * math.sin(f * 0.05 + i), CY + 1.2 + 0.8 * math.cos(i * 1.7), GZ + 3.4 * (1.0 - cyc) + 0.4)
        lf.rotation_euler = (f * 0.08 + i, 0.0, f * 0.05 + i * 2.0)
