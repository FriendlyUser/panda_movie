"""A trap that is really a welcome: the cyan sensor under the stump, wired to the lantern.

S041. 50 mm medium close on grey soil beside the centre stump, then one long
climb. Ember digs while Twiga folds her neck low beside her; the cyan pressure
sensor wakes in its hole and is packed over; the camera follows the wire up the
trunk tack by tack to the gold lantern's bracket, where the thought lands: we
know where a hungry panda goes first.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain
from .pebble_seed_jars import _box

FRAMES = 360
SET = "dome"
CUES = {"soil_parted": 1.500, "sensor_wakes": 5.500, "wire_climbs": 10.000, "lantern_above": 14.500}
STILLS = (1.50, 5.50, 10.00, 14.50)


def _g(x, y):
    return float(terrain.ground(x, y))


HOLE = np.array([8.5, -1.5])  # soil east of the root flare, clear of ramp and roots
EMBER_AT = (7.3, -2.8, _g(7.3, -2.8) - 0.25)  # west of the hole: sensor visible in the gap between her and Pao
TWIGA_AT = (9.2, -0.6, _g(9.2, -0.6))
PAO_AT = (8.1, -3.2, _g(8.1, -3.2))
CAM_A = np.array([7.0, -8.5, 2.2])  # east/SE clear of ramp+roots: trio + hole framed, trunk behind
LOOK_A = np.array([8.5, -1.5, 0.4])
WIRE_PTS = [(8.5, -1.5, 0.35), (6.2, -3.4, 3.0), (4.4, -3.8, 8.0), (3.4, -3.9, 14.0), (2.8, -4.0, 20.0),
            (2.4, -4.1, 26.0), (1.9, -4.2, 32.0), (1.4, -4.2, 37.0), (0.9, -4.0, 42.0), (0.0, -3.6, 44.3)]  # south face, radius outside the bark at every height


def _wire_pt(u):
    pts = np.array(WIRE_PTS, float)
    pos = u * (len(pts) - 1)
    i = min(int(pos), len(pts) - 2)
    return pts[i] * (1.0 - (pos - i)) + pts[i + 1] * (pos - i)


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
    """Low on the hands, then craning up along the wire in one long climb."""
    f = t * 24.0
    u = fx.smooth(f, 168, 145)  # slower climb: mid-trunk wire + tacks at f240
    low_at = CAM_A + np.array([0.5 * fx.smooth(f, 0, 168), 0.8 * fx.smooth(f, 0, 168), 0.1 * fx.smooth(f, 0, 168)])
    cp = _wire_pt(u)
    climb_at = cp + np.array([4.0, -6.0, 0.8]) * (1.0 - 0.35 * u)  # SE stand-off shrinking at the top: end cam stays inside the shell, limbs at frame edges, trunk in frame
    climb_look = _wire_pt(min(1.0, u + 0.16)) + np.array([0.0, 0.0, 0.4])
    blend = fx.smooth(f, 168, 30)  # one continuous move: settle onto the wire path, no jump
    at = low_at * (1.0 - blend) + climb_at * blend
    look = LOOK_A * (1.0 - blend) + climb_look * blend
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#5a6d94", 0.85)
    stage.sun(at=(0.35, -0.25, 0.85), strength=2.2, colour="#c8d4e8", soft=1.6, name="s041_sun")
    _bark = stage.paint("s041_bark", "#4f463c", rough=0.95)  # darker bark: pale wire reads against it
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("bridge", "tree_vines", "hero_stalk")):
            o.hide_render = o.hide_viewport = True
        if o.type == "MESH" and o.data is not None:
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "tree_bark" in m.name:
                    o.data.materials[si] = _bark
    gz = _g(float(HOLE[0]), float(HOLE[1]))
    # Grey soil patch + dug hole (dark disc) + loose mound + cloth with the sensor waiting.
    _box(stage, "s041_soil", np.array([HOLE[0], HOLE[1], gz + 0.015]), (1.7, 1.5, 0.03), stage.paint("s041_soilm", "#7a766c", rough=1.0))
    hole = _ball(stage, "s041_hole", (HOLE[0], HOLE[1], gz + 0.01), (0.34, 0.34, 0.05), stage.paint("s041_holem", "#2e2a24", rough=1.0))
    hole.visible_shadow = False
    mound = _ball(stage, "s041_mound", (HOLE[0] + 0.55, HOLE[1] + 0.3, gz + 0.10), (0.42, 0.38, 0.20), stage.paint("s041_moundm", "#6a655a", rough=1.0))
    kept["mound"] = mound
    _box(stage, "s041_cloth", np.array([HOLE[0] - 0.55, HOLE[1] - 0.45, gz + 0.04]), (0.55, 0.45, 0.04), stage.paint("s041_clothm", "#a89a7c", rough=1.0))
    # The cyan pressure sensor: dark disc + cyan ring (wakes f110-132).
    sensor = stage.shape("s041_sensor", np.array([(0.20 * math.cos(a), 0.20 * math.sin(a), z) for z in (0.0, 0.05) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], float),
                         np.array([[i, (i + 1) % 14, i + 14] for i in range(14)] + [[i, i + 14, (i + 1) % 14 + 14] for i in range(14)]),
                         material=stage.paint("s041_sensorm", "#2a2e33", rough=0.5, metal=0.6))
    sensor.location = (HOLE[0] - 0.55, HOLE[1] - 0.45, gz + 0.06)
    sensor.visible_shadow = False
    kept["sensor"] = sensor
    kept["sensor_start"] = np.array(sensor.location)
    ring_m = stage.glow("s041_ringm", world.CYAN, 0.2, lights=False)
    ring = stage.shape("s041_sring", np.array([(0.16 * math.cos(a), 0.16 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 18)], float),
                       np.array([[i, (i + 1) % 18, (i + 2) % 18] for i in range(18)]), material=ring_m)
    ring.location = (HOLE[0] - 0.55, HOLE[1] - 0.45, gz + 0.12)
    ring.visible_shadow = False
    kept["sring"] = ring
    kept["ring_mat"] = ring_m
    kept["sensor_lamp"] = stage.lamp(at=(HOLE[0], HOLE[1], gz + 0.4), strength=0, colour=world.CYAN, size=0.3, name="s041_sensorlamp")
    # Wire spool + the wire itself (rebuilt in tick as it unspools up the trunk) + leading glow bead.
    spool = stage.shape("s041_spool", np.array([(0.16 * math.cos(a), 0.16 * math.sin(a), z) for z in (0.0, 0.22) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], float),
                        np.array([[i, (i + 1) % 12, i + 12] for i in range(12)] + [[i, i + 12, (i + 1) % 12 + 12] for i in range(12)]),
                        material=stage.paint("s041_spoolm", "#8c6842", rough=0.8))
    spool.location = (HOLE[0] - 0.9, HOLE[1] - 0.2, gz + 0.02)
    spool.rotation_euler = (0.0, math.radians(90.0), 0.0)
    spool.visible_shadow = False
    kept["spool"] = spool
    kept["wire_mat"] = stage.glow("s041_wirem", "#9fd8e8", 0.8, lights=False)  # signal glow so the cable reads against bark
    wire = stage.shape("s041_wire", np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                       np.array([[0, 1, 2]]), material=kept["wire_mat"])
    wire.visible_shadow = False
    kept["wire"] = wire
    kept["lead"] = _ball(stage, "s041_lead", (HOLE[0], HOLE[1], gz + 0.15), (0.09, 0.09, 0.09), stage.glow("s041_leadm", world.CYAN, 2.2, lights=False))
    kept["tacks"] = []
    for i, u in enumerate((0.18, 0.38, 0.58, 0.78, 0.95)):
        tk = _ball(stage, "s041_tack%d" % i, tuple(_wire_pt(u)), (0.05, 0.05, 0.03), stage.paint("s041_tackm", "#b08d3e", rough=0.4, metal=0.8))
        tk.scale = (0.001, 0.001, 0.001)
        kept["tacks"].append((tk, u))
    # Gold lantern point at the bracket (the wire's destination).
    _ball(stage, "s041_lanternpt", (0.0, -3.6, 44.5), (0.18, 0.18, 0.18), stage.glow("s041_lanternm", "#ffc259", 2.2, lights=False))
    stage.lamp(at=(0.0, -3.4, 44.3), strength=14, colour=world.GOLD, size=0.5, name="s041_lanternlamp")
    # Ember digging + Twiga folded low.
    for nm, col in (("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212"),
                    ("twiga_gold", "#d9a84d"), ("twiga_head", "#e0b363"), ("twiga_spot", "#734d29"), ("twiga_dark", "#61442a")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    ember = keepers.bring(stage, "ember")
    ember.place(at=EMBER_AT, heading=138.0)
    kept["ember"] = ember
    twiga = keepers.bring(stage, "twiga")
    twiga.place(at=TWIGA_AT, heading=315.0)  # facing SW down at Ember and the hole
    kept["twiga"] = twiga


def act(t):
    """Pao watches the digging close by; the camera leaves him behind on the climb."""
    f = t * 24.0
    if f >= 168:
        return None  # out of shot: the camera is up the trunk with the wire now
    pose = dict(moves.alive(t, seed=41), at=PAO_AT, heading=150.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 18.0 * (1.0 - fx.smooth(f, 168, 60)) - 16.0 * fx.smooth(f, 168, 60)
    pose["arm_r"] = mf.arm(24.0 * fx.smooth(f, 72, 30) * (1.0 - fx.smooth(f, 168, 40)) + 6.0, 20.0, 14.0, 14.0)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    gz = _g(float(HOLE[0]), float(HOLE[1]))
    # Ember digs f0-71, sets the sensor f72-110, packs soil f110-167 (hand lingers).
    dig = fx.smooth(f, 0, 14) * (1.0 - fx.smooth(f, 64, 14))
    pack = fx.smooth(f, 110, 30) * (1.0 - fx.smooth(f, 168, 20))
    linger = fx.smooth(f, 140, 16) * (1.0 - fx.smooth(f, 168, 20))
    ember = kept["ember"]
    cyc = math.sin(f * 0.55)
    ember.tick(t, head_yaw=8.0 * math.sin(f * 0.3), lean=16.0 * dig + 12.0 * pack + 18.0 * linger,
               bob=0.008 * dig * cyc, arm_r_swing=34.0 * dig * cyc + 30.0 * pack * math.sin(f * 0.7) + 6.0 * linger,
               arm_l_swing=-30.0 * dig * cyc + 24.0 * pack * math.sin(f * 0.7 + 1.0))
    flick = 1.0 + 0.15 * math.sin(2 * math.pi * 3.0 * t)
    stage.glows("ember_flame", 3.0 * flick)  # glow modulation, not mesh scaling (cone stays attached)
    stage.glows("ember_flame_tip", 3.5 * flick)
    # Twiga folds her long neck low beside Ember, then taps the stump and follows the wire up.
    kept["twiga"].tick(t, head_yaw=-6.0, lean=10.0, bob=0.005 * math.sin(2 * math.pi * t / 4.0),
                       neck_fold=58.0 * (1.0 - fx.smooth(f, 264, 40)), arm_r_swing=16.0 * fx.smooth(f, 264, 30) * (1.0 - fx.smooth(f, 330, 24)),
                       arm_l_swing=8.0)
    # Sensor travels cloth -> hole f72-110, cyan ring wakes f110-132, soil packs over f120-167.
    sk = fx.smooth(f, 72, 38)
    spos = kept["sensor_start"] * (1.0 - sk) + np.array([HOLE[0], HOLE[1], gz + 0.02]) * sk
    kept["sensor"].location = tuple(spos)
    kept["sring"].location = tuple(spos + np.array([0.0, 0.0, 0.06]))
    wake = fx.smooth(f, 110, 22)
    stage.glows(kept["ring_mat"], 0.2 + 2.6 * wake * (1.0 - 0.55 * fx.smooth(f, 140, 27)))
    kept["sensor_lamp"].data.energy = 10.0 * wake * (1.0 - fx.smooth(f, 140, 27))
    mound = kept["mound"]
    ms = 1.0 + 0.5 * fx.smooth(f, 120, 47)
    mound.scale = (ms, ms, 0.8 + 0.5 * fx.smooth(f, 120, 47))
    mound.location = (HOLE[0] + 0.55 - 0.45 * fx.smooth(f, 120, 47), HOLE[1] + 0.3 - 0.25 * fx.smooth(f, 120, 47), gz + 0.10)
    # Wire unspools up the trunk f168-263; leading bead glows; tacks pin it in turn.
    u = fx.smooth(f, 168, 145)
    if u > 0.005:
        pts = [tuple(_wire_pt(x)) for x in np.linspace(0.0, u, 16)]  # absolute wire fraction (was u*j = u^2)
        cs, ts = props._tube(pts, 0.035, around=6)
        stage.shape("s041_wire", cs, ts, material=kept["wire_mat"])
        kept["lead"].location = tuple(_wire_pt(u))
        kept["lead"].scale = (1.0, 1.0, 1.0)
        kept["spool"].rotation_euler = (0.0, math.radians(90.0), 0.0)
    for tk, tu in kept["tacks"]:
        s = max(0.001, fx.smooth(f, 168 + tu * 95 - 6, 8))
        # keep the flattened disc proportions under the uniform grow
        tk.scale = (s, s, s)
    # The lantern overhead takes the wire's greeting: steady gold.
    try:
        domeset.lantern(stage, 0.55 + 0.3 * fx.smooth(f, 264, 60), swing=1.2 * math.sin(2 * math.pi * t / 5.0))
    except Exception:
        pass
