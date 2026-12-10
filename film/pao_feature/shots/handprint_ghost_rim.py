"""Ghosts on the rim: Frankie's wide palm, Pebble's small print inside it, Pao's paw between them.

S053. Extreme close-up 50mm on the curved pod rim, shallow focus, slow rack to
his face at the end; dust motes in raking light."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import vault as vaultset

FRAMES = 360
SET = "vault"
CUES = {"dust_motes": 0.500, "paw_press": 6.250, "head_tilt": 11.000}
STILLS = (0.50, 6.25, 11.00,)

PRINTS_AT = np.array([0.35, -3.96, 0.685])  # actual black rim top z=0.68 (cryopod.sculta), SE arc
GRIP53_L = mf.arm(-34, 50, 30, 12)  # sweep-best vs acting.placed palm_l: 0.030m from PRINTS_AT at f150 (diag2/sweep3)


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
    """Lock-off ECU on the rim prints; slow rack to his face at the end."""
    f = t * 24.0
    k = fx.smooth(f, 210, 50)  # rack done by f260: full tilted head + ears inside frame at f264
    look = PRINTS_AT * (1.0 - k) + np.array([0.0, -3.05, 1.35]) * k
    return dict(at=(1.3, -4.9, 1.5), look=tuple(look), lens=50.0, blur=0.65 - 0.3 * k)  # SE above: south-rim prints foreground, feet/mattress, belly behind


def dress(stage):
    kept = stage.kept
    print_mat = props._chalky(stage.paint("s053_printm", "#e8e2d4", rough=1.0), "#e8e2d4", see=0.55, soft=True)
    kept["frankie_print"] = _ball(stage, "s053_frankieprint", tuple(PRINTS_AT), (0.13, 0.05, 0.008), print_mat)  # elongated along south rim (tangential x)
    kept["pebble_print"] = _ball(stage, "s053_pebbleprint", tuple(PRINTS_AT + np.array([-0.06, 0.015, 0.003])), (0.07, 0.03, 0.008), print_mat)  # small print tucked inside Frankie's
    kept["motes"] = fx.burst(22, 53, (0.25, -3.95, 1.1), speed=0.05, up=-0.02, spread=(0.4, 0.35, 0.25), life=(3.0, 6.0))
    kept["motes_mat"] = props._chalky(stage.paint("s053_motem", "#e6dfd0", rough=1.0), "#e6dfd0", see=0.5, soft=True)
    _rake = stage.lamp(at=(2.5, -4.5, 1.2), strength=10, colour="#d8cbb2", size=0.35, name="s053_rake")
    try:
        _rake.visible_camera = False
    except Exception:
        pass


def act(t):
    """Leaning in the pod to the rim: paw hovers, presses inside Frankie's print, lifts, tilts, eyes flick mark to mark."""
    f = t * 24.0
    lean = fx.smooth(f, 91, 25) * (1.0 - fx.smooth(f, 185, 45))  # leans east only for the press, then settles back west
    at = np.array([-0.25, -3.0, 0.42]) * (1.0 - lean) + np.array([0.21, -3.46, 0.44]) * lean  # press at (0.21,-3.68) after south shift: palm_l 0.030m from prints
    pose = dict(mf.sitting(), at=tuple(at), heading=30.0, yaw=0.0)  # sat facing SE prints/camera: yaw=0 (heading alone turns via acting.placed; both set double-turns)
    pose["eyes"] = moves.alive(t, seed=53)["eyes"]
    hover = fx.smooth(f, 91, 20) * (1.0 - fx.smooth(f, 128, 10))
    press = mf.bump(f, 138, 24)
    pressk = fx.smooth(f, 120, 25) * (1.0 - fx.smooth(f, 175, 25))
    pose["arm_l"] = mf.mix(pose["arm_l"], GRIP53_L, max(0.75 * hover, pressk))  # LEFT paw presses into Frankie's print (verified via acting.placed)
    pose["bow"] = pose.get("bow", 0.0) + 20.0 * pressk  # leans south over the rim so the paw lands on the print
    if pressk > 0.01:
        pose["at"] = tuple(np.array(at) + np.array([0.0, -0.22, 0.0]) * pressk)
    pose["head_nod"] = 14.0 * press + 8.0 * hover
    pose["head_tilt"] = 2.0 + 16.0 * mf.bump(f, 256, 16)  # puzzled tilt at the f264 cue
    pose["head_yaw"] = 14.0 * math.sin((f - 291) * 0.35) * fx.smooth(f, 291, 10) * (1.0 - fx.smooth(f, 332, 12))
    pose["crouch"] = 6.0 * press
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    vaultset.lid(stage, 1.0)
    vaultset.frost(stage, 0.08)
    vaultset.power(stage, 0.035)
    vaultset.door(stage, 0.01)
    vaultset.lamp(stage, 0.2)
    vaultset.dust(stage, t)
    sf = max(0.001, fx.smooth(f, 0, 50))  # Frankie's ghost emerges in the raking light
    kept["frankie_print"].scale = (sf, sf, sf)
    sp = max(0.001, fx.smooth(f, 51, 39))  # Pebble's small print tucked inside it
    kept["pebble_print"].scale = (sp, sp, sp)
    dt = t % 6.0
    places, there = fx.fly(kept["motes"], dt, pull=0.01, floor=0.95)
    if np.any(there):
        thing = props._motes(stage, "s053_motes", places[there], fx.fade(kept["motes"], dt)[there],
                             material=kept["motes_mat"], round_=True)
        stage.hide(thing, False)
