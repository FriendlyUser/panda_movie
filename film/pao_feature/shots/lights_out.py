"""Lights out: the door hauled shut, the wheel locked, five silhouettes into the dark.

S047. 28 mm wide in the vault corridor outside the cryo-vault. The heavy blast
door fills frame left as the five keepers lean in and haul it shut; Frankie spins
the iron hand wheel until the lock pins drop, tests the cyan clutch collar, and
then they walk away together down the corridor as lamp after lamp clicks off
behind them, until only the lantern's standby spark holds far above.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 360
SET = "vault"
CUES = {"door_pulled": 1.250, "wheel_locked": 5.000, "first_lamp_off": 9.000, "standby_spark": 14.500}
STILLS = (1.25, 5.00, 9.00, 14.50)

CAM_A = np.array([0.0, -10.0, 1.9])
LOOK_A = np.array([-8.0, -9.3, 1.6])
CREW0 = (
    ("twiga", (-6.4, -10.6, 0.0), 262.0),
    ("ember", (-6.8, -9.2, 0.0), 258.0),
    ("kibo", (-7.0, -8.4, 0.0), 270.0),
    ("frankie", (-7.1, -9.6, 0.0), 268.0),
    ("pebble", (-6.2, -8.6, 0.0), 255.0),
)
LAMP_XS = (-6.0, -2.0, 2.0, 6.0, 10.0)
LAMP_OFF = (216.0, 246.0, 276.0, 304.0, 330.0)  # all five out by f330: spark alone at f348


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
    """Locked wide as the door closes, then a slow track following the five east into the dark."""
    f = t * 24.0
    wk = fx.smooth(f, 168, 170)
    at = CAM_A + np.array([7.0 * wk, 0.3 * wk, -0.2 * wk])
    look = LOOK_A * (1.0 - wk) + np.array([11.0, -9.4, 1.7]) * wk
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    stage.sky("#0a0e14", 0.5)
    conc = stage.paint("s047_conc", "#4a4d52", rough=0.95)
    darkm = stage.paint("s047_darkm", "#2e3236", rough=0.9)
    # Corridor shell: floor, walls, ceiling along x from the door (west) to the stair (east).
    _box(stage, "s047_floor", np.array([2.0, -9.5, -0.1]), (26.0, 3.6, 0.2), conc)
    _box(stage, "s047_wallN", np.array([2.0, -7.6, 1.7]), (26.0, 0.4, 3.4), conc)
    _box(stage, "s047_wallS", np.array([2.0, -11.4, 1.7]), (26.0, 0.4, 3.4), conc)
    _box(stage, "s047_ceiling", np.array([2.0, -9.5, 3.35]), (26.0, 3.6, 0.2), darkm)
    _box(stage, "s047_endE", np.array([14.2, -9.5, 1.7]), (0.4, 3.6, 3.4), conc)
    # Stair hint at the far east end (three dark treads rising).
    for i in range(3):
        _box(stage, "s047_stair%d" % i, np.array([12.6 + 0.5 * i, -10.4, 0.25 + 0.5 * i]), (1.0, 1.2, 0.5 + 0.5 * i), darkm)
    # Vault light sliver plane behind the door (fades as it shuts).
    kept["sliver_mat"] = stage.glow("s047_sliverm", "#cfe8ff", 2.2, lights=False)
    sliver = _box(stage, "s047_sliver", np.array([-8.7, -9.5, 1.6]), (0.1, 3.2, 3.2), kept["sliver_mat"])
    sliver.visible_shadow = False
    # The blast door: slab hinged at the south jamb, hazard stripes, hand wheel, lock pins, clutch collar.
    slab = _box(stage, "s047_door", np.array([0.0, 1.5, 1.6]), (0.25, 3.0, 3.2), stage.paint("s047_doorm", "#565e66", rough=0.55, metal=0.75))
    slab.location = (-8.0, -11.0, 0.0)
    slab.rotation_euler = (0.0, 0.0, -1.15)
    kept["door"] = slab
    stripe_m = stage.paint("s047_stripem", "#8a7a3a", rough=0.8)
    for i, sz in enumerate((0.5, 1.5, 2.5)):
        st = _box(stage, "s047_stripe%d" % i, np.array([0.16, 1.5, sz]), (0.04, 2.7, 0.28), stripe_m)
        st.parent = slab
    wheel_pts = [(0.0, 0.45 * math.cos(a), 0.45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    cs, ts = props._tube(wheel_pts, 0.05, around=8)
    wheel = stage.shape("s047_wheel", cs, ts, material=stage.paint("s047_wheelm", "#3c4046", rough=0.45, metal=0.85))
    wheel.parent = slab
    wheel.location = (0.22, 1.5, 1.5)
    kept["wheel"] = wheel
    for i, ang in enumerate((0.0, 2.1, 4.2)):
        cs, ts = props._tube([(0.22, 1.5, 1.5), (0.22, 1.5 + 0.42 * math.cos(ang), 1.5 + 0.42 * math.sin(ang))], 0.035, around=6)
        sp = stage.shape("s047_spoke%d" % i, cs, ts, material=stage.paint("s047_wheelm2", "#3c4046", rough=0.45, metal=0.85))
        sp.parent = wheel
        sp.location = (0.0, 0.0, 0.0)
    clutch = stage.shape("s047_clutch", np.array([(0.13 * math.cos(a), 0.13 * math.sin(a), z) for z in (-0.05, 0.05) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], float),
                         np.array([[i, (i + 1) % 14, i + 14] for i in range(14)] + [[i, i + 14, (i + 1) % 14 + 14] for i in range(14)]),
                         material=stage.paint("s047_clutchm", world.CYAN, rough=0.5))
    clutch.parent = wheel
    clutch.location = (0.10, 0.0, 0.0)
    clutch.rotation_euler = (0.0, math.radians(90.0), 0.0)
    kept["pins"] = []
    for i, pz in enumerate((2.7, 1.6, 0.5)):
        pin = _box(stage, "s047_pin%d" % i, np.array([0.18, 2.75, pz]), (0.10, 0.10, 0.34), stage.paint("s047_pinm", "#8c8f94", rough=0.4, metal=0.85))
        pin.parent = slab
        kept["pins"].append(pin)
    # Overhead lamps with pull chains, receding down the corridor.
    kept["lamps"] = []
    rodm = stage.paint("s047_rodm", "#3c4046", rough=0.5, metal=0.7)
    for i, lx in enumerate(LAMP_XS):
        cs, ts = props._tube([(lx, -9.5, 3.25), (lx, -9.5, 2.95)], 0.03, around=8)
        stage.shape("s047_lamprod%d" % i, cs, ts, material=rodm)
        _box(stage, "s047_lampshade%d" % i, np.array([lx, -9.5, 2.88]), (0.55, 0.4, 0.10), darkm)
        em = stage.glow("s047_lampm%d" % i, "#ffd9a8", 2.0, lights=False)
        bulb = _ball(stage, "s047_lampbulb%d" % i, (lx, -9.5, 2.80), (0.16, 0.13, 0.07), em)
        bulb.visible_shadow = False
        lamp = stage.lamp(at=(lx, -9.5, 2.65), strength=35, colour="#ffd9a8", size=0.5, name="s047_lamp%d" % i)
        cs, ts = props._tube([(lx + 0.32, -9.3, 3.2), (lx + 0.32, -9.3, 2.45)], 0.012, around=6)
        stage.shape("s047_chain%d" % i, cs, ts, material=rodm)
        _ball(stage, "s047_chainbead%d" % i, (lx + 0.32, -9.3, 2.42), (0.035, 0.035, 0.05), rodm)
        kept["lamps"].append((em, lamp))
    # The lantern's standby spark, far above the east end.
    _ball(stage, "s047_spark", (12.8, -8.05, 3.02), (0.16, 0.16, 0.16), stage.glow("s047_sparkm", "#ffc259", 6.0, lights=False))  # north gap below ceiling (bottom 3.25): end ray clears Frankie head
    stage.lamp(at=(12.8, -8.05, 2.9), strength=30, colour="#ffc259", size=0.4, name="s047_sparklamp")  # rim pool in the clear sightline
    # The five keepers at the door.
    for nm, col in (("twiga_gold", "#d9a84d"), ("twiga_head", "#e0b363"), ("twiga_spot", "#734d29"), ("twiga_dark", "#61442a"),
                    ("frankie_sage", "#7a8c6a"), ("frankie_head", "#8c9a7a"), ("frankie_steel", "#8c8f94"), ("frankie_dark", "#403e38"), ("frankie_wood", "#8c6842"),
                    ("kibo_charcoal", "#33353a"), ("kibo_pale", "#b8b4a8"), ("kibo_harness", "#bf7333"), ("kibo_steel", "#8c8f94"),
                    ("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212"),
                    ("pebble_navy", "#22304f"), ("pebble_white", "#eceae4"), ("pebble_orange", "#f2a633"), ("pebble_steel", "#8c8f94"), ("pebble_eye", "#0d0d0f")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    kept["crew"] = {}
    for nm, at, hd in CREW0:
        rig = keepers.bring(stage, nm)
        rig.place(at=at, heading=hd)
        kept["crew"][nm] = rig


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # The door hauls shut f0-71 (hinge grind shudder), sliver of vault light narrowing with it.
    dk = fx.smooth(f, 0, 71)
    kept["door"].rotation_euler = (0.0, 0.0, -1.15 * (1.0 - dk) + 0.012 * math.sin(f * 1.3) * dk * (1.0 - dk))
    stage.glows(kept["sliver_mat"], 2.2 * (1.0 - dk))
    # Frankie spins the wheel f72-140; lock pins drop f120-160; clutch collar tested f150-167.
    wk = fx.smooth(f, 72, 68)
    test = fx.smooth(f, 150, 6) * (1.0 - fx.smooth(f, 162, 6))
    kept["wheel"].rotation_euler = (3.2 * wk + 0.5 * test * math.sin(f * 0.8), 0.0, 0.0)
    for i, pin in enumerate(kept["pins"]):
        pin.location = (0.0, 0.0, -0.28 * fx.smooth(f, 120 + 12 * i, 14))
    # The five haul, watch the wheel, then walk away east together into the dark.
    walk = fx.smooth(f, 168, 170)
    for idx, (nm, at0, hd) in enumerate(CREW0):
        rig = kept["crew"][nm]
        haul = (1.0 - fx.smooth(f, 64, 14)) * fx.smooth(f, 0, 12)
        pos = np.array(at0) * (1.0 - walk) + np.array([at0[0] + 17.0, at0[1] + 0.3, 0.0]) * walk
        pos = pos + np.array([0.0, 0.0, 0.03 * abs(math.sin(f * 0.6 + idx)) * walk])
        if nm == "frankie":
            pos = pos + np.array([0.0, -0.45, 0.0]) * walk  # steps south clear of the spark sightline
        _turnk = fx.smooth(f, 168, 24)  # snap the turn east at walk start, not a 170f slide
        rig.place(at=tuple(pos), heading=hd * (1.0 - _turnk) + 90.0 * _turnk)  # all five turn east to walk (none backwards)
        wheelwork = fx.smooth(f, 72, 20) * (1.0 - fx.smooth(f, 140, 20)) if nm == "frankie" else 0.0
        rig.tick(t, head_yaw=0.0, lean=20.0 * haul + 10.0 * wheelwork - 14.0 * haul,
                 bob=0.03 * walk * abs(math.sin(f * 0.6 + idx)),
                 arm_r_swing=52.0 * haul + 40.0 * wheelwork * math.sin(f * 0.7) + 30.0 * walk * math.sin(f * 0.6 + idx),
                 arm_l_swing=44.0 * haul - 30.0 * walk * math.sin(f * 0.6 + idx))
        if nm == "ember":
            flick = 1.0 + 0.15 * math.sin(2 * math.pi * 3.0 * t)
            stage.glows("ember_flame", 3.0 * flick)  # glow modulation: cone stays attached
            stage.glows("ember_flame_tip", 3.5 * flick)
    # Lamp by lamp goes out behind them as they pass.
    for i, (em, lamp) in enumerate(kept["lamps"]):
        on = 1.0 - fx.smooth(f, LAMP_OFF[i] - 4, 8)
        stage.glows(em, 2.0 * on)  # fully dark when off (no grey disc)
        lamp.data.energy = 35.0 * on
