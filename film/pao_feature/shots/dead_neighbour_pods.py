"""Dead neighbours: pads past two dead pods, taps both, peers into the empty one, chirps, hugs himself.

S052. Wide-ish medium 32mm tracking laterally with Pao at his own height through
the dark vault; rows of dead pods recede into black."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import vault as vaultset

FRAMES = 390
SET = "vault"
CUES = {"pod_tap_one": 2.250, "pod_tap_echo": 3.500, "empty_pod_dust": 6.000, "small_chirp": 11.500}
STILLS = (2.25, 3.50, 6.00, 11.50,)

PATH = [(-1.2, -2.7, 0.0), (-1.9, -2.95, 0.0), (-1.65, -2.1, 0.0), (-2.5, -0.5, 0.0), (-2.45, 0.1, 0.0)]  # transit waypoint (-1.65,-2.1) bends east around DEAD[0] monitor (-2.21,-2.60,1.04)
END_AT = np.array(PATH[-1])


def camera(t):
    """Lateral track right-to-left with him at his height, settling as he stops."""
    f = t * 24.0
    wp = moves.walk(PATH, t, starts=0.0, speed=0.5)
    pao = np.array(wp["at"], float)
    k = fx.smooth(f, 200, 55)  # settle DONE before the f276 chirp still: own lid beam clears foreground
    off = np.array([3.0, -2.6, 1.3]) * (1.0 - k) + np.array([1.4, -3.4, 1.35]) * k  # east track, settle SE of him (done by f255): screen/lid clear of sightline
    return dict(at=tuple(pao + off), look=tuple(pao + np.array([-0.2, 0.35, 0.8])), lens=32.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    kept["dustdrift"] = fx.burst(20, 52, (-3.3, 0.0, 0.7), speed=0.08, up=-0.05, spread=(0.5, 0.5, 0.4), life=(4.0, 6.0), size=(0.02, 0.045))
    kept["dust_mat"] = props._chalky(stage.paint("s052_dustm", "#cfd8e2", rough=1.0), "#cfd8e2", see=0.5, soft=True)
    stage.lamp(at=(1.5, -4.5, 2.0), strength=5, colour="#9fc4e8", size=0.5, name="s052_fill")


def act(t):
    """Pads west past the shut pod (tap), to the cracked-open pod (peer, tap), looks up the racks, chirps, hugs himself, turns back."""
    f = t * 24.0
    pose = moves.walk(PATH, t, starts=0.0, speed=0.5)
    pose.pop("far", None)
    walking = pose.pop("walking", 0.0)
    tap1 = mf.bump(f, 48, 14)
    tap2 = mf.bump(f, 183, 14)
    pose["arm_l"] = mf.arm(55.0 * tap1 + 50.0 * tap2, 25.0 * (tap1 + tap2), 12.0, 14.0)  # pods are on his left: LEFT paw taps (NEON)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * mf.bump(f, 140, 40) - 12.0 * mf.bump(f, 235, 30)
    pose["crouch"] = pose.get("crouch", 0.0) + 8.0 * mf.bump(f, 140, 40)
    pose["mouth"] = 0.5 * mf.bump(f, 270, 14)  # small chirp
    hk = mf.bump(f, 330, 34)  # shoulders sink, hugs himself
    pose["crouch"] = pose.get("crouch", 0.0) + 8.0 * hk
    pose["arm_l"] = mf.arm(55.0 * tap1 + 50.0 * tap2 + 28.0 * hk, 25.0 * (tap1 + tap2) + 58.0 * hk, 16.0, 14.0)
    pose["arm_r"] = mf.arm(28.0 * hk + 8.0, 58.0 * hk, 20.0, 14.0)
    if walking < 1.0 and t > 0.5:
        end_heading = pose.get("heading", 180.0)
        arrived = dict(moves.alive(t, seed=52), at=tuple(END_AT),
                       heading=moves.turned(end_heading, -90.0, fx.smooth(f, 351, 30)))  # turns back toward his own pod cyan
        pose = acting.blend(pose, arrived, 1.0 - walking)
        pose["head_nod"] = pose.get("head_nod", 0.0) - 12.0 * mf.bump(f, 235, 30)
        pose["mouth"] = 0.5 * mf.bump(f, 270, 14)
        pose["crouch"] = pose.get("crouch", 0.0) + 8.0 * hk
        hk_arm = mf.arm(28.0 * hk + 8.0, 58.0 * hk, 20.0, 14.0)
        pose["arm_l"] = hk_arm
        pose["arm_r"] = hk_arm
        pose["head_yaw"] = -70.0 * mf.bump(f, 269, 14)  # chirp: head turns right/SE toward the settle camera at f276
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    vaultset.lid(stage, 1.0)
    vaultset.frost(stage, 0.1)
    vaultset.power(stage, 0.04)
    vaultset.door(stage, 0.01)
    vaultset.lamp(stage, 0.18)
    vaultset.dust(stage, t)
    dt = (t % 6.0)  # ancient dust drifting in the cracked-open pod mouth
    places, there = fx.fly(kept["dustdrift"], dt, pull=0.02, floor=0.45)
    if np.any(there):
        thing = props._motes(stage, "s052_poddust", places[there], fx.fade(kept["dustdrift"], dt)[there],
                             material=kept["dust_mat"], round_=True)
        stage.hide(thing, False)
