"""Months in one move: the dome starves quietly around a walking camera.

S039. 28 mm, one continuous lateral track along the terrace path past gardens,
river and playground. Green light dims to pale slate, gardens grey, the river
shrinks to wet mud and fallen reeds, bamboo yellows to bone and sheds its
leaves; at the picnic bank Pao empties his last bowl and ties a faded ribbon
to the keeper bell post. The bell swings once.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain
from .pebble_seed_jars import _box

FRAMES = 510
SET = "dome"
CUES = {"green_to_slate": 2.000, "river_retreats": 7.000, "bamboo_turns": 12.500, "bowl_empty": 15.500, "ribbon_tied": 21.000}
STILLS = (2.00, 7.00, 12.50, 15.50, 21.00)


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


CAM_A = np.array([-4.0, -17.0, 3.4])  # south valley path, raised over the ramp deck to the gardens
CAM_B = np.array([17.0, -16.2, 2.4])
PAO_AT = (8.6, -5.2, _g(8.6, -5.2))  # picnic bank on the river's south bank, north of the path
BELL_AT = np.array([9.9, -4.8])


def camera(t):
    """One continuous lateral track east; late in the move the look pans back to Pao."""
    k = fx.smooth(t, 0.0, 21.25)
    at = CAM_A * (1.0 - k) + CAM_B * k
    inw = fx.smooth(t * 24.0, 300, 110)  # curve inward f300-410 to ~4 m from Pao at the bank
    at = at * (1.0 - inw) + np.array([12.0, -7.8, 1.9]) * inw
    look_track = at + np.array([2.0, 15.0, -2.2])  # pitched down: river foreground, ramp mid, gardens/trunk behind
    k2 = fx.smooth(t * 24.0, 300, 120)
    look = look_track * (1.0 - k2) + np.array([9.2, -5.2, 1.0]) * k2
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.4)


def _lerp_mat(stage, name, hexcol):
    return stage.paint(name, hexcol, rough=0.9)


def _set_base(mat, rgb):
    try:
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = tuple(rgb) + (1.0,)
    except Exception:
        pass


def dress(stage):
    kept = stage.kept
    stage.sky("#7d8aa0", 0.9)  # pale slate dome light
    stage.sun(at=(0.35, -0.25, 0.85), strength=2.6, colour="#cfe8b8", soft=1.6, name="s039_sun")  # genuinely green at f0
    _bark = stage.paint("s039_bark", "#5a5148", rough=0.95)
    _silt = stage.paint("s039_silt", "#7a7668", rough=1.0)
    kept["grove_yellow"] = _lerp_mat(stage, "s039_grovey", "#9aa04e")
    kept["grove_bone"] = _lerp_mat(stage, "s039_groveb", "#8a9478")
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("bridge", "tree_vines", "hero_stalk", "bamboo")):
            o.hide_render = o.hide_viewport = True
        if o.type == "MESH" and o.data is not None:
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "tree_bark" in m.name:
                    o.data.materials[si] = _bark
                elif m is not None and "dome_silt" in m.name:
                    o.data.materials[si] = _silt
                elif m is not None and "grove_bone" in m.name:
                    o.data.materials[si] = kept["grove_yellow"]
                elif m is not None and "grove_grey" in m.name:
                    o.data.materials[si] = kept["grove_bone"]
    # Garden beds with crop rows (grey in tick).
    kept["crop_mat"] = _lerp_mat(stage, "s039_crop", "#5da34e")
    soil_mat = stage.paint("s039_soil", "#6a5c48", rough=1.0)
    for i, (gx, gy) in enumerate(((-8.0, -4.0), (-2.0, -3.0), (4.0, -4.5))):
        gz = _g(gx, gy)
        _box(stage, "s039_bed%d" % i, np.array([gx, gy, gz + 0.18]), (4.2, 1.3, 0.36), soil_mat)
        for j in range(6):
            _ball(stage, "s039_crop%d_%d" % (i, j), (gx - 1.7 + 0.68 * j, gy, gz + 0.45), (0.26, 0.26, 0.20), kept["crop_mat"])
    # Own bamboo row on the north side of the path (the set grove is west/behind the track start).
    for i in range(10):
        bx = 1.5 + 0.9 * i + 0.30 * math.sin(i * 2.7)  # jittered spacing, varied lean/height: a row, not a fence
        bz0 = _g(bx, -3.5)
        lean = 0.35 * math.sin(i * 1.9)
        hh = 3.9 + 0.8 * abs(math.sin(i * 1.3))
        cs, ts = props._tube([(bx, -3.5, bz0), (bx + lean, -3.5, bz0 + hh)], 0.055, around=7)
        stage.shape("s039_bam%d" % i, cs, ts, material=kept["grove_yellow"])
    # Sensor lamps along the path (click down one by one in tick).
    kept["sensors"] = []
    post_mat = stage.paint("s039_postm", "#4c5258", rough=0.5, metal=0.7)
    for i, sx in enumerate((-9.0, -3.0, 3.0)):
        sz = _g(sx, -12.5)
        cs, ts = props._tube([(sx, -12.5, sz), (sx, -12.5, sz + 1.1)], 0.045, around=8)
        stage.shape("s039_sensorpost%d" % i, cs, ts, material=post_mat)
        em = stage.glow("s039_sensorm%d" % i, "#bfe3c8", 1.6, lights=False)
        _ball(stage, "s039_sensor%d" % i, (sx, -12.5, sz + 1.18), (0.09, 0.09, 0.09), em)
        kept["sensors"].append(em)
    # River strip (shrinks in tick) + mud + waterline rings + falling reeds.
    xs = np.linspace(-12.0, 10.0, 19)
    verts = []
    for yy in (-12.4, -10.6):  # south of the ramp deck: the shrinking river passes in the foreground
        for xx in xs:
            verts.append((float(xx), yy, _g(float(xx), yy) + 0.07))
    tris = []
    for i in range(len(xs) - 1):
        tris.append([i, i + 1, i + 19]); tris.append([i + 1, i + 20, i + 19])
    river = stage.shape("s039_river", np.array(verts, float), np.array(tris, int),
                        material=stage.glow("s039_riverm", "#9fb8d8", 0.3, lights=False))
    river.visible_shadow = False
    kept["river"] = river
    mud = stage.shape("s039_mud", np.array(verts, float), np.array(tris, int),
                      material=stage.paint("s039_mudm", "#4c4238", rough=0.55))
    mud.location = (0.0, 0.0, -0.05)
    mud.visible_shadow = False
    kept["mud"] = mud
    ring_mat = stage.paint("s039_ringm", "#8a8478", rough=0.9)
    kept["rings"] = []
    for i, rx in enumerate((-2.0, 3.0)):
        pts = [(rx + 2.4 * math.cos(a), -11.5 + 0.85 * math.sin(a), _g(rx + 2.4 * math.cos(a), -11.5 + 0.85 * math.sin(a)) + 0.06)
               for a in np.linspace(0, 2 * math.pi, 17)]
        cs, ts = props._tube(pts, 0.05, around=6)
        r = stage.shape("s039_ring%d" % i, cs, ts, material=ring_mat)
        r.visible_shadow = False
        r.scale = (0.001, 0.001, 0.001)
        kept["rings"].append(r)
    reed_mat = stage.paint("s039_reedm", "#7a8a58", rough=1.0)
    kept["reeds"] = []
    for i in range(8):
        rx = -5.0 + 1.5 * i
        rz = _g(rx, -12.6)
        reed = stage.shape("s039_reed%d" % i, np.array([(0.035 * math.cos(a), 0.035 * math.sin(a), z) for z in (0.0, 0.9) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)], float),
                           np.array([[j, (j + 1) % 6, j + 6] for j in range(6)] + [[(j + 1) % 6, (j + 1) % 6 + 6, j + 6] for j in range(6)]), material=reed_mat)
        reed.location = (rx, -12.6, rz)
        kept["reeds"].append(reed)
    # Falling leaves from the yellowing grove edge (recycled motes).
    kept["leaves"] = fx.burst(40, 19, (5.0, -3.5, 3.2), speed=0.25, up=-0.3, spread=(4.5, 1.0, 1.2),
                               size=(0.04, 0.10), life=(1.6, 3.0))
    kept["leaf_mat"] = _lerp_mat(stage, "s039_leafm", "#a8a45e")
    # Playground: swing frame + slide, grey and still.
    pg_mat = stage.paint("s039_pgmet", "#6a7076", rough=0.5, metal=0.7)
    for i, px in enumerate((-6.8, -4.4)):
        cs, ts = props._tube([(px, -13.5, _g(px, -13.5)), (px, -13.5, _g(px, -13.5) + 1.7)], 0.05, around=8)
        stage.shape("s039_swingpost%d" % i, cs, ts, material=pg_mat)
    cs, ts = props._tube([(-6.8, -13.5, _g(-6.8, -13.5) + 1.7), (-4.4, -13.5, _g(-4.4, -13.5) + 1.7)], 0.05, around=8)
    stage.shape("s039_swingbar", cs, ts, material=pg_mat)
    swing = _box(stage, "s039_swingseat", np.array([0.0, 0.0, 0.0]), (0.55, 0.3, 0.06), stage.paint("s039_swingm", "#8a6a4a", rough=0.8))  # built at origin: tick sways it
    swing.location = (-5.6, -13.5, _g(-5.6, -13.5) + 0.55)
    kept["swing"] = swing
    _box(stage, "s039_slide", np.array([-3.2, -13.7, _g(-3.2, -13.7) + 0.55]), (1.8, 0.45, 0.08), stage.paint("s039_slidem", "#7a8894", rough=0.4, metal=0.6))
    # Picnic bank: stone, bowl, crumb, bell post + bell + ribbon.
    bz = _g(9.3, -5.0)
    _box(stage, "s039_stone", np.array([9.3, -5.0, bz + 0.22]), (0.7, 0.55, 0.44), stage.paint("s039_stonem", "#8a857a", rough=0.95))
    bowl = _ball(stage, "s039_bowl", (9.3, -5.0, bz + 0.52), (0.24, 0.24, 0.13), stage.paint("s039_bowlm", "#d8d2c4", rough=0.6))
    kept["bowl"] = bowl
    kept["bowl_home"] = np.array([9.3, -5.0, bz + 0.52])
    crumb = _ball(stage, "s039_crumb", (9.3, -5.0, bz + 0.62), (0.045, 0.045, 0.035), stage.paint("s039_crumbm", "#c8a86a", rough=1.0))
    crumb.scale = (0.001, 0.001, 0.001)
    kept["crumb"] = crumb
    brass = stage.paint("s039_brass", "#b08d3e", rough=0.35, metal=0.85)
    gz2 = _g(float(BELL_AT[0]), float(BELL_AT[1]))
    cs, ts = props._tube([(float(BELL_AT[0]), float(BELL_AT[1]), gz2), (float(BELL_AT[0]), float(BELL_AT[1]), gz2 + 1.15)], 0.05, around=8)
    stage.shape("s039_bellpost", cs, ts, material=brass)
    cs, ts = props._tube([(float(BELL_AT[0]) - 0.28, float(BELL_AT[1]), gz2 + 1.08), (float(BELL_AT[0]) + 0.28, float(BELL_AT[1]), gz2 + 1.08)], 0.035, around=8)
    stage.shape("s039_bellbar", cs, ts, material=brass)
    bell = stage.shape("s039_bell", np.array([(0.16 * math.cos(a), 0.16 * math.sin(a), z) for z in (0.0, 0.18) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(0, 0, 0.26)], float),
                       np.array([[i, (i + 1) % 10, i + 10] for i in range(10)] + [[(i + 1) % 10, (i + 1) % 10 + 10, i + 10] for i in range(10)] + [[i + 10, (i + 1) % 10 + 10, 20] for i in range(10)]), material=brass)
    bell.location = (float(BELL_AT[0]), float(BELL_AT[1]), gz2 + 0.78)
    kept["bell"] = bell
    ribbon = stage.shape("s039_ribbon", np.array([(0.10 * math.cos(a), 0.10 * math.sin(a), z) for z in (-0.05, 0.05) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], float),
                         np.array([[i, (i + 1) % 12, i + 12] for i in range(12)] + [[(i + 1) % 12, (i + 1) % 12 + 12, i + 12] for i in range(12)]),
                         material=stage.paint("s039_ribbonm", "#b45a4a", rough=1.0))
    ribbon.location = (float(BELL_AT[0]), float(BELL_AT[1]), gz2 + 1.02)
    ribbon.scale = (0.001, 0.001, 0.001)
    kept["ribbon"] = ribbon


def act(t):
    """Pao checks his bowl, tips the last crumb out, then ties the ribbon to the bell post."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=39), at=PAO_AT, heading=82.0)
    check = fx.smooth(f, 300, 30) * (1.0 - fx.smooth(f, 395, 25))
    if check > 0.01:
        pose["arm_r"] = mf.arm(42.0 * check + 6.0, 30.0 * check + 8.0, 16.0, 14.0)
        pose["head_nod"] = pose.get("head_nod", 0.0) + 22.0 * check  # looking down into the bowl
        pose["crouch"] = pose.get("crouch", 0.0) + 10.0 * check
    tie = fx.smooth(f, 408, 40) * (1.0 - fx.smooth(f, 480, 24))
    if tie > 0.01:
        pose["arm_r"] = mf.arm(68.0 * tie + 8.0, 26.0 * tie + 8.0, 18.0, 14.0)  # paw up at the post
        pose["arm_l"] = mf.arm(40.0 * tie + 6.0, 30.0 * tie + 8.0, 16.0, 14.0)
        pose["head_nod"] = pose.get("head_nod", 0.0) - 14.0 * tie
    pose["mouth"] = 0.3 * fx.smooth(f, 500, 8)  # the faintest almost-smile at the tink
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Light dims green-to-slate across the whole shot.
    sun = stage.thing("s039_sun")
    dk = fx.smooth(f, 0, 480)
    if sun is not None:
        sun.data.energy = 2.6 * (1.0 - 0.65 * dk)
        c = sun.data.color
        c[0] = 0.72 * (1.0 - dk) + 0.62 * dk
        c[1] = 1.0 * (1.0 - dk) + 0.70 * dk
        c[2] = 0.68 * (1.0 - dk) + 0.80 * dk
    try:
        domeset.lantern(stage, 0.25, swing=1.5 * math.sin(2 * math.pi * t / 6.0))
    except Exception:
        pass
    # Gardens grey f0-191; sensor lamps click down one by one f60-180.
    gk = fx.smooth(f, 0, 191)
    green = (0.36, 0.64, 0.30)
    grey = (0.54, 0.55, 0.52)
    _set_base(kept["crop_mat"], tuple(green[i] * (1 - gk) + grey[i] * gk for i in range(3)))
    for i, em in enumerate(kept["sensors"]):
        stage.glows(em, 1.6 * (1.0 - fx.smooth(f, 60 + 60 * i, 10)))
    # River shrinks into its bed f96-191: waterline rings appear, mud shows, reeds fall.
    rk = fx.smooth(f, 96, 95)
    kept["river"].scale = (1.0, max(0.15, 1.0 - 0.85 * rk), 1.0)
    kept["river"].location = (0.0, -11.5 * 0.85 * rk, -0.12 * rk)
    for i, r in enumerate(kept["rings"]):
        s = max(0.001, fx.smooth(f, 120 + 30 * i, 30))
        r.scale = (s, s, s)
    for i, reed in enumerate(kept["reeds"]):
        reed.rotation_euler = (1.25 * fx.smooth(f, 150 + 4 * i, 30), 0.0, 0.0)
    # Bamboo yellows to bone f192-299, leaves drifting down.
    bk = fx.smooth(f, 192, 107)
    _set_base(kept["grove_yellow"], tuple((0.60, 0.63, 0.31)[i] * (1 - bk) + (0.78, 0.80, 0.75)[i] * bk for i in range(3)))
    _set_base(kept["grove_bone"], tuple((0.54, 0.58, 0.47)[i] * (1 - bk) + (0.84, 0.85, 0.82)[i] * bk for i in range(3)))
    _set_base(kept["leaf_mat"], tuple((0.66, 0.64, 0.37)[i] * (1 - bk) + (0.80, 0.80, 0.72)[i] * bk for i in range(3)))
    if t >= 192 / 24.0:
        dtl = (t - 192 / 24.0) % 3.0
        places, there = fx.fly(kept["leaves"], dtl, pull=fx.EARTH, floor=0.4)
        if np.any(there):
            thing = props._motes(stage, "s039_leaves", places[there], fx.fade(kept["leaves"], dtl)[there] * bk,
                                 material=kept["leaf_mat"], round_=True)
            stage.hide(thing, False)
    # The swing barely stirs (months, no wind).
    kept["swing"].rotation_euler = (0.0, 0.0, 0.03 * math.sin(2 * math.pi * t / 4.5))
    # Bowl tips f340-372; the single crumb falls out at the cue.
    bowl = kept["bowl"]
    tipk = fx.smooth(f, 340, 32)
    bowl.rotation_euler = (2.4 * tipk, 0.0, 0.2 * tipk)  # tips upside down (X axis, not a Z spin)
    bowl.location = tuple(kept["bowl_home"] + np.array([0.35 * tipk, 0.0, 0.10 * tipk]))  # lifted to the stone's east edge as it tips
    crumb = kept["crumb"]
    if f >= 366:
        ck2 = min(1.0, (f - 366) / 16.0)  # crumb already falling on the f372 cue
        crumb.location = (9.62 + 0.33 * ck2, -5.15 - 0.20 * ck2, kept["bowl_home"][2] - 0.10 - 0.37 * ck2 * ck2)  # falls in clear air east of the stone, camera side
        crumb.scale = (1.0, 1.0, 1.0)
    # Ribbon wraps the post f408-470; the bell swings once with a decaying arc.
    rbk = fx.smooth(f, 408, 62)
    kept["ribbon"].scale = (max(0.001, rbk), max(0.001, rbk), max(0.001, rbk))
    if f >= 408:
        bell = kept["bell"]
        bell.rotation_euler = (0.55 * math.exp(-(f - 408) / 42.0) * math.sin((f - 408) * 0.55), 0.0, 0.0)
