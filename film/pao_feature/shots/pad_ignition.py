"""Ignition: the pad stops being quiet in one white bloom.

S018. 20 mm wide and low across the concrete trench, rocket base upper third, trench
mouth dark in the foreground. Vapour curls, a spark, a first white bloom in the trench;
the gold-white plume roars sideways, hold-down clamps snap free, steel arms recoil;
the Ark groans upward and rises out of frame in flooded light and dust.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props, world
from .pebble_seed_jars import _box

FRAMES = 240
SET = "ark_yard"
CUES = {"ignition_spark": 2.000, "plume_roar": 4.000, "clamps_snap": 5.000, "ark_lifts": 7.000}
STILLS = (1.00, 2.00, 4.00, 5.00, 7.00, 9.50)

rocket_objs = None  # filled in dress
CAM_A = np.array([0.0, -11.0, 1.1])
LOOK_A = np.array([6.5, 2.5, 3.4])


def _ball(stage, name, centre, radii, material):
    rings, segs = 10, 24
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
    """Locked on the quiet pad to f59; slow 6-degree tilt up f60-179 with roar shake;
    vibrating hold f180+ as the frame judders."""
    f = t * 24.0
    up = fx.smooth(t, 2.5, 5.0)
    roar = fx.smooth(f, 96, 24)
    judder = fx.smooth(f, 180, 12)
    sh = 0.03 * roar * math.sin(f * 3.1) + 0.07 * judder * math.sin(f * 7.3)
    at = CAM_A + np.array([sh, 0.0, 0.6 * up + sh * 0.5])
    look = LOOK_A + np.array([0.0, 0.0, 3.2 * up + sh])
    return dict(at=tuple(at), look=tuple(look), lens=20.0, blur=0.5)


def _lift(f):
    """Rocket rise in metres: groan 1.8 m f144-191, then away out of top frame."""
    return 1.8 * fx.smooth(f, 144, 48) + 22.0 * fx.smooth(f, 192, 48)


def dress(stage):
    kept = stage.kept
    # The trench: dark concrete trough across the foreground, lit from within at ignition.
    _box(stage, "s018_trench", np.array([2.0, -5.0, 0.45]), (18.0, 3.2, 0.5),
         stage.paint("s018_trenchm", "#3c3a36", rough=0.95))
    kept["trench_glow_mat"] = stage.glow("s018_trenchglow", "#ffb347", 0.0, lights=False)
    glow_plane = stage.shape("s018_trenchglow", np.array([[-8.0, -1.4, 0], [8.0, -1.4, 0], [8.0, 1.4, 0], [-8.0, 1.4, 0]], float),
                             np.array([[0, 1, 2], [0, 2, 3]]), material=kept["trench_glow_mat"])
    glow_plane.location = (3.0, -4.2, 0.71)  # above the pad top (z=0.50), in the trench rim
    glow_plane.visible_shadow = False
    # Hold-down clamps: steel arms at the rocket base, recoiling at f120.
    clamp_mat = stage.paint("s018_clamp", "#6d737c", rough=0.5, metal=0.75)
    kept["clamps"] = []
    for i, sx in enumerate((-1, 1)):
        arm = stage.shape("s018_clamp%d" % i, np.array([[-0.16, -0.25, 0], [0.16, -0.25, 0], [0.16, 0.25, 0], [-0.16, 0.25, 0],
                                                        [-0.16, -0.25, 1.9], [0.16, -0.25, 1.9], [0.16, 0.25, 1.9], [-0.16, 0.25, 1.9]], float),
                          np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1],
                                    [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=clamp_mat)
        arm.location = (7.0 + sx * 2.7, 3.0, 0.5)
        kept["clamps"].append((arm, sx))
    # Plume: gold-white tongue under the bell + sideways bloom in the trench.
    plume_mat = stage.glow("s018_plume", "#ffd9a0", 0.0, lights=False)
    kept["plume_mat"] = plume_mat
    tongue = _ball(stage, "s018_tongue", (7.0, 3.0, 0.9), (0.9, 0.9, 1.1), plume_mat)
    kept["tongue"] = tongue
    bloom = _ball(stage, "s018_bloom", (7.0, 1.2, 0.7), (3.2, 2.6, 0.9),
                  props._chalky(stage.paint("s018_bloomm", "#ff9f33", rough=1.0), "#ff9f33", see=0.65, soft=True))
    kept["bloom"] = bloom
    # Sideways jets along the trench (both lower corners).
    kept["jets"] = [(_ball(stage, "s018_jet%d" % i, (7.0 + sx * 3.0, -0.6, 0.7), (3.4, 1.3, 0.8), plume_mat), sx)
                     for i, sx in enumerate((-1, 1))]
    # Vapour curling off the tank before ignition (drifting chalky wisps).
    vap_mat = props._chalky(stage.paint("s018_vap", "#e8f2ee", rough=1.0), "#e8f2ee", see=0.30, soft=True)
    kept["vapour"] = [_ball(stage, "s018_vap%d" % i, p, (1.4, 1.0, 0.6), vap_mat)
                       for i, p in enumerate(((-9.0, -2.0, 2.6), (-9.0, -5.2, 2.6), (5.5, 1.5, 2.4)))]
    kept["vap_home"] = [tuple(o.location) for o in kept["vapour"]]
    # Lifting dust sheets at the pad.
    kept["dust"] = fx.burst(120, 41, (7.0, 2.0, 0.6), speed=1.6, up=0.9, spread=(4.0, 3.0, 0.4),
                              size=(0.03, 0.12), life=(1.2, 2.8))
    kept["dust_mat"] = props._chalky(stage.paint("s018_dust", "#c9a86a", rough=1.0), "#c9a86a", see=0.4, soft=True)
    for o in list(stage.scene.objects):
        if "crown" in o.name.lower() or "plate_04" in o.name or "tankfrost" in o.name:
            o.hide_render = o.hide_viewport = True  # crown/plate clutter beside the pad in this shot
    stage.lamp(at=(7.0, -1.0, 3.0), strength=0, colour="#ffb347", size=0.8, name="s018_ignlamp")
    kept["rocket_objs"] = [o for o in stage.scene.objects if o.name.startswith("rocket") or o.name.startswith("porthole")]
    kept["rocket_homes"] = [tuple(o.location) for o in kept["rocket_objs"]]


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    lift = _lift(f)
    for o, h in zip(kept.get("rocket_objs", []), kept.get("rocket_homes", [])):
        o.location = (h[0], h[1], h[2] + lift)
    # Plume growth: spark f48, roar f96 filling trench, rides with the rocket.
    grow = fx.smooth(f, 48, 48)
    _decay = 1.0 - fx.smooth(f, 200, 35)  # plume/bloom die away as the Ark clears
    stage.glows(kept["plume_mat"], 1.7 * fx.smooth(f, 48, 10))
    stage.glows(kept["trench_glow_mat"], 2.2 * fx.smooth(f, 48, 20) * (1.0 - 0.7 * fx.smooth(f, 210, 30)))
    _il = stage.thing("s018_ignlamp")
    if _il is not None:
        _il.data.energy = 220.0 * fx.smooth(f, 48, 48)  # real firelight on rocket + gantry
    for jet, sx in kept.get("jets", []):
        jet.scale = (0.001 + 1.9 * grow * _decay, 0.001 + 1.5 * grow * _decay, 0.001 + 1.3 * grow * _decay)
        jet.location = (7.0 + sx * (2.2 + 2.6 * grow), -0.6, 0.7)
    tongue = kept["tongue"]
    tongue.location = (7.0, 3.0, 0.8 + lift - 0.8 * grow)  # anchored to the bell, tongue hanging below it
    tongue.scale = (0.001 + 1.4 * grow, 0.001 + 1.4 * grow, 0.001 + 1.3 * grow)
    bloom = kept["bloom"]
    bloom.location = (7.0, 1.2, 0.7)  # bloom stays in the trench; only the tongue rides the rocket
    _decay = 1.0 - fx.smooth(f, 200, 35)  # plume/bloom die away as the Ark clears
    bloom.scale = (0.001 + 2.4 * grow * _decay, 0.001 + 2.4 * grow * _decay, 0.001 + 1.2 * grow * _decay)
    # Clamps snap free at f120 and recoil with a dying overshoot.
    rec = fx.smooth(f, 120, 10)
    for arm, sx in kept["clamps"]:
        ang = math.radians(58.0) * rec + math.radians(10.0) * math.exp(-0.06 * max(0.0, f - 120)) * math.sin((f - 120) * 0.7) if f > 120 else 0.0
        arm.rotation_euler = (0.0, sx * ang, 0.0)
    # Vapour drifts until ignition washes it away.
    vap_k = 1.0 - fx.smooth(f, 48, 12)
    for i, o in enumerate(kept["vapour"]):
        h = kept["vap_home"][i]
        o.location = (h[0] + 0.6 * math.sin(2 * math.pi * t / 5.0 + i), h[1], h[2] + 0.4 * math.sin(2 * math.pi * t / 7.0 + i * 2.0))
        o.scale = (max(0.001, vap_k),) * 3
    # Dust sheets lift from f144, riding the light.
    dt = t - 144 / 24.0
    if dt > 0:
        places, there = fx.fly(kept["dust"], dt, pull=0.25, floor=0.5)
        if np.any(there):
            thing = props._motes(stage, "s018_dust", places[there], fx.fade(kept["dust"], dt)[there],
                                 material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s018_dust", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["dust_mat"])
            stage.hide(thing, True)
