"""Plank snap: back foot presses Kibo's old single-knot plank, CRACK, it tumbles 42m down, Pao pitches forward and hooks the guide ropes, hanging kicking.

S078. Low three-quarter under the bridge line (dome hero bridge), violent jolt
on the break, shaky handheld hold. Bent capped at checker limit 30."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset

FRAMES = 270
SET = "dome"
CUES = {"plank_cracks": 2.000, "plank_falls": 3.000, "paws_hook_ropes": 5.500, "feet_kick_air": 6.750}
STILLS = (2.00, 3.00, 5.50, 6.75,)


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


def _s_of_f(f):
    return 0.60 + 0.06 * fx.smooth(f, 0, 42)  # crack at the hero bridge gap (0.655-0.695)


def _at(f):
    r = domeset.bridge(_s_of_f(f))
    return np.array(r["at"], float), r["heading"]


def camera(t):
    """Low three-quarter just under the bridge line; violent jolt on the break."""
    f = t * 24.0
    pao, _h = _at(f)
    drop = fx.smooth(f, 48, 5) * 0.35 * math.exp(-max(0.0, f - 48) / 22.0) * math.cos(max(0.0, f - 48) * 1.1) if f >= 48 else 0.0
    shake = 0.05 * math.sin(f * 0.9) * fx.smooth(f, 48, 20) + 0.02 * math.sin(f * 0.6)
    cam = pao + np.array([2.4, -3.8, -1.1 + drop + shake])
    look = pao + np.array([-0.4, 0.0, 0.10 - 0.45 * fx.smooth(f, 48, 40)])  # headroom early (crown clears top), easing down to the drop
    return dict(at=tuple(cam), look=tuple(look), lens=35.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    p58 = np.array(domeset.bridge(0.67)["at"], float)
    # Kibo's dry-rotted replacement plank (rectangular, darker grain) spanning the gap's east edge + single knot
    from .pebble_seed_jars import _box
    plank = _box(stage, "s078_plank", (0.0, 0.0, 0.0), (0.34, 1.24, 0.045), stage.paint("s078_plankm", "#8a6f4d", rough=1.0))  # _box bakes centre into verts: build at origin, place after
    plank.location = tuple(p58 + np.array([0.0, 0.0, 0.02]))  # brighter dry wood: reads against starfield
    kept["plank"] = plank
    kept["plank_home"] = np.array(plank.location)
    knot_pts = [(0.09 * math.cos(a), 0.09 * math.sin(a), 0.02 * math.sin(a * 2)) for a in np.linspace(0, 2 * math.pi, 13)]
    kcs, kts = props._tube(knot_pts, 0.022, around=6)
    knot = stage.shape("s078_knot", kcs, kts, material=stage.paint("s078_knotm", "#8a7a5c", rough=1.0))
    knot.location = tuple(p58 + np.array([0.10, -0.55, 0.05]))
    knot.visible_shadow = False
    kept["knot"] = knot
    # loose slat that swings and knocks his knee late in the shot
    slat = _box(stage, "s078_slat", (0.0, 0.0, 0.0), (0.30, 1.1, 0.04), stage.paint("s078_slatm", "#5d4b38", rough=1.0))
    slat.location = tuple(p58 + np.array([1.05, 0.45, -0.25]))
    kept["slat"] = slat
    kept["splinters"] = fx.burst(16, 79, tuple(p58 + np.array([0.3, 0.0, 0.15])), speed=0.5, up=0.3, spread=(0.3, 0.3, 0.2), life=(0.8, 1.6), size=(0.04, 0.10))
    kept["splinter_mat"] = stage.paint("s078_splinterm", "#9a7c55", rough=1.0)
    stage.lamp(at=tuple(p58 + np.array([0.0, -4.0, 2.0])), strength=220, colour="#c8d4e2", size=1.5, name="s078_fill")


def act(t):
    """Back foot presses, grain bows, CRACK, pitch forward yelp, claws hook ropes, hang kicking, grunt and pull."""
    f = t * 24.0
    at, heading = _at(f)
    press = fx.smooth(f, 0, 42)
    fall = fx.smooth(f, 54, 30)
    hang = fx.smooth(f, 84, 24)
    pose = dict(moves.alive(t, seed=78), at=tuple(at + np.array([0.0, 0.0, -0.8 * hang])), heading=heading)  # lower half drops INTO the gap
    pose["bow"] = 18.0 * press + 22.0 * fall
    pose["head_yaw"] = 34.0 * press * (1.0 - fall)  # looks back over his shoulder at the wrong moment
    pose["head_nod"] = pose.get("head_nod", 0.0) - 12.0 * fall
    pose["mouth"] = 0.7 * mf.bump(f, 52, 18)  # yelp
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(90, 70, 60, 26, -45), hang)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(90, 70, 60, 26, -45), hang)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(95, 75, 60, 28, -45), hang * mf.bump(f, 190, 60))  # starts to pull
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(95, 75, 60, 28, -45), hang * mf.bump(f, 190, 60))
    if fall > 0.01:
        pose = moves.face(pose, "scared", fall)
    kick = fx.smooth(f, 130, 20)
    fl = list(pose.get("foot_l", (0.0, 0.0, 0.0, 0.0, 0.0)))
    fr = list(pose.get("foot_r", (0.0, 0.0, 0.0, 0.0, 0.0)))
    fl[2] = 18.0 * math.sin(f * 0.7) * kick
    fr[2] = 18.0 * math.sin(f * 0.7 + 2.1) * kick
    pose["foot_l"] = tuple(fl)
    pose["foot_r"] = tuple(fr)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 1.3)  # panicked breath
    pose["crouch"] = pose.get("crouch", 0.0) + 8.0 * fall
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.6)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    plank = kept["plank"]
    home = kept["plank_home"]
    if f < 48:
        bow = fx.smooth(f, 0, 42)
        plank.rotation_euler = (0.0, 0.0, math.radians(90))
        plank.location = tuple(home + np.array([0.0, 0.0, -0.03 * bow]))
    else:
        dt = (f - 48) / 24.0
        plank.location = tuple(home + np.array([0.18 * dt, 0.05 * dt, -1.6 * dt * dt]))  # clean drop into open starfield, broadside by f72
        plank.rotation_euler = (dt * 1.4, 0.3, dt * 0.5)
    kept["knot"].scale = (max(0.05, 1.0 - fx.smooth(f, 48, 8)),) * 3
    sway = fx.smooth(f, 180, 20)
    kept["slat"].rotation_euler = (0.5 * sway * math.sin(f * 0.35), 0.0, 0.3 * sway * math.sin(f * 0.3 + 1.0))
    if f >= 48:
        dtf = (t - 48 / 24.0) % 1.4
        places, there = fx.fly(kept["splinters"], dtf, pull=1.1, floor=0.0)  # gentle: splinters hang in frame at f72
        if np.any(there):
            thing = props._motes(stage, "s078_splinters", places[there], fx.fade(kept["splinters"], dtf)[there] * fx.smooth(f, 48, 6) * (1.0 - fx.smooth(f, 110, 25)), material=kept["splinter_mat"], round_=True)
            stage.hide(thing, False)
