"""Thaw: lid hisses up, vapour pours, yawn, first look at the dead door line.

S050. Medium shot from the pod foot at Pao's height: pod left centre, blast door
far behind right with its thin grey line, dead pods frame left, cold edge lights.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props
from ..sets import vault as vaultset

FRAMES = 330
SET = "vault"
CUES = {"lid_hiss": 0.250, "vapour_pour": 1.250, "yawn_string_glide": 5.750, "frosty_breath": 9.500, "rim_creak": 12.500}
STILLS = (0.25, 1.25, 5.75, 9.50, 12.50)

SIT_AT = np.array([0.0, -2.9, 0.40])  # sat up in the pod, facing its foot (vault PLACES sit)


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
    """Lock-off south-east of the pod at his height: pod left, door line far right."""
    return dict(at=(2.6, -5.6, 1.35), look=(-0.2, -2.6, 0.9), lens=35.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    try:
        vaultset.years_shown(stage)
        vaultset.years(stage, "5,000")
    except Exception:
        pass
    stage.lamp(at=(-1.5, 0.5, 3.2), strength=12, colour="#bcd2ee", size=0.3, name="s050_edge1")  # cold edge light high behind
    stage.lamp(at=(1.8, 0.8, 3.0), strength=12, colour="#bcd2ee", size=0.3, name="s050_edge2")
    stub_mat = stage.paint("s050_stubm", "#3a78ff", rough=0.8)
    kept["stub"] = _ball(stage, "s050_stub", (0.30, -3.95, 0.55), (0.035, 0.035, 0.09), stub_mat)  # Pebble stub in the blanket fold at his toes
    puff_mat = props._chalky(stage.paint("s050_puffm", "#eef4fa", rough=1.0), "#eef4fa", see=0.5, soft=True)
    kept["puff"] = _ball(stage, "s050_puff", (0.0, -3.55, 0.95), (0.10, 0.08, 0.07), puff_mat)
    kept["puff"].scale = (0.001, 0.001, 0.001)


def act(t):
    """Lying under the easing lid, sits up groggy, huge yawn, looks round, paw to the rim."""
    f = t * 24.0
    sit = fx.smooth(f, 61, 69)  # f61-130: head first, then sagging upright
    yawn = mf.bump(f, 131, 36)  # bump peaks at start+width/2 = f149, high at the f138 cue still
    pose = vaultset._lying(plump=0.08 + 0.015 * math.sin(2 * math.pi * t / 3.8))
    pose["tip"] = -90.0 * (1.0 - sit)
    pose["pivot"] = 120.0
    pose["at"] = tuple(SIT_AT)
    pose["heading"] = 0.0
    pose["eyes"] = mf.lids(min(1.0, 0.55 * sit + 0.9 * yawn), 0.0)  # heavy-lidded, screwed shut in the yawn
    pose["mouth"] = 0.95 * yawn
    pose["arm_l"] = mf.arm(58.0 * yawn + 10.0 * sit, 34.0 * yawn + 12.0, 18.0, 14.0)  # bent shaking stretch
    pose["arm_r"] = mf.arm(58.0 * yawn + 10.0 * sit, 34.0 * yawn + 12.0, 18.0, 14.0)
    pose["head_nod"] = 12.0 * mf.bump(f, 112, 22) - 10.0 * yawn  # groggy sag, then yawn toss
    pose["ears"] = ((14.0 * mf.bump(f, 70, 7) + 12.0 * mf.bump(f, 82, 7), 0.0), (10.0 * mf.bump(f, 76, 7), 0.0))  # flicks twice
    wig = mf.bump(f, 110, 18)
    pose["foot_l"] = (0.0, 0.0, 5.0 * wig, 0.0, 0.0)  # toes wiggle as they thaw
    pose["foot_r"] = (0.0, 0.0, 5.0 * mf.bump(f, 118, 18), 0.0, 0.0)
    pose["head_yaw"] = 22.0 * fx.smooth(f, 211, 12) * (1.0 - fx.smooth(f, 228, 10)) - 18.0 * fx.smooth(f, 232, 10) * (1.0 - fx.smooth(f, 250, 12))
    pk = fx.smooth(f, 295, 24)
    pose["arm_r"] = mf.arm(58.0 * yawn + 52.0 * pk, 34.0 * yawn + 18.0 * pk, 14.0, 12.0)  # tentative paw toward the near rim
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    openk = fx.smooth(f, 0, 20) + 0.03 * math.sin(f * 0.5) * fx.smooth(f, 0, 14) * (1.0 - fx.smooth(f, 14, 10))  # hiss up with a bob
    vaultset.lid(stage, min(1.0, openk))
    vaultset.vapour(stage, t - 0.25)  # pours from the hiss cue, thins to a veil
    vaultset.frost(stage, 1.0 - fx.smooth(f, 0, 60))
    vaultset.power(stage, 0.03 + 0.02 * (1.0 - fx.smooth(f, 0, 80)))  # readout a dying ghost, pod strip faint
    vaultset.door(stage, 0.01)  # shut, but the thin grey line of light round it
    vaultset.lamp(stage, 0.25)
    vaultset.dust(stage, t)
    nudge = mf.bump(f, 115, 20)  # toes nudge Pebble's stub in the blanket fold
    kept["stub"].location = (0.30, -3.95, 0.55 + 0.02 * nudge)
    kept["stub"].rotation_euler = (0.4 * nudge, 0.0, 0.0)
    pk = mf.bump(f, 228, 14)  # small frosty breath puff drifting from his lips
    kept["puff"].scale = (max(0.001, pk),) * 3
    kept["puff"].location = (0.0, -3.55 - 0.35 * pk, 0.95 + 0.05 * pk)
