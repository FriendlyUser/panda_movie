"""The goodbye to Earth is wordless and dignified: silhouettes on a diagonal, smallest last.

S016. 24 mm extreme wide and low, the boarding gantry running as a diagonal from lower
left to the warm square hatch at upper right. Locked at the foot of the gantry as its
ramp lights hum on in banks; Twiga's long silhouette leads, then Frankie, Kibo bounding
two steps at a time with Ember's lantern bobbing beside her, Pebble pausing to touch
the rail; Pao last, vial glowing at his chest, stops at the hatch to look back once
down the long ramp at the dark yard; then turns back to the light and steps through as
the warm rectangle narrows.

The walkers are the four Keeper rigs + Pao on the gantry diagonal (the set's gantry
tower dressed with a lit ramp). Dusk key: amber lamps in banks, starlight above.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 390
SET = "ark_yard"
CUES = {"ramp_lights": 1.000, "first_walker": 2.750, "pao_pauses": 11.000, "hatch_begins": 15.000}
STILLS = (1.00, 2.75, 11.00, 15.00, 16.00)

# Gantry diagonal: from lower-left yard (-2, -4) up to hatch at rocket (6.6, 3.2, 10.4).
FOOT = np.array([-2.2, -4.2, 0.5])
HATCH = np.array([4.4, 4.9, 11.6])
CAM_A = np.array([-4.0, -15.0, 1.5])
LOOK_A = np.array([0.8, 0.8, 4.6])
WALKERS = ("twiga", "frankie", "kibo", "ember", "pebble")


def camera(t):
    """Locked at the foot of the gantry to f119; crane up five metres with an eight-degree
    tilt up following the walkers, ending tight on the hatch light."""
    k = fx.smooth(t, 5.0, 13.0)
    at = CAM_A + np.array([0.0, 0.6 * k, 2.2 * k])
    look = LOOK_A + np.array([1.0 * k, 0.6 * k, 1.6 * k])
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.5)


def _ramp_at(u):
    """A point u of the way along the gantry diagonal (FOOT to HATCH), on its surface."""
    p = FOOT * (1.0 - u) + HATCH * u
    p[2] += 0.35
    return p


def dress(stage):
    kept = stage.kept
    stage.sky("#1b1e36", 0.3)  # twilight indigo for the boarding
    stage.air("#3d3650", start=14.0, depth=55.0, thick=0.35)  # dusk air, not the yard's amber fog
    for _o in list(stage.scene.objects):
        if _o.type == "LIGHT":
            if _o.data.type == "SUN":
                _o.data.energy = 0.35
            elif _o.data.energy > 200:
                _o.data.energy = 120.0  # kill the midday fill; ramp/hatch lamps carry the shot
    for _o in list(stage.scene.objects):
        if "crate" in _o.name:
            _o.hide_render = _o.hide_viewport = True  # foreground crates were blocking the queue
    # Ramp light banks along the diagonal: small glowing spheres on posts (left side).
    kept["ramp_lamps"] = []
    for i in range(6):
        lamp_mat = stage.glow("s016_ramplamp%d" % i, "#ffc27a", 0.0, lights=False)  # own material per bank
        u = 0.08 + 0.16 * i
        p = _ramp_at(u) + np.array([-0.55, -0.55, 0.25])
        lamp = stage.shape("s016_ramplamp%d" % i,
                           np.array([(0.09 * math.cos(a), 0.09 * math.sin(a), 0.09 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)] + [(0, 0, 0.09)], float),
                           np.array([[j, (j + 1) % 8, 8] for j in range(8)]), material=lamp_mat)
        lamp.location = tuple(p)
        lamp.visible_shadow = False
        kept["ramp_lamps"].append((lamp, u, lamp_mat))
    # Ramp stringers + handrail tubes along the diagonal (treads sit between them).
    _rdir = HATCH - FOOT; _rdir[2] = 0.0; _rdir = _rdir / float(np.linalg.norm(_rdir))
    _rside = np.array([-_rdir[1], _rdir[0], 0.0])
    _str_mat = stage.paint("s016_stringer", "#4a5058", rough=0.55, metal=0.7)
    for _sgn in (-1, 1):
        for _lift, _nm in ((0.0, "stringer"), (0.85, "rail")):
            _pts = []
            for _u in (0.0, 0.5, 1.0):
                _p = FOOT * (1.0 - _u) + HATCH * _u + _rside * (_sgn * 0.72) + np.array([0.0, 0.0, _lift - 0.12 * _u])
                _pts.append(tuple(_p))
            _cs, _ts = props._tube(_pts, 0.045 if _nm == "rail" else 0.06, around=8)
            stage.shape("s016_%s%d" % (_nm, _sgn), _cs, _ts, material=_str_mat)
    # Stair treads up the diagonal so the walkers have somewhere to stand.
    _tread_mat = stage.paint("s016_tread", "#5a6068", rough=0.6, metal=0.6)
    for _i in range(15):
        _p = _ramp_at(_i / 14.0)
        _box(stage, "s016_tread%d" % _i, _p + np.array([0.0, 0.0, -0.10]), (1.35, 1.35, 0.12), _tread_mat, turn_z=0.78)
    # The hatch: warm glowing rectangle at the rocket, door begins to swing at f360.
    hatch_mat = stage.glow("s016_hatch", "#ffce8a", 2.4, lights=False)
    hatch = stage.shape("s016_hatch", np.array([[-0.55, 0, -0.85], [0.55, 0, -0.85], [0.55, 0, 0.85], [-0.55, 0, 0.85]], float),
                        np.array([[0, 1, 2], [0, 2, 3]]), material=hatch_mat)
    hatch.location = tuple(HATCH)
    hatch.rotation_euler = (0.0, 0.0, math.radians(-38.0))
    hatch.visible_shadow = False
    kept["hatch"] = hatch
    kept["hatch_mat"] = hatch_mat
    # Keepers on the ramp, staggered.
    stage.paint("twiga_gold", "#d9a84d", rough=0.85)
    stage.paint("twiga_head", "#e0b363", rough=0.85)
    stage.paint("twiga_spot", "#734d29", rough=0.9)
    stage.paint("twiga_dark", "#61442a", rough=0.9)
    stage.paint("frankie_sage", "#7a8c6a", rough=0.9)
    stage.paint("frankie_head", "#8c9a7a", rough=0.85)
    stage.paint("frankie_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("frankie_dark", "#403e38", rough=0.8)
    stage.paint("frankie_wood", "#8c6842", rough=0.9)
    stage.paint("kibo_charcoal", "#33353a", rough=0.9)
    stage.paint("kibo_pale", "#b8b4a8", rough=0.85)
    stage.paint("kibo_harness", "#bf7333", rough=0.8)
    stage.paint("kibo_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("ember_terra", "#cc6b33", rough=0.9)
    stage.paint("ember_dark", "#804226", rough=0.9)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.paint("ember_eye", "#141212", rough=0.5)
    stage.paint("ember_iron", "#383534", rough=0.6, metal=0.6)
    stage.glow("ember_lantern", "#ffc259", 2.0, lights=False)
    stage.paint("pebble_navy", "#22304f", rough=0.9)
    stage.paint("pebble_white", "#eceae4", rough=0.9)
    stage.paint("pebble_orange", "#f2a633", rough=0.8)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_steel", "#8c8f94", rough=0.85, metal=0.85)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    stage.paint("pebble_eye", "#0d0d0f", rough=0.35)
    kept["keepers"] = {}
    for name in WALKERS:
        rig = keepers.bring(stage, name)
        rig.place(at=tuple(FOOT), heading=144.0)
        kept["keepers"][name] = rig
    # Pao's vial at his chest (pulsing in tick).
    from .pebble_seed_jars import _jar
    kept["vial"] = _jar(stage, "s016_vial", tuple(FOOT + np.array([0.0, 0.0, -60.0])), tuple(FOOT))
    kept["vial"].scale = (0.8, 0.8, 0.8)
    seed_glow = stage.glow("s016_seedglow", world.GREEN, 1.6, lights=False)
    kept["vial_seed_mat"] = seed_glow
    vseed = stage.shape("s016_vseed", np.array([[0, 0, 0], [0.02, 0, 0], [0.01, 0.015, 0.012]], float),
                        np.array([[0, 1, 2]]), material=seed_glow)
    vseed.scale = (0.8, 0.8, 0.8)
    vseed.visible_shadow = False
    kept["vseed"] = vseed
    # Dusk: dim the yard sun feel via a warm low lamp + dark sky handled by set; dust streaks.
    kept["dust"] = fx.burst(160, 37, (0.0, 0.0, 1.0), speed=0.8, up=0.25, spread=(6.0, 5.0, 2.5),
                            size=(0.01, 0.04), life=(3.0, 6.0))
    kept["dust_mat"] = props._chalky(stage.paint("s016_dust", "#c9a86a", rough=1.0), "#c9a86a", see=0.25, soft=True)


def _walker_u(name, f):
    """Progress along the ramp: each keeper climbs in sequence, Pao last with a pause."""
    starts = {"twiga": 66, "frankie": 92, "kibo": 120, "ember": 135, "pebble": 160, "pao": 190}
    ends = {"twiga": 145, "frankie": 170, "kibo": 195, "ember": 215, "pebble": 248, "pao": 264}
    if name == "pao":
        return fx.smooth(f, 190, 74) * 0.96 + 0.04 * fx.smooth(f, 312, 40)  # trails Pebble, at hatch for the pause
    s, e = starts[name], ends[name]
    u = fx.smooth(f, s, e - s)
    if name == "kibo":
        u = u * u * (3.0 - 2.0 * u)  # bounds: ease kept simple
    return u


def act(t):
    """Smallest last: climbs, pauses at the hatch to look back (f264-f311), turns to
    the light, steps through as the door narrows (f352+)."""
    f = t * 24.0
    u = _walker_u("pao", f)
    pause = fx.smooth(f, 264, 12) * (1.0 - fx.smooth(f, 312, 14))
    step_in = fx.smooth(f, 352, 30)
    pos = _ramp_at(u) + np.array([0.7 * step_in, 1.0 * step_in, 0.0])
    pose = dict(moves.alive(t, seed=16), at=tuple(pos), heading=144.0 - 180.0 * pause)  # no backward spin when stepping in
    # Vial clutched at chest throughout.
    pose["arm_l"] = mf.arm(18.0, 34.0, 26.0, 16.0)
    pose["arm_r"] = mf.arm(18.0, 34.0, 26.0, 16.0)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 24.0 * pause
    pose["head_nod"] = pose.get("head_nod", 0.0) + 6.0 * pause
    if u > 0.02 and u < 0.98 and pause < 0.5:
        pose["crouch"] = pose.get("crouch", 0.0) + 3.0 * math.sin(2 * math.pi * (f - 246) / 16.0)
    pose = moves.face(pose, "resolve", 0.5 * fx.smooth(f, 312, 20))
    pose["eyes"] = mf.lids(max(0.2 * pause, moves.blinks(t)), 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Ramp lights hum on in banks, one after another.
    for lamp, u, lamp_mat in kept["ramp_lamps"]:
        on = fx.smooth(f, 24 + 18 * (u * 6), 10)
        stage.glows(lamp_mat, 2.4 * on)
    # Walkers climb the diagonal in sequence; Pebble pauses to touch the rail (lean).
    _dir = HATCH - FOOT
    _dir[2] = 0.0
    _dir = _dir / max(1e-6, float(np.linalg.norm(_dir)))
    _side = np.array([-_dir[1], _dir[0], 0.0])
    for _idx, (name, rig) in enumerate(kept["keepers"].items()):
        u = _walker_u(name, f)
        _start = FOOT - _dir * (_idx * 1.15) + _side * (((_idx % 2) * 2 - 1) * 0.45)
        _end = HATCH + _dir * 1.1 + _side * (((_idx % 2) * 2 - 1) * 0.35)
        p = _start * (1.0 - u) + _end * u
        rail_touch = mf.bump(f, 250, 18) if name == "pebble" else 0.0
        rig.place(at=tuple(p), heading=144.0)
        rig.tick(t, head_yaw=6.0 * math.sin(2 * math.pi * t / 4.0), lean=10.0 + 4.0 * rail_touch,
                 bob=0.004 * math.sin(2 * math.pi * t / 3.4))
        for _th in rig.things.values():
            _th.hide_render = _th.hide_viewport = u > 0.97  # stepped through the hatch
    # Hatch door narrows as it begins to swing (f360+): scale x down.
    swing = fx.smooth(f, 360, 26)
    hatch = kept["hatch"]
    hatch.scale = (1.0 - 0.85 * swing, 1.0, 1.0)
    stage.glows(kept["hatch_mat"], 2.4 * (1.0 - 0.5 * swing))
    # Vial at Pao's chest, pulsing on the beat.
    if stage.pao is not None:
        chest = props._np(stage.socket("chest"))[:3, 3] + np.array([0.0, 0.0, 0.0])  # socket sits on the chest front
        kept["vial"].location = tuple(chest)
        kept["vseed"].location = tuple(chest + np.array([0.0, 0.0, 0.02]))
    pulse = 0.75 + 0.45 * math.exp(-3.0 * (f % 15) / 15.0)
    stage.glows(kept["vial_seed_mat"], 1.8 * pulse)
    # Wind dust crossing left to right.
    places, there = fx.fly(kept["dust"], t, pull=0.2, floor=0.2)
    if np.any(there):
        thing = props._motes(stage, "s016_dust", places[there] + np.array([0.35 * t, 0.0, 0.0]),
                             fx.fade(kept["dust"], t)[there], material=kept["dust_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s016_dust", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                            np.array([[0, 1, 2]]), material=kept["dust_mat"])
        stage.hide(thing, True)
