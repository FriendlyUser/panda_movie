"""Iris open, total silence: eight blades grind open, gauge falls to zero, final air
plume rushes out, then at f210 every external sound drops dead; ninety frames of stillness,
then one slow breath inside the helmet.

S103. Low angle from beside his boots, 28mm looking up at the overhead iris (airlock set;
night-sky disc with stars just above the blades so the aperture opens onto hard stars)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 420
SET = "airlock"
CUES = {"iris_grind_open": 1.25, "dome_air_zero": 5.0, "final_air_plume": 6.25, "total_silence": 8.75, "solitary_breath_returns": 12.5}
STILLS = (0.50, 1.25, 5.00, 6.25, 7.50, 8.75, 12.50, 17.46)  # 7.50s = mid-plume verification

IRIS_C = np.array([0.0, 1.84, 1.9])
GAUGE_AT = np.array([2.05, 1.10, 1.95])  # on the locker front, facing camera, frame right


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


def _gauge_value(f):
    return 3.0 - 1.0 * fx.smooth(f, 45, 55) - 1.0 * fx.smooth(f, 95, 30) - 1.0 * fx.smooth(f, 118, 16)


def camera(t):
    return dict(at=(-0.6, -2.6, 0.5), look=(0.15, 1.84, 1.7), lens=28.0, blur=0.25)  # low beside his boots: ring high, Pao small bottom, gauge right


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    stage.glow("airlock_button", world.GOLD, 0.25, lights=False)  # continuity: dimmed in S102, stays dimmed
    kept["helmet_rig"] = props.helmet(stage)
    from mathutils import Vector as _V
    kept["blades"] = []
    _C = _V((0.0, 1.84, 1.9))
    for o in list(stage.scene.objects):
        if "blade" in o.name.lower():
            try:
                mw = o.matrix_world.copy()
                mid = sum((mw @ v.co for v in o.data.vertices), _V()) / len(o.data.vertices)  # world centroid (NEON verified)
                out = mid - _C
                out.y = 0.0
                out.normalize()
                anchor = _C + out * 1.06  # rim radius: blades scale-retract INTO the torus
                kept["blades"].append((o, mw, tuple(anchor)))
            except Exception:
                pass
    blackm = stage.paint("s103_sky", "#020306", rough=1.0)
    sky = _ball(stage, "s103_skydisc", (0.0, 1.87, 1.9), (1.35, 0.03, 1.35), blackm)  # vertical void disc behind the porthole ring
    sky.visible_shadow = False
    starm = props._chalky(stage.paint("s103_starm", "#e8f2ff", rough=1.0), "#e8f2ff", glow=0.7, see=0.95)
    rng = np.random.default_rng(3)
    for i in range(46):
        a = rng.uniform(0, 2 * math.pi)
        r = 1.1 * math.sqrt(rng.uniform(0.05, 1.0))
        s = rng.uniform(0.02, 0.05)
        _ball(stage, "s103_star%d" % i, (r * math.cos(a), 1.855, 1.9 + r * math.sin(a)), (s, s * 0.4, s), starm)
    kept["frostmat"] = props._chalky(stage.paint("s103_frostm", "#dff2fa", rough=1.0), "#dff2fa", see=0.85, soft=True)  # round motes, not cubes
    kept["plumemat"] = props._chalky(stage.paint("s103_plumem", "#eef4fa", rough=1.0), "#eef4fa", glow=0.25, see=0.35, soft=True)
    kept["puffs"] = []  # smooth UV-sphere puffs (motes octahedra read as hard diamonds at this size)
    for i in range(14):
        _jr = 0.85 + 0.3 * abs(math.sin(i * 12.9898))
        kept["puffs"].append(_ball(stage, "s103_puff%d" % i, (0.0, 0.0, -60.0), (0.13 * _jr, 0.13 * _jr, 0.22 * _jr), kept["plumemat"]))
    steel = stage.paint("s103_steel", "#5a5f66", rough=0.4, metal=0.85)
    _ball(stage, "s103_gaugerim", tuple(GAUGE_AT + np.array([0.0, 0.03, 0.0])), (0.28, 0.05, 0.28), steel)
    _ball(stage, "s103_gaugeface", tuple(GAUGE_AT), (0.24, 0.045, 0.24),
          stage.paint("s103_gaugem", "#e0e1dc", rough=0.3))
    kept["needle"] = _box(stage, "s103_needle", (0.0, 0.0, 0.0), (0.015, 0.026, 0.17),
                          stage.paint("s103_needlem", "#c8302a", rough=0.4))
    kept["alarmmat"] = stage.glow("s103_alarm", "#ff3524", 1.0, lights=False)
    _ball(stage, "s103_alarmball", (-2.38, 1.2, 2.3), (0.05, 0.10, 0.10), kept["alarmmat"])
    kept["alarm"] = stage.lamp(at=(-2.2, 1.2, 2.3), strength=7, colour="#ff2a20", size=0.3, name="s103_red")
    kept["fog"] = _ball(stage, "s101_fog103", (0.0, 0.0, -60.0), (0.17, 0.04, 0.145),
                        props._chalky(stage.paint("s103_fogm", "#dfeaf2", rough=1.0), "#dfeaf2", see=0.45, soft=True))


def act(t):
    f = t * 24.0
    brace = mf.bump(f, 150, 60)
    pose = dict(moves.alive(t, seed=103), at=(0.0, 1.5, 0.0), heading=200.0)
    pose["arm_r"] = mf.arm(*props.ARMS["chest"]["arm_r"])
    pose["arm_l"] = mf.arm(*props.ARMS["chest"]["arm_l"])
    pose["head_nod"] = pose.get("head_nod", 0.0) - 18.0  # looking up through the iris
    pose["crouch"] = pose.get("crouch", 0.0) + 7.0 * brace
    pose["ears"] = ((-30.0 * brace, 4.0), (-30.0 * brace, 4.0))  # flattened tight inside the glass to brace
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4)
    pose["mouth"] = 0.06
    pose["eyes"] = mf.lids(0.12, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.carry(stage, seed, "chest", t)
    props.glow(stage, seed, 1.4)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    openk = fx.smooth(f, 10, 115)
    from mathutils import Matrix as _Mx103
    for o, mw, anchor in kept["blades"]:
        sc = max(0.02, 1.0 - 0.98 * openk)  # shrink about rim anchor: bounds stay inside iris_ring [0.92,1.18] (NEON verified)
        _a = _Mx103.Translation(anchor)
        o.matrix_world = _a @ _Mx103.Scale(sc, 4) @ _Mx103.Translation((-anchor[0], -anchor[1], -anchor[2])) @ mw
    sky = stage.scene.objects.get("s103_skydisc")
    if sky is not None:
        sky.scale = (1.0, 1.0, 1.0)
    v = _gauge_value(f)
    a = math.radians(55.0 - (3.0 - v) * (110.0 / 3.0))
    kept["needle"].location = tuple(GAUGE_AT + np.array([math.sin(a) * 0.085, -0.055, math.cos(a) * 0.085]))
    kept["needle"].rotation_euler = (0.0, a, 0.0)
    pulse = 0.5 + 0.5 * math.sin(f * 0.35)
    stage.glows(kept["alarmmat"], 0.35 + 1.1 * pulse)  # keeps pulsing, silently, after f210
    try:
        kept["alarm"].data.energy = 3.0 + 6.0 * pulse
    except Exception:
        pass
    _fpts, _fsz = [], []
    if f < 210.0:  # frost shedding from blade edges, falling in the ring plane
        for i in range(10):
            u = ((f + i * 17.0) % 90.0) / 90.0
            ang = i * 2.4
            _fpts.append((0.85 * math.cos(ang), 1.84, 1.9 + 0.85 * math.sin(ang) - 1.55 * u))
            _fsz.append(0.05)
    elif f >= 300.0:  # frost crystals disperse into vacuum like disappearing sparks
        u = (f - 300.0) / 110.0
        for i in range(10):
            ang = i * 2.4 + u * 0.8
            rr = 0.3 + 1.5 * u
            _fpts.append((rr * math.cos(ang), 1.84 - 0.35 * u, 1.9 + rr * math.sin(ang)))
            _fsz.append(0.05 * max(0.05, 1.0 - u))
    if not _fpts:
        _fpts, _fsz = [(0.0, 0.0, -60.0)], [0.001]
    props._motes(stage, "s103_frost", np.array(_fpts, float), np.array(_fsz, float), material=kept["frostmat"], round_=True)
    for i, puff in enumerate(kept["puffs"]):  # staggered smooth puffs rushing through the open ring, gone at f210
        if 150.0 <= f < 210.0:
            ui = fx.smooth(f, 150 + i * 2.0, 55)
            ang = i * 2.4
            jx = 0.08 * math.sin(i * 7.3)
            jz = 0.08 * math.sin(i * 3.1)
            sx, sz0 = 0.30 * math.cos(ang) + jx, 0.95 + 0.1 * (i % 3) + jz
            ex, ez = 0.75 * math.cos(ang + 0.5), 2.6
            puff.location = (sx + (ex - sx) * ui, 1.55 + 0.4 * ui, sz0 + (ez - sz0) * ui)
            _ps = 0.6 + 1.1 * ui
            puff.scale = (_ps, _ps, _ps)
        else:
            puff.scale = (0.001, 0.001, 0.001)
    try:
        head = props._np(stage.socket("head"))
        fog = kept["fog"]
        fog.location = tuple((head @ np.array([0.0, -0.29, 0.02, 1.0]))[:3])  # between nose and glass
        from mathutils import Matrix as _Mx
        fog.rotation_euler = tuple(_Mx(head[:3, :3].tolist()).to_euler())
        fs = (0.4 + 0.6 * (0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.4))) * fx.smooth(f, 300, 40)
        fog.scale = (max(fs, 0.001), max(fs, 0.001), max(fs, 0.001))
    except Exception:
        pass
