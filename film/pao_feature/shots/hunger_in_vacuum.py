"""Hunger in vacuum: cathedral silence, tummy quivers and rumbles inside the helmet,
ears flatten betrayed, left paw drifts bellyward and hovers one beat from landing.

S108. Medium close-up 45mm from his side, profile; Earth ghost in visor; rack of focus
toward the belly as it moves (moon set, cheated visor Earth disc)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 330
SET = "moon"
CUES = {"tummy_rumble_vacuum": 5.000, "string_note_drops": 7.500, "paw_drifts_bellyward": 11.250}
STILLS = (0.50, 2.50, 5.00, 7.50, 10.00, 11.25, 13.71)

PAO_AT = np.array([2.5, 2.8, moonset.deck(3.75)])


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
    f = t * 24.0
    return dict(at=(2.6, -0.7, PAO_AT[2] + 0.95), look=(2.5, 2.8, PAO_AT[2] + 0.8), lens=45.0, blur=0.35 + 0.25 * fx.smooth(f, 120, 120))  # south side: true profile, belly in frame


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["earth"] = _ball(stage, "s108_earth", (0.0, 0.0, -60.0), (0.19, 0.028, 0.19),
                          props._chalky(stage.paint("s108_earthm", "#3a78ff", rough=0.6), "#3a78ff", glow=0.45, see=0.30, soft=True))


def act(t):
    f = t * 24.0
    rumble = fx.smooth(f, 60, 20) * (1.0 - fx.smooth(f, 170, 30))
    pose = dict(moves.alive(t, seed=108), at=tuple(PAO_AT), heading=95.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # seed paw still
    belly = mf.arm(25.0, 35.0, 20.0, 10.0, 0.0)
    pose["arm_l"] = mf.mix(mf.arm(10.0, 8.0, 12.0, 10.0, 0.0), belly, fx.smooth(f, 240, 70))  # left paw drifts bellyward, hovers
    pose["crouch"] = pose.get("crouch", 0.0) + 2.2 * math.sin(f * 0.85) * rumble  # tummy quiver/roll
    pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * fx.smooth(f, 180, 30)  # eyes drop to belly
    flat = fx.smooth(f, 180, 25)
    pose["ears"] = ((-26.0 * flat, 4.0), (-26.0 * flat, 4.0))  # betrayed ears flatten
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.2)
    pose["mouth"] = 0.16
    pose = moves.face(pose, "scared", 0.22 * fx.smooth(f, 180, 30))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "paw_r", t)  # free left paw must not drag the seed
    props.glow(stage, seed, 1.4)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)
    try:
        head = props._np(stage.socket("head"))
        from mathutils import Matrix as _Mx
        kept["earth"].location = tuple((head @ np.array([0.02, -0.32, 0.06, 1.0]))[:3])
        kept["earth"].rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
        kept["earth"].scale = (0.85, 0.85, 0.85)
    except Exception:
        pass
