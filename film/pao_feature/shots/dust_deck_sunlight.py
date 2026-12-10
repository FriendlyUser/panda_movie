"""Through the dust deck into the indigo: the sky changes its mind in one breath.

S020. 24 mm exterior wide beside the Ark's flank: amber dust boiling below, indigo above.
The sky shifts amber to rose to deep indigo, the first star appears and stays; the
booster's locks fire in a ring of sparks and the empty stage peels away tumbling,
falling back toward the dust deck like a small silver star as the Ark holds steady.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props, world

FRAMES = 270
SET = "ark_yard"
CUES = {"dust_break": 1.000, "first_star": 3.750, "booster_fires": 5.000, "peel_away": 6.500, "silent_height": 9.500}
STILLS = (1.00, 3.75, 5.00, 6.50, 9.50)

CAM_A = np.array([-26.0, -34.0, 16.0])  # wider: nose + separating booster both framed f0-269
LOOK_A = np.array([7.0, 3.0, 6.0])


def _ball(stage, name, centre, radii, material):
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
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Tracks up 3 m with the rocket f0-89; holds through the peel; reframes down a
    touch f210+ as the sky thins."""
    f = t * 24.0
    up = 7.5 * fx.smooth(f, 0, 180)  # tracks most of the climb: nose stays framed to f269
    drift = fx.smooth(f, 210, 59)
    at = CAM_A + np.array([0.0, 0.0, up])
    look = LOOK_A + np.array([0.0, 0.0, up - 0.8 * drift])
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.5)


def _lift(f):
    """Rocket climb: punches up through the deck, steady against the black by f228."""
    return 3.0 * fx.smooth(f, 0, 90) + 6.0 * fx.smooth(f, 90, 140)


def dress(stage):
    kept = stage.kept
    stage.air("#4a4460", start=25.0, depth=80.0, thick=0.18)  # thin indigo air: let the sky lerp read
    for o in list(stage.scene.objects):
        if o.type == "MESH" and not (o.name.startswith("rocket") or o.name.startswith("porthole")):
            o.hide_render = o.hide_viewport = True  # the yard is far below now: sky, deck, rocket only
    kept["rocket_objs"] = [o for o in stage.scene.objects if o.name.startswith("rocket") or o.name.startswith("porthole")]
    kept["rocket_homes"] = [tuple(o.location) for o in kept["rocket_objs"]]
    # The booster stage below the rocket (peels away at f114).
    bmat = stage.paint("s020_booster", "#d7dade", rough=0.25, metal=0.9)
    _segs = 16
    _cv = []
    for _j in range(2):
        for _i in range(_segs):
            _a = 2 * math.pi * _i / _segs
            _cv.append((2.3 * math.cos(_a), 2.3 * math.sin(_a), 6.0 * _j))
    _ct = []
    for _i in range(_segs):
        _a2, _b2 = _i, (_i + 1) % _segs
        _ct.append([_a2, _b2, _b2 + _segs]); _ct.append([_a2, _b2 + _segs, _a2 + _segs])
    booster = stage.shape("s020_booster", np.array(_cv, float), np.array(_ct), material=bmat)
    booster.location = (7.0, 3.0, -5.5)  # mounted BELOW the hull, top flush at the rocket base (z=0.5)
    _capb = stage.shape("s020_boostercap", np.array([(2.3 * math.cos(a), 2.3 * math.sin(a), 0.02) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)] + [(0, 0, 0.02)], float), np.array([[i, 18, (i + 1) % 18] for i in range(18)]), material=bmat)
    _capb.location = (0.0, 0.0, 0.0)
    _capb.parent = booster
    kept["booster"] = booster
    # Boiling dust deck: big soft amber cloud ellipsoids below/around the pad.
    dmat = props._chalky(stage.paint("s020_deck", "#c9a86a", rough=1.0), "#c9a86a", see=0.55, soft=True)
    kept["deck"] = []
    _slab = _ball(stage, "s020_deckslab", (8.0, 14.0, -3.0), (30.0, 26.0, 2.5), dmat)  # one great boiling deck surface filling the lower frame
    kept["deck"].append((_slab, (8.0, 14.0, -3.0)))
    for i, p in enumerate(((2.0, 6.0, 0.5), (9.0, -2.0, 1.5), (13.0, 7.0, 2.0))):  # boiling puffs on top of the slab
        kept["deck"].append((_ball(stage, "s020_deck%d" % i, p, (6.0, 4.0, 1.3), dmat), p))
    # First star, upper sky (scales in at f90 and stays).
    star = _ball(stage, "s020_star", (22.0, 34.0, 25.0), (0.35, 0.35, 0.35),
                 stage.glow("s020_starm", "#dfeaff", 3.0, lights=False))
    star.scale = (0.001, 0.001, 0.001)
    kept["star"] = star
    # Pale wide plume under the climbing Ark.
    kept["plume_mat"] = stage.glow("s020_plume", "#cfe4ff", 0.0, lights=False)
    plume = _ball(stage, "s020_plume", (7.0, 3.0, 2.0), (1.6, 1.6, 2.2), kept["plume_mat"])
    kept["plume"] = plume
    # Spark ring at the booster locks.
    kept["sparks"] = fx.burst(60, 23, (7.0, 3.0, 5.6), speed=2.2, up=0.4, spread=3.2,  # wide ring outside the plume radius, at the seam
                                size=(0.12, 0.25), life=(0.4, 1.0))
    kept["spark_mat"] = stage.glow("s020_spark", "#ffe9b0", 1.8, lights=False)  # glowing motes, readable at distance
    wt = stage.scene.world.node_tree
    kept["bg"] = wt.nodes.get("Background")


