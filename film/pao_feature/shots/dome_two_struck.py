"""Dome-02 struck in silence across the plain: plume, dying gold, the red pulse.

S034. 20 mm extreme wide, locked off on the lunar ridge. Dome-02 glows gold across
the grey plain (Dome-04's lit flank just enters frame left, Earth at the top edge);
a flick of white sparks on its crown, a crack races, a silent plume erupts into
vacuum; gold windows gutter out one by one; the crown beacon pulses red.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import props, sky

FRAMES = 240
SET = "moon"
CUES = {"impact_flick": 2.500, "plume_erupts": 4.000, "gold_dies": 7.000, "red_pulse_begins": 9.500}
STILLS = (2.50, 4.00, 7.00, 9.50)

CAM_A = np.array([-26.0, -64.0, -28.0])
LOOK_A = np.array([25.0, 120.0, -30.0])
DOME2 = np.array([40.0, 150.0, -48.0])  # centre at plain level; crown top (40,150,0)
DOME4 = np.array([-110.0, 7.0, -48.0])  # flank just entering the left frame edge (centre ~65 deg off-axis)
IMPACT = np.array([40.0, 148.0, 1.5])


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
    return dict(at=tuple(CAM_A), look=tuple(LOOK_A), lens=20.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("top_", "rib", "glass_up", "glass_dn", "pane", "crown", "shard", "vap", "pipe", "iris", "pod", "mast", "cabinet", "dish", "plume", "hatch", "foot_wall", "ruin_", "beacon_", "crack")):
            o.hide_render = o.hide_viewport = True  # late-film dressing of the home dome site
    try:
        g = stage.kept["set"]["earth"]
        g.location = tuple(np.array(sky.way(8.0, 20.0)) * 3600.0)
        g.scale = (1.2, 1.2, 1.2)  # blue edge cropped at the top of frame
    except Exception:
        pass
    gold2 = stage.glow("s034_gold2", "#ffcf8a", 0.75, lights=False)
    gold4 = stage.glow("s034_gold4", "#ffcf8a", 0.7, lights=False)
    for nm, cen, mat in (("s034_dome2", DOME2, gold2), ("s034_dome4", DOME4, gold4)):
        shell = stage.bring(sets.made("pao_feature/sets/shell.sculta"), name=nm, at=tuple(cen), turn=0.0, size=1.0)
        for o in shell.values():
            if o.type != "MESH" or o.data is None:
                continue
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "glass" in m.name.lower():
                    o.data.materials[si] = mat
    kept["gold2"] = gold2
    # Impact spark + crack line (rebuilt per tick) + white plume cone + ghost flower balls.
    kept["spark"] = _ball(stage, "s034_spark", tuple(IMPACT), (3.0, 3.0, 3.0),
                          stage.glow("s034_sparkm", "#ffffff", 4.0, lights=False))
    kept["spark"].scale = (0.001, 0.001, 0.001)
    kept["crack"] = stage.shape("s034_crack", np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                                np.array([[0, 1, 2]]), material=stage.glow("s034_crackm", "#ffffff", 2.0, lights=False))
    kept["crack"].visible_shadow = False
    plume_mat = stage.glow("s034_plumem", "#dfeaf6", 0.55, lights=False)  # luminous vapour in vacuum light
    kept["plume_mat"] = plume_mat
    kept["plume_burst"] = fx.burst(60, 19, tuple(IMPACT), speed=4.0, up=5.0, spread=(3.0, 3.0, 1.2),
                                    size=(1.5, 4.0), life=(2.2, 3.4))  # fanning air plume as recycled motes, kept below Earth
    cone_mat = props._chalky(stage.paint("s034_conem", "#eef4fa", rough=1.0), "#eef4fa", see=0.35, soft=True)
    cone_v = [(0.0, 0.0, 0.0)] + [(math.cos(a), math.sin(a), 1.0) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    cone_t = [[0, 1 + i, 1 + (i + 1) % 12] for i in range(12)]
    pcone = stage.shape("s034_plumecone", np.array(cone_v, float), np.array(cone_t, int), material=cone_mat)
    pcone.location = tuple(IMPACT)
    pcone.rotation_euler = (0.46, 0.0, 0.0)
    pcone.visible_shadow = False
    pcone.scale = (0.001, 0.001, 0.001)
    kept["plumecone"] = pcone
    flower_mat = props._chalky(stage.paint("s034_flowerm", "#eef4fa", rough=1.0), "#eef4fa", see=0.3, soft=True)
    kept["flower"] = []
    for i, off in enumerate(((0.0, -2.0, 9.0), (-4.0, -3.0, 7.0), (4.0, -2.0, 8.0), (-2.0, -5.0, 6.0))):
        b = _ball(stage, "s034_flower%d" % i, tuple(IMPACT + np.array(off)), (4.5, 3.5, 2.8), flower_mat)
        b.scale = (0.001, 0.001, 0.001)
        kept["flower"].append(b)
    # Red crown beacon + its wash on the dust.
    kept["beacon"] = _ball(stage, "s034_beacon", tuple(IMPACT + np.array([0.0, 0.0, 0.8])), (1.4, 1.4, 1.4),
                           stage.glow("s034_beaconm", "#ff2a1a", 0.0, lights=False))
    kept["beacon_mat"] = kept["beacon"].data.materials[0]
    kept["beacon_lamp"] = stage.lamp(at=tuple(IMPACT + np.array([0.0, -4.0, 3.0])), strength=0, colour="#ff2a1a", size=2.0, name="s034_beaconlamp")
    # Drifting dust in the foreground (recycled motes).
    kept["dust"] = fx.burst(50, 19, (-10.0, -30.0, -44.0), speed=0.5, up=0.1, spread=(25.0, 18.0, 2.0),
                             size=(0.08, 0.28), life=(3.0, 5.0))
    kept["dust_mat"] = props._chalky(stage.paint("s034_dustm", "#8a857a", rough=1.0), "#8a857a", see=0.45, soft=True)  # dimmer foreground motes


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Impact flick at f48, crack racing f60-119 down the camera-facing meridian.
    kept["spark"].scale = (max(0.001, mf.bump(f, 50, 14) * 1.8),) * 3  # peak f57: flick reads at the f60 cue still
    ck = fx.smooth(f, 56, 63)
    if ck > 0.01:
        az0 = math.atan2(CAM_A[0] - DOME2[0], CAM_A[1] - DOME2[1])
        n = max(2, int(ck * 12))
        pts = []
        for i in range(n + 1):
            s = i / 12.0
            el = math.radians(86.0 - 52.0 * s)
            az = az0 + 0.35 * s
            d = np.array([math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)])
            pts.append(tuple(DOME2 + d * 49.2))  # sphere centre at plain level (40,150,-48)
        cs, ts = props._tube(pts, 0.55, around=6)
        stage.shape("s034_crack", cs, ts, material=stage.glow("s034_crackm", "#ffffff", 2.0, lights=False))
    # Silent plume erupts f96+ as a fanning ghost flower of recycled motes (no gravity in vacuum).
    pk = fx.smooth(f, 88, 20)  # plume already fanning at the f96 cue
    kept["plumecone"].scale = (max(0.001, 2.0 + 13.0 * pk), max(0.001, 2.0 + 13.0 * pk), max(0.001, 4.0 + 13.0 * pk))  # fan stays below Earth's limb
    fk = fx.smooth(f, 140, 90)  # ghost-flower head persists and spreads
    for i, b in enumerate(kept["flower"]):
        s = max(0.001, fk * (0.85 + 0.12 * i))
        b.scale = (s, s, s)
    if t >= 4.0:
        dtp = (t - 4.0) % 3.4
        places, there = fx.fly(kept["plume_burst"], dtp, pull=0.0, floor=-10.0)
        if np.any(there):
            thing = props._motes(stage, "s034_plume", places[there], fx.fade(kept["plume_burst"], dtp)[there] * pk,
                                 material=kept["plume_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s034_plume", np.zeros((3, 3)) + np.array([0.0, 0.0, -200.0]),
                                np.array([[0, 1, 2]]), material=kept["plume_mat"])
            stage.hide(thing, True)
    # Gold windows gutter and drop out one by one (stepped losses) f120-191.
    gk = (1.0 - fx.smooth(f, 120, 71)) * (1.0 - 0.3 * fx.smooth(f, 140, 10) - 0.3 * fx.smooth(f, 165, 10) - 0.35 * fx.smooth(f, 190, 12))
    flick = 0.8 + 0.2 * math.sin(f * 1.7) * math.sin(f * 0.43)
    stage.glows(kept["gold2"], 0.75 * max(0.04, gk) * flick)
    # Red beacon pulses bright and regular from f192.
    pulse = max(0.0, math.sin(2 * math.pi * t / 1.0 - math.pi / 2)) ** 2 * fx.smooth(f, 192, 20)  # peaks at t=9.5s (f228 cue)
    stage.glows(kept["beacon_mat"], 6.0 * pulse)
    kept["beacon_lamp"].data.energy = 120.0 * pulse
    # Dust drifting (recycled).
    dt = t % 5.0
    places, there = fx.fly(kept["dust"], dt, pull=-0.01, floor=-47.5)
    if np.any(there):
        thing = props._motes(stage, "s034_dust", places[there], fx.fade(kept["dust"], dt)[there],
                             material=kept["dust_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s034_dust", np.zeros((3, 3)) + np.array([0.0, 0.0, -200.0]),
                            np.array([[0, 1, 2]]), material=kept["dust_mat"])
        stage.hide(thing, True)
