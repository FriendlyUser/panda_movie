"""Wake: 4,997 to 5,000 through the frosted lid, the twelve-frame melt, eyes opening.

S049. Extreme close-up looking down through the curved frosted pod lid at Pao's
sleeping face (left), the YEARS ASLEEP readout lower right, cyan strip below.
Lock-off; frost (vaultset.frost) retreats f51-62; the count climbs to 5,000 at
f45 and the pod power dies.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props
from ..sets import vault as vaultset

FRAMES = 300
SET = "vault"
CUES = {"readout_tick": 0.000, "readout_tick_high": 1.250, "five_thousand_bell": 1.880, "pod_hum_dies": 2.500, "eyes_open_heartbeat": 3.750}
STILLS = (0.00, 1.25, 1.88, 2.50, 3.75)

FACE = np.array([0.0, -2.5, 0.65])  # sleeper's face: head at the north (door) end of the lying body


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Lock-off above the lid, looking down through the glass; focus creeps as frost clears."""
    f = t * 24.0
    return dict(at=(-0.75, -4.15, 1.95), look=(0.4, -2.7, 0.8), lens=40.0, blur=0.55 - 0.25 * fx.smooth(f, 51, 80))  # 40mm (spec 50): SW lock-off over head end: face left, full readout right


def dress(stage):
    kept = stage.kept
    try:
        vaultset.years_shown(stage)
        vaultset.years(stage, "4,997")
    except Exception:
        pass
    stage.lamp(at=(-1.0, -4.5, 3.0), strength=6, colour="#cfe4ff", size=0.5, name="s049_facelight")  # cold vault falloff: face stays readable after pod power dies
    fog_mat = props._chalky(stage.paint("s049_fogm", "#eef4fa", rough=1.0), "#eef4fa", see=0.5, soft=True)
    kept["fog1"] = _ball(stage, "s049_fog1", tuple(FACE + np.array([0.0, 0.0, 0.5])), (0.16, 0.13, 0.05), fog_mat)
    kept["fog2"] = _ball(stage, "s049_fog2", tuple(FACE + np.array([0.0, 0.0, 0.52])), (0.24, 0.19, 0.06), fog_mat)
    kept["fog1"].scale = kept["fog2"].scale = (0.001, 0.001, 0.001)
    kept["ytext"] = "4,997"


def act(t):
    """Asleep through the count; ear twitch f15-29; eyes snap open f89; gasp f161-224."""
    f = t * 24.0
    breath = 0.015 * math.sin(2 * math.pi * t / 4.6) + 0.012 * fx.smooth(f, 113, 30) * math.sin(2 * math.pi * t / 1.7)
    openk = fx.smooth(f, 89, 7)
    lid = min(1.0, (1.0 - openk) + 0.9 * mf.bump(f, 104, 5) + 0.85 * mf.bump(f, 150, 6))
    pose = vaultset._lying(plump=0.08 + breath,
                           mouth=0.3 * fx.smooth(f, 161, 18) * (1.0 - fx.smooth(f, 214, 16)))
    pose["eyes"] = mf.lids(lid, 0.0)
    pose["head_nod"] = 14.0 * mf.bump(f, 192, 44)  # tries to lift his head against the lid
    pose["head_yaw"] = -14.0  # head tipped to one side (spec): patches toward the SE camera
    pose["ears"] = ((16.0 * mf.bump(f, 22, 9), 0.0), (0.0, 0.0))  # one ear twitches in sleep
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # The count: 4,997 / 4,998 / 4,999 / 5,000 on the real readout.
    txt = "4,997" if f < 15 else "4,998" if f < 30 else "4,999" if f < 45 else "5,000"
    if txt != kept.get("ytext"):
        try:
            vaultset.years(stage, txt)
        except Exception:
            pass
        kept["ytext"] = txt
    # Power: full, double flash at the bell, stutter-die f51-62, ghost, then black.
    flash = mf.bump(f, 47, 4) + mf.bump(f, 52, 4)
    pw = (1.0 - fx.smooth(f, 51, 11)) * (1.0 + 0.8 * flash) + 0.08 * fx.smooth(f, 51, 11) * (1.0 - fx.smooth(f, 225, 74))
    vaultset.power(stage, min(1.6, pw))
    vaultset.frost(stage, 0.4 - 0.35 * fx.smooth(f, 51, 12))  # frost thin enough over face at f0 (eye patches read), melts centre-first f51-62
    vaultset.lid(stage, 0.0)
    vaultset.door(stage, 0.002)
    vaultset.lamp(stage, 0.12)
    vaultset.dust(stage, t)
    # Breath fog on the inner glass: one small patch f30-44, pulses, then the gasp bloom.
    s1 = max(0.001, mf.bump(f, 37, 9))
    kept["fog1"].scale = (s1, s1, s1)
    s2 = max(0.001, 0.7 * mf.bump(f, 135, 18), fx.smooth(f, 165, 25) * (1.0 - fx.smooth(f, 235, 50)))
    kept["fog2"].scale = (s2, s2, s2)
