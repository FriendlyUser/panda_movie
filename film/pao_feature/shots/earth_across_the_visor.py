"""Earth across the visor: chin lifts inside the bubble, the blue Earth swells across
the curved glass - cloud arcs, dry pale continents - while he stands very small under it.

S107. Medium close-up 50mm from in front and slightly below, slow 6-degree orbit, real
moon set behind (cheated Earth reflection disc socket-tracked on the visor)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import moon as moonset

FRAMES = 450
SET = "moon"
CUES = {"earth_swells_visor": 5.000, "high_string_g5": 11.250}
STILLS = (0.50, 2.50, 5.00, 7.50, 10.00, 11.25, 15.00, 18.71)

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
    ang = math.radians(-3.0 + 6.0 * fx.smooth(f, 0, 450))  # slow 6-degree orbit
    off = np.array([-2.3, -2.0, 0.45])  # camera SW of Pao: real sky Earth (NW horizon) leaves the frame
    ca, sa = math.cos(ang), math.sin(ang)
    rot = np.array([off[0] * ca - off[1] * sa, off[0] * sa + off[1] * ca, off[2]])
    at = np.array([2.5, 2.8, PAO_AT[2] + 0.55]) + rot
    return dict(at=tuple(at), look=(2.5, 2.8, PAO_AT[2] + 1.02), lens=50.0, blur=0.34)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["earth"] = _ball(stage, "s107_earth", (0.0, 0.0, -60.0), (0.17, 0.028, 0.17),
                          props._chalky(stage.paint("s107_earthm", "#3a78ff", rough=0.6), "#3a78ff", glow=0.5, see=0.55, soft=True))
    kept["clouds"] = []
    cloudm = props._chalky(stage.paint("s107_cloudm", "#eef4ff", rough=1.0), "#eef4ff", glow=0.4, see=0.6, soft=True)
    for i, off in enumerate(((-0.07, 0.10), (0.05, 0.03), (0.0, 0.14))):
        kept["clouds"].append(_ball(stage, "s107_cloud%d" % i, (0.0, 0.0, -60.0), (0.075, 0.014, 0.035), cloudm))
        kept["clouds"][-1]["off"] = off


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=107), at=tuple(PAO_AT), heading=355.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    pose["head_nod"] = pose.get("head_nod", 0.0) - 22.0 * fx.smooth(f, 0, 120)  # chin lifts inside the glass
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
    swell = 0.05 + 0.95 * fx.smooth(f, 60, 180)  # thin blue line grows into the full Earth curve
    try:
        head = props._np(stage.socket("head"))
        from mathutils import Matrix as _Mx
        kept["earth"].location = tuple((head @ np.array([-0.02, -0.325, 0.06, 1.0]))[:3])  # up-left on visor, clear of his eyes
        kept["earth"].rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
        kept["earth"].scale = (swell, swell, swell)
        for c in kept["clouds"]:
            ox, oz = c["off"]
            c.location = tuple((head @ np.array([ox, -0.34, 0.06 + oz, 1.0]))[:3])
            c.rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
            c.scale = (swell, swell, swell)
    except Exception:
        pass
