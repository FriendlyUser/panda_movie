"""Food instinct: nose in for two sniffs, wet lip smack, hunger vs curiosity, both dusty paws lift the twin capsule like an egg to his chest.

S085. Close 50mm handheld micro-movement following the sniff, settling as he
lifts (loft set; carry "up" via props.ARMS from f180)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 300
SET = "loft"
CUES = {"lean_in": 1.000, "sniff_one": 3.500, "lip_smack": 4.000, "capsule_lifted": 10.000}
STILLS = (1.00, 3.50, 4.00, 10.00,)

PAO_AT = np.array([2.01, 1.52, 0.0])  # backed off 3cm: snout clears the pull-ring
CAP = np.array([1.55, 1.2, 0.52])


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
    """Handheld micro-movement following the sniff, settling as he lifts."""
    f = t * 24.0
    micro = 1.0 - fx.smooth(f, 180, 60)
    at = np.array([0.62, -0.28, 1.08]) + np.array([0.012 * math.sin(f * 0.9), 0.010 * math.sin(f * 0.7 + 1.0), 0.012 * math.cos(f * 0.8)]) * micro
    look = (CAP + np.array([0.0, 0.0, 0.14])) * (1.0 - fx.smooth(f, 180, 60)) + (PAO_AT + np.array([-0.28, -0.18, 0.82])) * fx.smooth(f, 180, 60)  # eyes/snout in frame through the sniffs
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    kept["rollcap"] = _ball(stage, "s085_rollcap", (1.38, 1.02, 0.50), (0.045, 0.045, 0.06), stage.paint("s085_rollm", "#3a3d42", rough=0.5))
    kept["greenlamp"] = stage.lamp(at=tuple(CAP + np.array([0.0, 0.0, 0.15])), strength=18, colour="#3dff7a", size=0.12, name="s085_green")


def act(t):
    """Sniff, sniff deeper, lip smack, paws spread wide, both paws lift the capsule like an egg to his chest."""
    f = t * 24.0
    lean = fx.smooth(f, 0, 47)
    pose = dict(moves.alive(t, seed=85), at=tuple(PAO_AT), heading=-58.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 8.0 * lean + 4.0 * mf.bump(f, 16, 16) + 6.0 * mf.bump(f, 76, 18)  # sniff one, deeper two (no chin/lid collision)
    pose["head_yaw"] = -8.0 * mf.bump(f, 84, 24)  # eyes cross on it
    pose["mouth"] = 0.55 * mf.bump(f, 92, 14) + 0.3 * mf.bump(f, 120, 40)  # wet lip smack, tongue at the corner
    spread = fx.smooth(f, 108, 35)
    pose["arm_l"] = mf.mix(pose.get("arm_l", mf.arm(8, 10, 0, 10)), mf.arm(25, 45, 35, 20), spread)
    pose["arm_r"] = mf.mix(pose.get("arm_r", mf.arm(8, 10, 0, 10)), mf.arm(25, 45, 35, 20), spread)
    lift = fx.smooth(f, 168, 55)
    up = props.ARMS["up"]
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(*up["arm_l"]), lift)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(*up["arm_r"]), lift)
    if lift > 0.01:
        pose = moves.face(pose, "wonder", 0.6 * lift)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.2)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.9, swing=1.0 * math.sin(2 * math.pi * t / 4.6))
        loftset.dust(stage, t)
        if f < 165:
            loftset.capsule(stage, True)
            props.frost(stage, stage.kept["set"]["capsule"], 0.85)
        else:
            loftset.capsule(stage, False)
            seed = stage.kept["set"]["capsule"]
            props.carry(stage, seed, "up", t)
            props.frost(stage, seed, 0.85)
            props.glow(stage, seed, 2.2)
            _u = fx.smooth(f, 175, 210)  # matrix lerp STAND -> palms as paws close: no teleport
            if _u < 1.0:
                from mathutils import Matrix as _Mx2
                _stand = _Mx2.Translation((1.55, 1.2, 0.45)) @ _Mx2.Rotation(math.pi, 4, "Z")
                _cm = np.array(seed["capsule"].matrix_world, float)
                _sm = np.array(_stand, float)
                seed["capsule"].matrix_world = _Mx2(_sm * (1.0 - _u) + _cm * _u)
    except Exception:
        pass
    # a dead capsule rolls off the table edge behind him as he lifts
    ru = fx.smooth(f, 180, 80)
    kept["rollcap"].location = (1.38 - 0.30 * ru, 1.02 - 0.05 * ru, 0.50 - 0.55 * ru * ru)
    kept["rollcap"].rotation_euler = (ru * 4.0, 0.0, ru * 0.8)
    try:  # green lamp TRACKS the capsule at low wattage (no white clip)
        _pl = np.array(stage.socket("palm_l").translation, float)
        _pr = np.array(stage.socket("palm_r").translation, float)
        kept["greenlamp"].location = tuple((_pl + _pr) / 2.0 + np.array([0.0, 0.0, 0.10]))
        stage.lit(kept["greenlamp"], 8.0 + 4.0 * fx.smooth(f, 180, 60))
    except Exception:
        pass
