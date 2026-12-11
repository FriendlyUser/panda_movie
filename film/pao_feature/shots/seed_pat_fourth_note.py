"""Seed pat, fourth note: the paw that hovered over his belly rises instead to the
capsule - lift, pat, PAT - glow flaring green on his palm, head bowing, eyes closing
in a smile as the theme finally resolves.

S109. Close-up 60mm on chest and seed, helmet glass above; tiny push-in on second pat."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 360
SET = "moon"
CUES = {"paw_pause": 1.250, "paw_lifts_clear": 5.000, "seed_pat_one": 6.500, "seed_pat_two_fourth_note": 10.000, "c_add9_home_chord": 10.250}
STILLS = (0.50, 1.25, 5.00, 6.50, 8.50, 10.00, 12.50, 14.96)

PAO_AT = np.array([2.5, 2.8, moonset.deck(3.75)])
HOVER = mf.arm(25.0, 35.0, 20.0, 10.0, 0.0)   # paw hanging toward belly (S108 end)
HIGH = mf.arm(-5.0, 56.0, 14.0, 14.0, 0.0)    # clean lift clearly off the glass (NEON)
PAT = mf.arm(*props.ARMS["chest"]["arm_l"])  # anchored to the proven paw-on-capsule pose (NEON)


def camera(t):
    f = t * 24.0
    push = fx.smooth(f, 240, 60)
    at = np.array([2.45, -0.3 + 0.18 * push, PAO_AT[2] + 0.58])  # dropped 0.20m (NEON): capsule never clips on push-in
    look = np.array([2.5, 2.79, PAO_AT[2] + 0.52 + 0.05 * fx.smooth(f, 60, 120) - 0.03 * push])  # chest+seed+paws lower-mid third, helmet glass above
    return dict(at=tuple(at), look=tuple(look), lens=60.0, blur=0.42)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=109), at=tuple(PAO_AT), heading=350.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # seed paw never moves
    arm_l = mf.mix(HOVER, HIGH, fx.smooth(f, 60, 60))            # rises cleanly to chest height
    arm_l = mf.mix(arm_l, PAT, fx.smooth(f, 150, 6))             # pat one lands f156
    arm_l = mf.mix(arm_l, HIGH, fx.smooth(f, 205, 18))           # lifts clear again
    arm_l = mf.mix(arm_l, PAT, fx.smooth(f, 234, 6))             # PAT two lands f240
    arm_l = mf.mix(arm_l, mf.arm(*props.ARMS["chest"]["arm_l"]), fx.smooth(f, 300, 45))  # settles into the hug
    pose["arm_l"] = arm_l
    bow = 6.0 * fx.smooth(f, 156, 12) + 6.0 * fx.smooth(f, 240, 12) - 3.0 * fx.smooth(f, 310, 40)
    pose["head_nod"] = pose.get("head_nod", 0.0) + bow
    pose["bow"] = pose.get("bow", 0.0) + 0.5 * bow
    close = fx.smooth(f, 300, 40)
    pose["eyes"] = mf.lids(0.55 * close + 0.08, 0.03)  # eyes closing from below in a smile
    if close > 0.01:
        pose = moves.face(pose, "tender", 0.5 * close)
    pose["mouth"] = 0.0
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)
    flare = 1.4 + 1.3 * mf.bump(f, 156, 34) + 1.7 * mf.bump(f, 240, 40)  # green wash flares on each pat
    props.glow(stage, seed, flare)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)
