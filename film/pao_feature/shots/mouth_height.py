"""Mouth height: jaw opens, tooth glints, capsule rises to his mouth; breath washes the glass; he holds, trembling, eyes half-closed, capsule touches his lower lip.

S086. Close profile 50mm slow push with a slight tilt down to the belly and
back (loft set; capsule carried "up")."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 330
SET = "loft"
CUES = {"jaw_opens": 0.750, "capsule_at_mouth": 2.000, "chord_thins": 4.000, "held_note": 13.000}
STILLS = (0.75, 2.00, 4.00, 13.00,)

PAO_AT = np.array([2.10, 1.58, 0.0])  # stepped back ~0.11m along -FWD: capsule base clears the table
CAP_T = np.array([1.76, 1.37, 0.72])


def camera(t):
    """Slow push in on the jaw with a slight tilt down toward the belly and back."""
    f = t * 24.0
    k = fx.smooth(f, 0, 320)
    at = np.array([2.3, -0.5, 1.15]) * (1.0 - k) + np.array([2.2, -0.1, 1.05]) * k  # SE side pulled back (inside east wall x<=2.5): jaw+capsule+belly framed
    dip = math.sin(fx.smooth(f, 120, 180) * math.pi) * 0.10 * (1.0 - fx.smooth(f, 240, 60))
    look = CAP_T + np.array([0.03, 0.03, -0.06 - dip])
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    kept["greenlamp"] = stage.lamp(at=tuple(CAP_T + np.array([0.0, 0.0, 0.12])), strength=26, colour="#3dff7a", size=0.10, name="s086_green")
    kept["rimlamp"] = stage.lamp(at=(0.9, 0.2, 1.6), strength=70, colour="#ffc878", size=0.5, name="s086_rim")


def act(t):
    """Jaw opens over the rising capsule; breath over glass; hold with trembling paws, eyes half-close; onto his lower lip."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=86), at=tuple(PAO_AT), heading=-58.0)
    pose.update(props.ARMS["up"])
    pose["mouth"] = 0.85 * fx.smooth(f, 0, 40) * (1.0 - 0.35 * fx.smooth(f, 228, 60))
    pose["head_nod"] = pose.get("head_nod", 0.0) + 2.0 * fx.smooth(f, 48, 40) + 7.0 * fx.smooth(f, 228, 50)  # breath washes, then down to the lip
    hold = fx.smooth(f, 132, 40)
    pose["eyes"] = mf.lids(0.45 * hold, 0.0)
    trem = 1.2 * math.sin(f * 1.7) * hold
    pose["arm_l"] = mf.arm(*(tuple(a + (trem if i == 1 else 0.0) for i, a in enumerate(props.ARMS["up"]["arm_l"]))))
    pose["arm_r"] = mf.arm(*(tuple(a + (trem if i == 1 else 0.0) for i, a in enumerate(props.ARMS["up"]["arm_r"]))))
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.0)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.9, swing=0.8 * math.sin(2 * math.pi * t / 4.6))
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "up", t)
        try:  # carried capsule lowered 3cm clear of the open jaw/lid teeth
            from mathutils import Matrix as _Mx3
            _root = seed["capsule"]
            _root.matrix_world = _Mx3.Translation((0.0, 0.0, -0.015)) @ _root.matrix_world
        except Exception:
            pass
        props.frost(stage, seed, 0.85)
        props.glow(stage, seed, 2.4 + 0.8 * math.sin(f * 0.2))
        _pl = np.array(stage.socket("palm_l").translation, float)
        _pr = np.array(stage.socket("palm_r").translation, float)
        kept["greenlamp"].location = tuple((_pl + _pr) / 2.0 + np.array([0.0, 0.0, 0.10]))  # tracks capsule, ~10W no hotspot
        stage.lit(kept["greenlamp"], 10.0 + 3.0 * math.sin(f * 0.15))
    except Exception:
        pass
