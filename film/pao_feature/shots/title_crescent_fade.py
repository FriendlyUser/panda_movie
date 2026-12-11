"""Title crescent fade: final pull-back holding Earth's glowing crescent frame-right,
the pod's tiny gold spark crossing home at centre; PAO fades in warm white frame-left
on the 5,000 bell, subtitle rises, one last tiny rumble, fade to black.

S120. Wide 24mm continuous pull-back (moon set dressed for orbit). No Panda in frame."""
import math

import numpy as np

from kit import fx

from .. import props, world
from ..sets import moon as moonset

FRAMES = 420
SET = "moon"
CUES = {"pao_title_fade_in": 5.000, "five_thousand_bell_struck": 7.500, "subtitle_rises": 7.750, "final_tummy_rumble": 13.750, "picture_fades_black": 16.750}
STILLS = (0.50, 5.00, 7.50, 7.75, 10.00, 13.75, 16.75, 17.46)

POD0 = np.array([2.0, 150.0, moonset._ground(2.0, 150.0) + 150.0])
POD1 = np.array([-6.0, 320.0, moonset._ground(-6.0, 320.0) + 380.0])
TITLE_AT = np.array([-34.0, 58.0, 44.0])  # frame-left in black sky (az -39 elev -6 from end camera)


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


def _podpos(f):
    u = fx.smooth(f, 0, 419)
    return POD0 * (1.0 - u) + POD1 * u


def camera(t):
    f = t * 24.0
    pull = fx.smooth(f, 0, 419)
    at = np.array([16.0, -6.0, 34.0]) * (1.0 - pull) + np.array([30.0, -20.0, 55.0]) * pull
    _az = math.radians(-32.0)
    look = np.array([at[0] + math.sin(_az) * 60.0, at[1] + math.cos(_az) * 60.0, 30.0])
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.20)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    stage.hide(kept["seed"]["capsule"], True)
    for _k in ("helmet", "pack", "hose"):
        stage.hide(kept["helmet_rig"][_k], True)
    kept["titlemat"] = stage.glow("s120_title", "#f6f4ee", 0.0, lights=False)
    kept["title"] = stage.words("s120_pao", "PAO", at=tuple(TITLE_AT), size=9.0, material=kept["titlemat"], font="mono")
    kept["submat"] = stage.glow("s120_sub", "#e8ecf0", 0.0, lights=False)
    kept["sub"] = stage.words("s120_sub", "5,000 YEARS ABOVE EARTH", at=tuple(TITLE_AT + np.array([0.0, 0.0, -13.0])), size=2.6, material=kept["submat"], font="mono")
    kept["halo"] = _ball(stage, "s120_halo", tuple(TITLE_AT + np.array([5.4, 0.4, 0.2])), (2.6, 0.5, 2.6),
                         props._chalky(stage.paint("s120_halom", "#3a78ff", rough=1.0), "#3a78ff", glow=0.4, see=0.35, soft=True))  # Earth-blue halo on the O (size 9 mono)
    kept["halo"].scale = (0.001, 0.001, 0.001)
    kept["fadeball"] = _ball(stage, "s120_fade", (0.0, 0.0, -80.0), (1.0, 1.0, 1.0),
                             stage.paint("s120_fadem", "#000000", rough=1.0))


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    moonset.pod_at(stage, at=tuple(_podpos(f)), heading=172.0, size=2.2)
    moonset.pod_lamp(stage, t, k=1.0)
    moonset.plumes(stage, t, pane=0.0)
    tin = fx.smooth(f, 120, 60)
    stage.glows(kept["titlemat"], 3.2 * tin)
    stage.glows(kept["submat"], 2.2 * fx.smooth(f, 186, 40))
    kept["title"].scale = (0.85 + 0.15 * tin,) * 3
    kept["halo"].scale = (max(tin, 0.001),) * 3  # (halo centre offset set in dress)
    kept["sub"].location = tuple(TITLE_AT + np.array([0.0, 0.0, -13.0 + 2.0 * fx.smooth(f, 186, 40)]))
    # fade to black over the last 18 frames: a black shell eats the frame from the lens
    cam = camera(t)
    at = np.array(cam["at"], float)
    look = np.array(cam["look"], float)
    fwd = look - at
    fwd = fwd / np.linalg.norm(fwd)
    kept["fadeball"].location = tuple(at + fwd * 1.2)
    fs = fx.smooth(f, 402, 18)
    kept["fadeball"].scale = (max(fs, 0.001) * 3.0,) * 3
