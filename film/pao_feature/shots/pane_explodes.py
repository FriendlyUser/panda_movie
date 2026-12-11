"""Pane explodes: hairline creeps, three lightning cracks spider-web, the pane bursts outward in white flash, air roars through the hole tearing papers past; Pao flattened over the seed.

S093. Wide 21mm on the broken corner, nearly locked with a violent jolt
(loft set; loft.crack/burst controls)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 240
SET = "loft"
CUES = {"first_crack": 1.000, "three_cracks": 2.000, "pane_explodes": 3.000, "air_roars": 6.000}
STILLS = (1.00, 2.00, 3.00, 6.00,)

PAO_AT = np.array([2.22, 1.65, 0.0])  # stepped clear of the round table: no chin-on-tabletop clip
CORNER = np.array([2.6, 2.7, 1.9])


def camera(t):
    """Nearly locked wide on the broken corner; violent jolt at the burst."""
    f = t * 24.0
    jolt = 0.05 * math.sin(f * 2.2) * math.exp(-max(0.0, f - 72) / 10.0) if f >= 72 else 0.0
    at = np.array([-0.9, -2.3, 1.45]) + np.array([jolt, 0.6 * jolt, 0.8 * jolt])
    look = np.array([2.2, 2.3, 1.7])
    return dict(at=tuple(at), look=tuple(look), lens=21.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    kept["stream"] = fx.burst(26, 93, (0.6, 0.2, 1.2), speed=0.2, up=0.1, spread=(1.2, 1.2, 0.9), life=(1.6, 2.6), size=(0.03, 0.09))
    kept["stream_mat"] = props._chalky(stage.paint("s093_streamm", "#dfe8f0", rough=1.0), "#dfe8f0", see=0.35, soft=True)
    kept["flashlamp"] = stage.lamp(at=tuple(CORNER + np.array([0.5, 0.5, 0.5])), strength=0, colour="#eaf4ff", size=1.5, name="s093_flash")


def act(t):
    """At chest clutch throughout; at the burst he flattens over the seed, head tucked."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=93), at=tuple(PAO_AT), heading=-58.0)
    pose.update(props.ARMS["chest"])
    pose["head_nod"] = pose.get("head_nod", 0.0) - 14.0 * fx.smooth(f, 30, 42)  # up at the pane as cracks creep
    if fx.smooth(f, 48, 24) > 0.01:
        pose = moves.face(pose, "scared", 0.7 * fx.smooth(f, 48, 24))  # flinch starts on the crack ramp (f48+)
    flat = fx.smooth(f, 60, 24)  # flatten begins BEFORE the burst cue
    pose["bow"] = pose.get("bow", 0.0) + 20.0 * flat
    pose["head_nod"] = pose.get("head_nod", 0.0) + 22.0 * flat  # head tucked down over the seed
    pose["crouch"] = pose.get("crouch", 0.0) + 10.0 * flat
    pose["ears"] = ((4 + 14 * flat, 2 + 20 * flat), (4 + 14 * flat, 2 + 20 * flat))
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.4)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.85, swing=3.0 * math.sin(2 * math.pi * t / 2.2) * fx.smooth(f, 72, 30))
        if f < 72:
            loftset.crack(stage, 0.15 + 0.35 * fx.smooth(f, 24, 12) + 0.5 * fx.smooth(f, 48, 12))
            loftset.burst(stage, -1.0)
        else:
            loftset.burst(stage, (f - 66) / 24.0)  # shards already flying at the f72 burst frame
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "chest", t)
        props.frost(stage, seed, 0.15)
        props.glow(stage, seed, 2.4)
        stage.lit(kept["flashlamp"], 900.0 * mf.bump(f, 68, 10))
    except Exception:
        pass
    if f >= 144:  # papers and dust tear past toward the hole
        dtf = (t - 144 / 24.0) % 2.2
        places, there = fx.fly(kept["stream"], dtf, pull=0.6, floor=0.1)
        if np.any(there):
            pp = places[there].copy()
            pp = pp + (CORNER - np.array([0.6, 0.2, 1.2])) * (dtf / 2.2) * 0.8
            thing = props._motes(stage, "s093_stream", pp, fx.fade(kept["stream"], dtf)[there] * fx.smooth(f, 144, 20), material=kept["stream_mat"], round_=True)
            stage.hide(thing, False)
