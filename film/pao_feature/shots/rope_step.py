"""Rope step: first careful feet on the hero bridge slats, bridge sways and twists, hemp fiber insert pings and parts, halfway across eyes on the gold.

S077. Handheld low 50->35mm breathing with the bridge (dome hero bridge);
hemp insert third of the way through. Bent capped at checker limit 30."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset

FRAMES = 240
SET = "dome"
CUES = {"first_step": 1.000, "bridge_tilts": 2.500, "rope_taut": 4.750, "fiber_pings": 6.000}
STILLS = (1.00, 2.50, 4.75, 6.00,)


def _s_of_f(f):
    if f < 36:
        return 0.02 + 0.03 * fx.smooth(f, 0, 36)
    if f < 96:
        return 0.05 + 0.13 * fx.smooth(f, 36, 60)
    if f < 168:
        return 0.18 + 0.10 * fx.smooth(f, 96, 72)
    return 0.28 + 0.22 * fx.smooth(f, 168, 72)


def _at(f):
    r = domeset.bridge(_s_of_f(f))
    return np.array(r["at"], float), r["heading"]


def camera(t):
    """Handheld low, breathing with the bridge; one tight insert on the rope."""
    f = t * 24.0
    pao, _h = _at(f)
    sway = 0.05 * math.sin(f * 0.11)
    base = pao + np.array([1.5, -3.0, 0.8 + sway])
    look = pao + np.array([0.0, 0.0, 0.12])  # tight on feet and slats to start
    ins = fx.smooth(f, 92, 14) * (1.0 - fx.smooth(f, 158, 14))
    ins_at = pao + np.array([1.3, -1.6, 0.35])  # close on the south foot rope beside his feet
    ins_look = pao + np.array([-0.3, -0.62, -0.05])
    at = base * (1.0 - ins) + ins_at * ins
    lk = look * (1.0 - ins) + ins_look * ins
    lens = 50.0 - 15.0 * fx.smooth(f, 90, 70)
    return dict(at=tuple(at), look=tuple(lk), lens=lens, blur=0.45)


def dress(stage):
    kept = stage.kept
    # the doomed hemp strand on the south foot rope: taut tube that pings and parts
    p0, _h = _at(150)
    strand_c = p0 + np.array([0.0, -0.62, 0.10])
    a = strand_c + np.array([-0.35, 0.0, 0.02])
    b = strand_c + np.array([0.35, 0.0, 0.02])
    cs, ts = props._tube([tuple(a), tuple((a + b) / 2 + np.array([0.0, 0.0, 0.015])), tuple(b)], 0.014, around=6)
    kept["strand"] = stage.shape("s077_strand", cs, ts, material=stage.paint("s077_strandm", "#cbb98a", rough=1.0))
    kept["strand"].visible_shadow = False
    kept["puff"] = fx.burst(10, 78, tuple(strand_c), speed=0.3, up=0.2, spread=(0.1, 0.1, 0.1), life=(0.4, 0.8), size=(0.03, 0.07))
    kept["dust_mat"] = props._chalky(stage.paint("s077_dustm", "#b8a888", rough=1.0), "#b8a888", see=0.5, soft=True)
    _bp, _bh = _at(120)
    stage.lamp(at=tuple(_bp + np.array([0.0, -4.0, 2.5])), strength=220, colour="#c8d4e2", size=1.5, name="s077_fill")


def act(t):
    """Careful toes-spreading steps, bridge twist, arms windmill, then eyes fixed ahead breathing fast."""
    f = t * 24.0
    at, heading = _at(f)
    sway_z = 0.045 * math.sin(f * 0.11 + _s_of_f(f) * 20.0)
    pose = dict(moves.alive(t, seed=77), at=tuple(at + np.array([0.0, 0.0, sway_z])), heading=heading)
    pose["rock"] = 4.0 * math.sin(f * 0.11) * fx.smooth(f, 36, 30)
    step_l = mf.bump(f, 16, 18)
    step_r = mf.bump(f, 52, 18)
    fl = list(pose.get("foot_l", (0.0, 0.0, 0.0, 0.0, 0.0)))
    fr = list(pose.get("foot_r", (0.0, 0.0, 0.0, 0.0, 0.0)))
    fl[2] = 14.0 * step_l
    fr[2] = 14.0 * step_r
    pose["foot_l"] = tuple(fl)
    pose["foot_r"] = tuple(fr)
    wind = mf.bump(f, 52, 44)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(70, 20, 40, 15), wind * (0.5 + 0.5 * math.sin(f * 0.5)))
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(70, 20, 40, 15), wind * (0.5 - 0.5 * math.sin(f * 0.5)))
    pose["crouch"] = pose.get("crouch", 0.0) + 4.0 * wind + 3.0 * step_l + 3.0 * step_r
    pose["head_nod"] = -8.0  # eyes fixed on the gold beyond
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 1.7)  # breathing fast through his nose
    pose["mouth"] = 0.3
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.6)
        domeset.door(stage, 1.0)
    except Exception:
        pass
    ping = fx.smooth(f, 114, 26)  # strand draws taut...
    part = fx.smooth(f, 144, 10)  # ...then parts with a tiny puff
    kept["strand"].scale = (1.0 - 0.92 * part, 1.0, 1.0)
    kept["strand"].location = (-0.3 * part, 0.0, -0.05 * part)
    if f >= 140:
        dtp = (t - 144 / 24.0) % 0.7
        places, there = fx.fly(kept["puff"], dtp, pull=0.4, floor=22.0)
        if np.any(there):
            thing = props._motes(stage, "s077_puff", places[there], fx.fade(kept["puff"], dtp)[there] * mf.bump(f, 140, 24), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
