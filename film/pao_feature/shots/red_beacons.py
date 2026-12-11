"""Red beacons: alarm pulses red through swaying gold, hurricane mist rips toward the hole, Pao a tight crouched ball wrapped around the seed.

S094. Medium-wide 28mm handheld shaking with the wind, tightening on his
crouch (loft set; alarm/burst controls)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 270
SET = "loft"
CUES = {"beacons_pulse": 1.000, "alarm_two_tone": 3.000, "mist_rips": 6.000, "pao_crouches": 9.000}
STILLS = (1.00, 3.00, 6.00, 9.00,)

PAO_AT = np.array([2.22, 1.65, 0.0])  # stepped clear of the round table (STAND 1.55,1.2)
CORNER = np.array([2.6, 2.7, 1.9])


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
    """Handheld shaking with the wind, tightening on his crouch."""
    f = t * 24.0
    shake = 1.0 - 0.6 * fx.smooth(f, 144, 80)
    at = np.array([0.3, -2.2, 1.35]) + np.array([0.03 * math.sin(f * 1.8), 0.025 * math.cos(f * 1.5), 0.03 * math.sin(f * 2.1)]) * shake
    push = fx.smooth(f, 180, 80)
    at = at * (1.0 - push) + np.array([0.85, -1.3, 1.18]) * push
    look = PAO_AT + np.array([-0.1, -0.05, 0.72])
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    kept["papers"] = []  # loft.burst's own LoftPapers carry the debris (no giant floating ovals)
    kept["stream"] = fx.burst(24, 94, (0.4, 0.0, 1.1), speed=0.25, up=0.05, spread=(1.2, 1.6, 0.8), life=(1.4, 2.4), size=(0.03, 0.08))
    kept["stream_mat"] = props._chalky(stage.paint("s094_streamm", "#d8e2ea", rough=1.0), "#d8e2ea", see=0.35, soft=True)


def act(t):
    """Crouches tight around the seed, back to the wind: eyes shut, ears flat, holding on."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=94), at=tuple(PAO_AT), heading=-58.0)
    pose.update(props.ARMS["chest"])
    crouch = 0.45 + 0.55 * fx.smooth(f, 150, 66)  # already crouched/scared at f0 (S093 continuity), tightening to a ball
    pose["crouch"] = pose.get("crouch", 0.0) + 16.0 * crouch + 1.2 * math.sin(f * 1.1) * fx.smooth(f, 120, 40)
    pose["bow"] = pose.get("bow", 0.0) + 22.0 * crouch
    pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * crouch
    pose["eyes"] = mf.lids(0.85 * fx.smooth(f, 190, 40), 0.0)
    pose["ears"] = ((4 + 14 * crouch, 2 + 20 * crouch), (4 + 14 * crouch, 2 + 20 * crouch))
    if fx.smooth(f, 0, 30) > 0.01:
        pose = moves.face(pose, "scared", 0.55 * fx.smooth(f, 0, 30))  # terror from S093 carries in
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.8)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.8, swing=5.0 * math.sin(2 * math.pi * t / 2.0))
        loftset.alarm(stage, (f - 24) / 24.0, k=fx.smooth(f, 24, 20))  # beacons pulse from f24
        loftset.burst(stage, 3.0 + f / 24.0)  # time-varying: built-in papers/mist/gust run naturally
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "chest", t)
        props.frost(stage, seed, 0.15)
        props.glow(stage, seed, 2.4)
    except Exception:
        pass
    gust = fx.smooth(f, 120, 30)  # hurricane mist rips toward the hole
    for p, home, i in kept.get("papers", []):
        u = ((f * 0.011 + i * 0.37) % 1.0) * gust
        pos = home * (1.0 - u) + CORNER * u + np.array([0.0, 0.0, 0.25 * math.sin(u * 9.0 + i)])
        p.location = tuple(pos)
        p.rotation_euler = (u * 7.0 + i, u * 5.0, u * 3.0)
    if f >= 130:
        dtf = (t - 144 / 24.0) % 2.0
        places, there = fx.fly(kept["stream"], dtf, pull=0.5, floor=0.1)
        if np.any(there):
            pp = places[there].copy()
            pp = pp + (CORNER - np.array([0.4, 0.0, 1.1])) * (dtf / 2.0) * 0.85
            thing = props._motes(stage, "s094_stream", pp, fx.fade(kept["stream"], dtf)[there] * fx.smooth(f, 130, 25), material=kept["stream_mat"], round_=True)
            stage.hide(thing, False)
