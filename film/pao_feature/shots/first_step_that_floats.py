"""First step that floats: the ordinary push is six times too strong; he coasts clean
off the deck, turns gently inside the open iris ring and glides out toward the hard stars.

S104. Medium wide 35mm from just outside the iris looking back down into it; airlock set
hidden and restaged as deck + ring + vanes over the Moon plain and Dome-04 crown."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props

FRAMES = 480
SET = "airlock"
CUES = {"foot_leaves_deck": 1.25, "step_never_lands": 3.75, "weightless_rise": 8.75, "iris_starlight": 13.75}
STILLS = (0.50, 1.25, 3.75, 8.75, 10.00, 13.75, 16.67, 19.96)

RING_C = np.array([0.0, 1.84, 1.05])  # low hatch ring on its collar well, just above the deck
ZKEYS = [(0.0, 0.0), (60.0, 0.04), (119.0, 0.72), (180.0, 1.18), (239.0, 1.72),
         (300.0, 2.32), (359.0, 2.92), (419.0, 3.38), (479.0, 3.28)]


def _rise_z(f):
    for (f0, z0), (f1, z1) in zip(ZKEYS, ZKEYS[1:]):
        if f <= f1:
            u = fx.smooth(f, f0, f1 - f0)
            return z0 * (1.0 - u) + z1 * u
    return ZKEYS[-1][1]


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


def _disc(stage, name, centre, r, thick, material):
    segs = 48
    verts = [(0.0, 0.0, thick / 2.0)]
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        verts.append((r * math.cos(a), r * math.sin(a), thick / 2.0))
    verts.append((0.0, 0.0, -thick / 2.0))
    bot = len(verts) - 1
    tris = []
    for i in range(segs):
        tris.append([0, 1 + i, 1 + (i + 1) % segs])
        tris.append([bot, 1 + (i + 1) % segs, 1 + i])
        n = segs
        tris.append([1 + i, bot + 0, 1 + (i + 1) % segs])
    # side wall needs its own bottom ring; rebuild properly:
    verts = [(0.0, 0.0, thick / 2.0)]
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        verts.append((r * math.cos(a), r * math.sin(a), thick / 2.0))
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        verts.append((r * math.cos(a), r * math.sin(a), -thick / 2.0))
    verts.append((0.0, 0.0, -thick / 2.0))
    bot = len(verts) - 1
    tris = []
    for i in range(segs):
        ni = (i + 1) % segs
        tris.append([0, 1 + i, 1 + ni])
        tris.append([1 + i, 1 + segs + i, 1 + segs + ni])
        tris.append([1 + i, 1 + segs + ni, 1 + ni])
        tris.append([bot, 1 + segs + ni, 1 + segs + i])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    return obj


def _collar(r_bot, r_top, h, segs):
    verts = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        verts.append((r_bot * math.cos(a), r_bot * math.sin(a), 0.0))
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        verts.append((r_top * math.cos(a), r_top * math.sin(a), h))
    tris = []
    for i in range(segs):
        ni = (i + 1) % segs
        tris.append([i, ni, segs + ni])
        tris.append([i, segs + ni, segs + i])
    return np.array(verts, float), np.array(tris)


def _at(f):
    drift = fx.smooth(f, 180, 300)
    return np.array([0.4 * drift, 1.84 + 0.4 * drift, _rise_z(f)])


def camera(t):
    f = t * 24.0
    head = _at(f) + np.array([0.0, 0.0, 1.05])
    follow = fx.smooth(f, 60, 240)
    look = (RING_C + np.array([0.0, 0.0, -0.6])) * (1.0 - follow) + head * follow
    return dict(at=(3.2, -3.4, 3.4), look=tuple(look), lens=35.0, blur=0.32)


def dress(stage):
    kept = stage.kept
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("airlock", "chamber", "iris_ring", "blade", "steps", "locker",
                                "bracket", "button", "gauge", "plan_board", "door")):
            o.hide_render = o.hide_viewport = True
    stage.lamp(at=(6.0, -6.0, 14.0), strength=3200, colour="#cfd8e6", size=6.0, name="s104_sun")
    stage.lamp(at=(-5.0, -9.0, 3.0), strength=900, colour="#9db8e8", size=4.0, name="s104_fill")
    stage.lamp(at=(-2.0, 6.0, 6.0), strength=1600, colour="#bcd2ff", size=3.0, name="s104_rim")  # starlight rim from behind-above
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    steel = stage.paint("s104_steel", "#6d7278", rough=0.42, metal=0.85, glow="#565c63", glows=0.18)
    _disc(stage, "s104_deck", (0.0, 1.84, -0.05), 3.1, 0.1, stage.paint("s104_deckm", "#757b83", rough=0.6, metal=0.15, glow="#5d636a", glows=0.22))
    pts = [(RING_C[0] + 1.05 * math.cos(a), RING_C[1] + 1.05 * math.sin(a), RING_C[2]) for a in np.linspace(0, 2 * math.pi, 25)]
    cs, ts = props._tube(pts, 0.13, around=10)
    stage.shape("s104_ring", cs, ts, material=steel)
    from .pebble_seed_jars import _box
    for i in range(8):
        th = math.radians(45.0 * i + 22.0)
        vane = _box(stage, "s104_vane%d" % i, (0.0, 0.0, 0.0), (1.12, 0.05, 0.42), steel)
        vane.location = (RING_C[0] + 0.62 * math.cos(th), RING_C[1] + 0.62 * math.sin(th), RING_C[2])
        vane.rotation_euler = (0.0, 0.0, th + 0.22)
    _cv, _ct = _collar(1.18, 1.02, 1.0, 36)  # open well collar from deck to ring
    _col = stage.shape("s104_collar", _cv, _ct, material=steel)
    _col.location = (0.0, 1.84, 0.05)
    moonm = stage.paint("s104_moon", "#a3a9b1", rough=1.0, glow="#aeb4bc", glows=0.5)  # self-lit: reads moonlit at any lamp distance
    stage.mottle(moonm, "#767c84", scale=6.0, detail=5, bump=0.15, sharp=0.3)
    moon = _ball(stage, "s104_moonplain", (0.0, 20.0, -20.0), (120.0, 120.0, 2.0), moonm)
    moon.visible_shadow = False
    _ball(stage, "s104_crown", (-8.0, 22.0, -24.0), (18.0, 18.0, 11.0),
          stage.paint("s104_crownm", "#3a3f47", rough=0.7, metal=0.3, glow="#454b54", glows=0.3))
    starm = props._chalky(stage.paint("s104_starm", "#e8f2ff", rough=1.0), "#e8f2ff", glow=0.8, see=0.95)
    rng = np.random.default_rng(4)
    pts, sizes = [], []
    for i in range(220):
        th = rng.uniform(0, 2 * math.pi)
        ph = rng.uniform(0.05, 1.35)
        r = rng.uniform(55.0, 85.0)
        pts.append((r * math.sin(ph) * math.cos(th), 1.84 + r * math.sin(ph) * math.sin(th), r * math.cos(ph)))
        sizes.append(rng.uniform(0.09, 0.26))
    kept["stars"] = props._motes(stage, "s104_stars", np.array(pts, float), np.array(sizes, float), material=starm, round_=True)
    kept["dust"] = []
    dustm = props._chalky(stage.paint("s104_dustm", "#c9ccd2", rough=1.0), "#c9ccd2", see=0.7, soft=True)
    for i in range(6):
        kept["dust"].append(_ball(stage, "s104_dust%d" % i, (0.0, 0.0, -60.0), (0.045, 0.045, 0.045), dustm))
    kept["frostbits"] = []
    for i in range(8):
        kept["frostbits"].append(_ball(stage, "s104_frost%d" % i, (0.0, 0.0, -60.0), (0.04, 0.04, 0.04), dustm))


def act(t):
    f = t * 24.0
    at = _at(f)
    heading = moves.turned(180.0, 300.0, fx.smooth(f, 240, 60))
    pose = dict(moves.alive(t, seed=104), at=tuple(at), heading=heading)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])  # clutching the green glow to his chest
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    push = 1.0 - fx.smooth(f, 60, 60)
    pose["foot_l"] = (0.0, 26.0 * push, -30.0 * push, 40.0 * push, 0.0)  # trailing foot still pushing at f0
    pose["head_nod"] = pose.get("head_nod", 0.0) - 6.0 - 14.0 * fx.smooth(f, 300, 120)
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4)
    pose["mouth"] = 0.08
    pose["eyes"] = mf.lids(0.10, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.6)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    for i, d in enumerate(kept["dust"]):
        u = (f - 62.0 - i * 6.0) / 55.0
        if 0.0 <= u <= 1.0:
            d.location = (-0.35 + 0.14 * i, 1.6 + 0.09 * (i % 3), 0.06 - 1.1 * u)
            d.scale = (1.0 - 0.4 * u,) * 3
        else:
            d.scale = (0.001, 0.001, 0.001)
    for i, d in enumerate(kept["frostbits"]):
        u = ((f + i * 23.0) % 200.0) / 200.0
        if f < 330.0:
            ang = i * 2.1
            d.location = (0.95 * math.cos(ang), 1.84 + 0.95 * math.sin(ang), 1.75 - 0.8 * u)
            d.scale = (1.0, 1.0, 1.0)
        else:
            d.scale = (0.001, 0.001, 0.001)
