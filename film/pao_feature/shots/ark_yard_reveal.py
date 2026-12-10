"""Scale in one picture: the Ark is huge and real and being built by people who care.

S009. 18 mm extreme wide, horizon low in the bottom fifth. The lunar Ark rocket rises
through the right third and out of the top of frame; the stacked geodesic glass rings
stand at frame left like a necklace against the dust; the steel crown marked 04 catches
the light at mid-right. Locked at ground level while amber dust churns and gantry lamps
blink, the crawler nosing in at lower left hauling crates with two small riders; then
the crane climbs the rocket's flank eight metres, frost boiling off the tanks, the
crown 04 passing as its beacon sweeps once across the haze.

The crown's 04 plate and the beacon sweep are per-shot dressing; the crawler is the
S008 prop brought in at small scale.
"""
import math

import numpy as np

from kit import fx, sets

from .. import props, world

FRAMES = 450
SET = "ark_yard"
CUES = {"yard_beacon": 0.0, "crawler_enters": 3.75, "rocket_frost": 9.0, "crown_04": 10.5}
STILLS = (0.0, 3.75, 9.0, 10.5, 14.0, 16.5, 18.5)

CAM_A = np.array([-8.0, -20.0, 1.3])
LOOK_A = np.array([2.0, 4.0, 5.0])
CRAWL_DIR = np.array([0.94, 0.34])


