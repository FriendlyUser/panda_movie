"""Ear jam pull-tab: stretches up one-pawed, yanks the helmet off its bracket, and it
sticks fast on his round black ears; wriggle, tug, and one determined hop, seed never let go.

S099. Medium close-up 40->50mm from below his chin; cyan under-glass glow, bracket above
(airlock set; helmet worn via props.wear/squeeze, manual bracket placement before the yank)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world

FRAMES = 270
SET = "airlock"
CUES = {"pull_tab_yank": 1.875, "ear_jam_squeak": 5.75, "determined_hop": 9.5}
STILLS = (0.50, 1.88, 3.75, 5.75, 7.50, 9.50, 11.21)

BRACKET_C = np.array([-1.8, 1.78, 2.25])


def _on(f):
    if f < 45.0:
        return 0.0
    v = 0.35 + 0.27 * fx.smooth(f, 45, 90)
    v = v + (0.62 - v) * fx.smooth(f, 90, 45)
    if f > 180.0:
        v = 0.62 + 0.025 * math.sin(f * 0.55)
    if f > 228.0:
        v = 0.62 - 0.03 * mf.bump(f, 228, 22) + 0.012 * math.sin(f * 0.55)
    return v


def _at(f):
    drag = fx.smooth(f, 45, 75)
    at = np.array([-1.62, 1.6, 0.0]) * (1.0 - drag) + np.array([-1.35, 1.05, 0.0]) * drag
    hop = 0.12 * mf.bump(f, 228, 20)
    stretch = 0.10 * mf.bump(f, 28, 16)
    return at + np.array([0.0, 0.0, hop + stretch])


def camera(t):
    f = t * 24.0
    shake = 0.012 * math.sin(f * 2.2) * mf.bump(f, 45, 18)
    at = np.array([-0.2 + shake, -2.3, 1.05 + shake * 0.5])
    look = np.array([-1.5, 1.35, 1.22])
    return dict(at=tuple(at), look=tuple(look), lens=40.0 + 6.0 * fx.smooth(f, 0, 200), blur=0.30)  # face + rim + seed in frame


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    stage.lamp(at=(-0.5, -1.8, 2.3), strength=26, colour="#e8eefc", size=0.4, name="s099_fill")
    stage.lamp(at=(-1.8, 1.1, 2.0), strength=7, colour=world.CYAN, size=0.3, name="s099_cyan")


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=99), at=tuple(_at(f)), heading=95.0)  # profile to camera: face + jam + seed read; left arm stretches up
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # right paw never leaves the seed
    pat = 6.0 * math.sin(f * 0.35) * (1.0 - fx.smooth(f, 45, 8))
    reach = mf.arm(80.0 + pat, 34.0, 9.0, 12.0, 0.0)  # free arm extended clearly up-forward to the tab (touchdown-proven reach)
    tug = mf.arm(38.0, -30.0, 16.0, 10.0, 0.0)
    flap = mf.arm(55.0 + 14.0 * math.sin(f * 0.5), -22.0, 12.0, 10.0, 0.0)
    arm_l = reach
    arm_l = mf.mix(arm_l, tug, fx.smooth(f, 45, 22))
    arm_l = mf.mix(arm_l, flap, fx.smooth(f, 180, 20) * (1.0 - fx.smooth(f, 225, 12)))
    arm_l = mf.mix(arm_l, mf.arm(70.0, -14.0, 10.0, 10.0, 0.0), fx.smooth(f, 225, 18))
    pose["arm_l"] = arm_l
    pose["head_nod"] = pose.get("head_nod", 0.0) - 12.0 * fx.smooth(f, 90, 40) + 6.0 * mf.bump(f, 228, 16)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) - 15.0  # face a little toward camera

    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 1.1)
    pose["mouth"] = 0.28 + 0.15 * math.sin(f * 0.8)
    pose = props.squeeze(_on(f), pose)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)  # seed anchored to clamped right paw while left arm works
    props.glow(stage, seed, 1.4)
    props.visor(stage, kept["helmet_rig"], k=0.0)  # readout dark until S101 wakes it
    rig = kept["helmet_rig"]
    on = _on(f)
    if f < 80.0:
        from mathutils import Matrix as _Mx, Euler as _Eu
        for key in ("pack", "hose"):
            stage.hide(rig[key], True)
        if on <= 0.0:
            rock = 0.03 * math.sin(t * 2.1 + 0.4 * pat_phase(f))
            m = _Mx.Translation(tuple(BRACKET_C)) @ _Eu((rock, 0.0, 2.0 * rock)).to_matrix().to_4x4()
            rig["helmet"].matrix_world = m
        else:
            high, nod, rk = props._lift(on)
            head = props._np(stage.socket("head"))
            put = head @ props._moved(*props.SEAT) @ props._moved(0.0, 0.0, high) @ props._turn(nod, rk, 0.0)
            u = fx.smooth(f, 45, 80)
            pos = BRACKET_C * (1.0 - u) + put[:3, 3] * u
            m = _Mx(put.tolist())
            m.translation = pos
            rig["helmet"].matrix_world = m
    else:
        props.wear(stage, rig, on=on, t=t)
        stage.hide(rig["pack"], True)  # pack+hose hidden for ALL of S099 (settle beat is S100)
        stage.hide(rig["hose"], True)


def pat_phase(f):
    return f * 0.05
