"""Earth across the visor: chin lifts inside the bubble, the blue Earth swells across
the curved glass - cloud arcs, dry pale continents - while he stands very small under it.

S107. Medium close-up 50mm from in front and slightly below, slow 6-degree orbit, real
moon set behind (cheated Earth reflection disc socket-tracked on the visor)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, sky
from ..sets import moon as moonset

FRAMES = 450
SET = "moon"
CUES = {"earth_swells_visor": 5.000, "high_string_g5": 11.250}
STILLS = (0.50, 2.50, 5.00, 7.50, 10.00, 11.25, 15.00, 18.71)

_VISOR = moonset._stood(2.4, -140.0)  # set's visor-view place: on the plate by the hatch, turned to the Earth
PAO_AT = np.array(_VISOR["at"], float)
HDG = _VISOR["heading"]


def camera(t):
    f = t * 24.0
    ang = math.radians(-3.0 + 6.0 * fx.smooth(f, 0, 450))  # slow 6-degree orbit around the set's visor eye
    eye = np.array(moonset._towards(moonset._face(_VISOR, 0.88), moonset.bearing(-28.0), 4.6, -8.0), float)
    off = eye - np.array([PAO_AT[0], PAO_AT[1], PAO_AT[2] + 0.55])
    ca, sa = math.cos(ang), math.sin(ang)
    rot = np.array([off[0] * ca - off[1] * sa, off[0] * sa + off[1] * ca, off[2]])
    at = np.array([PAO_AT[0], PAO_AT[1], PAO_AT[2] + 0.55]) + rot
    return dict(at=tuple(at), look=tuple(moonset._face(_VISOR, 0.8)), lens=50.0, blur=0.34)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)

def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=107), at=tuple(PAO_AT), heading=HDG)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    _fwd = np.array([math.sin(math.radians(HDG)), -math.cos(math.radians(HDG)), 0.0])
    _tgt0 = PAO_AT + _fwd * 10.0 + np.array([0.0, 0.0, 1.0])
    _tgt1 = PAO_AT + np.array(sky.EARTH, float) * 500.0
    pose = moves.look_at(pose, tuple(_tgt0 * (1.0 - fx.smooth(f, 0, 120)) + _tgt1 * fx.smooth(f, 0, 120)))  # chin lifts to the Earth
    pose["eyes"] = mf.lids(0.20 - 0.15 * fx.smooth(f, 270, 60), 0.03)  # eyes widen under the marble
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.8)
    pose["mouth"] = 0.10
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.4)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)
    props.mirror(stage, kept["helmet_rig"], towards=sky.EARTH, flat=0.15 + 0.55 * fx.smooth(f, 60, 120), k=0.12 + 0.20 * fx.smooth(f, 60, 120))  # real Earth swells in visor, clear of eyes (NEON)
