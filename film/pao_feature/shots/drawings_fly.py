"""Drawings fly: pins pop, the earth drawing tears free past camera, drawing after drawing peels and spins to the hole; keepers flashes close in tragic macro then vanishes; the cyan lamp at the steps ticks steady as mist thins.

S095. Medium 35mm whip-pan following the drawings (loft set; set drawings
animated via their rest matrices off the top-edge hang)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 330
SET = "loft"
CUES = {"first_drawing_tears": 1.500, "keepers_flash": 6.000, "drawing_vanishes": 8.000, "cyan_lamp_blinks": 10.500, "tick_tick": 13.000}
STILLS = (1.50, 6.00, 8.00, 10.50, 13.00,)

PAO_AT = np.array([1.72, 0.95, 0.0])
HOLE = np.array([2.6, 2.8, 2.3])
LAMP_AT = np.array([-1.95, -0.55, 2.15])  # on the steps' south face: visible from below-deck settle camera
FLIGHTS = {
    "earth": (36, 150, np.array([0.8, -1.6, 1.5])),
    "bamboo": (60, 150, np.array([1.2, -0.6, 1.9])),
    "seed": (84, 150, np.array([1.0, -1.0, 1.7])),
    "panda_helmet": (108, 150, np.array([0.9, -1.3, 1.6])),
    "pod": (120, 150, np.array([1.1, -0.8, 1.8])),
    "keepers": (150, 203, np.array([0.85, -1.35, 1.5])),  # close pass ~0.7m from camera at f168-185
}


def _ball95(stage, name, centre, radii, material):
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


def _bez(a, b, c, u):
    return a * (1 - u) * (1 - u) + b * (2 * (1 - u) * u) + c * (u * u)


REST = {"earth": np.array([2.42, -0.98, 1.35]), "bamboo": np.array([2.42, -1.68, 1.35]), "seed": np.array([2.42, 1.14, 1.35]), "panda_helmet": np.array([2.42, 0.43, 1.35]), "pod": np.array([2.42, -0.28, 1.35]), "keepers": np.array([2.42, 1.86, 1.45])}  # immutable rest anchors (pure function of f)


def _fly_pos(name, f):
    t0, t1, ctrl = FLIGHTS[name]
    u = fx.smooth(f, t0, t1 - t0)
    return _bez(REST[name], ctrl, HOLE, u), u


def camera(t):
    """Whip-pan following the drawings, settling on the cyan lamp."""
    f = t * 24.0
    at = np.array([0.55, -2.05, 1.3]) + np.array([0.03 * math.sin(f * 1.6), 0.02 * math.cos(f * 1.3), 0.03 * math.sin(f * 1.9)]) + np.array([0.3, -0.4, 0.15]) * fx.smooth(f, 210, 45)  # settle pulls back
    look_e, _ue = _fly_pos("earth", f)
    look_k, _uk = _fly_pos("keepers", f)
    look_l = LAMP_AT * 0.55 + (PAO_AT + np.array([0.0, 0.0, 1.05])) * 0.45  # settle frames lamp (left) + Pao shoulder/seed glow (right)
    w1 = fx.smooth(f, 120, 40)
    w2 = fx.smooth(f, 210, 45)
    look = look_e * (1.0 - w1) + look_k * w1 * (1.0 - w2) + look_l * w2
    lens = 35.0 - 15.0 * w2  # widen on settle so lamp + Pao share the frame
    return dict(at=tuple(at), look=tuple(look), lens=lens, blur=0.35)


def dress(stage):
    kept = stage.kept
    kept["drawings"] = {}
    for name in FLIGHTS:
        pass  # REST anchors are module constants (pure paths)
    try:
        for thing, top in stage.kept["set"]["drawings"]:
            nm = thing.name.replace("loft_drawing_", "")
            if nm in FLIGHTS:
                kept["drawings"][nm] = (thing, thing.matrix_world.copy())
    except Exception:
        pass
    _hous = _ball95(stage, "s095_lamphousing", tuple(LAMP_AT + np.array([0.0, 0.06, 0.02])), (0.055, 0.055, 0.07), stage.paint("s095_housem", "#2c3138", rough=0.5, metal=0.6))  # real visible fixture on the steps
    kept["lampball"] = _ball95(stage, "s095_lamp", tuple(LAMP_AT + np.array([0.0, -0.02, 0.03])), (0.045, 0.045, 0.045), stage.glow("s095_lampm", "#39e6ff", 0.5, lights=False))
    kept["lamp"] = stage.lamp(at=tuple(LAMP_AT), strength=0, colour="#39e6ff", size=0.25, name="s095_cyanlamp")
    kept["stream"] = fx.burst(20, 95, (0.4, 0.0, 1.2), speed=0.2, up=0.05, spread=(1.2, 1.6, 0.8), life=(1.4, 2.4), size=(0.03, 0.08))
    kept["stream_mat"] = props._chalky(stage.paint("s095_streamm", "#d8e2ea", rough=1.0), "#d8e2ea", see=0.35, soft=True)


def act(t):
    """Crouched over the seed at frame edge; head follows the flying drawings, then turns to the cyan lamp."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=95), at=tuple(PAO_AT), heading=-58.0)
    pose.update(props.ARMS["chest"])
    pose["crouch"] = pose.get("crouch", 0.0) + 12.0
    pose["bow"] = pose.get("bow", 0.0) + 16.0
    pose["head_yaw"] = 30.0 * fx.smooth(f, 290, 30)  # turns his head toward the cyan lamp
    pose["head_nod"] = pose.get("head_nod", 0.0) - 14.0 * fx.smooth(f, 290, 30)  # chin up-left at the lamp
    pose["head_tilt"] = 8.0 * fx.smooth(f, 290, 30)
    pose["eyes"] = mf.lids(0.4 * (1.0 - fx.smooth(f, 240, 40)), 0.0)  # opens toward the lamp late
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 2.8)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        from mathutils import Matrix, Euler, Vector
        loftset.lantern(stage, 0.75, swing=4.0 * math.sin(2 * math.pi * t / 2.0))
        loftset.alarm(stage, 4.0 + f / 24.0, k=1.0)
        loftset.burst(stage, 3.0 + f / 24.0)
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "chest", t)
        props.frost(stage, seed, 0.15)
        props.glow(stage, seed, 2.4)
        for name, (thing, rest) in kept.get("drawings", {}).items():
            pos, u = _fly_pos(name, f)  # PURE path from immutable REST (no stateful cache)
            rest_pos = Vector(rest.translation)
            damp = (1.0 - 0.85 * fx.smooth(f, 165, 25)) if name == "keepers" else 1.0  # faces lens during the close pass
            rot = Euler((u * 5.0 * damp, u * 3.0 * damp, u * 4.0 * damp)).to_matrix().to_4x4()
            thing.matrix_world = Matrix.Translation(Vector(pos)) @ rot @ Matrix.Translation(-rest_pos) @ rest
            _sc = 1.0
            if u >= 0.92:  # ALL drawings scale out past the hole (no frozen hoverers at f252+)
                _sc = max(0.05, 1.0 - 0.95 * fx.smooth(u, 0.92, 0.08))  # duration 0.08 (not end frame!) so scale-out completes by u=1
            thing.scale = (_sc, _sc, _sc)
            try:
                stage.hide(thing, u >= 0.98)  # gone past the hole: no frozen hoverers
            except Exception:
                pass
    except Exception:
        pass
    try:
        blink = max(mf.bump(f, 244, 16), 0.75 * mf.bump(f, 300, 10), 0.25)
        stage.glows("s095_lampm", 0.5 + 5.0 * blink)
        stage.lit(kept["lamp"], 60.0 * blink)
    except Exception:
        pass
    if f >= 120:  # mist streaming, thinning around the lamp late
        dtf = (t - 144 / 24.0) % 2.0
        places, there = fx.fly(kept["stream"], dtf, pull=0.5, floor=0.1)
        if np.any(there):
            pp = places[there].copy()
            pp = pp + (HOLE - np.array([0.4, 0.0, 1.2])) * (dtf / 2.0) * 0.85
            thing = props._motes(stage, "s095_stream", pp, fx.fade(kept["stream"], dtf)[there] * fx.smooth(f, 120, 25) * (1.0 - 0.55 * fx.smooth(f, 240, 60)), material=kept["stream_mat"], round_=True)
            stage.hide(thing, False)