def camera(t):
    """Locked at ground level to f149; then a crane up of eight metres with a ten-degree
    tilt up, revealing the rocket's height rib by rib; the top is lost in the dust."""
    k = fx.smooth(t, 6.25, 11.25)
    at = CAM_A + np.array([1.5 * k, 1.0 * k, 8.0 * k])
    look = LOOK_A + np.array([2.0 * k, 1.0 * k, 16.0 * k])
    return dict(at=tuple(at), look=tuple(look), lens=18.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    yard = kept["set"]
    # The steel crown marked 04: a plate on the crown with a glow numeral quad.
    stage.paint("yard_steel04", "#8a8f96", rough=0.45, metal=0.8)
    _crown = [o for o in stage.scene.objects if o.name.startswith("crown_04")]
    kept["crown"] = _crown[0] if _crown else None
    # The 04 plate: small light plate on the crown's camera face.
    plate_mat = stage.paint("s009_plate", "#c8ccd2", rough=0.4, metal=0.6)
    plate = stage.shape("s009_plate", np.array([[-0.7, 0, 0], [0.7, 0, 0], [0.7, 0, 0.8], [-0.7, 0, 0.8]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=plate_mat)
    plate.location = (10.5, -5.73, 0.95)
    plate.rotation_euler = (0.0, 0.0, 0.0)
    plate.visible_shadow = False
    kept["plate"] = plate
    # Real 04 digits on the plate (dark strokes proud of its south face).
    _d4 = stage.paint("s009_04", "#26282c", rough=0.6, metal=0.3)
    _ring = [(10.22 + 0.11 * math.cos(a), -5.80, 1.32 + 0.17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)]
    _cs, _ts = props._tube(_ring, 0.028, around=6)
    stage.shape("s009_digit0", _cs, _ts, material=_d4)
    for _i, _pts in enumerate(([(10.78, -5.80, 1.52), (10.52, -5.80, 1.28)],
                               [(10.44, -5.80, 1.28), (10.80, -5.80, 1.28)],
                               [(10.72, -5.80, 1.52), (10.72, -5.80, 1.12)])):
        _cs, _ts = props._tube(_pts, 0.028, around=6)
        stage.shape("s009_digit4_%d" % _i, _cs, _ts, material=_d4)
    # Crawler with crate cart at lower left, entering at f90.
    crawler = stage.bring(sets.made("pao_feature/props/crawler.sculta"), name="s009_crawler")
    stage.paint("crawler_hull", "#615747", rough=0.6, metal=0.5)
    stage.paint("crawler_dark", "#242220", rough=0.7, metal=0.4)
    stage.glow("crawler_lamp", "#ffb347", 2.5, lights=False)
    stage.glass("crawler_glass", "#bfd9e8", kind="thin")
    kept["crawler"] = crawler
    kept["cart"] = stage.shape("s009_cart", np.array([[0, 0, 0], [1.6, 0, 0], [1.6, 0.9, 0], [0, 0.9, 0],
                                                      [0, 0, 0.7], [1.6, 0, 0.7], [1.6, 0.9, 0.7], [0, 0.9, 0.7]], float),
                               np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1],
                                         [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]),
                               material=stage.paint("s009_cartw", "#7a5c3d", rough=0.9))
    kept["cart"].visible_shadow = False
    # Dust clouds: soft puffs over the yard, churning in tick.
    kept["clouds"] = []
    for i, (cx, cy, cz, sx) in enumerate(((-6.0, 2.0, 2.5, 6.0), (4.0, -2.0, 3.5, 5.0), (10.0, 8.0, 6.0, 7.0), (-12.0, -6.0, 4.0, 5.5))):
        base = stage.paint("s009_cloud%d" % i, "#c9a86a", rough=1.0)
        mat = props._chalky(base, "#c9a86a", see=0.30 + 0.05 * i, soft=True)
        obj = stage.shape("s009_cloud%d" % i, np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                          np.array([[0, 1, 2]]), material=mat)
        kept["clouds"].append((obj, (cx, cy, cz), sx))
    # Warning beacon: a rotating spotlight cone at the crown, sweeping once.
    stage.lamp(at=(10.5, -3.5, 3.4), strength=0, colour="#ffd9a0", size=0.4, name="s009_beacon")
    kept["beacon_lamp"] = stage.thing("s009_beacon")
    _bmat = stage.glow("s009_beam", "#ffd9a0", 1.1, lights=False)
    # True searchlight wedge: apex at the crown, widening base ring up-east (pivots in tick).
    _na = 12
    _cv = [(0.0, 0.0, 0.0)] + [(14.0, 2.0 * math.cos(a), 7.0 + 2.0 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, _na, endpoint=False)] + [(14.0, 0.0, 7.0)]
    _ct = [[0, 1 + i, 1 + (i + 1) % _na] for i in range(_na)] + [[1 + _na, 1 + (i + 1) % _na, 1 + i] for i in range(_na)]
    _cone = stage.shape("s009_beaconcone", np.array(_cv, float), np.array(_ct), material=_bmat)
    _cone.location = (10.5, -3.5, 3.4)
    _cone.visible_shadow = False
    kept["beacon_cone"] = _cone
    for _o in list(stage.scene.objects):
        if "plate_04" in _o.name:
            _o.hide_render = _o.hide_viewport = True  # blocky set plate collides with the real 04 digits
    # Upper dust haze the rocket nose is lost in; crew specks on girders/rims.
    _hmat = props._chalky(stage.paint("s009_haze", "#c9a86a", rough=1.0), "#c9a86a", see=0.35, soft=True)
    _cloud(stage, "s009_hazecard", (7.0, -1.0, 25.5), (12.0, 4.0, 3.0), _hmat)
    _smat = stage.paint("s009_speck", "#3a332a", rough=0.9)
    for _i, _p in enumerate(((0.6, 6.42, 7.0), (3.4, 6.42, 11.0), (0.6, 9.58, 11.0), (-11.0, 2.2, 2.6), (-15.0, 5.8, 1.8))):
        _cloud(stage, "s009_crew%d" % _i, _p, (0.10, 0.10, 0.16), _smat)
    # Tiny riders on the crawler: round Pao + Pebble with her cyan band.
    kept["rider_pao"] = _cloud(stage, "s009_rider_pao", (-21.0, -13.0, 1.8), (0.17, 0.17, 0.19),
                               stage.paint("s009_riderw", "#e8e4da", rough=0.9))
    kept["rider_pebble"] = _cloud(stage, "s009_rider_pebble", (-21.0, -13.0, 1.8), (0.15, 0.15, 0.17),
                                  stage.paint("s009_ridern", "#22304f", rough=0.9))
    _band = [(0.15 * math.cos(a), 0.15 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 13)]
    _cs, _ts = props._tube(_band, 0.03, around=6)
    kept["rider_band"] = stage.shape("s009_riderband", _cs, _ts,
                                     material=stage.glow("s009_ridercyan", "#7fe8ff", 1.2, lights=False))
    kept["tankfrost"] = [o for o in stage.scene.objects if "tankfrost" in o.name]


def _cloud(stage, name, centre, radii, material):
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


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Dust clouds churn slowly across the yard.
    for i, (obj, home, sx) in enumerate(kept["clouds"]):
        if i == 0 and not kept.get("_clouds_built"):
            kept["_clouds_built"] = True
            built = []
            for j, (o2, home2, sx2) in enumerate(kept["clouds"]):
                mat = o2.data.materials[0] if o2.data.materials else None
                nb = _cloud(stage, "s009_cloudb%d" % j, home2, (sx2 * 0.7, sx2 * 0.42, 1.1), mat)
                stage.hide(o2, True)
                built.append((nb, home2, sx2))
            kept["clouds"] = built
            break
    for i, (obj, home, sx) in enumerate(kept["clouds"]):
        obj.location = (home[0] + 0.35 * t + 0.4 * math.sin(2 * math.pi * t / 9.0 + i),
                        home[1] + 0.15 * t, home[2] + 0.25 * math.sin(2 * math.pi * t / 7.0 + i * 1.7))
    # Gantry lamps blink on the 30-frame beat (yard_lamp is emissive in the set build).
    blink = 0.55 + 0.45 * math.sin(2 * math.pi * (f / 30.0))
    if kept.get("yard_lamp_mat") is None:
        kept["yard_lamp_mat"] = stage.glow("yard_lamp", "#ffb347", 1.2, lights=False)
    stage.glows(kept["yard_lamp_mat"], 0.8 + 1.6 * blink)
    # The crawler noses in from off-frame lower-left from f90 (front -x along travel).
    enter = fx.smooth(f, 90, 160)
    crawler = kept["crawler"]
    root = crawler.get("")
    if root is not None:
        yaw = math.degrees(math.atan2(CRAWL_DIR[1], CRAWL_DIR[0])) + 180.0
        x = -21.0 + 11.0 * enter * CRAWL_DIR[0]
        y = -13.0 + 11.0 * enter * CRAWL_DIR[1]
        root.location = (x, y, 0.55)
        root.rotation_euler = (0.0, 0.0, math.radians(yaw))
        root.scale = (0.60, 0.60, 0.60)
        cart = kept["cart"]
        cart.location = (x - CRAWL_DIR[0] * 2.7, y - CRAWL_DIR[1] * 2.7, 0.55)
        cart.rotation_euler = (0.0, 0.0, math.radians(yaw))
        cart.scale = (0.85, 0.85, 0.85)
        # Riders ride with the crawler (world = pos + Rz(yaw) @ local*0.6).
        _yr = math.radians(yaw)
        _c, _s = math.cos(_yr), math.sin(_yr)
        for _key, _loc in (("rider_pao", (-0.7, 0.32, 2.02)), ("rider_pebble", (0.85, -0.30, 1.92))):
            _o = kept.get(_key)
            if _o is not None:
                _lx, _ly, _lz = _loc[0] * 0.6, _loc[1] * 0.6, _loc[2] * 0.6
                _o.location = (x + _lx * _c - _ly * _s, y + _lx * _s + _ly * _c, 0.55 + _lz)
        _band_o = kept.get("rider_band")
        _pb = kept.get("rider_pebble")
        if _band_o is not None and _pb is not None:
            _band_o.location = tuple(_pb.location)
            _band_o.rotation_euler = (0.0, 0.0, _yr)
    # Tank frost boils (f180-f269): the set frost puffs swell and sigh.
    _fenv = fx.smooth(f, 180, 20) * (1.0 - fx.smooth(f, 250, 20))
    for _i, _o in enumerate(kept.get("tankfrost", [])):
        _sc = 1.0 + 0.35 * _fenv * (0.5 + 0.5 * math.sin(2 * math.pi * (f - 180) / 30.0 + _i * 1.3))
        _o.scale = (_sc, _sc, _sc)
    # The beacon sweeps once across the haze in the last ninety frames (cone card + lamp).
    sweep = fx.smooth(f, 360, 12) * (1.0 - fx.smooth(f, 438, 12))
    lamp = kept["beacon_lamp"]
    if lamp is not None:
        lamp.data.energy = 900.0 * sweep
        lamp.rotation_euler = (math.radians(65.0), 0.0, math.radians(120.0 + 140.0 * sweep))
    _cone = kept.get("beacon_cone")
    if _cone is not None:
        _phase = fx.smooth(f, 360, 90)
        _cone.scale = (max(0.001, sweep),) * 3
        _cone.rotation_euler = (0.0, 0.0, math.radians(52.0 - 34.0 * _phase))  # angled up, sweeping the haze
