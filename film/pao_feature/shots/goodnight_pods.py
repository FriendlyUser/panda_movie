"""Goodnight: five hugs through a rim, the lid hissing down, frost, and 0000.

S046. 35 mm at pod height in the underground cryo-vault, slow orbit a quarter
turn around Pod 02 between its two dead neighbours. Pao climbs in heavy-lidded,
hugs each keeper through the rim (Twiga's neck, Ember, Kibo and Frankie, then
Pebble last with her worn blue crayon stub tucked beside his blanket), yawns
enormously; the curved glass lid lowers, five palms press the warming glass,
frost creeps in from the corners, and the readout wakes: YEARS ASLEEP: 0000.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets import vault as vaultset
from .pebble_seed_jars import _box

FRAMES = 450
SET = "vault"
CUES = {"climbs_in": 1.500, "hugs_twiga": 6.000, "pebble_last": 10.500, "lid_hiss": 15.000, "counter_zero": 18.500}
STILLS = (1.50, 6.00, 10.50, 15.00, 18.44)

POD_C = np.array([0.0, -3.0, 0.0])
PAO_BED = (0.0, -3.07, 0.40)
CREW = (
    ("twiga", (0.3, -1.1, 0.0), 185.0),
    ("ember", (2.8, -4.6, 0.0), 250.0),  # SE corner tuck: clear of camera->Pebble hug ray at f252
    ("frankie", (2.2, -1.6, 0.0), 255.0),
    ("kibo", (-1.6, -2.4, 0.0), 95.0),
    ("pebble", (1.85, -3.6, 0.0), 270.0),  # east rim: hug reads from the SE orbit at f252
)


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
    """Slow orbit a quarter turn around the rim, ending on the glass lid as it lowers."""
    f = t * 24.0
    th = math.radians(65.0) * fx.smooth(f, 0, 449)
    off = np.array([4.4 * math.sin(th), -4.4 * math.cos(th), 0.7])
    at = np.array([0.0, -1.2, 0.0]) + off + np.array([0.0, 0.0, 1.05])  # orbit centre shifted north: stays inside the vault (south wall y=-6)
    k = fx.smooth(f, 282, 120)
    look = np.array([0.7, -2.9, 0.95]) * (1.0 - k) + np.array([0.3, -3.1, 1.05]) * k
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.4)


def dress(stage):
    kept = stage.kept
    stage.sky("#0a1220", 0.7)
    stage.lamp(at=(1.5, -5.5, 2.6), strength=16, colour="#ffd9a8", size=0.8, name="s046_key")
    stage.lamp(at=(-2.5, 1.5, 2.8), strength=8, colour="#bcd2ee", size=0.8, name="s046_rim")
    for o in list(stage.scene.objects):
        if "loftdust" in o.name.lower():
            o.hide_render = o.hide_viewport = True
    # Pod 02 open; power low until the readout wakes near the end.
    try:
        vaultset.lid(stage, 1.0)
        vaultset.readout(stage, "0000", "YEARS ASLEEP")
        vaultset.power(stage, 0.15)
    except Exception:
        pass
    # Sleep blanket folded over the rim + blanket inside the pod + little ladder at the foot.
    blanket_mat = stage.paint("s046_blankm", "#7a8c6a", rough=1.0)
    _box(stage, "s046_blanketrim", np.array([0.0, -4.15, 0.92]), (1.05, 0.5, 0.16), blanket_mat)
    _box(stage, "s046_blanketbed", np.array([0.0, -3.05, 0.46]), (0.95, 1.9, 0.07), blanket_mat)
    lad_mat = stage.paint("s046_ladm", "#8c8f94", rough=0.45, metal=0.8)
    for i, ly in enumerate((-3.95, -3.45)):
        cs, ts = props._tube([(1.25, ly, 0.0), (0.85, ly, 0.85)], 0.035, around=8)  # east-rim ladder
        stage.shape("s046_ladrail%d" % i, cs, ts, material=lad_mat)
    for i in range(3):
        lx = 1.25 - 0.13 * i
        cs, ts = props._tube([(lx, -3.95, 0.18 + 0.28 * i), (lx, -3.45, 0.18 + 0.28 * i)], 0.03, around=8)
        stage.shape("s046_ladrung%d" % i, cs, ts, material=lad_mat)
    # Gold standby light far behind them (north corridor).
    _ball(stage, "s046_standby", (0.0, 5.2, 2.6), (0.09, 0.09, 0.09), stage.glow("s046_standbym", "#ffc259", 1.8, lights=False))
    stage.lamp(at=(0.0, 5.0, 2.6), strength=7, colour=world.GOLD, size=0.4, name="s046_standbylamp")
    # Five handprints on the warming glass (scale in staggered as the lid lowers).
    kept["prints"] = []
    print_mat = props._chalky(stage.paint("s046_printm", "#eef4fa", rough=1.0), "#eef4fa", see=0.5, soft=True)
    for i, (px, py, pz) in enumerate(((-0.28, -2.65, 1.24), (0.28, -2.85, 1.28), (-0.30, -3.25, 1.27), (0.30, -3.45, 1.22), (0.0, -3.55, 1.20))):
        pr = _ball(stage, "s046_print%d" % i, (px, py, pz), (0.10, 0.10, 0.015), print_mat)  # unparented on closed dome surface (parenting used stale matrix_world)
        pr.scale = (0.001, 0.001, 0.001)
        kept["prints"].append(pr)
    # Frost creeping in from the lid corners.
    kept["frosts"] = []
    frost_mat = props._chalky(stage.paint("s046_frostm", "#eef6ff", rough=1.0), "#eef6ff", see=0.45, soft=True)
    for i, (px, py, pz) in enumerate(((-0.36, -2.72, 1.12), (0.36, -2.72, 1.12), (-0.36, -3.42, 1.08), (0.36, -3.42, 1.08))):
        fb = _ball(stage, "s046_frost%d" % i, (px, py, pz), (0.13, 0.11, 0.02), frost_mat)  # on closed dome, inside rim
        fb.scale = (0.001, 0.001, 0.001)
        kept["frosts"].append(fb)
    # Pebble's worn blue crayon stub, tucked beside his blanket at the last hug.
    stub = _ball(stage, "s046_stub", (0.48, -3.95, 1.08), (0.05, 0.05, 0.12), stage.glow("s046_stubm", "#3a78ff", 1.0, lights=False))  # on blanket rim NE corner: inside frame from the SE orbit at f252
    stub.scale = (0.001, 0.001, 0.001)
    kept["stub"] = stub
    # The five keepers ring the open rim.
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
    for nm, at, hd in CREW:
        rig = keepers.bring(stage, nm)
        rig.place(at=at, heading=hd)
        kept["crew"][nm] = rig


def act(t):
    """Pao climbs into Pod 02, hugs each keeper through the rim, yawns, sleeps."""
    f = t * 24.0
    climb = fx.smooth(f, 10, 80)
    at = np.array([1.15, -3.7, 0.05]) * (1.0 - climb) + np.array(PAO_BED) * climb  # up the east-rim ladder
    at = at + np.array([0.0, 0.0, 0.30 * math.sin(climb * math.pi)])  # step up and over the rim
    pose = dict(at=tuple(at), heading=270.0 + 90.0 * climb, tip=-90.0 * climb, pivot=120.0 * climb,
                eyes=mf.lids(0.55 * fx.smooth(f, 180, 90), 0.05))
    wiggle = fx.smooth(f, 84, 12) * (1.0 - fx.smooth(f, 120, 16))
    pose["plump"] = 0.08 + 0.05 * wiggle * math.sin(f * 0.7)
    # Hugs in turn: Twiga (both arms up) f110, Ember (right) f150, Kibo (left) f185, Frankie (right) f215, Pebble last f252.
    def _hug(c, w=26, side="both"):
        k = mf.bump(f, c, w)
        p = {}
        if side in ("both", "r"):
            p["arm_r"] = mf.arm(58.0 * k + 8.0, 34.0 * k + 10.0, 22.0, 14.0)
        if side in ("both", "l"):
            p["arm_l"] = mf.arm(58.0 * k + 8.0, 34.0 * k + 10.0, 22.0, 14.0)
        return p
    for c, sd in ((118, "both"), (156, "r"), (192, "l"), (222, "r")):
        pose.update(_hug(c, 30, sd))
    peb = mf.bump(f, 252, 26)
    pose.update(_hug(252, 26, "both"))
    pose["head_nod"] = 26.0 * peb  # forehead to Pebble's
    yawn = mf.bump(f, 268, 24)
    if yawn > 0.01:
        pose["mouth"] = 0.95 * yawn
        pose["head_nod"] = pose.get("head_nod", 0.0) - 18.0 * yawn
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Each keeper bends low for their hug, then presses a paw/hand to the warming glass.
    windows = {"twiga": (118, 30), "ember": (156, 30), "kibo": (192, 30), "frankie": (222, 30), "pebble": (252, 26)}
    for nm, rig in kept["crew"].items():
        c, w = windows[nm]
        hug = mf.bump(f, c, w)
        press = fx.smooth(f, 300, 40) * (1.0 - fx.smooth(f, 400, 30))
        rig.tick(t, head_yaw=0.0, lean=20.0 * hug + 8.0 * press, bob=0.005 * math.sin(2 * math.pi * t / 4.0),
                 arm_r_swing=46.0 * hug + 52.0 * press, arm_l_swing=30.0 * hug + 20.0 * press,
                 neck_fold=20.0 * hug)
        if nm == "ember":
            flick = 1.0 + 0.15 * math.sin(2 * math.pi * 3.0 * t)
            stage.glows("ember_flame", 3.0 * flick)  # glow modulation: cone stays attached to her head
            stage.glows("ember_flame_tip", 3.5 * flick)
    # Pebble's crayon stub appears beside the blanket at her hug.
    ss = max(0.001, fx.smooth(f, 236, 12))  # stub fully tucked on the rim by the f252 hug
    kept["stub"].scale = (ss, ss, ss)
    # The curved lid lowers f282-371 with its gentle hiss; the seal ring wakes; handprints bloom.
    lk = fx.smooth(f, 282, 89)
    try:
        vaultset.lid(stage, 1.0 - lk)
        vaultset.power(stage, 0.03 + 0.97 * fx.smooth(f, 372, 40))  # readout dark until the counter wakes
    except Exception:
        pass
    for i, pr in enumerate(kept["prints"]):
        s = max(0.001, fx.smooth(f, 300 + 14 * i, 24))
        pr.scale = (s, s, s)
    # Frost creeps in from the corners f372+; the readout ticks to 0000.
    for i, fb in enumerate(kept["frosts"]):
        s = max(0.001, fx.smooth(f, 372 + 10 * i, 40))
        fb.scale = (s, s, s)
