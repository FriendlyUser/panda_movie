"""The family portrait with a planet in it.

S022. 40 mm medium wide inside the cabin: the round porthole upper centre, Earth
filling it at first, shrinking notch by notch to one bright star. Below, crowded
into the lower third, six silhouettes: five keepers of five heights and Pao smallest
in the middle. Twiga bends her neck double to see; Frankie's paw rests on Pao's head;
Pebble draws a blue crayon circle in the air and Pao puts his paw through it.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 480
SET = "ark_cabin"
CUES = {"porthole_earth": 0.000, "twiga_bends": 4.000, "crayon_circle": 11.000, "paw_through": 14.000}
STILLS = (0.00, 4.00, 8.00, 11.00, 14.00, 19.90)

CAM_A = np.array([0.0, -4.3, 1.55])
LOOK_A = np.array([0.0, 2.1, 1.95])
# The six, backs to camera, heads tilted up at the porthole (x, y, z, heading).
CREW = (("twiga", (-1.85, 1.15, 0.0), 188.0), ("pebble", (-1.25, 1.0, 0.0), 184.0),
        ("frankie", (-0.78, 1.05, -0.6), 174.0), ("kibo", (0.55, 1.05, 0.0), 176.0),  # Frankie nudged left/back: head+bolt clear of the ring  # Frankie seated low: porthole/Earth unobstructed
        ("ember", (1.15, 0.95, 0.0), 186.0))  # +180: facing the porthole (+y), backs to camera
PAO_AT = (0.02, 0.78, 0.30)


def camera(t):
    """Locked to f149; then a very slow 2 m push toward the porthole to f479."""
    k = fx.smooth(t, 6.25, 13.75)
    at = CAM_A + np.array([0.0, 2.0 * k, 0.35 * k])
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=40.0, blur=0.55)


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


def dress(stage):
    kept = stage.kept
    for nm, col, rough in (("twiga_gold", "#d9a84d", 0.85), ("twiga_head", "#e0b363", 0.85), ("twiga_spot", "#734d29", 0.9), ("twiga_dark", "#61442a", 0.9),
                           ("frankie_sage", "#7a8c6a", 0.9), ("frankie_head", "#8c9a7a", 0.85), ("frankie_steel", "#8c8f94", 0.35), ("frankie_dark", "#403e38", 0.8), ("frankie_wood", "#8c6842", 0.9),
                           ("kibo_charcoal", "#33353a", 0.9), ("kibo_pale", "#b8b4a8", 0.85), ("kibo_harness", "#bf7333", 0.8), ("kibo_steel", "#8c8f94", 0.35),
                           ("ember_terra", "#cc6b33", 0.9), ("ember_dark", "#804226", 0.95), ("ember_iron", "#383534", 0.6), ("ember_eye", "#141212", 0.5),
                           ("pebble_navy", "#22304f", 0.9), ("pebble_white", "#eceae4", 0.9), ("pebble_orange", "#f2a633", 0.8), ("pebble_steel", "#8c8f94", 0.85), ("pebble_crayon", "#3a78ff", 0.7), ("pebble_eye", "#0d0d0f", 0.35)):
        stage.paint(nm, col, rough=rough)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.glow("ember_lantern", "#ffc259", 2.0, lights=False)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    kept["crew"] = {}
    for nm, at, hd in CREW:
        rig = keepers.bring(stage, nm)
        rig.place(at=at, heading=hd)
        kept["crew"][nm] = rig
    # Earth outside the porthole: blue marble + cloud swirls + atmosphere rim, shrinking.
    _scr = stage.glow("cabin_screen", world.CYAN, 0.15, lights=False)
    stage.glows(_scr, 0.15)  # dim the countdown screen so it stops competing with Earth
    earth_mat = stage.glow("s022_earthm", "#4a86e8", 0.55, lights=False)
    earth = _ball(stage, "s022_earth", (0.0, 9.0, 2.30), (3.1, 3.1, 3.1), earth_mat)
    kept["earth"] = earth
    cloud_mat = props._chalky(stage.paint("s022_cloud", "#f2f6ff", rough=1.0), "#f2f6ff", see=0.75, soft=True)
    kept["clouds"] = []
    rng = np.random.default_rng(22)
    for i in range(5):
        c = _ball(stage, "s022_cloud%d" % i,
                  (rng.uniform(-1.8, 1.8), 6.15 + rng.uniform(-0.3, 0.3), 2.30 + rng.uniform(-1.6, 1.6)),
                  (rng.uniform(0.7, 1.3), 0.5, rng.uniform(0.35, 0.6)), cloud_mat)
        kept["clouds"].append(c)
    kept["cloud_homes"] = [tuple(c.location) for c in kept["clouds"]]
    rim = _ball(stage, "s022_rim", (0.0, 9.0, 2.30), (3.25, 3.25, 3.25),
                props._chalky(stage.paint("s022_rimm", "#9fc4ff", rough=1.0), "#9fc4ff", see=0.30, soft=True))
    kept["rim"] = rim
    # Stars around Earth.
    star_mat = stage.glow("s022_star", "#dfeaff", 2.0, lights=False)
    for i in range(22):
        _ball(stage, "s022_star%d" % i,
              (rng.uniform(-7, 7), rng.uniform(7.5, 12.0), rng.uniform(-1.0, 6.5)),
              (0.05, 0.05, 0.05), star_mat)
    # Pebble's blue crayon circle hanging in the air (scaled in at f240).
    _ring = [(0.22 * math.cos(a), 0.0, 0.22 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
    _cs, _ts = props._tube(_ring, 0.018, around=6)
    circle = stage.shape("s022_circle", _cs, _ts, material=stage.glow("s022_circlem", "#5aa0ff", 1.6, lights=False))
    circle.location = (-0.22, 0.94, 1.32)  # centred on the computed palm_r target (FK-verified)
    circle.rotation_euler = (0.2, 0.0, 0.0)
    circle.visible_shadow = False
    circle.scale = (0.001, 0.001, 0.001)
    kept["circle"] = circle
    # Ember's low warm lantern glow at the edge.
    stage.lamp(at=(1.5, 0.6, 1.1), strength=20, colour=world.GOLD, size=0.3, name="s022_lant")
    # Frankie support visual: trays/seats are set dressing; add Pao's small seat.
    _box(stage, "s022_paoseat", np.array([0.02, 1.05, 0.18]), (0.6, 0.55, 0.4),
         stage.paint("s022_seat", "#566774", rough=0.85))


def act(t):
    """Seated smallest in the middle, head tilted up; paw through the crayon circle."""
    f = t * 24.0
    base = moves.alive(t, seed=22)
    sit = dict(mf.sitting(), yaw=0.0)
    for kk in ("crouch", "plump", "foot_l", "foot_r"):
        base[kk] = sit[kk]
    pose = dict(base, at=PAO_AT, heading=180.0)  # facing the porthole with everyone else
    pose["head_nod"] = pose.get("head_nod", 0.0) - 22.0  # tilted up at the marble the whole shot
    reach = fx.smooth(f, 304, 24) * (1.0 - fx.smooth(f, 400, 30))  # peaked by the f336 paw_through cue
    if reach > 0.01:
        pose["arm_r"] = mf.arm(135.0 * reach + 6.0, -35.0 * reach, -10.0 * reach, 6.0)  # negative forward reaches +y after the 180 flip; palm_r lands in the ring
        pose["at"] = (PAO_AT[0], PAO_AT[1], PAO_AT[2] + 0.12 * reach)  # lifts off the seat a touch so the paw clears ear height
        pose["head_nod"] = pose.get("head_nod", 0.0) - 8.0 * reach
    pose["eyes"] = mf.lids(0.12, 0.05)
    pose = moves.face(pose, "wonder", 0.45)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Earth shrinks notch by notch, clouds/rim ride with it.
    shrink = 1.0 - 0.72 * fx.smooth(f, 72, 360)
    kept["earth"].scale = (shrink, shrink, shrink)
    kept["rim"].scale = (shrink, shrink, shrink)
    _cc = np.array([0.0, 9.0, 2.30])
    for c, home in zip(kept["clouds"], kept.get("cloud_homes", [])):
        c.location = tuple(_cc + (np.array(home) - _cc) * shrink)  # from stored homes: order-independent
        c.scale = (shrink, shrink, shrink)
    # Crew: stillness with small life; Twiga bends double f72-151 then holds; Frankie's
    # paw comes to rest on Pao's head f152+; Pebble's flipper raises through the circle.
    bend = fx.smooth(f, 72, 60) * (1.0 - 0.45 * fx.smooth(f, 200, 60))
    twiga = kept["crew"]["twiga"]
    twiga.tick(t, head_yaw=0.0, lean=6.0 * bend, bob=0.004 * math.sin(2 * math.pi * t / 4.0), neck_fold=62.0 * bend)
    frankie = kept["crew"]["frankie"]
    rest = fx.smooth(f, 152, 24)
    frankie.tick(t, head_yaw=-18.0, lean=10.0 * rest, bob=0.004 * math.sin(2 * math.pi * t / 3.6),
                 arm_l_swing=38.0 * rest, arm_r_swing=8.0 * rest)  # arm_l is Pao-side after the +180 flip; positive = forward
    pebble = kept["crew"]["pebble"]
    draw = fx.smooth(f, 240, 30)
    pebble.tick(t, head_yaw=6.0 * math.sin(2 * math.pi * t / 5.0), lean=4.0 * draw,
                bob=0.004 * math.sin(2 * math.pi * t / 3.0), arm_r_swing=52.0 * draw)
    kibo = kept["crew"]["kibo"]
    flick = mf.bump(f, 180, 8)
    kibo.tick(t, head_yaw=12.0 * flick, lean=3.0, bob=0.005 * math.sin(2 * math.pi * t / 2.8))
    ember = kept["crew"]["ember"]
    flick2 = 1.0 + 0.15 * math.sin(2 * math.pi * 3.0 * t)
    ember.tick(t, head_yaw=-8.0, lean=3.0, bob=0.008 * math.sin(2 * math.pi * 3.0 * t))
    for _fn in ("flame_core", "flame_tip"):
        th = ember.things.get(_fn)
        if th is not None:
            th.scale = (flick2, flick2, flick2)
    # Crayon circle draws itself in f240-319, hangs, Pao's paw passes through f336.
    circ = fx.smooth(f, 240, 79)
    circle = kept["circle"]
    cs = max(0.001, circ)
    through = mf.bump(f, 336, 20)
    circle.scale = (cs * (1.0 + 0.25 * through), cs, cs)
