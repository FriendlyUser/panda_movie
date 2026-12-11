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

STRAND_C = np.array(domeset.span("hero", 0.24, d=-0.62, up=0.03), float).reshape(-1)[:3]  # on the south foot rope at his insert-time step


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
    base = pao + np.array([0.8, -3.8, 1.25 + sway])  # south side-on track clear of the bridge posts
    look = pao + np.array([0.0, 0.0, 0.12 + 0.55 * fx.smooth(f, 60, 80)])
    ins = fx.smooth(f, 92, 14) * (1.0 - fx.smooth(f, 158, 14))
    ins_at = STRAND_C + np.array([0.55, -0.75, 0.35])  # tight on the strand beside his f120-144 step
    ins_look = STRAND_C
    at = base * (1.0 - ins) + ins_at * ins
    lk = look * (1.0 - ins) + ins_look * ins
    lens = 50.0 - 15.0 * fx.smooth(f, 90, 70)
    return dict(at=tuple(at), look=tuple(lk), lens=lens, blur=0.45)


def dress(stage):
    kept = stage.kept
    # doomed hemp strand ON the south foot rope (span d=-0.62): two local halves that ping taut then part
    strand_c = STRAND_C
    kept["strand_c"] = strand_c
    _sm = stage.paint("s077_strandm", "#cbb98a", rough=1.0)
    for _nm, _sgn in (("s077_strandL", -1), ("s077_strandR", 1)):
        _pts = [(0.0, 0.0, 0.0), (_sgn * 0.18, 0.0, 0.012), (_sgn * 0.35, 0.0, 0.0)]
        _cs, _ts = props._tube(_pts, 0.013, around=6)
        _o = stage.shape(_nm, _cs, _ts, material=_sm)
        _o.location = tuple(strand_c)
        _o.visible_shadow = False
        kept[_nm] = _o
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
    part = fx.smooth(f, 138, 8)  # ...then parts cleanly into two recoiling halves BY f144
    _sc = kept["strand_c"]
    kept["s077_strandL"].scale = (1.0 + 0.25 * ping, 1.0, 1.0 - 0.35 * part)
    kept["s077_strandR"].scale = (1.0 + 0.25 * ping, 1.0, 1.0 - 0.35 * part)
    kept["s077_strandL"].location = tuple(_sc + np.array([-0.16 * part, 0.0, -0.09 * part]))
    kept["s077_strandR"].location = tuple(_sc + np.array([0.16 * part, 0.0, -0.09 * part]))
    if f >= 140:
        dtp = (t - 144 / 24.0) % 0.7
        places, there = fx.fly(kept["puff"], dtp, pull=0.4, floor=22.0)
        if np.any(there):
            thing = props._motes(stage, "s077_puff", places[there], fx.fade(kept["puff"], dtp)[there] * mf.bump(f, 140, 24), material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
