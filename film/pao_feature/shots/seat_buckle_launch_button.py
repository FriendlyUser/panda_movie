"""Seat, buckle, launch button: climbs into the padded seat, pulls the harness across
his round tummy (click), pats it once, notices the pinned sketch, presses launch.

S116. Medium 35mm from the open hatch looking in; dash frame-left, cradle glowing beside him."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world, pictures
from .pebble_seed_jars import _box

FRAMES = 360
SET = "escape_pod_interior"
CUES = {"harness_click": 5.500, "pinned_sketch_notice": 8.000, "launch_button_press": 13.750}
STILLS = (0.50, 2.50, 5.50, 7.50, 8.00, 10.00, 13.75, 14.96)

SEAT_AT = np.array([0.85, -0.62, 0.18])  # seated in the right pod seat (base top z0.63)
CRADLE_POS = np.array([0.0, 0.9, 0.55])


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


def camera(t):
    f = t * 24.0
    down = fx.smooth(f, 0, 120)
    look = np.array([0.3, 0.6, 0.95]) * (1.0 - down) + np.array([0.35, 0.5, 0.8]) * down
    return dict(at=(-0.85, -2.9, 1.5), look=(0.25, 0.25, 0.9), lens=35.0, blur=0.32)  # wider-left: mini-dash+sketch+button enter frame left


def dress(stage):
    kept = stage.kept
    kept["seed"] = props.capsule(stage)
    kept["helmet_rig"] = props.helmet(stage)
    from mathutils import Matrix as _Mx
    kept["seed"]["capsule"].matrix_world = _Mx.Translation(tuple(CRADLE_POS))  # seed home in cradle (S115 end state)
    strapm = stage.paint("s116_strapm", "#b07a3e", rough=0.55, metal=0.2)  # lighter webbing reads against dark suit
    kept["strap"] = _box(stage, "s116_strap", (0.0, 0.0, -60.0), (0.66, 0.045, 0.17), strapm)
    kept["buckle"] = _box(stage, "s116_buckle", (0.0, 0.0, -60.0), (0.16, 0.08, 0.18),
                          stage.paint("s116_bucklem", "#b9bec4", rough=0.35, metal=0.85))
    _dash = _box(stage, "s116_minidash", (-1.15, -0.55, 0.55), (0.55, 0.3, 0.85), stage.paint("s116_dashm", "#4a4f56", rough=0.5, metal=0.6))
    _dash.rotation_euler = (math.radians(-18.0), 0.0, 0.0)
    pic = stage.picture("s116_sketch", pictures.made("earth"), (-1.15, -0.72, 1.02), wide=0.34, turn=(65.0, 0.0, 0.0))  # pinned sketch on mini-dash (frame left)
    kept["btnmat"] = stage.glow("s116_btnring", world.GOLD, 1.2, lights=False)
    _stalk = _box(stage, "s116_btnstalk", (0.15, -1.05, 0.95), (0.09, 0.09, 0.6), stage.paint("s116_stalkm", "#4a4f56", rough=0.5, metal=0.6))  # button stalk under his pressing paw arc
    pts = [(0.15 + 0.12 * math.cos(a), -1.05 + 0.12 * math.sin(a) * 0.42, 1.25 + 0.12 * math.sin(a) * 0.91) for a in np.linspace(0, 2 * math.pi, 21)]  # ring tilted on stalk top
    cs, ts = props._tube(pts, 0.018, around=8)
    stage.shape("s116_btnring", cs, ts, material=kept["btnmat"])
    kept["btnball"] = _ball(stage, "s116_btnball", (0.15, -1.05, 1.25), (0.085, 0.03, 0.085),
                            stage.glow("s116_btnm", "#ffbf26", 1.0, lights=False))
    kept["lamp"] = stage.lamp(at=(0.0, 0.3, 2.5), strength=26, colour="#ffe2b8", size=0.4, name="s116_warm")


def act(t):
    f = t * 24.0
    climb = fx.smooth(f, 0, 59)
    at = np.array([0.35, -1.5, 0.0]) * (1.0 - climb) + SEAT_AT * climb  # starts south-west of seat, climbs in
    at = at + np.array([0.0, 0.0, 0.10 * mf.bump(f, 18, 22)])  # step up into the seat
    pose = dict(moves.alive(t, seed=116), at=tuple(at), heading=180.0 + 180.0 * fx.smooth(f, 20, 39))  # climbs north-facing, turns to face south (seat backrest behind)
    walk = acting_waddle = None
    step = fx.smooth(f, 0, 59)
    pose["foot_l"] = (0.0, 6.0 * step, 10.0 * step, 8.0, -15.0)  # legs swing up into the seat
    pose["foot_r"] = (0.0, 6.0 * step, 10.0 * step, 8.0, -15.0)
    pose["crouch"] = pose.get("crouch", 0.0) + 14.0 * climb * (1.0 - fx.smooth(f, 90, 40))
    pull = fx.smooth(f, 60, 50) * (1.0 - fx.smooth(f, 150, 30))  # pulls harness across
    pose["arm_r"] = mf.mix(mf.arm(10.0, 8.0, 12.0, 10.0, 0.0), mf.arm(28.0, 42.0, 18.0, 12.0, 0.0), pull)
    pat = mf.bump(f, 140, 26)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(-8.0, 45.0, 20.0, 12.0, 0.0), pat)  # pats strapped tummy once
    notice = fx.smooth(f, 180, 30)
    hover = fx.smooth(f, 240, 30)
    pose["arm_l"] = mf.arm(10.0, 8.0, 12.0, 10.0, 0.0)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(48.0, 30.0, 14.0, 12.0, 0.0), notice)  # right paw lifts toward sketch (west)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(64.0, 26.0, 8.0, 12.0, 0.0), fx.smooth(f, 300, 30))  # then presses the launch button f330
    pose["head_yaw"] = pose.get("head_yaw", 0.0) - 16.0 * notice + 10.0 * fx.smooth(f, 290, 40)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 6.0 * pat
    pose["breath"] = 0.5 + 0.5 * math.sin(2.0 * math.pi * t / 2.6) * (1.0 - 0.85 * fx.smooth(f, 330, 20))  # held breath at press
    pose["mouth"] = 0.06
    pose["eyes"] = mf.lids(0.10, 0.03)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    seed = kept["seed"]
    props.glow(stage, seed, 1.6)
    props.wear(stage, kept["helmet_rig"], on=1.0, t=t)
    from mathutils import Matrix as _Mx
    seed["capsule"].matrix_world = _Mx.Translation(tuple(CRADLE_POS))  # stays seated in cradle
    # harness strap across his lap, pulled in f60-132, buckle clicks home f132
    pull = fx.smooth(f, 60, 72)
    cx = SEAT_AT[0] + 0.18 * (1.0 - pull)
    kept["strap"].location = (cx, SEAT_AT[1] - 0.42, SEAT_AT[2] + 0.60)  # proud of belly fur
    kept["strap"].rotation_euler = (0.0, 0.0, 0.0)  # across lap facing south
    kept["strap"].scale = (0.25 + 0.75 * pull, 1.0, 1.0)
    kept["buckle"].location = (SEAT_AT[0], SEAT_AT[1] - 0.45, SEAT_AT[2] + 0.60)
    kept["buckle"].scale = (1.0, 1.0, 1.0) if f >= 132.0 else (0.001, 0.001, 0.001)
    pressk = fx.smooth(f, 330, 6)
    stage.glows(kept["btnmat"], 1.2 + 3.2 * pressk)  # gold ring brightens on the press
    kept["btnball"].scale = (1.0, 1.0, 1.0 - 0.35 * pressk)
