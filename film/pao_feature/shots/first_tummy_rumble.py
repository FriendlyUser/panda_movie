"""First rumble: hunger wakes, two pats on his belly, awkward climb over the rim, tumble, shake-off.

S051. Medium close-up low from the pod foot (Thaw sitting/on_belly patterns),
slow push 40mm to ~46mm on belly and face; open lid and dead pods behind."""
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
RIM_AT = np.array([0.85, -3.1, 0.95])  # feet point clears EAST of the rim (x>=0.82) before the drop
FLOOR_AT = np.array([1.35, -3.45, 0.0])  # tumbles onto the vault floor east of the pod


def camera(t):
    """Low from the pod foot, pushing in; look follows him over the rim to the floor, pulled back for the tumble."""
    f = t * 24.0
    k = fx.smooth(f, 0, 330)
    at = np.array([1.35, -5.3, 1.0]) * (1.0 - k) + np.array([1.7, -5.85, 1.35]) * k
    ck = fx.smooth(f, 191, 99)
    look = np.array([0.0, -3.05, 0.95]) * (1.0 - ck) + np.array([1.05, -3.45, 0.45]) * ck
    return dict(at=tuple(at), look=tuple(look), lens=40.0 - 6.0 * k, blur=0.45)  # 34mm end: full head+feet+paws fit at the thump


def dress(stage):
    kept = stage.kept
    pod = stage.kept["set"]["pod"]
    for name in ("pod_readout", "pod_readout_hood", "pod_leds", "pod_readout_chin", "pod_readout_arm"):
        try:
            stage.hide(pod[name])
        except Exception:
            pass
    for name in ("ReadoutBig", "ReadoutSmall"):
        try:
            stage.hide(stage.thing(name))
        except Exception:
            pass
    kept["shake"] = fx.burst(26, 51, (1.35, -3.45, 0.8), speed=0.35, up=0.2, spread=(0.5, 0.5, 0.5), life=(0.8, 1.4))
    kept["shake_mat"] = props._chalky(stage.paint("s051_shakem", "#dfe8f2", rough=1.0), "#dfe8f2", see=0.5, soft=True)


def act(t):
    """Sat in pod: paw hovers, rumble quivers, looks down, o-mouth, two on_belly pats, climb east rim, tumble, shake."""
    f = t * 24.0
    pose = dict(mf.sitting(), yaw=0.0, **moves.alive(t, seed=51), at=tuple(SIT_AT), heading=0.0)
    sit_crouch = pose.get("crouch", 0.0)
    hover = fx.smooth(f, 0, 20) * (1.0 - fx.smooth(f, 28, 8))
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(55, 25, 0, 25), hover)
    u = t - 1.75  # rumble cue f48 = t2.0; quiver window follows
    rumble = -math.sin(2 * math.pi * 3 * u) * mf.hold(u, 0.0, 0.6, 0.08) if u >= 0 else 0.0
    pose["plump"] = pose.get("plump", 0.08) + 0.1 * rumble
    pose["x"] = 1.4 * rumble
    struck = mf.hold(u, 0.02, 0.5, 0.06)  # caught out: small o, eyes wide, ears back
    pose["ears"] = tuple((e[0] - 10 * struck, e[1] + 6 * struck) for e in pose.get("ears", ((0.0, 0.0), (0.0, 0.0))))
    pose["mouth"] = max(pose.get("mouth", 0.0), 0.45 * struck)
    pose["pupil"] = 1.0 - 0.25 * struck
    if struck > 0.25:
        pose["eyes"] = mf.lids(0.08, 0.05)
    head_down = mf.hold(u, 0.16, 0.95, 0.2)  # looks down at it, surprised
    pose["head_nod"] = pose.get("head_nod", 0.0) + 14 * head_down
    pose["bow"] = pose.get("bow", 0.0) + 4 * head_down
    near = mf.hold(t, 5.5, 7.9, 0.14)  # pats: near paw on_belly, peaking on the f138/f168 cues
    pat = max(mf.bump(t, 5.66, 0.18), mf.bump(t, 6.91, 0.18))
    paw = mf.mix(mf.on_belly(1, 1.0), mf.on_belly(1), pat)
    pose["arm_r"] = mf.mix(pose["arm_r"], paw, near)
    pose["plump"] += 0.03 * pat
    c1 = fx.smooth(f, 191, 36)  # scramble up and over the east rim, feet clear east by f227
    c2 = fx.smooth(f, 227, 37)  # drop finishes ON the f264 floor_thump cue (z=0, no rim clip)
    if c1 > 0.0:
        at = SIT_AT * (1.0 - c1) + RIM_AT * c1
        at = at * (1.0 - c2) + FLOOR_AT * c2
        pose["at"] = tuple(at)
        pose["heading"] = moves.turned(0.0, -90.0, c2)
        pose["yaw"] = pose["heading"]
        pose["crouch"] = sit_crouch * (1.0 - c2) + 8.0 * math.sin(c1 * math.pi) * (1.0 - c2)
        pose["arm_l"] = mf.arm(45.0 + 25.0 * math.sin(f * 0.5), 30.0, 12.0, 14.0)
        pose["arm_r"] = mf.arm(45.0 - 25.0 * math.sin(f * 0.5), 30.0, 12.0, 14.0)
    thump = mf.bump(f, 257, 14)  # tumble landing, peak at the f264 cue still
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(10, 15, 5, 15), c2)  # paddle arms stand down as he lands (no windmill T-pose)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(10, 15, 5, 15), c2)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(18, 28, 8, 18), thump)  # brace on the thump
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(18, 28, 8, 18), thump)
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
    vaultset.power(stage, 0.012)  # pod dead: strips barely breathing cyan
    vaultset.door(stage, 0.01)
    vaultset.lamp(stage, 0.25)
    vaultset.dust(stage, t)
    if f >= 288:
        dtf = (t - 12.0) % 1.5
        places, there = fx.fly(kept["shake"], dtf, pull=fx.EARTH, floor=0.02)
        if np.any(there):
            thing = props._motes(stage, "s051_shake", places[there],
                                 fx.fade(kept["shake"], dtf)[there] * fx.smooth(f, 291, 8) * (1.0 - fx.smooth(f, 340, 18)),
                                 material=kept["shake_mat"], round_=True)
            stage.hide(thing, False)
