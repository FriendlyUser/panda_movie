"""First rumble: hunger wakes, two pats, awkward climb over the rim, tumble, shake-off.

S051. Medium close-up low from the pod foot, slow push 40mm to 50mm on belly and
face; the open lid and dead pods behind; air above him for the climb.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import vault as vaultset

FRAMES = 360
SET = "vault"
CUES = {"tummy_rumble": 2.000, "tummy_pat_one": 5.750, "tummy_pat_two": 7.000, "floor_thump": 11.000}
STILLS = (2.00, 5.75, 7.00, 11.00,)

SIT_AT = np.array([0.0, -2.9, 0.40])
RIM_AT = np.array([0.62, -3.1, 0.45])  # over the east rim (feet point rises over the side)
FLOOR_AT = np.array([1.35, -3.45, 0.0])  # tumbles onto the vault floor east of the pod, in frame


def camera(t):
    """Low from the pod foot, pushing in 40mm to 50mm on belly and face."""
    f = t * 24.0
    k = fx.smooth(f, 0, 330)
    at = np.array([1.35, -5.3, 1.0]) * (1.0 - k) + np.array([1.3, -5.1, 1.1]) * k
    ck = fx.smooth(f, 191, 99)  # look follows him over the east rim to the floor
    look = np.array([0.0, -3.05, 0.95]) * (1.0 - ck) + np.array([0.7, -3.5, 0.6]) * ck
    return dict(at=tuple(at), look=tuple(look), lens=40.0 + 10.0 * k, blur=0.45)


def dress(stage):
    kept = stage.kept
    kept["shake"] = fx.burst(26, 51, (1.35, -3.45, 0.8), speed=0.35, up=0.2, spread=(0.5, 0.5, 0.5), life=(0.8, 1.4))
    kept["shake_mat"] = props._chalky(stage.paint("s051_shakem", "#dfe8f2", rough=1.0), "#dfe8f2", see=0.5, soft=True)


def act(t):
    """Paw hovers, rumble quiver, look down, o-mouth, two pats, climb, tumble, shake, look to dead pods."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=51), at=tuple(SIT_AT), heading=0.0)
    hover = fx.smooth(f, 0, 20) * (1.0 - fx.smooth(f, 28, 8))
    pose["arm_r"] = mf.arm(48.0 * hover, 18.0 * hover, 10.0, 12.0)
    pose["plump"] = 0.10 + 0.05 * math.sin(f * 0.75) * mf.bump(f, 65, 45)  # belly quivers at the rumble
    pose["head_nod"] = 18.0 * mf.bump(f, 88, 26)  # looks down at it, surprised
    earback = mf.bump(f, 90, 30)
    pose["ears"] = ((-12.0 * earback, -8.0 * earback), (-12.0 * earback, -8.0 * earback))
    pose["mouth"] = 0.45 * mf.bump(f, 115, 22)  # small o mouth
    if mf.bump(f, 115, 60) > 0.25:
        pose["eyes"] = mf.lids(0.08, 0.05)  # wide surprised stare
    pat1 = mf.bump(f, 130, 16)
    pat2 = mf.bump(f, 156, 16)
    pose["arm_l"] = mf.arm(30.0 + 34.0 * pat1, 62.0 * pat1 + 8.0, 10.0, 12.0)  # pat one (left paw to belly)
    pose["arm_r"] = mf.arm(30.0 + 34.0 * pat2, 62.0 * pat2 + 8.0, 10.0, 12.0)  # pat two (right paw)
    c1 = fx.smooth(f, 191, 50)  # hunger-driven: scramble up and over the east rim, short arms paddling
    c2 = fx.smooth(f, 241, 49)  # then drop to the floor east of the pod
    if c1 > 0.0:
        at = SIT_AT * (1.0 - c1) + RIM_AT * c1
        at = at * (1.0 - c2) + FLOOR_AT * c2
        at = at + np.array([0.0, 0.0, 0.30 * math.sin(c1 * math.pi) * (1.0 - c2)])
        pose["at"] = tuple(at)
        pose["heading"] = moves.turned(0.0, -90.0, c2)  # turns east over the rim
        pose["crouch"] = 10.0 * math.sin(c1 * math.pi) * (1.0 - c2)
        pose["arm_l"] = mf.arm(45.0 + 25.0 * math.sin(f * 0.5), 30.0, 12.0, 14.0)
        pose["arm_r"] = mf.arm(45.0 - 25.0 * math.sin(f * 0.5), 30.0, 12.0, 14.0)
    thump = mf.bump(f, 257, 14)  # tumble landing
    pose["crouch"] = pose.get("crouch", 0.0) + 16.0 * thump
    pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * thump
    if f > 291:
        pose["rock"] = 7.0 * math.exp(-(f - 291) / 16.0) * math.sin((f - 291) * 0.65)  # wobble, shaking frost off
    pose["head_yaw"] = -28.0 * fx.smooth(f, 330, 14)  # looks toward the two dead pods
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    vaultset.lid(stage, 1.0)
    vaultset.frost(stage, 0.08)
    vaultset.power(stage, 0.035)
    vaultset.door(stage, 0.01)
    vaultset.lamp(stage, 0.25)
    vaultset.dust(stage, t)
    if f >= 288:  # frost shakes off him as he stands
        dtf = (t - 12.0) % 1.5
        places, there = fx.fly(kept["shake"], dtf, pull=fx.EARTH, floor=0.02)
        if np.any(there):
            thing = props._motes(stage, "s051_shake", places[there],
                                 fx.fade(kept["shake"], dtf)[there] * fx.smooth(f, 291, 8) * (1.0 - fx.smooth(f, 340, 18)),
                                 material=kept["shake_mat"], round_=True)
            stage.hide(thing, False)
