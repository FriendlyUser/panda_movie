"""One living capsule: paw pushes a dead capsule aside, the leaf-marked centre cradle glimmers cyan, green bloom washes his chin and muzzle, frost fogs under his breath.

S084. Close 50mm slow push to the capsule on its table (loft set), rack focus
glass->chin; green lamp bloom + cyan blink at the seam."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 330
SET = "loft"
CUES = {"rack_scanned": 1.000, "cyan_strip": 4.000, "green_bloom": 6.000, "chin_lit": 7.500}
STILLS = (1.00, 4.00, 6.00, 7.50,)

PAO_AT = np.array([2.04, 1.54, 0.0])  # backed off ~0.07m: pull-ring clears his nose
CAP = np.array([1.55, 1.2, 0.52])


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = [(0.0, 0.0, radii[2])]
    for j in range(1, rings):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    verts.append((0.0, 0.0, -radii[2]))
    bot = len(verts) - 1
    tris = []
    for i in range(segs):
        tris.append([0, 1 + (i + 1) % segs, 1 + i])
    for j in range(1, rings - 1):
        a0 = 1 + (j - 1) * segs
        b0 = 1 + j * segs
        for i in range(segs):
            ni = (i + 1) % segs
            tris.append([a0 + i, b0 + ni, b0 + i]); tris.append([a0 + i, a0 + ni, b0 + ni])
    lb = 1 + (rings - 2) * segs
    for i in range(segs):
        tris.append([bot, lb + i, lb + (i + 1) % segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Very slow push to the capsule, then rack focus drift glass->chin."""
    f = t * 24.0
    k = fx.smooth(f, 0, 300)
    at = np.array([0.55, -0.05, 0.98]) * (1.0 - k) + np.array([1.02, 0.52, 0.82]) * k
    focus = fx.smooth(f, 120, 90)
    look = CAP * (1.0 - focus) + (PAO_AT + np.array([-0.15, -0.1, 0.78])) * focus
    blur = 0.35 + 0.3 * focus
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=blur)


def dress(stage):
    kept = stage.kept
    # the dead capsule his paw pushes aside at f0-47
    kept["deadcap"] = _ball(stage, "s084_deadcap", (1.42, 1.05, 0.50), (0.045, 0.045, 0.06), stage.paint("s084_deadcapm", "#3a3d42", rough=0.5))
    kept["deadcap_home"] = np.array([1.42, 1.05, 0.50])
    # cyan seam via the capsule's built-in strip/readout (props.readout in tick); no ad-hoc disc
    kept["greenlamp"] = stage.lamp(at=tuple(CAP + np.array([-0.05, -0.08, 0.10])), strength=0, colour="#3dff7a", size=0.12, name="s084_green")  # kept dim; bloom rides props.glow
    kept["fog"] = fx.burst(10, 85, tuple(CAP + np.array([-0.08, -0.10, 0.08])), speed=0.12, up=0.12, spread=(0.06, 0.06, 0.05), life=(1.2, 2.2), size=(0.03, 0.07))
    kept["fog_mat"] = props._chalky(stage.paint("s084_fogm", "#dfeeF5".lower(), rough=1.0), "#dfeef5", see=0.35, soft=True)


def act(t):
    """Paw pushes dead capsule aside; eyes wide at the cyan blink; chin drops in; green blooms on his muzzle; leans closer, breath fogs glass."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=84), at=tuple(PAO_AT), heading=-58.0)
    push = fx.smooth(f, 0, 47)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(35, 58, 18, 22), push * (1.0 - fx.smooth(f, 90, 40)))
    wide = fx.smooth(f, 48, 30)
    if wide > 0.01:
        pose = moves.face(pose, "wonder", 0.85 * wide)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 11.0 * fx.smooth(f, 48, 40) - 6.0 * fx.smooth(f, 204, 60)  # chin drops in (ring clears muzzle), then leans closer
    pose["mouth"] = 0.38 * fx.smooth(f, 120, 40)
    pose["crouch"] = pose.get("crouch", 0.0) + 4.0 * fx.smooth(f, 204, 70)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.9, swing=1.0 * math.sin(2 * math.pi * t / 4.6))
        loftset.capsule(stage, True)
        loftset.dust(stage, t)  # props.frost/readout/glow driven below (after capsule placed)
        from . import props as _p
    except Exception:
        pass
    # dead capsule nudged TANGENTIALLY along the tabletop (stays within r=0.20 of centre)
    pu = fx.smooth(f, 0, 47)
    _ang0 = math.atan2(kept["deadcap_home"][1] - CAP[1], kept["deadcap_home"][0] - CAP[0]) - 0.9 * pu
    _rad0 = math.hypot(kept["deadcap_home"][0] - CAP[0], kept["deadcap_home"][1] - CAP[1])
    kept["deadcap"].location = (CAP[0] + _rad0 * math.cos(_ang0), CAP[1] + _rad0 * math.sin(_ang0), kept["deadcap_home"][2] - 0.01 * pu)
    kept["deadcap"].rotation_euler = (0.8 * pu, 0.3 * pu, 0.0)
    # built-in strip/readout: one blink at f96, frosted jar, glow dim until the bloom
    blink = mf.bump(f, 88, 16)
    breathe = 0.5 + 0.5 * math.sin(f * 0.14)
    try:
        _seed = stage.kept["set"]["capsule"]
        props.frost(stage, _seed, 0.85)
        props.readout(stage, _seed, k=0.25 + 0.75 * blink + 0.3 * breathe * fx.smooth(f, 96, 30))
        props.glow(stage, _seed, 0.15 + 1.9 * fx.smooth(f, 120, 60))
        stage.lit(kept["greenlamp"], 10.0 * fx.smooth(f, 144, 60))
    except Exception:
        pass
    if f >= 204:  # breath fogging the frosted glass
        dtf = (t - 204 / 24.0) % 1.8
        places, there = fx.fly(kept["fog"], dtf, pull=0.2, floor=CAP[2] - 0.1)
        if np.any(there):
            thing = props._motes(stage, "s084_fog", places[there], fx.fade(kept["fog"], dtf)[there] * fx.smooth(f, 204, 25) * (1.0 - fx.smooth(f, 300, 30)), material=kept["fog_mat"], round_=True)
            stage.hide(thing, False)
