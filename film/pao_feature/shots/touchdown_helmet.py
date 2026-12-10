"""Touchdown: the first boot prints on the Moon.

S024. 28 mm wide and low in the regolith: the ramp descending from frame left, the
towering half-built steel frame of Sanctuary Dome-04 at frame right, Earth a blue disc
upper right. Landing pads bite and ballistic dust falls fast in vacuum; the ramp lowers
silently spilling gold light; Pao appears in his bubble helmet, steps out, looks up
and up at the frame and Earth, lifts a paw toward it, and steps down into the dust.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from .pebble_seed_jars import _box

FRAMES = 540
SET = "moon"
CUES = {"pads_bite": 0.500, "ramp_lowers": 3.750, "pao_at_hatch": 7.500, "dome_frame": 12.000, "earth_overhead": 16.000}
STILLS = (0.50, 3.75, 7.50, 12.00, 16.00, 22.40)

CAM_A = np.array([-13.0, -17.0, 3.2])
LOOK_A = np.array([3.0, 4.0, 4.2])
ARK_AT = np.array([-9.0, 5.0, 0.0])
PAO_RAMP = np.array([-5.9, 4.1, 1.45])  # standing on the ramp surface, mid-descent


def _ball(stage, name, centre, radii, material):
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
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def camera(t):
    """Locked wide to f179; slow 4 m push toward Pao's helmeted face f180-419; tilt up
    20 degrees f420-539 to the Dome frame and Earth."""
    f = t * 24.0
    push = fx.smooth(f, 180, 240)
    tilt = fx.smooth(f, 420, 119)
    at = CAM_A + np.array([2.2 * push, 3.2 * push, 0.5 * push])
    look_base = LOOK_A * (1.0 - push) + np.array([-6.3, 3.9, 2.0]) * push  # push lands on Pao at the ramp
    look = look_base + np.array([0.0, 0.0, 2.0 * tilt])  # then tilts up to frame + Earth, Pao low in frame
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("top_", "rib", "glass_up", "glass_dn", "pane", "crown", "shard", "vap", "pipe", "iris", "pod", "mast", "cabinet", "dish", "plume", "earth")):
            o.hide_render = o.hide_viewport = True  # Act 1 landing field, not the finished crown
    # Landing field dressing: mare patch, the landed Ark frame-left, Dome-04 frame right.
    grey = stage.paint("s024_mare", "#9a968c", rough=1.0)
    stage.mottle(grey, "#7d7970", scale=3.0, detail=5, bump=0.2, sharp=0.4)
    _box(stage, "s024_field", np.array([2.0, 6.0, -0.3]), (60.0, 46.0, 0.6), grey)
    hull = stage.paint("s024_hull", "#d2d3d5", rough=0.55, metal=0.2)
    stage.lamp(at=(-2.0, 2.0, 14.0), strength=4000, colour="#cfd8e6", size=8.0, name="s024_earthshine")  # soft fill over the field (physical falloff)
    from .lunar_flip_burn import _tube_mesh as _ark_mesh
    _av, _at = _ark_mesh((0.0, 0.0, 0.0), 2.0, 10.0, segs=36)
    ark = stage.shape("s024_ark", _av, _at, material=hull)
    ark.location = tuple(ARK_AT)
    kept["ark"] = ark
    _box(stage, "s024_arkdoor", ARK_AT + np.array([1.55, -0.9, 2.2]), (0.18, 1.1, 2.2),
         stage.paint("s024_door", "#3c3f44", rough=0.5, metal=0.7))
    # Gold light wedge from the hatch (scales/widens as the ramp lowers).
    wedge = stage.shape("s024_wedge", np.array([[0, 0, 0], [3.2, -1.1, -1.9], [3.2, 1.1, -1.9]], float),
                        np.array([[0, 1, 2]]),
                        material=props._chalky(stage.paint("s024_wedgem", "#ffce8a", rough=1.0), "#ffce8a", see=0.30, soft=True))
    wedge.location = tuple(ARK_AT + np.array([1.6, -0.9, 2.6]))
    wedge.visible_shadow = False
    kept["wedge"] = wedge
    # The ramp: a wedge panel pivoting down from the hatch sill.
    ramp = _box(stage, "s024_ramp", (0.0, 0.0, 0.0), (3.4, 1.15, 0.12),
                stage.paint("s024_rampm", "#8a8f96", rough=0.45, metal=0.75))
    ramp.location = tuple(ARK_AT + np.array([1.6, -0.9, 2.45]))
    kept["ramp"] = ramp
    stage.lamp(at=tuple(ARK_AT + np.array([2.2, -0.9, 2.6])), strength=60, colour=world.GOLD, size=0.5, name="s024_hatchlamp")
    # Half-built Dome-04 frame: rising arcs + girders + gold work lamps, frame right.
    steel = stage.paint("s024_frame", "#7d838c", rough=0.45, metal=0.85)
    for i, (r, cx) in enumerate(((7.0, 12.0), (10.5, 13.0), (14.0, 15.0))):
        _cs, _ts = props._tube([(cx + r * math.cos(a), 8.0, r * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 9)], 0.16, around=8)
        stage.shape("s024_arc%d" % i, _cs, _ts, material=steel)
    for i, x in enumerate((7.0, 12.0, 18.0, 23.0)):
        _box(stage, "s024_girder%d" % i, np.array([float(x), 8.0, 4.2]), (0.35, 0.35, 8.4), steel)
    _box(stage, "s024_beam", np.array([15.0, 8.0, 8.2]), (16.0, 0.35, 0.35), steel)
    kept["weld_mats"] = []
    for i, p in enumerate(((12.0, 8.0, 8.4), (18.0, 8.0, 8.4), (9.0, 8.0, 5.2))):
        m = stage.glow("s024_weld%d" % i, "#bfe0ff", 0.0, lights=False)
        _ball(stage, "s024_weld%d" % i, p, (0.22, 0.22, 0.22), m)
        kept["weld_mats"].append(m)
        stage.lamp(at=p, strength=25, colour="#cfe4ff", size=0.25, name="s024_weldlamp%d" % i)
    for i, p in enumerate(((6.0, 4.0, 3.0), (16.0, 5.0, 2.2), (22.0, 9.0, 3.4))):
        _ball(stage, "s024_worklamp%d" % i, p, (0.3, 0.3, 0.3), stage.glow("s024_worklamp%d" % i, world.GOLD, 2.2, lights=False))
        stage.lamp(at=p, strength=40, colour=world.GOLD, size=0.35, name="s024_work%d" % i)
    # Earth overhead, upper right.
    earth = _ball(stage, "s024_earth", (26.0, 30.0, 26.0), (3.4, 3.4, 3.4), stage.paint("s024_earthm", "#3a6fd8", rough=0.55))
    _ball(stage, "s024_cloud", (25.0, 26.8, 27.0), (1.5, 0.8, 0.6),
          props._chalky(stage.paint("s024_cloudm", "#f2f6ff", rough=1.0), "#f2f6ff", see=0.8, soft=True))
    kept["earth"] = earth
    # Ballistic dust at the pads (fast fall, no drag).
    kept["dust"] = fx.burst(160, 49, tuple(ARK_AT + np.array([0.0, 0.0, 0.5])), speed=2.2, up=1.4,
                              spread=(2.6, 2.6, 0.3), size=(0.03, 0.10), life=(0.5, 1.3))
    kept["dust_mat"] = props._chalky(stage.paint("s024_dust", "#b8b2a4", rough=1.0), "#b8b2a4", see=0.6, soft=True)
    # Bubble helmet + suit pack (follow Pao's head/chest sockets in tick).
    kept["helmet"] = _ball(stage, "s024_helmet", (0.0, 0.0, -60.0), (0.34, 0.34, 0.34),
                           stage.glass("s024_helmetm", "#cfe6ff", kind="thin"))
    kept["pack"] = _box(stage, "s024_pack", (0.0, 0.0, -60.0), (0.34, 0.18, 0.44),
                        stage.paint("s024_packm", "#8a8f96", rough=0.5, metal=0.6))
    kept["vial_mat"] = stage.glow("s024_vialglow", world.GREEN, 1.4, lights=False)
    kept["vial"] = _box(stage, "s024_vial", (0.0, 0.0, -60.0), (0.09, 0.05, 0.16),
                        stage.paint("s024_vialm", "#9fe8b0", rough=0.4))
    kept["vial"].visible_shadow = False
    # Boot prints appearing along his path (scale in sequentially in tick).
    kept["prints"] = []
    for i in range(6):
        pr = _ball(stage, "s024_print%d" % i, (-6.4 + 0.55 * i, 3.4 - 0.5 * i, 0.03), (0.16, 0.24, 0.03),
                   stage.paint("s024_printm", "#6e6a62", rough=1.0))
        pr.scale = (0.001, 0.001, 0.001)
        kept["prints"].append(pr)


def act(t):
    """Appears in the hatch f180, one cautious step; looks up and up at frame/Earth,
    paw reaching; steps down into the dust at f450."""
    f = t * 24.0
    appear = fx.smooth(f, 168, 24)
    step_out = fx.smooth(f, 180, 40)
    down = fx.smooth(f, 450, 60)
    # Hatch -> ramp top -> down into the dust (all pure functions of f).
    at = np.array([-7.35, 4.05, 2.45]) * (1.0 - step_out) + PAO_RAMP * step_out
    at = at * (1.0 - down) + np.array([-5.2, 2.6, 0.55]) * down
    pose = dict(moves.alive(t, seed=24), at=tuple(at), heading=115.0)  # inside the hull until f180 (hidden by the hull mesh)
    look_up = fx.smooth(f, 270, 30)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 30.0 * look_up - 14.0 * fx.smooth(f, 360, 30)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 16.0 * fx.smooth(f, 360, 30)
    reach = fx.smooth(f, 360, 30) * (1.0 - fx.smooth(f, 440, 20))
    if reach > 0.01:
        pose["arm_r"] = mf.arm(70.0 * reach + 8.0, 30.0 * reach + 8.0, 10.0, 12.0)
    if down > 0.01:
        pose["arm_l"] = mf.arm(14.0 * down + 6.0, 26.0 * down + 10.0, 12.0, 14.0)
        pose["arm_r"] = mf.arm(14.0 * down + 6.0, 26.0 * down + 10.0, 12.0, 14.0)
    pose["eyes"] = mf.lids(0.08, 0.05)
    pose = moves.face(pose, "wonder", 0.5 * fx.smooth(f, 270, 40))
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Ballistic dust falls fast in vacuum (strong pull, short life).
    dt = t - 12 / 24.0
    if dt > 0:
        places, there = fx.fly(kept["dust"], dt, pull=6.0, floor=0.05)
        if np.any(there):
            thing = props._motes(stage, "s024_dust", places[there], fx.fade(kept["dust"], dt)[there],
                                 material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s024_dust", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["dust_mat"])
            stage.hide(thing, True)
    # Ramp lowers f90-179 (pivot at the sill, rotating down); gold wedge widens with it.
    low = fx.smooth(f, 90, 89)
    ramp = kept["ramp"]
    # Centre slides down-slope as it lowers (pure tick): east end lands on the regolith.
    ramp.location = tuple(ARK_AT + np.array([1.6 + 1.45 * low, -0.9, 2.45 - 1.05 * low]))
    ramp.rotation_euler = (0.0, math.radians(36.0) * low, 0.0)
    wedge = kept["wedge"]
    wedge.scale = (0.4 + 0.6 * low, 0.4 + 0.6 * low, 0.4 + 0.6 * low)
    # Welding sparks flash soundlessly on the frame (hashy pure function).
    for i, m in enumerate(kept["weld_mats"]):
        fl = max(0.0, math.sin(f * (1.7 + i * 0.6) + i * 13.0)) ** 8
        stage.glows(m, 3.0 * fl * fx.smooth(f, 200 + 40 * i, 30))
    # Helmet/pack/vial follow the sockets; boot prints appear as he steps down.
    if stage.pao is not None and f >= 168:
        hm = props._np(stage.socket("head"))
        kept["helmet"].location = tuple(hm[:3, 3] + np.array([0.0, 0.0, 0.06]))
        kept["helmet"].scale = (1.0, 1.0, 1.0)
        cm = props._np(stage.socket("chest"))[:3, 3]
        kept["pack"].location = tuple(cm + np.array([0.0, 0.24, 0.05]))
        kept["pack"].scale = (1.0, 1.0, 1.0)
        kept["vial"].location = tuple(cm + np.array([0.13, -0.20, -0.10]))
        kept["vial"].scale = (1.0, 1.0, 1.0)
    stage.glows(kept["vial_mat"], 1.0 + 1.2 * math.exp(-3.0 * ((f % 15) / 15.0)))
    for i, pr in enumerate(kept["prints"]):
        s = max(0.001, fx.smooth(f, 450 + 12 * i, 8))
        pr.scale = (s, s, 1.0)
