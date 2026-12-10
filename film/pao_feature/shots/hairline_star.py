"""The pane Twiga set blooms a star of hairlines: the whistle begins.

S036. 85 mm extreme close-up from inside on the top-ring pane glass_up8_0 (the pane
of S025), steel crown dark at frame top, black beyond. A fragment kisses the glass;
a star of white hairlines races and stops, races and stops; frost rings it; a thin
mist thread curls from the centre. Far below at the bottom edge, Twiga and a tiny
Panda on the catwalk give the crack its scale.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets.moon import _pane as _socket_pane

FRAMES = 240
SET = "dome"
CUES = {"fragment_impact": 2.250, "star_blooms": 3.750, "frost_ring": 7.500, "whistle_starts": 9.500}
STILLS = (2.25, 3.75, 7.50, 9.50)

CORNERS, MID_MOON, OUT = _socket_pane()
SOCKET = np.array(MID_MOON) + np.array([0.0, 0.0, 48.0])
OUTV = np.array(OUT, float)
LOCAL = [tuple(np.array(c) - np.array(MID_MOON)) for c in CORNERS]
T1 = np.array([-0.7071, 0.7071, 0.0])
T2 = np.cross(OUTV, T1)
T2 = T2 / np.linalg.norm(T2)
IMPACT = SOCKET + (np.array(LOCAL[0]) + np.array(LOCAL[1]) + np.array(LOCAL[2])) / 3.0  # pane incenter
CAM_A = SOCKET - OUTV * 24.0 + np.array([2.0, -6.0, 0.0])
LOOK_A = SOCKET + np.array([0.0, 0.0, -1.2])  # look just below pane centre: tiny figures at the bottom edge stay in the 85mm field
CATWALK_AT = (SOCKET[0], SOCKET[1] - 1.2, SOCKET[2] - 9.5)  # dropped far below: figures read small against the pane
TWIGA_AT = (CATWALK_AT[0] + 0.8, CATWALK_AT[1] + 0.2, CATWALK_AT[2] + 0.2)
PAO_AT = (CATWALK_AT[0] - 0.3, CATWALK_AT[1] - 0.2, CATWALK_AT[2] + 0.2)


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
    """Locked off, dead still: the crack does all the moving."""
    return dict(at=tuple(CAM_A), look=tuple(LOOK_A), lens=85.0, blur=0.25)


def dress(stage):
    kept = stage.kept
    stage.sky("#05070d", 1.2)  # the black beyond the glass
    stage.sun(at=(0.35, 0.4, 0.85), strength=1.6, colour="#bcd2ee", soft=1.2, name="s036_sun")
    for o in list(stage.scene.objects):
        if "glass_up8_0" in o.name:
            o.hide_render = o.hide_viewport = False  # the set's own pane, shown for the ECU
    # Our pane overlay on the inside face + frosted rim (reads at 85mm).
    pane = stage.shape("s036_pane", np.array(LOCAL, float), np.array([[0, 1, 2]]),
                       material=stage.glass("s036_panem", "#b9d9f2", kind="thin"))  # semi-transparent: stars/black read through
    pane.location = tuple(SOCKET - OUTV * 0.05)
    pane.visible_shadow = False
    kept["pane"] = pane
    frost_mat = props._chalky(stage.paint("s036_frostm", "#eef4ff", rough=1.0), "#eef4ff", see=0.5, soft=True)
    for i, (p1, p2) in enumerate(((LOCAL[0], LOCAL[1]), (LOCAL[1], LOCAL[2]), (LOCAL[2], LOCAL[0]))):
        cs, ts = props._tube([p1, p2], 0.09, around=6)
        e = stage.shape("s036_paneedge%d" % i, cs, ts, material=frost_mat)
        e.parent = pane
        e.visible_shadow = False
    for i, (p1, p2) in enumerate(((LOCAL[0], LOCAL[1]), (LOCAL[1], LOCAL[2]), (LOCAL[2], LOCAL[0]))):
        for j, tt in enumerate((0.3, 0.65)):
            c = np.array(p1) * (1 - tt) + np.array(p2) * tt
            fb = _ball(stage, "s036_frost%d_%d" % (i, j), tuple(SOCKET - OUTV * 0.22 + c), (0.16, 0.16, 0.03), frost_mat)
            try:  # align the thin disc to the pane plane (T1, T2, OUTV basis)
                from mathutils import Matrix
                _fm = Matrix.Identity(4)
                _fm.col[0][:3] = tuple(T1); _fm.col[1][:3] = tuple(T2); _fm.col[2][:3] = tuple(OUTV)
                _fm.translation = tuple(SOCKET - OUTV * 0.22 + c)
                fb.matrix_world = _fm
            except Exception:
                pass  # thin rim frost discs
            fb.scale = (0.001, 0.001, 0.001)
            kept.setdefault("frosts", []).append(fb)
    # Impact flash + hairline star + frost ring + mist thread (rebuilt in tick).
    kept["flash"] = _ball(stage, "s036_flash", tuple(IMPACT - OUTV * 0.35), (0.14, 0.14, 0.14),
                          stage.glow("s036_flashm", "#ffffff", 5.0, lights=False))
    kept["flash"].scale = (0.001, 0.001, 0.001)
    kept["flash_lamp"] = stage.lamp(at=tuple(IMPACT - OUTV * 1.2), strength=0, colour="#ffffff", size=0.4, name="s036_flashlamp")
    kept["hair_mat"] = stage.glow("s036_hairm", "#ffffff", 0.0, lights=False)
    for i in range(9):
        h = stage.shape("s036_hair%d" % i, np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                        np.array([[0, 1, 2]]), material=kept["hair_mat"])
        h.visible_shadow = False
    kept["ring_mat"] = props._chalky(stage.paint("s036_ringm", "#eef6ff", rough=1.0), "#eef6ff", see=0.45, soft=True)
    kept["ring"] = stage.shape("s036_ring", np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                               np.array([[0, 1, 2]]), material=kept["ring_mat"])
    kept["ring"].visible_shadow = False
    kept["mist_mat"] = stage.glow("s036_mistm", "#dfeaf6", 0.5, lights=False)
    kept["mist"] = stage.shape("s036_mist", np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                               np.array([[0, 1, 2]]), material=kept["mist_mat"])
    kept["mist"].visible_shadow = False
    # Catwalk far below + Twiga and tiny Pao silhouetted at the bottom edge (scale).
    steel = stage.paint("s036_steel", "#7d838c", rough=0.45, metal=0.8)
    catwalk = stage.shape("s036_catwalk", np.array([[-2.2, -0.55, 0], [2.2, -0.55, 0], [2.2, 0.55, 0], [-2.2, 0.55, 0], [-2.2, -0.55, 0.14], [2.2, -0.55, 0.14], [2.2, 0.55, 0.14], [-2.2, 0.55, 0.14]], float),
                          np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=steel)
    catwalk.location = CATWALK_AT
    catwalk.scale = (1.0, 1.25, 1.0)
    for nm, col in (("twiga_gold", "#d9a84d"), ("twiga_head", "#e0b363"), ("twiga_spot", "#734d29"), ("twiga_dark", "#61442a")):
        stage.paint(nm, col, rough=0.85)
    twiga = keepers.bring(stage, "twiga")
    twiga.place(at=TWIGA_AT, heading=150.0)
    kept["twiga"] = twiga


def act(t):
    """Tiny Pao on the catwalk far below, watching the pane; turns his head at the whistle."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=36), at=PAO_AT, heading=165.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 26.0  # face up at the glass
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 24.0 * fx.smooth(f, 192, 24)
    startle = mf.bump(f, 48, 10)
    pose["crouch"] = pose.get("crouch", 0.0) + 10.0 * startle
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Frost feathers at the frame from the start.
    for i, fb in enumerate(kept.get("frosts", [])):
        s = max(0.001, fx.smooth(f, i * 6, 40))
        fb.scale = (s, s, s)
    # Fragment kiss: white flash f48 (bump peaks f53, the f54 cue).
    fl = mf.bump(f, 48, 10)
    kept["flash"].scale = (max(0.001, fl * 1.6),) * 3
    kept["flash_lamp"].data.energy = 70.0 * fl
    # Hairline star: three races with stops, f54-119.
    grow = fx.smooth(f, 54, 20) * 0.34 + fx.smooth(f, 80, 18) * 0.33 + fx.smooth(f, 104, 15) * 0.33
    stage.glows(kept["hair_mat"], 2.4 * fx.smooth(f, 54, 14))
    base = IMPACT - OUTV * 0.32
    for i in range(9):
        ang = i * math.pi / 4.5 + 0.35
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        reach = (1.25 + 0.45 * ((i * 37) % 3)) * grow * 0.26 * (0.7 + 0.3 * ((i * 53) % 4) / 3.0)  # <=0.55 m, strictly inside the triangle
        cs, ts = props._tube([tuple(base), tuple(base + dirv * reach)], 0.016, around=5)
        stage.shape("s036_hair%d" % i, cs, ts, material=kept["hair_mat"])
    # Frost ring blooms around the star f120-191.
    rk = fx.smooth(f, 120, 71)
    if rk > 0.01:
        rr_ring = 0.20 + 0.25 * rk  # max 0.45, strictly inside the pane
        pts = [tuple(base + (T1 * math.cos(a) + T2 * math.sin(a)) * rr_ring * (1.0 + 0.08 * math.sin(a * 3 + 1.3) + 0.05 * math.sin(a * 7))) for a in np.linspace(0, 2 * math.pi, 25)]
        cs, ts = props._tube(pts, 0.04, around=5)
        stage.shape("s036_ring", cs, ts, material=kept["ring_mat"])
    # Thin mist thread curls from the centre f150-239, wobbling with the whistle.
    mk = fx.smooth(f, 150, 80)
    if mk > 0.01:
        pts = []
        for j in range(13):
            u = j / 12.0 * mk
            wob = 0.10 * math.sin(f * 0.35 + u * 9.0) * u
            pts.append(tuple(base - OUTV * (1.7 * u) + T1 * (wob + 0.35 * u * u) + T2 * (0.12 * math.cos(u * 7.0) * u)))
        cs, ts = props._tube(pts, 0.035, around=5)
        stage.shape("s036_mist", cs, ts, material=kept["mist_mat"])
    # Twiga far below turns her head up at the whistle (f192+).
    kept["twiga"].tick(t, head_yaw=18.0 * fx.smooth(f, 192, 24), lean=-6.0,
                       bob=0.004 * math.sin(2 * math.pi * t / 3.8), neck_fold=10.0)
