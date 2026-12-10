"""The sky turns threat: silent streaks over a dark dome, Twiga frozen, then running.

S033. 24 mm lock-off from inside the dark dome looking up through the glass. Twiga
stands foreground backlit black, ears silhouetted; tree/loft a dark mass with the
lantern a small gold point; first white streaks cross the black, one kisses the
top-ring pane and leaves a faint hairline; Twiga freezes, then runs for the ramp.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets import dome_terrain as terrain
from ..sets import dome as domeset

FRAMES = 390
SET = "dome"
CUES = {"night_hum": 1.500, "first_streak": 5.000, "twiga_freezes": 9.500, "run_for_ramp": 13.750, "dome_creaks": 16.000}
STILLS = (1.50, 5.00, 9.50, 13.75, 16.00)

# Hairline impact point on the NE shell along the camera's 33-degree ray (sphere r=48 at origin).
IMPACT = np.array([29.4, 22.6, 30.6])  # clear sky right of the ramp helix in frame
OUTV = IMPACT / 48.0
T1 = np.array([-0.819, 0.574, 0.0])  # azimuth tangent at the impact azimuth (35 deg)
T2 = np.cross(OUTV, T1)
T2 = T2 / np.linalg.norm(T2)
LOCAL = [tuple(T1 * -1.7 - T2 * 1.1), tuple(T1 * 1.7 - T2 * 1.1), tuple(T2 * 1.9)]


def _g(x, y):
    return float(terrain.ground(x, y))


CAM_A = np.array([0.5, -28.0, 1.8])
LOOK_A = np.array([4.0, 8.0, 18.0])  # elev ~24 deg: glass/loft windows top, Twiga foreground lower-left
TWIGA_AT = (-2.5, -19.0, _g(-2.5, -19.0))  # foreground west, clear of the ramp helix, head/ears in frame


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
    """Locked off, tilted up: the glass fills two thirds of the frame."""
    return dict(at=tuple(CAM_A), look=tuple(LOOK_A), lens=24.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    stage.sky("#05070d", 1.2)  # dome night: black beyond the glass
    stage.sun(at=(0.35, 0.45, 0.8), strength=0.45, colour="#8fb4ff", soft=2.0, name="s033_moon")  # darker night fill on trunk/Twiga
    _bark = stage.paint("s033_bark", "#4a3a28", rough=0.95)
    _silt = stage.paint("s033_silt", "#4a4238", rough=1.0)
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("bridge", "tree_vines", "hero_stalk")):
            o.hide_render = o.hide_viewport = True  # ruined set bridges/vines do not exist yet
        if o.type == "MESH" and o.data is not None:
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "tree_bark" in m.name:
                    o.data.materials[si] = _bark
                elif m is not None and "dome_silt" in m.name:
                    o.data.materials[si] = _silt
    # River glinting south of the tree in the dark.
    xs = np.linspace(-14.0, 14.0, 15)
    verts = []
    for yy in (-6.9, -5.1):
        for xx in xs:
            verts.append((float(xx), yy, _g(float(xx), yy) + 0.08))
    tris = []
    for i in range(len(xs) - 1):
        tris.append([i, i + 1, i + 15]); tris.append([i + 1, i + 16, i + 15])
    river = stage.shape("s033_river", np.array(verts, float), np.array(tris, int),
                        material=stage.glow("s033_riverm", "#9fb8d8", 0.35, lights=False))
    river.visible_shadow = False
    # Warm keeper windows in the dark treehouse mass + a silhouette crossing one.
    win_mat = stage.glow("s033_winm", "#ffb347", 1.1, lights=False)
    for i, (wx, wy, wz) in enumerate(((2.0, 3.0, 36.0), (-3.0, 5.0, 39.0), (5.0, -2.0, 33.0))):
        w = stage.shape("s033_win%d" % i, np.array([[-0.35, 0, -0.45], [0.35, 0, -0.45], [0.35, 0, 0.45], [-0.35, 0, 0.45]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=win_mat)
        w.location = (wx, wy, wz)
        w.visible_shadow = False
    cross = stage.shape("s033_cross", np.array([[-0.16, 0, -0.5], [0.16, 0, -0.5], [0.16, 0, 0.5], [-0.16, 0, 0.5]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=stage.paint("s033_crossm", "#141210", rough=1.0))
    cross.location = (1.2, 2.85, 36.0)
    cross.visible_shadow = False
    kept["cross"] = cross
    _ball(stage, "s033_lanternpt", (3.0, -6.0, 24.0), (0.16, 0.16, 0.16), stage.glow("s033_lanternm", "#ffc259", 2.4, lights=False))
    # One subtle in-pane glint where the streak kisses the glass (the full star is S036's reveal).
    pane = stage.shape("s033_pane", np.array(LOCAL, float), np.array([[0, 1, 2]]),
                       material=stage.glow("s033_panem", "#b9d9f2", 0.12, lights=False))
    pane.scale = (0.92, 0.92, 0.92)
    pane.location = tuple(IMPACT - OUTV * 0.3)
    pane.visible_shadow = False
    kept["pane"] = pane
    frost_mat = props._chalky(stage.paint("s033_frostm", "#eef4ff", rough=1.0), "#eef4ff", see=0.5, soft=True)
    for i, (p1, p2) in enumerate(((LOCAL[0], LOCAL[1]), (LOCAL[1], LOCAL[2]), (LOCAL[2], LOCAL[0]))):
        cs, ts = props._tube([p1, p2], 0.07, around=6)
        e = stage.shape("s033_paneedge%d" % i, cs, ts, material=frost_mat)
        e.parent = pane
        e.visible_shadow = False
    kept["hair_mat"] = stage.glow("s033_hairm", "#ffffff", 0.0, lights=False)
    kept["hair"] = []
    for i in range(8):
        h = stage.shape("s033_hair%d" % i, np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                        np.array([[0, 1, 2]]), material=kept["hair_mat"])
        h.visible_shadow = False
        kept["hair"].append(h)
    # Meteor streaks: thin stretched glows crossing the black above the glass.
    streak_mat = stage.glow("s033_streakm", "#ffffff", 3.2, lights=False)
    kept["streaks"] = []
    rng = np.random.default_rng(33)
    starts = [72, 108, 146, 170, 186, 202, 218, 234, 250, 264, 278, 284, 290, 296, 302, 308, 314, 320, 326, 332]
    _preset = [(np.array([15.0, 35.0, 50.0]), np.array([70.0, -10.0, -20.0])),
               (np.array([20.0, 30.0, 55.0]), np.array([60.0, -15.0, -22.0])),
               (np.array([5.0, 45.0, 58.0]), np.array([80.0, -20.0, -24.0]))]  # first waves forced through clear frustum
    for i, t0 in enumerate(starts):
        if i < 3:
            p0, d = _preset[i]
        else:
            p0 = np.array([rng.uniform(-45, 20), rng.uniform(25, 60), rng.uniform(38, 58)])
            d = np.array([rng.uniform(55, 85), rng.uniform(-20, 0), rng.uniform(-25, -12)])
        s = _ball(stage, "s033_streak%d" % i, tuple(p0), (3.2, 0.10, 0.10), streak_mat)
        s.rotation_euler = (0.0, -math.atan2(d[2], math.hypot(d[0], d[1])), math.atan2(d[1], d[0]))
        s.scale = (0.02, 1.0, 1.0)
        kept["streaks"].append((s, p0, d, float(t0), float(rng.uniform(16, 26)), 0.75 + 0.5 * rng.random()))
    # Twiga foreground silhouette + keeper colours.
    for nm, col in (("twiga_gold", "#d9a84d"), ("twiga_head", "#e0b363"), ("twiga_spot", "#734d29"), ("twiga_dark", "#61442a")):
        stage.paint(nm, col, rough=0.85)
    twiga = keepers.bring(stage, "twiga")
    twiga.place(at=TWIGA_AT, heading=182.0)
    kept["twiga"] = twiga




def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # A keeper crosses the lit window and is gone (f10-60).
    ck = fx.smooth(f, 10, 50)
    kept["cross"].location = (1.2 + 1.6 * ck, 2.85, 36.0)
    kept["cross"].scale = (max(0.02, fx.smooth(f, 8, 8) * (1.0 - fx.smooth(f, 58, 10))), 1.0, 1.0)
    # The loft lantern: one small gold point in the dark mass.
    try:
        domeset.lantern(stage, 0.35, swing=2.0 * math.sin(2 * math.pi * t / 5.0))
    except Exception:
        pass
    # Meteor streaks in waves, silent.
    for s, p0, d, t0, dur, ln in kept["streaks"]:
        u = (f - t0) / dur
        if 0.0 < u < 1.0:
            s.location = tuple(p0 + d * u)
            s.scale = (max(0.02, math.sin(math.pi * u) * ln * 3.2), 1.0, 1.0)
        else:
            s.scale = (0.001, 0.001, 0.001)
    # Hairline star blooms in three races with stops (f185-275) after the kiss.
    grow = fx.smooth(f, 185, 25) * 0.34 + fx.smooth(f, 215, 20) * 0.33 + fx.smooth(f, 240, 22) * 0.33
    stage.glows(kept["hair_mat"], 1.4 * fx.smooth(f, 185, 20))
    for i, h in enumerate(kept["hair"]):
        ang = i * math.pi / 4.0 + 0.3
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        reach = (2.2 + 0.5 * ((i * 37) % 3)) * grow * 0.55 * (0.55 + 0.45 * ((i * 53) % 4) / 3.0)  # subtle glint inside the pane
        _base = IMPACT - OUTV * 0.55  # inside face: camera side of the pane overlay
        cs, ts = props._tube([tuple(_base), tuple(_base + dirv * reach)], 0.06, around=5)
        stage.shape("s033_hair%d" % i, cs, ts, material=kept["hair_mat"])
    # Twiga: still, frozen ears-up at the streaks, then wheeling round and running for the ramp.
    twiga = kept["twiga"]
    run = fx.smooth(f, 276, 110)
    start = np.array(TWIGA_AT)
    pos = start * (1.0 - run) + np.array([-7.5, -13.5, _g(-7.5, -13.5)]) * run
    twiga.place(at=tuple(pos), heading=182.0 + 95.0 * run)
    freeze = fx.smooth(f, 168, 16) * (1.0 - fx.smooth(f, 270, 14))
    bob = 0.02 * run * abs(math.sin(f * 0.85)) + 0.004 * math.sin(2 * math.pi * t / 3.8)
    twiga.tick(t, head_yaw=0.0, lean=-7.0 * freeze + 10.0 * run, bob=bob,
               arm_r_swing=42.0 * run * math.sin(f * 0.85) + 30.0 * run,
               arm_l_swing=-42.0 * run * math.sin(f * 0.85) + 30.0 * run,
               neck_fold=14.0 * (1.0 - freeze))
