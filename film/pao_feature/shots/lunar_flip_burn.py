"""The destination revealed: bone-grey, cratered, already being built.

S023. 22 mm exterior wide: the Ark in profile right third, the Moon filling the lower
two-thirds, terminator soft, silver mare horizon ahead. The Ark drifts in engine-dark,
flips nose right-to-left on attitude-jet puffs, lights the pale blue-white braking
burn, and settles nose-up over the mare as four cyan beacons blink on in a wide arc.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props, world

FRAMES = 420
SET = "moon"
CUES = {"moon_fill": 0.000, "flip_jets": 3.000, "brake_burn": 6.250, "beacons_on": 13.000}
STILLS = (0.00, 3.00, 6.25, 9.50, 13.00, 17.40)

CAM_A = np.array([30.0, -16.0, -28.0])
LOOK_A = np.array([8.0, 20.0, -40.0])  # staged over the real plain (z=-48); Ark fully framed


def _tube_mesh(centre, r, h, segs=18):
    verts = []
    for j in range(2):
        for i in range(segs):
            a = 2 * math.pi * i / segs
            verts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), centre[2] + h * j))
    tris = []
    for i in range(segs):
        a, b = i, (i + 1) % segs
        tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    return np.array(verts, float), np.array(tris)


def camera(t):
    """Locked on the flip to f139; from f140 a slow drift down toward the surface."""
    k = fx.smooth(t, 5.83, 11.67)
    at = CAM_A + np.array([0.0, 1.5 * k, -4.0 * k])
    look = LOOK_A + np.array([0.0, 1.0 * k, -3.0 * k])
    return dict(at=tuple(at), look=tuple(look), lens=22.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    # The destination plain is ours here: hide the late-film dome-crown set dressing.
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("top_", "rib", "glass_up", "glass_dn", "pane", "crown", "shard", "vap", "pipe", "iris", "pod", "mast", "cabinet", "dish", "plume", "hatch", "foot_wall", "ruin_", "beacon_", "crack")):
            o.hide_render = o.hide_viewport = True  # late-film dome crown dressing; Act 1 lands on the open mare
    # Mare surface patch + craters (the set plain runs to the horizon; we dress the near field).
    grey = stage.paint("s023_mare", "#9a968c", rough=1.0)
    stage.mottle(grey, "#7d7970", scale=3.0, detail=5, bump=0.2, sharp=0.4)
    # (mare staging is the set plain itself at z=-48: no floating ring/discs here)
    # The Ark: shape-built rocket (body, nose, bell, fins) parented to the body.
    hull = stage.paint("s023_hull", "#d2d3d5", rough=0.4, metal=0.35)
    bv, bt = _tube_mesh((0.0, 0.0, 0.0), 1.7, 9.0)
    body = stage.shape("s023_body", bv, bt, material=hull)
    body.location = (14.0, 10.0, -38.0)
    body.rotation_euler = (0.0, math.radians(90.0), 0.0)  # nose toward +x (frame right) at entry
    nv = []
    for i in range(16):
        a = 2 * math.pi * i / 16
        nv.append((1.7 * math.cos(a), 1.7 * math.sin(a), 0.0))
    nv.append((0.0, 0.0, 3.2))
    nose = stage.shape("s023_nose", np.array(nv, float), np.array([[i, (i + 1) % 16, 16] for i in range(16)]), material=hull)
    nose.location = (0.0, 0.0, 9.0)
    nose.parent = body
    bell = stage.shape("s023_bell", np.array([(0.55 * math.cos(a), 0.55 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
                                             + [(0.95 * math.cos(a), 0.95 * math.sin(a), -0.9) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], float),
                       np.array([[j, (j + 1) % 14, 14 + j] for j in range(14)] + [[j, 14 + j, 14 + (j + 1) % 14] for j in range(14)]),
                       material=stage.paint("s023_bellm", "#3c3f44", rough=0.5, metal=0.7))
    bell.location = (0.0, 0.0, 0.2)
    bell.parent = body
    _cap = stage.shape("s023_cap", np.array([(1.7 * math.cos(a), 1.7 * math.sin(a), 0.02) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)] + [(0, 0, 0.02)], float),
                       np.array([[i, 18, (i + 1) % 18] for i in range(18)]), material=hull)
    _cap.location = (0.0, 0.0, 0.0)
    _cap.parent = body
    # Hull rings + 3 fins so the shape-built Ark matches the yard rocket silhouette.
    _ringm = stage.paint("s023_ringm", "#8a8f96", rough=0.45, metal=0.7)
    for _rz in (3.0, 6.5):
        _rv, _rt = _tube_mesh((0.0, 0.0, 0.0), 1.78, 0.18)
        _ring = stage.shape("s023_ring%d" % _rz, _rv, _rt, material=_ringm)
        _ring.location = (0.0, 0.0, _rz)
        _ring.parent = body
    for _ai in range(3):
        _A = math.radians(120.0 * _ai)
        _fin = stage.shape("s023_fin%d" % _ai, np.array([[-0.06, -0.55, -1.1], [0.06, -0.55, -1.1], [0.06, 0.55, -1.1], [-0.06, 0.55, -1.1], [-0.06, -0.55, 1.1], [0.06, -0.55, 1.1], [0.06, 0.55, 1.1], [-0.06, 0.55, 1.1]], float), np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=_ringm)
        _fin.location = (1.95 * math.cos(_A), 1.95 * math.sin(_A), 1.2)
        _fin.rotation_euler = (0.0, 0.0, _A)
        _fin.parent = body
    kept["ark"] = body
    # Braking plume (pale blue-white cone under the bell, parented to the body).
    pv = [(0.0, 0.0, 0.0)] + [(1.5 * math.cos(a), 1.5 * math.sin(a), -6.5) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    plume = stage.shape("s023_plume", np.array(pv, float),
                        np.array([[0, 1 + i, 1 + (i + 1) % 12] for i in range(12)]),
                        material=stage.glow("s023_plumem", "#bfe0ff", 0.0, lights=False))
    plume.location = (0.0, 0.0, -0.6)
    plume.parent = body
    plume.visible_shadow = False
    kept["plume"] = plume
    kept["plume_mat"] = plume.data.materials[0] if plume.data.materials else None
    # Attitude jet puffs at nose and tail.
    puff_mat = props._chalky(stage.paint("s023_puff", "#f4f8ff", rough=1.0), "#f4f8ff", see=0.5, soft=True)
    kept["puff_mat"] = puff_mat
    kept["puffs"] = []
    for i, (seg, base) in enumerate((((1.75, 0.0, 10.8), (1.75, 0.0, 10.8)), ((-1.75, 0.0, 0.6), (-1.75, 0.0, 0.6)))):  # radial, on opposite hull sides
        o = _ball(stage, "s023_puff%d" % i, (0.0, 0.0, 0.0), (0.5, 0.5, 0.9), puff_mat)
        o.parent = body
        o.location = base
        o.scale = (0.001, 0.001, 0.001)
        kept["puffs"].append(o)
    kept["puff_burst"] = fx.burst(50, 31, (0.0, 0.0, 0.0), speed=1.2, up=0.2, spread=0.5, size=(0.05, 0.16), life=(0.5, 1.4))
    # Four cyan beacons across the mare (Domes 01-04), blinking on in an arc.
    kept["beacons"] = []
    for i, p in enumerate(((-6.0, 20.0, -47.6), (6.0, 26.0, -47.6), (18.0, 24.0, -47.6), (29.0, 17.0, -47.6))):
        m = stage.glow("s023_beacon%d" % i, world.CYAN, 0.0, lights=False)
        kept["beacons"].append(m)
        _ball(stage, "s023_beaconb%d" % i, p, (0.32, 0.32, 0.32), m)
        _box_h = stage.shape("s023_beaconhouse%d" % i, np.array([[-0.3, -0.3, 0], [0.3, -0.3, 0], [0.3, 0.3, 0], [-0.3, 0.3, 0], [-0.3, -0.3, 0.5], [0.3, -0.3, 0.5], [0.3, 0.3, 0.5], [-0.3, 0.3, 0.5]], float), np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=stage.paint("s023_house", "#6d737c", rough=0.6, metal=0.6))
        _box_h.location = (p[0], p[1], p[2] - 0.45)
        kept.setdefault("beacon_balls", []).append(stage.thing("s023_beaconb%d" % i))


def _ball(stage, name, centre, radii, material):
    rings, segs = 6, 12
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


def act(t):
    return dict(at=(14.0, 10.0, -52.0), heading=0.0)  # crew parked under the plain, hidden (never floating by the hull)


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    ark = kept["ark"]
    # Drift in from frame right (engine dark), flip nose right-to-left f70-149,
    # braking burn f150-229, settle nose-up over the field.
    entry = fx.smooth(f, 0, 70)
    ark.location = (14.0 - 4.0 * entry, 10.0, -38.0 - 2.0 * fx.smooth(f, 150, 80))  # descends/decelerates through the burn
    flip = fx.smooth(f, 70, 79)
    ark.rotation_euler = (0.0, math.radians(90.0 - 90.0 * flip), 0.0)
    burn = fx.smooth(f, 140, 16) * (1.0 - fx.smooth(f, 214, 26))  # lit by the f150 cue
    plume = kept["plume"]
    plume.scale = (0.3 + 1.5 * burn, 0.3 + 1.5 * burn, max(0.001, 0.2 + 1.3 * burn))
    if kept.get("plume_mat") is not None:
        stage.glows(kept["plume_mat"], 3.2 * burn)
    # Attitude puffs alternate at nose/tail during the flip.
    for i, o in enumerate(kept["puffs"]):
        on = mf.bump(f, 70 + i * 26, 12) + mf.bump(f, 92 + i * 26, 12)
        s = max(0.001, min(1.0, on) * 2.2)
        o.scale = (s, s, s)
    # Beacons blink on in sequence f312+, pulsing on the 30-frame grid.
    for i, m in enumerate(kept["beacons"]):
        on = fx.smooth(f, 312 + 16 * i, 8)
        pulse = 0.7 + 0.6 * math.exp(-3.0 * (((f + 30 * i) % 30) / 30.0))
        stage.glows(m, 2.4 * on * pulse)
    for i, b in enumerate(kept.get("beacon_balls", [])):
        _s = max(0.001, fx.smooth(f, 312 + 16 * i, 8))
        b.scale = (_s, _s, _s)  # glow orb grows from its grey housing (no black holes before f312)