def _lerp3(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    lift = _lift(f)
    for o, h in zip(kept.get("rocket_objs", []), kept.get("rocket_homes", [])):
        o.location = (h[0], h[1], h[2] + lift)
    # Sky: amber -> rose (f54-90) -> deep indigo (f90-150).
    bg = kept.get("bg")
    if bg is not None:
        k1 = fx.smooth(f, 54, 36)
        k2 = fx.smooth(f, 90, 60)
        amber, rose, indigo = (0.55, 0.36, 0.18), (0.58, 0.28, 0.27), (0.04, 0.05, 0.14)
        c = _lerp3(_lerp3(amber, rose, k1), indigo, k2)
        bg.inputs[0].default_value = (c[0], c[1], c[2], 1.0)
    # First star fades in at f90 and stays.
    sk = max(0.001, fx.smooth(f, 76, 20))  # already reading at the f90 first_star cue
    kept["star"].scale = (sk, sk, sk)
    # Booster: rides until f114, locks spark, peels and tumbles back to the deck.
    booster = kept["booster"]
    peel = fx.smooth(f, 114, 20)
    fall = 12.0 * (fx.smooth(f, 156, 100) ** 2) if f > 114 else 0.0  # tumbles away down toward the receding deck
    booster.location = (7.0 - 2.5 * fx.smooth(f, 180, 90), 3.0 - 3.5 * fx.smooth(f, 180, 90),
                        -5.5 + lift * (1.0 - peel) + _lift(114) * peel - fall)
    booster.rotation_euler = (math.radians(70.0) * peel, 0.0, math.radians(40.0) * peel)
    # Dust deck boils early, thins as the sky clears.
    thin = 1.0 - 0.55 * fx.smooth(f, 54, 90)
    for i, (o, p) in enumerate(kept["deck"]):
        o.location = (p[0] + 0.8 * math.sin(2 * math.pi * t / 9.0 + i * 1.7), p[1] + 0.5 * math.sin(2 * math.pi * t / 11.0 + i), p[2] + 0.3 * math.sin(2 * math.pi * t / 7.0 + i) - 4.0 * fx.smooth(f, 54, 160))  # deck recedes downward from f54 as we climb
        o.scale = (thin * (1.0 + 0.08 * math.sin(2 * math.pi * t / 5.0 + i)),) * 3
    # Plume: punches through the deck, pales and widens, drains away by f228.
    plume = kept["plume"]
    pw = fx.smooth(f, 0, 40) * (1.0 - fx.smooth(f, 186, 38)) * (1.0 - 0.85 * mf.bump(f, 114, 12))  # dies by f224; dips as sparks fire
    plume.location = (7.0, 3.0, 2.0 + lift * 0.8)
    plume.scale = (0.001 + 2.0 * pw, 0.001 + 2.0 * pw, 0.001 + 1.7 * pw)  # fully extinguished by f228 (no grey balloon)
    stage.glows(kept["plume_mat"], 1.8 * pw)
    # Spark ring at the locks (f114).
    dt = t - 114 / 24.0
    if dt > 0:
        places, there = fx.fly(kept["sparks"], dt, pull=fx.EARTH, floor=0.5)
        if np.any(there):
            thing = props._motes(stage, "s020_sparks", places[there], fx.fade(kept["sparks"], dt)[there],
                                 material=kept["spark_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s020_sparks", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["spark_mat"])
            stage.hide(thing, True)
