"""Cheek on glass: curled around the capsule at his chest, cheek comes down to the curved glass (tap), gold and green together, tiny lullaby rocking, almost sleep.

S091. Intimate close 50mm, slow ten-degree orbit then absolutely still
(loft set; capsule carried "chest")."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 420
SET = "loft"
CUES = {"head_curls": 2.000, "cheek_touch": 5.000, "glassy_tap": 6.000, "gold_and_green": 11.500, "warmest_frames": 16.500}
STILLS = (2.00, 5.00, 6.00, 11.50, 16.50,)

PAO_AT = np.array([2.10, 1.85, 0.0])  # matches S090 end position (dissolve continuity), clear of STAND sightline  # stepped clear of STAND table (sightline no longer sliced)
CAP_T = np.array([1.79, 1.66, 0.66])  # at his chest-carried capsule (PAO 2.12,1.59 + front 0.36)
HDG = -58.0
FWD = np.array([math.sin(math.radians(HDG)), -math.cos(math.radians(HDG)), 0.0])


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = [(0.0, 0.0, radii[2])]
    for j in range(1, rings):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    verts.append((0.0, 0.0, -radii[2]))
    bot = len(verts) - 1
    tris = []
    for i in range(segs):
        tris.append([0, 1 + (i + 1) % segs, 1 + i])
    for j in range(1, rings - 1):
        a0 = 1 + (j - 1) * segs
        b0 = 1 + j * segs
        for i in range(segs):
            ni = (i + 1) % segs
            tris.append([a0 + i, b0 + ni, b0 + i]); tris.append([a0 + i, a0 + ni, b0 + ni])
    lb = 1 + (rings - 2) * segs
    for i in range(segs):
        tris.append([bot, lb + i, lb + (i + 1) % segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Very slow ten-degree orbit, then absolutely still."""
    f = t * 24.0
    centre = CAP_T + np.array([0.02, 0.03, 0.26])  # z=0.92: span fits bowed head top + jar bottom  # lower: curved glass solid in lower third
    base_ang = math.atan2(FWD[1], FWD[0]) + math.radians(-5.0 + 10.0 * fx.smooth(f, 0, 155))
    r = 1.55  # wide enough for head (top ~1.29) + jar (bottom ~0.55) in one 50mm frame  # pulled back: bowed face + capsule at chest both in frame
    at = centre + np.array([r * math.cos(base_ang), r * math.sin(base_ang), 0.12])  # level camera: no downward table slice
    return dict(at=tuple(at), look=tuple(centre), lens=50.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    kept["greenlamp"] = stage.lamp(at=tuple(CAP_T + np.array([0.0, 0.0, 0.12])), strength=12, colour="#3dff7a", size=0.12, name="s091_green")
    # breath fog driven via props.frost at=cheek/lips (no opaque disc on the cap)


def act(t):
    """Head curls down, cheek to glass (tap), eye closes; gold+green rocking lullaby; stillness almost sleep, tiny smile."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=91), at=tuple(PAO_AT), heading=HDG)
    pose.update(props.ARMS["chest"])
    _lift = mf.mix(mf.arm(*props.ARMS["chest"]["arm_l"]), mf.arm(*props.ARMS["up"]["arm_l"]), 0.50 * fx.smooth(f, 0, 120))  # arms raise capsule toward cheek (NEON polish)
    pose["arm_l"] = _lift
    pose["arm_r"] = mf.mix(mf.arm(*props.ARMS["chest"]["arm_r"]), mf.arm(*props.ARMS["up"]["arm_r"]), 0.50 * fx.smooth(f, 0, 120))
    curl = fx.smooth(f, 0, 120)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * curl  # head DOWN: cheek rests on the curved glass side
    pose["head_tilt"] = 26.0 * curl
    pose["head_yaw"] = 18.0 * curl
    pose["bow"] = pose.get("bow", 0.0) + 8.0 * curl
    pose["eyes"] = mf.lids(1.0 * fx.smooth(f, 110, 30), 0.0)  # eye fully closes at contact (no hollow-orb read)
    rock = fx.smooth(f, 252, 40) * (1.0 - fx.smooth(f, 348, 40))
    pose["crouch"] = pose.get("crouch", 0.0) + 2.0 * math.sin(f * 0.35) * rock
    flick = mf.bump(f, 270, 18)
    pose["ears"] = ((4 + 12 * flick, 2), (4, 2))  # one ear flicks at the wind
    if fx.smooth(f, 348, 50) > 0.01:
        pose = moves.face(pose, "tender", 0.5 * fx.smooth(f, 348, 50))  # tender softening...
    pose["mouth"] = 0.0  # ...but force mouth shut after (tender preset opens 0.03)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.8)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 1.0, swing=1.0 * math.sin(2 * math.pi * t / 4.6))
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "chest", t)
        try:  # capsule eased down/forward clear of his chin
            from mathutils import Matrix as _Mx9
            _rt = seed["capsule"]
            _rt.matrix_world = _Mx9.Translation((-0.017, -0.011, 0.01)) @ _rt.matrix_world  # capsule raised slightly toward his cheek
        except Exception:
            pass
        props.frost(stage, seed, k=0.15 + 0.30 * mf.bump(f, 180, 110))  # breath fog via frost shader at lips
        props.glow(stage, seed, 2.6)
        _pl = np.array(stage.socket("palm_l").translation, float)
        _pr = np.array(stage.socket("palm_r").translation, float)
        _cap = (_pl + _pr) / 2.0 + np.array([0.0, 0.0, 0.06])
        kept["greenlamp"].location = tuple(_cap + np.array([0.0, 0.0, 0.10]))
    except Exception:
        pass
