"""Year zero counter: cyan digits hold 5,000, roll softly down through a cyan flash,
settle on YEAR 0; rack to the cradle where a microscopic dew tip glistens on the curl.

S118. Extreme close-up 60mm on the dash counter, cradle with seed at frame right,
slow rack to the cradle at the end (escape_pod_interior set). No Panda in frame."""
import math

import numpy as np

from kit import fx

from .. import props, world

FRAMES = 300
SET = "escape_pod_interior"
CUES = {"counter_holds_five_thousand": 2.500, "counter_rolls_cyan": 5.000, "year_zero_lands": 7.500, "dew_tip_glisten": 10.000}
STILLS = (0.50, 2.50, 5.00, 6.25, 7.50, 10.00, 12.46)

CRADLE_POS = np.array([0.0, 0.9, 0.55])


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
    rack = fx.smooth(f, 240, 55)
    at = np.array([0.55, -0.15, 1.85]) * (1.0 - rack) + np.array([0.45, 0.05, 1.35]) * rack
    look = np.array([0.0, 1.42, 1.55]) * (1.0 - rack) + np.array([0.05, 0.95, 0.8]) * rack
    return dict(at=tuple(at), look=tuple(look), lens=60.0, blur=0.42)


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    from mathutils import Matrix as _Mx
    kept["seed"]["capsule"].matrix_world = _Mx.Translation(tuple(CRADLE_POS))  # seed home in cradle
    props.shoot(stage, kept["seed"])  # the green shoot + bamboo curl in the warm glass
    kept["digitmat"] = stage.glow("s118_digits", "#53e9ff", 2.2, lights=False)
    stage.words("s118_counter", "5,000", at=(0.0, 1.31, 1.62), size=0.17, material=kept["digitmat"], turn=(72.0, 0.0, 0.0), font="mono")
    kept["dewmat"] = props._chalky(stage.paint("s118_dewm", "#dff4ff", rough=0.25), "#dff4ff", glow=0.55, see=0.85, soft=True)
    kept["dew"] = _ball(stage, "s118_dew", (0.02, 0.9, 0.90), (0.010, 0.010, 0.013), kept["dewmat"])  # on the curl tip inside the glass
    kept["dew"].scale = (0.001, 0.001, 0.001)
    stage.lamp(at=(0.0, 0.3, 2.5), strength=24, colour="#ffe2b8", size=0.4, name="s118_warm")
    stage.glow("pod_screen", world.CYAN, 0.55, lights=False)  # dim set screen so the digits read hot against it


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.glow(stage, seed, 1.7)
    from mathutils import Matrix as _Mx
    seed["capsule"].matrix_world = _Mx.Translation(tuple(CRADLE_POS))
    if f < 120.0:
        txt = "5,000"
    elif f < 180.0:
        v = int(round(5000.0 * (1.0 - fx.smooth(f, 120, 60))))
        txt = f"{v:,}"
    else:
        txt = "YEAR 0"
    stage.words("s118_counter", txt, at=(0.0, 1.31, 1.62), size=0.17, material=kept["digitmat"], turn=(72.0, 0.0, 0.0), font="mono")
    if 120.0 <= f < 180.0:
        stage.glows(kept["digitmat"], 2.2 + 3.0 * math.sin(f * 0.9) ** 2)  # rolls through a cyan flash
    else:
        stage.glows(kept["digitmat"], 2.2)
    dew = fx.smooth(f, 240, 45)
    kept["dew"].scale = (max(dew, 0.001), max(dew, 0.001), max(dew, 0.001))
