"""The last valley under the dust: a green bowl in a dying plain, held still while the world blows past it.

S001. 24 mm extreme wide from the ridge lip (the lip rocks run out of the lower left), the
valley left of centre under lifting mist, dead trunks in a line far below, dust sheets
crawling left to right across the plain so the eye is pulled away from the green. Locked
off while the dust moves, then a slow drift in as the gust parts the mist, settling on the
one faint green glimmer deep in the bowl: the promise the whole film keeps.

Heat shimmer is carried by the layered dust sheets and the set's air rather than a
distortion pass (Cycles has none cheap enough at this scale); the last stalk sways among
the dead trunks from f180 (a laid culm copy, turned in tick). No Panda in this shot.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props, world
from ..sets import valley_terrain as terrain

FRAMES = 420
SET = "earth_valley"
CUES = {"wind_gust": 3.75, "valley_mist": 6.25, "dry_leaf_skitter": 11.0, "green_glimmer": 13.75}
STILLS = (0.0, 3.75, 6.25, 11.0, 13.75, 16.0)

CAM_A = np.array([11.0, -18.0, terrain.ground(11.0, -18.0) + 2.2])
LOOK = np.array([-5.0, 7.0, 0.4])
_DRIFT = LOOK[:2] - CAM_A[:2]
_DRIFT = _DRIFT / np.linalg.norm(_DRIFT)


def camera(t):
    """Locked off to f119; from f120 a slow forward drift of 6 m and a metre down; the
    last sixty frames settle with a faint 10 cm float, as if the ridge breathes out."""
    k = fx.smooth(t, 5.0, 9.96)
    at = CAM_A + np.array([_DRIFT[0] * 6.0 * k, _DRIFT[1] * 6.0 * k, -1.0 * k + 0.1 * mf.ramp(t, 15.0, 17.5)])
    return dict(at=tuple(at), look=tuple(LOOK), lens=24.0)


def _puff(stage, name, centre, radii, material):
    """A flattened soft sphere (lat/long grid) at centre: a mist bank with no card edges."""
    rings, segs = 7, 14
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
            tris.append([a, b, b + segs])
            tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def _quad(stage, name, corners, material):
    obj = stage.shape(name, np.array(corners, float), np.array([[0, 1, 2], [0, 2, 3]]), material=material)
    obj.visible_shadow = False
    return obj


def dress(stage):
    kept = stage.kept
    # Two layered dust sheets crawling across the plain (parallax in tick).
    dust1 = stage.paint("s001_dust1", "#a87c50", rough=1.0, see=0.65)
    dust2 = stage.paint("s001_dust2", "#caa26e", rough=1.0, see=0.6)
    kept["dust1"] = _quad(stage, "s001_dust1", [(-25, 20, 1.0), (15, 20, 1.0), (15, 20, 8.0), (-25, 20, 8.0)], dust1)
    kept["dust2"] = _quad(stage, "s001_dust2", [(-30, 30, 1.0), (20, 30, 1.0), (20, 30, 11.0), (-30, 30, 11.0)], dust2)
    # Low mist over the bowl: three flattened soft puffs, parted by the gust in tick.
    # (Cards read as glass, motes as paper triangles at this distance: puffs veil edges.)
    kept["mists"] = []
    for i, (cx, cy, sx) in enumerate(((-6.0, 2.0, 5.0), (-2.0, 6.0, 4.0), (1.5, 9.0, 3.2))):
        mat = props._chalky(stage.paint("s001_mist%d" % i, "#e8e2cc", rough=1.0), "#e8e2cc", see=0.20 + 0.05 * i, soft=True)
        kept["mists"].append(_puff(stage, "s001_mist%d" % i, (cx, cy, terrain.ground(cx, cy) + 1.6 + 0.5 * i), (sx, sx * 0.55, 0.55), mat))
    # The green glimmer deep in the bowl (local quad, scaled in tick about its own centre).
    glimmer_mat = stage.glow("s001_glimmer", world.GREEN, 14.0, lights=False)
    kept["glimmer"] = _quad(stage, "s001_glimmer",
                            [(-1.6, 0, -1.0), (1.6, 0, -1.0), (1.6, 0, 1.0), (-1.6, 0, 1.0)], glimmer_mat)
    kept["glimmer"].location = (-2.0, 6.0, terrain.ground(-2.0, 6.0) + 3.8)
    kept["glimmer"].rotation_euler = (0.0, 0.0, math.radians(-32.0))
    kept["glimmer"].scale = (0.001, 0.001, 0.001)
    # One dry leaf on the foreground lip rock (local quad, skittered in tick).
    leaf_mat = stage.paint("s001_leaf", "#9a7a45", rough=1.0)
    kept["leaf"] = _quad(stage, "s001_leaf",
                         [(-0.11, 0, 0.0), (0.11, 0, 0.0), (0.05, 0.16, 0.03), (-0.05, 0.16, 0.03)], leaf_mat)
    kept["leaf_home"] = (6.5, -14.5, terrain.ground(6.5, -14.5) + 1.35)
    # The last stalk swaying among the dead trunks: the laid culm nearest (1, 19).
    culms = stage.kept["set"]["culms"]
    near = min(culms, key=lambda o: (o.location.x - 1.0) ** 2 + (o.location.y - 19.0) ** 2)
    kept["sway"] = near
    kept["sway_rest"] = near.rotation_euler.z


def tick(stage, t):
    kept = stage.kept
    # Dust sheets crawl to the right, the nearer faster (parallax).
    kept["dust1"].location.x = 0.45 * t
    kept["dust2"].location.x = 0.28 * t
    # The gust (f90) parts the mist sideways and lifts it; the haze thickens back.
    gust = mf.ramp(t, CUES["wind_gust"], 7.4) - 0.45 * mf.ramp(t, 10.5, 14.5)
    for i, puff in enumerate(kept["mists"]):
        puff.location = ((2.2 - 0.5 * i) * gust, 0.0, (0.55 - 0.1 * i) * gust + 0.05 * i * mf.ramp(t, 12.0, 17.0))
    # The last stalk sways, f180-f299, then stills.
    env = fx.smooth(t, 7.5, 1.2) * (1.0 - fx.smooth(t, 11.2, 1.25))
    sway = kept["sway"]
    sway.rotation_euler.z = kept["sway_rest"] + math.radians(2.5) * env * math.sin(2 * math.pi * (t - 7.5) / 1.8)
    # The dry leaf skitters over the foreground rock from its cue, and is gone.
    leaf = kept["leaf"]
    home = kept["leaf_home"]
    u = t - CUES["dry_leaf_skitter"]
    if u < 0.0:
        leaf.location = home
        leaf.scale = (1.0, 1.0, 1.0)
        leaf.rotation_euler = (0.0, 0.0, 0.4)
    elif u < 2.75:
        hop = abs(math.sin(u * 9.0)) * 0.22 * (1.0 - u / 3.0)
        leaf.location = (home[0] + 1.8 * u, home[1] + 0.5 * u, home[2] + hop)
        leaf.rotation_euler = (u * 3.0, 0.0, 0.4 + u * 5.0)
        leaf.scale = (1.0, 1.0, 1.0)
    else:
        leaf.scale = (0.001, 0.001, 0.001)
    # The green glimmer pulses in from its cue to the last frame.
    k = mf.ramp(t, CUES["green_glimmer"], 15.2)
    s = max(0.001, k * (0.85 + 0.3 * math.sin(2 * math.pi * (t - CUES["green_glimmer"]) / 2.2)))
    kept["glimmer"].scale = (s, s, s)
