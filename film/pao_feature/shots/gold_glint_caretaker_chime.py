"""Gold glint, caretaker chime: smile under the visor after the pat; at the lower-left
edge of the curved glass a tiny gold glint flashes, ears perk, he peers down the slope.

S110. Medium close-up 50mm from slightly left of his face, lock-off (moon set)."""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import moves, props, world
from ..sets import moon as moonset

FRAMES = 330
SET = "moon"
CUES = {"visor_gold_glint": 5.000, "caretaker_chime_b": 7.500, "ears_perk": 10.000}
STILLS = (0.50, 2.50, 5.00, 6.25, 7.50, 10.00, 13.71)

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
    return dict(at=(1.5, 0.5, PAO_AT[2] + 1.08), look=(2.5, 2.8, PAO_AT[2] + 1.0), lens=50.0, blur=0.38)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    kept["glintmat"] = stage.glow("s110_glint", world.GOLD, 0.0, lights=False)
    kept["glint"] = _ball(stage, "s110_glintball", (0.0, 0.0, -60.0), (0.012, 0.008, 0.012), kept["glintmat"])  # needle-small


def act(t):
    f = t * 24.0
    pose = dict(moves.alive(t, seed=110), at=tuple(PAO_AT), heading=348.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # paw still on the seed
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 10.0 * mf.bump(f, 180, 26) - 10.0 * fx.smooth(f, 300, 25)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * fx.smooth(f, 300, 25)  # peers down the moonlit slope
    perk = fx.smooth(f, 240, 20)
    pose["ears"] = ((-6.0 + 22.0 * perk, 3.0), (-6.0 + 22.0 * perk, 3.0))  # ears perk at the chime
    pose["eyes"] = mf.lids(0.30, 0.03)  # eyes crease in the smile
    pose = moves.face(pose, "tender", 0.45)
    pose["mouth"] = min(pose.get("mouth", 0.0), 0.03)
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.5)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    moonset.iris(stage, 1.0)
    moonset.plumes(stage, t, pane=0.0)  # kill the pane-jet waterfall at frame right
    flash = mf.bump(f, 120, 55)  # the needle-small gold glint at the glass edge
    stage.glows(kept["glintmat"], 3.0 * flash + 0.8 * fx.smooth(f, 180, 40))
    try:
        head = props._np(stage.socket("head"))
        from mathutils import Matrix as _Mx
        kept["glint"].location = tuple((head @ np.array([-0.19, -0.31, -0.09, 1.0]))[:3])  # at the glass EDGE
        kept["glint"].rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
        gs = 0.5 + 0.9 * flash
        kept["glint"].scale = (gs, gs, gs)
    except Exception:
        pass
