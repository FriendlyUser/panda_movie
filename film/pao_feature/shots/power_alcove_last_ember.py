"""The last ember: frosted power cells, one breathing cyan, dying; Pao walks to the door line.

S054. Wide 28mm in the dark alcove along the west wall; slow push to the dying
cell, then tilt up to the distant blast-door grey line."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import vault as vaultset
from .pebble_seed_jars import _box

FRAMES = 360
SET = "vault"
CUES = {"ember_pulse": 2.250, "ember_dies": 6.750, "door_line_glint": 8.500, "footstep_dark": 12.000}
STILLS = (2.25, 6.75, 8.50, 12.00,)

EMBER_AT = np.array([-6.38, 0.9, 1.25])
PATH1 = [(-4.6, -3.2, 0.0), (-5.15, -0.6, 0.0)]
PATH2 = [(-5.15, -0.6, 0.0), (-3.4, -1.9, 0.0), (-1.2, 1.0, 0.0), (-0.2, 4.35, 0.15)]  # south of DEAD[2] tub then east aisle: never through the tub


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
    """Push from the alcove mouth to the dying cell, then tilt up to the door line."""
    f = t * 24.0
    k = fx.smooth(f, 0, 180)
    at = np.array([1.8, -5.5, 1.7]) * (1.0 - k) + np.array([-4.8, -2.9, 1.5]) * k
    lk = fx.smooth(f, 181, 60)
    at = at * (1.0 - lk) + np.array([-6.4, -5.0, 2.0]) * lk  # swing to far SW corner: distance keeps walking Pao in frame, ray clears DEAD[2] lid
    look = EMBER_AT * (1.0 - lk) + np.array([0.0, 5.9, 1.5]) * lk
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.5)


def dress(stage):
    kept = stage.kept
    cellm = stage.paint("s054_cellm", "#33383e", rough=0.7, metal=0.5)
    frostm = props._chalky(stage.paint("s054_frostm", "#dfe8f2", rough=1.0), "#dfe8f2", see=0.5, soft=True)
    for i, cy in enumerate((-4.5, -2.7, -0.9, 0.9, 2.7, 4.5)):
        _box(stage, "s054_cell%d" % i, np.array([-7.1, cy, 1.15]), (1.4, 1.5, 2.3), cellm)
        _ball(stage, "s054_cellfrost%d" % i, (-7.1, cy, 2.32), (0.72, 0.78, 0.05), frostm)
    kept["ember_mat"] = stage.glow("s054_emberm", "#59e6ff", 3.0, lights=False)
    kept["ember"] = _ball(stage, "s054_ember", tuple(EMBER_AT), (0.06, 0.34, 0.34), kept["ember_mat"])
    kept["ember_lamp"] = stage.lamp(at=tuple(EMBER_AT + np.array([0.5, 0.0, 0.1])), strength=20, colour="#59e6ff", size=0.3, name="s054_emberlamp")
    fill = stage.lamp(at=(-5.0, 3.0, 3.4), strength=7, colour="#aebfd4", size=0.3, name="s054_fill")
    try:
        fill.visible_camera = False
        fill.visible_glossy = False
    except Exception:
        pass


def act(t):
    """Enters small at frame left, looks up at the ember, turns to the door line, walks into the dark toward it."""
    f = t * 24.0
    if f < 221:
        pose = moves.walk(PATH1, t, starts=3.0, speed=0.75)
        pose.pop("far", None)
        walking = pose.pop("walking", 0.0)
        pose["head_nod"] = pose.get("head_nod", 0.0) - 14.0 * mf.bump(f, 130, 30)  # looks up at the breathing cell
        if walking < 1.0 and t > 3.5:
            arrived = dict(moves.alive(t, seed=54), at=tuple(PATH1[-1]),
                           heading=moves.turned(pose.get("heading", 180.0), 180.0, fx.smooth(f, 190, 30)))
            pose = acting.blend(pose, arrived, 1.0 - walking)
            pose["head_nod"] = -14.0 * mf.bump(f, 150, 30)
            pose["head_yaw"] = 16.0 * math.sin((f - 181) * 0.3) * fx.smooth(f, 181, 12) * (1.0 - fx.smooth(f, 216, 14))  # eyes adjust, finds the line
        return pose
    alive0 = dict(moves.alive(t, seed=54), at=tuple(PATH2[0]), heading=180.0)
    pose = moves.walk(PATH2, t, starts=221 / 24.0, speed=1.0)
    pose.pop("far", None)
    pose.pop("walking", None)
    return acting.blend(alive0, pose, fx.smooth(f, 221, 14))


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pulse = (0.75 + 0.25 * math.sin(2 * math.pi * t / 1.8)) * (1.0 - fx.smooth(f, 146, 20))  # breathes, gutters, dies (dim by the f162 cue)
    stage.glows(kept["ember_mat"], 3.2 * pulse)
    kept["ember_lamp"].data.energy = 26.0 * pulse
    vaultset.lid(stage, 1.0)
    vaultset.frost(stage, 0.1)
    vaultset.power(stage, 0.02)
    vaultset.door(stage, 0.03)  # wider seam: grey Earthlight line reads from the west camera
    vaultset.lamp(stage, 0.0)
    vaultset.dust(stage, t)
