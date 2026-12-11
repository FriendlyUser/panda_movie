"""Belly argument: jaw trembling open inches from the capsule, the big rumble, eyes flicking seed->belly->seed, ears drooping, torn closer-then-away.

S089. Close 50mm handheld micro-tremble with one rack focus jaw->belly->seed
(loft set; capsule carried "up" at his mouth)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 390
SET = "loft"
CUES = {"jaw_trembles": 1.500, "tummy_rumble": 5.000, "ears_droop": 9.000, "hunger_wars": 14.000}
STILLS = (1.50, 5.00, 9.00, 14.00,)

PAO_AT = np.array([2.12, 1.59, 0.0])  # stepped clear of table, back clear of +x wall (2.50)
CAP_T = np.array([1.81, 1.40, 0.72])  # shifted with PAO_AT (jaw aim centred)


def camera(t):
    """Tight handheld micro-tremble; one rack focus jaw -> belly -> seed."""
    f = t * 24.0
    trem = np.array([0.006 * math.sin(f * 1.7), 0.005 * math.sin(f * 1.3 + 1.0), 0.006 * math.cos(f * 1.5)])
    at = np.array([0.45, -0.25, 1.02]) + trem  # pulled back clear of STAND sightline: jaw+capsule+belly share frame
    jaw = CAP_T + np.array([0.10, 0.08, 0.02])
    belly = PAO_AT + np.array([-0.18, -0.14, 0.40])
    focus = mf.bump(f, 70, 110)  # jaw -> belly -> back to seed (subtle tilt only; rack focus via blur)
    look = jaw * (1.0 - 0.3 * focus) + belly * (0.3 * focus)
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.45 + 0.25 * focus)  # rack focus rides blur, frame holds


def dress(stage):
    kept = stage.kept
    kept["greenlamp"] = stage.lamp(at=tuple(CAP_T + np.array([0.0, 0.0, 0.10])), strength=10, colour="#3dff7a", size=0.1, name="s089_green")


def act(t):
    """Jaw trembles open at the capsule; the big rumble rolls through him (eyes to belly, back to seed); ears droop; torn closer-then-away."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=89), at=tuple(PAO_AT), heading=-58.0)
    pose.update(props.ARMS["up"])
    pose["mouth"] = 0.85 * fx.smooth(f, 0, 40)
    trem = 1.0 * math.sin(f * 1.9) * fx.smooth(f, 30, 30)
    pose["head_nod"] = pose.get("head_nod", 0.0) + trem
    pose["arm_l"] = mf.arm(*(tuple(a + (trem * 0.7 if i == 1 else 0.0) for i, a in enumerate(props.ARMS["up"]["arm_l"]))))
    pose["arm_r"] = mf.arm(*(tuple(a + (trem * 0.7 if i == 1 else 0.0) for i, a in enumerate(props.ARMS["up"]["arm_r"]))))
    rumble = mf.bump(f, 70, 95)
    pose["crouch"] = pose.get("crouch", 0.0) + 2.2 * math.sin(f * 0.95) * rumble  # rumble shivers through him
    pose["head_nod"] = pose.get("head_nod", 0.0) + 5.0 * mf.bump(f, 95, 60)  # eyes flick down to the belly (nose clears ring)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 9.0 * fx.smooth(f, 170, 40)  # ...and back to the seed
    droop = fx.smooth(f, 156, 60)
    pose["ears"] = ((4 + 14 * droop, 2 + 20 * droop), (4 + 14 * droop, 2 + 20 * droop))
    wars = mf.bump(f, 270, 90)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 7.0 * wars * math.sin((f - 270) * 0.16)  # a hair closer, then away
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.4)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 1.0, swing=1.2 * math.sin(2 * math.pi * t / 4.6))
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "up", t)
        try:  # capsule hovers inches from the open jaw, lid clear of teeth
            from mathutils import Matrix as _Mx9
            _rt = seed["capsule"]
            _rt.matrix_world = _Mx9.Translation((-0.051, -0.032, -0.07)) @ _rt.matrix_world  # NEON: ~0.06fwd + -0.07z clear of teeth/lip
        except Exception:
            pass
        props.frost(stage, seed, 0.15)
        props.glow(stage, seed, 2.2)
        _pl = np.array(stage.socket("palm_l").translation, float)
        _pr = np.array(stage.socket("palm_r").translation, float)
        kept["greenlamp"].location = tuple((_pl + _pr) / 2.0 + np.array([0.0, 0.0, 0.10]))
    except Exception:
        pass
