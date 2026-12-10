"""Cracked panel plume: telephoto insert on glass_up8_0 - fracture star, frost ring, resin scraps, ceaseless plume.

S058. 85mm lock-off with slow drift n the pane (socket geometry as S048);
Earthlight across the mist; one resin flake peels and spins away f161-240."""
import math

import numpy as np

from kit import fx

from .. import props
from ..sets import dome as domeset
from ..sets.moon import _pane as _socket_pane

FRAMES = 360
SET = "dome"
CUES = {"plume_hiss": 1.000, "resin_flake_peel": 7.500, "pane_shiver": 12.500}
STILLS = (1.00, 7.50, 12.50,)

CORNERS, MID_MOON, OUT = _socket_pane()
SOCKET = np.array(MID_MOON) + np.array([0.0, 0.0, 48.0])
OUTV = np.array(OUT, float)
LOCAL = [tuple(np.array(c) - np.array(MID_MOON)) for c in CORNERS]
T1 = np.array([-0.7071, 0.7071, 0.0])
T2 = np.cross(OUTV, T1); T2 = T2 / np.linalg.norm(T2)
IMPACT = SOCKET + (np.array(LOCAL[0]) + np.array(LOCAL[1]) + np.array(LOCAL[2])) / 3.0
CAM0 = IMPACT - OUTV * 6.5 - T1 * 3.0  # inside the pane rib triangle (NEON): star centre clear of ribs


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
    """Locked telephoto with a slow drift, pane large in frame."""
    f = t * 24.0
    k = fx.smooth(f, 0, 359)
    at = CAM0 + T1 * (2.2 * k) + T2 * (-1.2 * k)
    return dict(at=tuple(at), look=tuple(IMPACT), lens=85.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    pane = stage.shape("s058_pane", np.array(LOCAL, float), np.array([[0, 1, 2]]),
                       material=stage.glass("s058_panem", "#b9d9f2", kind="thin", bend=1.05))
    pane.location = tuple(SOCKET - OUTV * 0.05)
    pane.visible_shadow = False
    # Fracture star
    hair_mat = stage.glow("s058_hairm", "#ffffff", 0.8, lights=False)
    base = IMPACT - OUTV * 0.32
    for i in range(9):
        ang = i * math.pi / 4.5 + 0.35
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        reach = (1.25 + 0.45 * ((i * 37) % 3)) * 0.26 * (0.7 + 0.3 * ((i * 53) % 4) / 3.0)
        cs, ts = props._tube([tuple(base), tuple(base + dirv * reach)], 0.016, around=5)
        h = stage.shape("s058_hair%d" % i, cs, ts, material=hair_mat)
        h.visible_shadow = False
    # Frost crystal ring around the star
    frost_mat = props._chalky(stage.paint("s058_frostm", "#eef6ff", rough=1.0), "#eef6ff", see=0.45, soft=True)
    ring_pts = [tuple(IMPACT - OUTV * 0.34 + (T1 * math.cos(a) + T2 * math.sin(a)) * (0.62 * (1.0 + 0.08 * math.sin(a * 3 + 1.3)))) for a in np.linspace(0, 2 * math.pi, 25)]  # S037 frost tube ring, not polka balls
    cs_r, ts_r = props._tube(ring_pts, 0.045, around=5)
    ring = stage.shape("s058_ring", cs_r, ts_r, material=frost_mat)
    ring.visible_shadow = False
    kept["ring"] = [ring]
    # Resin patch remnant + trembling scraps + the flake that peels away
    patch = stage.shape("s058_patch", np.array([(0.50 * math.cos(a), 0.0, 0.50 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)] + [(0, 0, 0)], float),  # placeholder removed below (ragged shards instead)
                        np.array([[16, j, (j + 1) % 16] for j in range(16)]),
                        material=stage.glow("s058_patchm", "#ffb347", 0.15, lights=False))
    try:
        from mathutils import Matrix
        _pm = Matrix.Identity(4)
        _pm.col[0][:3] = tuple(T1); _pm.col[1][:3] = tuple(OUTV); _pm.col[2][:3] = tuple(T2)
        _pm.translation = tuple(IMPACT - OUTV * 0.30)
        patch.matrix_world = _pm
    except Exception:
        patch.location = tuple(IMPACT - OUTV * 0.30)
    patch.visible_shadow = False
    patch.hide_render = patch.hide_viewport = True  # intact disc read as clip-art orange slice: ragged shards replace it
    scrap_mat = stage.paint("s058_scrapm", "#b57a28", rough=0.85)
    kept["scraps"] = []
    for i in range(5):
        ang = i * 1.3 + 0.7
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        sc = _ball(stage, "s058_scrap%d" % i, tuple(IMPACT + dirv * (0.45 + 0.05 * (i % 3)) - OUTV * 0.34), (0.09 + 0.03 * (i % 3), 0.07, 0.02), scrap_mat)  # inside frost ring, hugging hub
        kept["scraps"].append((sc, dirv, i))
    kept["flake"] = _ball(stage, "s058_flake", tuple(IMPACT - T1 * 0.25 - OUTV * 0.34), (0.20, 0.16, 0.03), stage.glow("s058_flakem", "#c47f2e", 0.8, lights=False))  # near hub; peels -T1 upper-right into plume (NEON screen basis)
    kept["plume_mat"] = props._chalky(stage.paint("s058_plumem", "#eef4fa", rough=1.0), "#eef4fa", see=0.35, soft=True)
    kept["plume_glow"] = stage.glow("s058_plumeg", "#dfeaf6", 0.7, lights=False)
    # Layered plume cones (soft volumes; glow cone wired as the core)
    kept["puffs"] = []  # overlapping soft puff chain along +OUTV (visible from f24), inner puffs glow-wired
    for i in range(14):
        u = i / 13.0
        cen = IMPACT + OUTV * (0.4 + u * 8.5) + T1 * (0.5 * u * math.sin(u * 7.0 + i)) + T2 * (0.5 * u * math.cos(u * 6.0 + i * 1.3))
        rr = 0.28 + 0.85 * u
        pf = _ball(stage, "s058_puff%d" % i, tuple(cen), (rr, rr * 0.85, rr), kept["plume_glow"] if i % 3 == 0 else kept["plume_mat"])
        kept["puffs"].append((pf, i))


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)
    except Exception:
        pass
    shiver = 1.0 + 0.006 * math.sin(f * 1.7) * fx.smooth(f, 281, 20)  # pane shivers at the whistle lift
    # frost ring tube is built in world coords (no object scaling); growth reads via the live plume/glow instead
    for sc, dirv, i in kept["scraps"]:  # resin scraps tremble in the draft
        sc.rotation_euler = (0.12 * math.sin(f * 0.9 + i * 2.1), 0.1 * math.sin(f * 0.7 + i), 0.0)
    pk = fx.smooth(f, 161, 79)  # one flake peels back and spins away into the plume
    flake = kept["flake"]
    flake.location = tuple(IMPACT - T1 * 0.25 - OUTV * 0.34 + OUTV * (2.2 * pk * pk) - T1 * (1.6 * pk))  # peel upper-right (+OUTV/-T1 per NEON screen basis)  # peel INTO upper-right plume, stays framed
    flake.rotation_euler = (pk * 9.0, pk * 6.0, pk * 4.0)
    fs = max(0.05, 1.0 - 0.75 * pk)
    flake.scale = (fs, fs, fs)
    # Ceaseless plume bending upper-right (toward +T1/+T2 drift grows late)
    bend = fx.smooth(f, 281, 79)
    n = 46
    places = []
    sizes = []
    for i in range(n):
        u = ((t * 0.13 + i / float(n)) % 1.0)
        wob = 1.1 * u
        places.append(IMPACT + OUTV * (u * 15.0) + T1 * (wob * math.sin(u * 8.0 + i) + bend * u * 2.2) + T2 * (wob * math.cos(u * 6.0 + i * 1.7) + bend * u * 1.2))
        sizes.append(0.3 + 1.7 * u)
    _pm2 = props._motes(stage, "s058_plume", np.array(places), np.array(sizes) * 0.10, material=kept["plume_mat"], round_=True)  # fine soft motes around the puff chain (no pixelated blocks)
    stage.glows(kept["plume_glow"], 0.55 + 0.3 * math.sin(f * 0.22))  # Earthlight catches the mist edges
