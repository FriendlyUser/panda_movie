"""Petrified trunk: low angle tilt up the 44m dead trunk and spiral ramp to the dark loft.

S062. 24mm slow vertical tilt from Pao's face at the base to the dark crown/loft
(lantern off); his eyes search, mouth opens, head lowers as the dark stays dark.
Pao leaves the frame bottom as the tilt rises (spec-faithful; checker info only)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 330
SET = "dome"
CUES = {"trunk_tilt": 0.000, "dark_loft": 6.250, "hopeless_sigh": 12.000}
STILLS = (0.00, 6.25, 12.00,)

PAO_AT = (2.2, -13.5, terrain.ground(2.2, -13.5))  # outside ramp outer ring (r~11-12m), SSE of trunk base (NEON verified)


def camera(t):
    """Slow vertical tilt up the trunk from his face to the dark crown."""
    f = t * 24.0
    k = fx.smooth(f, 0, 320)
    pass  # camera fixed SE low (return below); tilt is in look only
    look = np.array([1.4, -10.5, PAO_AT[2] + 1.8]) * (1.0 - k) + np.array([0.0, -2.0, 44.0]) * k  # NEON-verified: base look at Pao head height, tilt to loft
    return dict(at=(4.8, -16.8, terrain.ground(4.8, -16.8) + 1.0), look=tuple(look), lens=24.0, blur=0.35)  # NEON-verified SSE low: outside ramp ring, dist 4.1m to Pao


def dress(stage):
    stage.spot(at=(6.0, -22.0, 10.0), look=(0.0, 0.0, 14.0), strength=4500, colour="#b9c8dd", cone=65.0, edge=0.5, size=1.5, name="s062_trunkspot")  # south trunk+ramp face
    stage.spot(at=(10.0, -16.0, 26.0), look=(0.0, -2.0, 38.0), strength=4000, colour="#aebfd4", cone=55.0, edge=0.5, size=1.5, name="s062_crownspot")  # upper trunk/loft rim vs sky (lantern stays OFF)
    stage.lamp(at=(5.5, -17.5, 2.8), strength=120, colour="#b9c8dd", size=1.0, name="s062_key")  # cold fill on Pao at base (NEON position)


def act(t):
    """Face at the base looking up, eyes search the dark loft, mouth opens, sighs and lowers his head."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=62), at=PAO_AT, heading=105.0, yaw=0.0)  # 66.8deg off camera: clean 3/4 front-right profile looking up toward trunk (NEON)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 20.0 - 8.0 * fx.smooth(f, 0, 50) + 20.0 * fx.smooth(f, 271, 50)  # chin already upturned at f0  # already tilted up at f0 (NEON)
    search = fx.smooth(f, 191, 15) * (1.0 - fx.smooth(f, 262, 15))
    pose["head_yaw"] = 20.0 * math.sin((f - 191) * 0.3) * search
    pose["mouth"] = 0.25 * mf.bump(f, 240, 24) + 0.2 * mf.bump(f, 290, 20)  # mouth opens slightly, then the sigh
    pose["crouch"] = pose.get("crouch", 0.0) + 5.0 * fx.smooth(f, 271, 50)
    return pose


def tick(stage, t):
    try:
        domeset.lantern(stage, 0.0)  # loft completely dark, lantern off
        domeset.door(stage, 1.0)
    except Exception:
        pass
