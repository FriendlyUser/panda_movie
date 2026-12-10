"""Breaks free: ramp, towers-over-him rusted wheel, body weight, hop and hang, CLUNK, quarter-turn ride.

S055. Medium wide 32mm low from the ramp foot, slight push in on the wheel;
hazard stripes soft in the dark, amber lamp pooling on the door wall."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import vault as vaultset
from .pebble_seed_jars import _box

FRAMES = 390
SET = "vault"
CUES = {"claw_ticks": 0.750, "rust_squeal": 7.000, "spoke_creak": 10.500, "wheel_clunk": 12.000, "door_mechanism_wake": 15.000}
STILLS = (0.75, 7.00, 10.50, 12.00, 15.00,)

WHEEL_C = np.array([0.0, 5.55, 2.0])  # raised: wheel towers in the upper third over him
STRETCH_L = mf.arm(88, 34, 0, 27, 20)  # Thaw stretch arms: up-out-forward grip, not T-pose
STRETCH_R = mf.arm(84, 38, 0, 28, 20)
PATH = [(0.0, 2.55, 0.26), (0.0, 3.9, 0.68), (0.0, 5.28, 1.0)]  # closer to the wheel plane (y5.55)
LAND_AT = np.array([0.0, 5.28, 1.0])
GRIP_L = mf.arm(55, 90, 50, 20, 8)  # sweep-best (diag): positive across = INWARD, forward to wheel plane
GRIP_R = mf.arm(52, 93, 50, 20, 8)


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
    """Low at the ramp foot, slight push in on the wheel as he reaches it."""
    f = t * 24.0
    k = fx.smooth(f, 80, 120)
    at = np.array([0.85, 0.4, 0.45]) * (1.0 - k) + np.array([0.65, 1.7, 0.7]) * k
    look = np.array([0.0, 4.9, 1.65]) * (1.0 - k) + np.array([0.0, 5.35, 1.85]) * k
    return dict(at=tuple(at), look=tuple(look), lens=32.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    rustm = stage.paint("s055_rustm", "#6e4526", rough=1.0, metal=0.3)
    frostm = props._chalky(stage.paint("s055_frostm", "#dfe8f2", rough=1.0), "#dfe8f2", see=0.5, soft=True)
    _box(stage, "s055_shaft", np.array([0.0, 5.8, 2.0]), (0.16, 0.5, 0.16), rustm)  # through-shaft to the door clutch
    hub = _ball(stage, "s055_hub", tuple(WHEEL_C), (0.09, 0.09, 0.09), rustm)
    kept["hub"] = hub
    rim_pts = [(0.45 * math.cos(a), 0.0, 0.45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(rim_pts, 0.045, around=8)
    wheel = stage.shape("s055_wheel", cs, ts, material=rustm)
    wheel.parent = hub
    wheel.location = (0.0, 0.0, 0.0)
    for i, ang in enumerate((0.3, 1.87, 3.44, 5.0)):
        sp_pts = [(0.0, 0.0, 0.0), (0.45 * math.cos(ang), 0.0, 0.45 * math.sin(ang))]
        cs2, ts2 = props._tube(sp_pts, 0.03, around=6)
        spoke = stage.shape("s055_spoke%d" % i, cs2, ts2, material=rustm)
        spoke.parent = hub
        spoke.location = (0.0, 0.0, 0.0)
    for i, ang in enumerate((0.9, 2.6, 4.4)):
        fb = _ball(stage, "s055_wfrost%d" % i, tuple(WHEEL_C + np.array([0.45 * math.cos(ang), -0.05, 0.45 * math.sin(ang)])), (0.07, 0.04, 0.05), frostm)
        fb.parent = hub
        fb.location = (0.45 * math.cos(ang), -0.05, 0.45 * math.sin(ang))
    kept["flakes"] = fx.burst(18, 55, (0.0, 5.5, 1.9), speed=0.15, up=-0.4, spread=(0.4, 0.2, 0.3), life=(1.2, 2.2))
    kept["flake_mat"] = stage.paint("s055_flakem", "#7a4a2c", rough=1.0)


def act(t):
    """Up the ramp, grabs the wheel, hangs his weight on it, hops and swings, rides the quarter turn, drops panting."""
    f = t * 24.0
    pose = moves.walk(PATH, t, starts=0.0, speed=0.9)
    pose.pop("far", None)
    walking = pose.pop("walking", 0.0)
    if walking < 1.0 and t > 0.5:
        arrived = dict(moves.alive(t, seed=55), at=tuple(LAND_AT), heading=180.0)
        pose = acting.blend(pose, arrived, 1.0 - walking)
    if f < 80:
        return pose
    grab = fx.smooth(f, 81, 20) * (1.0 - fx.smooth(f, 330, 30))
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), GRIP_L, grab)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), GRIP_R, grab)
    throw = max(mf.bump(f, 121, 60), mf.bump(f, 150, 44))  # two heaves: strain still visible at f168 cue
    pose["crouch"] = pose.get("crouch", 0.0) + 18.0 * throw  # whole round body weight downward
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * throw
    hop = mf.bump(f, 205, 64)  # hang still raised at the f252 cue
    at = np.array(pose.get("at", LAND_AT), float)
    at[2] += 0.30 * hop - 0.05 * throw
    pose["at"] = tuple(at)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(48, 85, 42, 22, 8), throw * 0.7)  # heave: arms pull down-forward in the strain
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(48, 85, 42, 22, 8), throw * 0.7)
    pose["rock"] = 10.0 * math.sin((f - 241) * 0.55) * fx.smooth(f, 241, 10) * (1.0 - fx.smooth(f, 275, 10))  # swings, paws slipping
    pose["crouch"] = pose.get("crouch", 0.0) + 14.0 * mf.bump(f, 277, 24)  # CLUNK dip, peak at f289 ride
    if f > 340:
        pose["crouch"] = pose.get("crouch", 0.0) + 4.0 * math.sin(f * 0.9) * fx.smooth(f, 341, 10)  # panting
        pose["arm_l"] = mf.arm(12.0, 8.0, 10.0, 14.0)
        pose["arm_r"] = mf.arm(12.0, 8.0, 10.0, 14.0)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    rot = math.radians(12.0 * fx.smooth(f, 241, 40) + 78.0 * fx.smooth(f, 281, 59))  # creep, CLUNK, quarter-turn ride
    kept["hub"].rotation_euler = (0.0, rot, 0.0)
    vaultset.lid(stage, 1.0)
    vaultset.frost(stage, 0.08)
    vaultset.power(stage, 0.02)
    vaultset.door(stage, 0.002)  # still shut: the mechanism only wakes at the end
    vaultset.lamp(stage, 0.55)  # amber emergency lamp pools on the door wall and ramp
    vaultset.dust(stage, t)
    if f >= 240:  # rust flakes sift down as it strains
        dtf = (t - 10.0) % 1.6
        places, there = fx.fly(kept["flakes"], dtf, pull=fx.EARTH, floor=1.0)
        if np.any(there):
            thing = props._motes(stage, "s055_flakes", places[there],
                                 fx.fade(kept["flakes"], dtf)[there] * fx.smooth(f, 240, 20),
                                 material=kept["flake_mat"], round_=True)
            stage.hide(thing, False)
