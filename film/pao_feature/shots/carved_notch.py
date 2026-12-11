"""Carved notch: Pao waddles up the spiral at z=12m, stops at Kibo's faded panda-height mark, traces it, then climbs on with both paws on the rail.

S074. Medium-wide 28mm handheld follow beside the ramp with a gentle roll
matching the spiral, easing to a stop on the notch. Built ramp tops at 24.3m:
z=12m sits at s~0.55 of the built helix."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset

FRAMES = 390
SET = "dome"
CUES = {"rail_creaks": 1.250, "notch_found": 4.000, "kibo_memory": 7.000, "climb_resumes": 10.000}
STILLS = (1.25, 4.00, 7.00, 10.00,)


def _ramp_at(s):
    r = domeset.ramp(max(0.0, min(1.0, s)))
    return np.array(r["at"], float), r["heading"]


def _outward(at):
    v = np.array([at[0], at[1], 0.0])
    n = np.linalg.norm(v)
    return v / n if n > 1e-6 else np.array([1.0, 0.0, 0.0])


def _s_of_f(f):
    """Walk fraction along the ramp: up, stop at the notch (s=0.55), resume."""
    if f < 48:
        return 0.50 + 0.05 * fx.smooth(f, 0, 48)
    if f < 120:
        return 0.55 - 0.015 * fx.smooth(f, 48, 30)  # backs up two steps to the mark
    if f < 216:
        return 0.535
    if f < 312:
        return 0.535 + 0.055 * fx.smooth(f, 216, 96)
    return 0.59 + 0.05 * fx.smooth(f, 312, 78)


def camera(t):
    """Handheld follow beside the ramp, gentle spiral roll easing off at the notch."""
    f = t * 24.0
    s = _s_of_f(f)
    at, heading = _ramp_at(s)
    out = _outward(at)
    tang = np.array([math.sin(math.radians(heading)), -math.cos(math.radians(heading)), 0.0])
    stop = fx.smooth(f, 48, 25) * (1.0 - fx.smooth(f, 200, 30))  # dwell on the notch
    cam = at - out * 0.55 + tang * 2.4 + np.array([0.0, 0.0, 1.05 + 0.12 * math.sin(f * 0.4)])  # AHEAD-side orbit: front 3/4 face + inward post face together
    look = at + out * 0.45 + np.array([0.0, 0.0, 0.85])  # bias toward the notch post
    roll = math.radians(8.0) * (1.0 - stop) + math.radians(2.0) * math.sin(f * 0.21) * (1.0 - stop)
    return dict(at=tuple(cam), look=tuple(look), lens=28.0, blur=0.4, roll=roll)


def dress(stage):
    kept = stage.kept
    at55, _h = _ramp_at(0.535)
    out = _outward(at55)
    tang = np.array([out[1], -out[0], 0.0])
    base = at55 + out * 0.82  # post right at his dwell position, paw touches the mark
    post_mat = stage.paint("s074_postm", "#4c463e", rough=1.0)
    pts = [(0.0, 0.0, 0.0), (0.005, 0.0, 0.6), (0.01, 0.005, 1.15)]
    cs, ts = props._tube(pts, 0.06, around=8)
    post = stage.shape("s074_post", cs, ts, material=post_mat)
    post.location = tuple(base)
    post.visible_shadow = False
    # the worn notch: dark dash + pale star beside it, facing the ramp walkway
    inw = -out
    ctr = base + np.array([0.0, 0.0, 0.88]) + inw * 0.065
    notch = stage.shape("s074_notch", np.array([[-0.055, -0.012, -0.018], [0.055, -0.012, -0.018], [0.055, 0.012, -0.018], [-0.055, 0.012, -0.018]], float), np.array([[0, 1, 2], [0, 2, 3]]), material=stage.paint("s074_notchm", "#241d16", rough=1.0))
    notch.location = tuple(ctr)
    notch.rotation_euler = (0.0, 0.0, math.atan2(inw[1], inw[0]))
    notch.visible_shadow = False
    star_c = ctr + np.array([0.0, 0.0, 0.06])  # ON the post face, not floating beside it
    sv = [tuple(star_c)]  # small FLAT star flush on the post face (tang/up plane, facing inw)
    for i in range(10):
        rr = 0.045 if i % 2 == 0 else 0.02
        a = math.pi * i / 5.0 + math.pi / 2.0
        sv.append(tuple(star_c + tang * (rr * math.cos(a)) + np.array([0.0, 0.0, rr * math.sin(a)])))
    star = stage.shape("s074_star", np.array(sv, float), np.array([[0, 1 + i, 1 + (i + 1) % 10] for i in range(10)]), material=stage.paint("s074_starm", "#cfc8b4", rough=0.9))
    star.visible_shadow = False
    # frayed rope loops hanging off the post, swaying after he passes
    loop_pts = [(0.02 * math.sin(a), 0.10 * math.cos(a), -0.10 - 0.10 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
    lcs, lts = props._tube(loop_pts, 0.018, around=6)
    loop = stage.shape("s074_loop", lcs, lts, material=stage.paint("s074_loopm", "#7a7264", rough=1.0))
    loop.location = tuple(base + tang * 0.08 + np.array([0.0, 0.0, 0.98]))  # hangs vertically below the rail post top
    loop.visible_shadow = False
    kept["loop"] = loop
    stage.lamp(at=tuple(base + np.array([0.0, 0.0, 1.7])), strength=70, colour="#ffc878", size=0.35, name="s074_notchglow")  # warm pool on the mark
    kept["dust"] = fx.burst(16, 75, tuple(at55 + np.array([0.0, 0.0, 0.4])), speed=0.08, up=-0.1, spread=(0.8, 0.8, 0.4), life=(2.0, 3.5), size=(0.03, 0.07))
    kept["dust_mat"] = props._chalky(stage.paint("s074_dustm", "#8a7a5f", rough=1.0), "#8a7a5f", see=0.5, soft=True)


def act(t):
    """Waddles up, passes the notch, stops, backs up, traces the mark (memory beat), climbs on gripping the rail as it steepens."""
    f = t * 24.0
    s = _s_of_f(f)
    at, heading = _ramp_at(s)
    moving = 0.0
    for a, b in ((0, 48), (216, 312), (312, 390)):
        if a < f < b:
            moving = 1.0
    dwell = fx.smooth(f, 48, 20) * (1.0 - fx.smooth(f, 200, 25))
    at55, _hh = _ramp_at(0.55)
    out = _outward(at55)
    hdg_notch = math.degrees(math.atan2(out[0], -out[1]))
    sgn = 1.0 if abs(heading) < 90 else -1.0
    if dwell > 0.0:  # boundary fix: turn fully to the notch through the whole dwell
        hdg = heading
        dh = (hdg_notch - hdg + 180.0) % 360.0 - 180.0
        heading = hdg + dh * dwell
    pose = dict(moves.alive(t, seed=74), at=tuple(at), heading=heading)
    pose["crouch"] = pose.get("crouch", 0.0) + (4.0 * abs(math.sin(f * 0.7)) * moving) + 3.0 * fx.smooth(f, 312, 40)
    pose["rock"] = 2.5 * math.sin(f * 0.7) * moving
    trace = mf.bump(f, 130, 80)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(30, 60, 25, 22), trace)  # both paws forward onto the mark at notch height
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(30, 60, 10, 22), trace)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 8.0 * trace
    pose["head_tilt"] = 9.0 * mf.bump(f, 150, 60)
    pose["mouth"] = 0.25 * mf.bump(f, 168, 30)  # small soft huff at memory
    if trace > 0.01:
        pose = moves.face(pose, "wonder", 0.6 * trace)
    grip = fx.smooth(f, 300, 40)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(15, 55, 28, 22), grip)  # both paws on the rail as it steepens
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(15, 55, 28, 22), grip)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.35 + 0.1 * math.sin(f * 0.35))
        domeset.door(stage, 1.0)
    except Exception:
        pass
    kept["loop"].rotation_euler = (0.25 * math.sin(f * 0.22) * fx.smooth(f, 216, 40), 0.0, 0.18 * math.sin(f * 0.17 + 1.0))
    if f >= 24:
        dtf = (t - 30 / 24.0) % 2.8
        places, there = fx.fly(kept["dust"], dtf, pull=fx.EARTH, floor=10.5)
        if np.any(there):
            thing = props._motes(stage, "s074_dust", places[there], fx.fade(kept["dust"], dtf)[there] * fx.smooth(f, 28, 12), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
