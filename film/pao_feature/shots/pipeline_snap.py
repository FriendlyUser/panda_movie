"""The lifeline snaps: needles climb, frost creeps, the shutter slams home.

S035. 35 mm medium inside Dome-04's service gallery along the wall: the thick
pipeline enters through a heavy collar, pressure needles climb into red, frost
creeps along the metal; outside the porthole the pipeline snaps in a plume of
frost crystals; alarms strobe, the red shutter drops shuddering, then slams home
and the nearest needle falls to zero. Pao watches from the gallery floor.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import dome_terrain as terrain
from .pebble_seed_jars import _box

FRAMES = 180
SET = "dome"
CUES = {"pressure_climbs": 0.750, "pipe_snaps": 3.000, "shutter_drops": 5.500, "shutter_slams": 7.250}
STILLS = (0.75, 3.00, 5.50, 7.25)


def _g(x, y):
    return float(terrain.ground(x, y))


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


CAM_A = np.array([5.0, 9.0, 2.0])  # north gallery at y=14.2, clear of the trunk root flare (radius ~8 m)
LOOK_A = np.array([0.5, 13.8, 1.2])  # low axis: Pao foreground in frame, tilt-up brings the shutter in
PAO_AT = (1.2, 12.2, _g(1.2, 12.2))


def camera(t):
    """Slight handheld tension, tilting up from the needles to the shutter."""
    f = t * 24.0
    at = CAM_A + np.array([0.035 * math.sin(t * 1.7), 0.03 * math.sin(t * 2.3 + 1.0), 0.025 * math.sin(t * 2.9)])
    look = LOOK_A + np.array([0.0, 0.0, 0.55 * fx.smooth(f, 84, 90)])
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#16202e", 0.8)
    stage.sun(at=(0.3, -0.3, 0.8), strength=0.7, colour="#8fb4ff", soft=1.5, name="s035_sun")
    conc = stage.paint("s035_conc", "#6a6e72", rough=0.95)
    slate = stage.paint("s035_slate", "#565a5e", rough=1.0)
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("bridge", "tree_vines", "hero_stalk", "bamboo")):
            o.hide_render = o.hide_viewport = True
        if o.type == "MESH" and o.data is not None:
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "dome_silt" in m.name:
                    o.data.materials[si] = slate
    # Gallery wall (segments around the porthole hole at (-1.75, 6.2, 2.1)).
    _box(stage, "s035_wallL", np.array([-3.45, 14.2, 2.0]), (2.1, 0.6, 4.2), conc)
    _box(stage, "s035_wallR", np.array([2.7, 14.2, 2.0]), (7.6, 0.6, 4.2), conc)
    _box(stage, "s035_wallB", np.array([-1.75, 14.2, 0.8]), (1.3, 0.6, 1.6), conc)
    _box(stage, "s035_wallT", np.array([-1.75, 14.2, 3.35]), (1.3, 0.6, 1.5), conc)
    steel = stage.paint("s035_steel", "#8a929c", rough=0.35, metal=0.85)
    darksteel = stage.paint("s035_darksteel", "#4a4f55", rough=0.5, metal=0.8)
    # Porthole ring + glass (frost splats appear on it at the snap).
    ring = [( -1.75 + 0.55 * math.cos(a), 13.88, 2.1 + 0.55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)]
    cs, ts = props._tube(ring, 0.09, around=8)
    stage.shape("s035_portring", cs, ts, material=darksteel)
    glass = stage.shape("s035_portglass", np.array([(0.5 * math.cos(a), 0.0, 0.5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)] + [(0, 0, 0)], float),
                        np.array([[14, i, (i + 1) % 14] for i in range(14)]),
                        material=stage.glass("s035_portm", "#9fc4e8", kind="thin"))  # transparent: the snap outside reads through it
    glass.location = (-1.75, 14.05, 2.1)
    glass.visible_shadow = False
    kept["splats"] = []
    splat_mat = props._chalky(stage.paint("s035_splatm", "#eef6ff", rough=1.0), "#eef6ff", see=0.45, soft=True)
    for i, (sx, sz, sr) in enumerate(((-1.95, 2.3, 0.18), (-1.45, 1.95, 0.13), (-1.8, 2.4, 0.10))):  # splats fit inside the ring
        sp = _ball(stage, "s035_splat%d" % i, (sx, 13.82, sz), (sr, 0.03, sr * 0.8), splat_mat)
        sp.scale = (0.001, 0.001, 0.001)
        kept["splats"].append(sp)
    # Outside the porthole: dark backing + the silver pipeline to Dome-03, snapping at x=0.8.
    _box(stage, "s035_outback", np.array([0.5, 18.5, 2.0]), (14.0, 0.4, 6.0), stage.paint("s035_outm", "#2c3138", rough=1.0))
    cs, ts = props._tube([(-7.5, 15.8, 2.1), (-4.35, 15.8, 2.1)], 0.30, around=10)  # snap point on the porthole sightline
    stage.shape("s035_outpipeA", cs, ts, material=steel)
    cs, ts = props._tube([(0.0, 0.0, 0.0), (5.2, 0.1, 0.0)], 0.30, around=10)
    outb = stage.shape("s035_outpipeB", cs, ts, material=steel)
    outb.location = (-3.85, 15.8, 2.1)
    kept["outpipeB"] = outb
    kept["snapburst"] = fx.burst(46, 19, (-4.1, 15.8, 2.1), speed=2.5, up=1.2, spread=(1.2, 0.6, 1.2),
                                  size=(0.10, 0.30), life=(1.2, 2.4))  # bigger frost crystals read through the porthole glass
    stage.lamp(at=(-4.1, 17.5, 3.5), strength=20, colour="#cfe0f2", size=0.8, name="s035_outlamp")  # lit exterior for the snap
    kept["snap_mat"] = props._chalky(stage.paint("s035_snapm", "#eef6ff", rough=1.0), "#eef6ff", see=0.5, soft=True)
    # Inside pipeline: stub through the collar + main run along the wall (flexes in tick).
    cs, ts = props._tube([(0.9, 15.2, 2.2), (0.9, 13.55, 2.2)], 0.34, around=12)
    stage.shape("s035_stub", cs, ts, material=steel)
    cs, ts = props._tube([(0.0, 0.0, 0.0), (4.9, 0.0, 0.0)], 0.34, around=12)
    main = stage.shape("s035_mainpipe", cs, ts, material=steel)
    main.location = (0.9, 13.55, 2.2)
    kept["mainpipe"] = main
    _ball(stage, "s035_elbow", (0.9, 13.55, 2.2), (0.40, 0.40, 0.40), darksteel)
    collar = [(0.9 + 0.55 * math.cos(a), 14.0, 2.2 + 0.55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)]
    cs, ts = props._tube(collar, 0.12, around=8)
    stage.shape("s035_collar", cs, ts, material=darksteel)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 6, endpoint=False)):
        _box(stage, "s035_bolt%d" % i, np.array([0.9 + 0.55 * math.cos(a), 13.82, 2.2 + 0.55 * math.sin(a)]), (0.09, 0.09, 0.09), steel)
    # Pressure needles on the pipe flank.
    kept["needles"] = []
    face_mat = stage.paint("s035_facem", "#e8e4da", rough=0.6)
    for i, gx in enumerate((2.2, 3.4)):
        disc = stage.shape("s035_gauge%d" % i, np.array([(0.20 * math.cos(a), 0.0, 0.20 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)] + [(0, -0.05, 0)], float),
                           np.array([[16, j, (j + 1) % 16] for j in range(16)]), material=face_mat)
        disc.location = (gx, 13.12, 2.45)
        needle_m = stage.paint("s035_needlem", "#c23a28", rough=0.5)
        _bez = [(gx + 0.21 * math.cos(a), 13.10, 2.45 + 0.21 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)]
        _cs2, _ts2 = props._tube(_bez, 0.028, around=6)
        stage.shape("s035_bezel%d" % i, _cs2, _ts2, material=darksteel)
        _arc = [(gx + 0.155 * math.cos(a), 13.06, 2.45 + 0.155 * math.sin(a)) for a in np.linspace(0.35, 1.25, 7)]  # red zone arc
        _cs3, _ts3 = props._tube(_arc, 0.022, around=6)
        stage.shape("s035_redarc%d" % i, _cs3, _ts3, material=stage.paint("s035_redzonem", "#c23a28", rough=0.6))
        nd = stage.shape("s035_needle%d" % i, np.array([[-0.015, 0, -0.04], [0.015, 0, -0.04], [0.009, 0, 0.17], [-0.009, 0, 0.17]], float),
                         np.array([[0, 1, 2], [0, 2, 3]]), material=needle_m)
        nd.location = (gx, 13.02, 2.45)
        nd.visible_shadow = False
        kept["needles"].append(nd)
    # Creeping frost fingers along the pipe top.
    frost_mat = props._chalky(stage.paint("s035_frostm", "#eef6ff", rough=1.0), "#eef6ff", see=0.5, soft=True)
    kept["frosts"] = []
    for i, fx_ in enumerate((1.6, 2.4, 3.2, 4.0, 4.8)):
        fb = _ball(stage, "s035_frost%d" % i, (fx_, 13.55, 2.52), (0.5, 0.30, 0.18), frost_mat)
        fb.scale = (0.001, 0.001, 0.001)
        kept["frosts"].append(fb)
    # Red emergency shutter + housing + alarm strip/lamp.
    _box(stage, "s035_housing", np.array([0.9, 13.85, 3.80]), (2.6, 0.5, 0.5), darksteel)
    shutter = _box(stage, "s035_shutter", np.array([0.0, 0.0, 0.0]), (2.4, 0.16, 1.7),
                   stage.paint("s035_shutterm", "#a83226", rough=0.7))  # built at origin: tick places it
    shutter.location = (0.9, 13.78, 3.55)
    kept["shutter"] = shutter
    kept["alarm_mat"] = stage.glow("s035_alarmm", "#ff3a28", 0.0, lights=False)
    strip = stage.shape("s035_alarmstrip", np.array([[-1.1, 0, -0.07], [1.1, 0, -0.07], [1.1, 0, 0.07], [-1.1, 0, 0.07]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=kept["alarm_mat"])
    strip.location = (0.9, 13.62, 3.55)
    strip.visible_shadow = False
    kept["alarm_lamp"] = stage.lamp(at=(0.9, 12.4, 3.1), strength=0, colour="#ff3a28", size=0.6, name="s035_alarm")
    kept["work_lamp"] = stage.lamp(at=(2.5, 12.3, 3.6), strength=30, colour="#ffd9a8", size=0.5, name="s035_work")
    stage.lamp(at=(5.0, 6.0, 3.0), strength=9, colour="#ffd9a8", size=0.6, name="s035_fill")
    kept["dustsift"] = fx.burst(30, 19, (0.9, 13.7, 3.9), speed=0.25, up=-0.2, spread=(0.9, 0.25, 0.2),
                                 size=(0.02, 0.05), life=(1.2, 2.4))
    kept["dust_mat"] = props._chalky(stage.paint("s035_dustm", "#cbbfa8", rough=1.0), "#cbbfa8", see=0.5, soft=True)


def act(t):
    """Pao watches the needles climb, flinches at the bang, covers his ears at the alarms."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=35), at=PAO_AT, heading=168.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 16.0  # watching the pipe/shutter above
    flinch = mf.bump(f, 68, 14) + mf.bump(f, 148, 12)  # bang f72, slam f155 (bump peaks +4..6f)
    if flinch > 0.01:
        pose["crouch"] = pose.get("crouch", 0.0) + 18.0 * flinch
        pose["head_nod"] = pose.get("head_nod", 0.0) + 20.0 * flinch
    cover = fx.smooth(f, 84, 16) * (1.0 - fx.smooth(f, 150, 24))
    if cover > 0.01:
        pose["arm_l"] = mf.arm(95.0 * cover, 55.0 * cover + 10.0, 30.0, 20.0)
        pose["arm_r"] = mf.arm(95.0 * cover, 55.0 * cover + 10.0, 30.0, 20.0)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Pipe flexes under climbing pressure f0-35, then the snap releases it.
    kept["mainpipe"].rotation_euler = (0.0, 0.0, 0.004 * math.sin(f * 0.5) * fx.smooth(f, 0, 35) * (1.0 - fx.smooth(f, 36, 8)))
    # Outside pipe snaps at f36: far segment droops, frost plume sprays, splats hit the glass.
    kept["outpipeB"].rotation_euler = (0.10 * fx.smooth(f, 36, 12), -0.16 * fx.smooth(f, 36, 12), 0.0)
    if t >= 36 / 24.0:
        dtp = (t - 36 / 24.0) % 2.4
        places, there = fx.fly(kept["snapburst"], dtp, pull=0.0, floor=1.2)  # vacuum drift: plume hangs in the porthole view
        if np.any(there):
            thing = props._motes(stage, "s035_snap", places[there], fx.fade(kept["snapburst"], dtp)[there] * (1.0 - 0.7 * fx.smooth(f, 132, 40)),
                                 material=kept["snap_mat"], round_=True)
            stage.hide(thing, False)
    for i, sp in enumerate(kept["splats"]):
        s = max(0.001, fx.smooth(f, 38 + 3 * i, 10))
        sp.scale = (s, 1.0, s)
    # Frost creeps along the metal f0-83.
    for i, fb in enumerate(kept["frosts"]):
        s = max(0.001, fx.smooth(f, 8 + 13 * i, 30))
        fb.scale = (s, s, s)
    # Needles climb into red f0-35, hold, drop to zero after the slam (nearest first).
    climb = fx.smooth(f, 0, 35)
    for i, nd in enumerate(kept["needles"]):
        drop = fx.smooth(f, 132 + 8 * i, 16)
        ang = -2.05 + 2.75 * climb * (1.0 - drop)
        nd.rotation_euler = (0.0, ang, 0.0)
    # Shutter: shuddering half-drop f84-131, slam home f132-155.
    drop = fx.smooth(f, 84, 47)
    slam = fx.smooth(f, 132, 20)
    shudder = 0.035 * math.sin(f * 1.9) * drop * (1.0 - slam)
    kept["shutter"].location = (0.9, 13.78 + 0.0, 3.55 - 0.65 * drop - 0.75 * slam + shudder)
    # Alarm strobe + sifting dust from f84.
    alarm_on = fx.smooth(f, 84, 8)
    strobe = alarm_on * (0.55 + 0.45 * math.sin(f * 0.85))
    stage.glows(kept["alarm_mat"], 3.0 * strobe)
    kept["alarm_lamp"].data.energy = 150.0 * strobe
    kept["work_lamp"].data.energy = 30.0 * (1.0 - 0.7 * fx.smooth(f, 132, 20))  # work light dies back on the slam
    if t >= 84 / 24.0:
        dtd = (t - 84 / 24.0) % 2.4
        places, there = fx.fly(kept["dustsift"], dtd, pull=fx.EARTH, floor=2.6)
        if np.any(there):
            thing = props._motes(stage, "s035_dust", places[there], fx.fade(kept["dustsift"], dtd)[there] * (1.0 - fx.smooth(f, 150, 24)),
                                 material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
