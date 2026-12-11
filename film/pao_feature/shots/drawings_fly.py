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
LAMP_AT = np.array([-1.95, 0.25, 2.72])
FLIGHTS = {
    "earth": (36, 150, np.array([0.8, -1.6, 1.5])),
    "bamboo": (60, 150, np.array([1.2, -0.6, 1.9])),
    "seed": (84, 150, np.array([1.0, -1.0, 1.7])),
    "panda_helmet": (108, 150, np.array([0.9, -1.3, 1.6])),
    "pod": (120, 150, np.array([1.1, -0.8, 1.8])),
    "keepers": (150, 203, np.array([0.85, -1.35, 1.5])),
}


def _bez(a, b, c, u):
    return a * (1 - u) * (1 - u) + b * (2 * (1 - u) * u) + c * (u * u)


def _fly_pos(name, f):
    t0, t1, ctrl = FLIGHTS[name]
    return _bez_cache[name], ctrl, t0, t1


_bez_cache = {}


def camera(t):
    """Whip-pan following the drawings, settling on the cyan lamp."""
    f = t * 24.0
    at = np.array([0.55, -2.05, 1.3]) + np.array([0.03 * math.sin(f * 1.6), 0.02 * math.cos(f * 1.3), 0.03 * math.sin(f * 1.9)])
    earth_p = _bez_cache.get("earth", np.array([2.42, -0.98, 1.35]))
    keep_p = _bez_cache.get("keepers", np.array([2.42, 1.86, 1.45]))
    look_e = earth_p
    look_k = keep_p
    look_l = LAMP_AT + np.array([0.0, 0.0, -0.1])
    w1 = fx.smooth(f, 120, 40)
    w2 = fx.smooth(f, 210, 45)
    look = look_e * (1.0 - w1) + look_k * w1 * (1.0 - w2) + look_l * w2
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    kept["drawings"] = {}
    for name in FLIGHTS:
        _bez_cache[name] = np.array([2.42, {"earth": -0.98, "bamboo": -1.68, "seed": 1.14, "panda_helmet": 0.43, "pod": -0.28, "keepers": 1.86}[name], 1.35])
    try:
        for thing, top in stage.kept["set"]["drawings"]:
            nm = thing.name.replace("loft_drawing_", "")
            if nm in FLIGHTS:
                kept["drawings"][nm] = (thing, thing.matrix_world.copy())
    except Exception:
        pass
    kept["lampball"] = stage.shape("s095_lamp", np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float), np.array([[0, 1, 2]]), material=stage.glow("s095_lampm", "#39e6ff", 0.5, lights=False))
    kept["lampball"].location = tuple(LAMP_AT)
    kept["lampball"].visible_shadow = False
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
    pose["head_tilt"] = 8.0 * fx.smooth(f, 290, 30)
    pose["eyes"] = mf.lids(0.4, 0.0)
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
            t0, t1, ctrl = FLIGHTS[name]
            u = fx.smooth(f, t0, t1 - t0)
            start = _bez_cache[name]
            pos = _bez(start, ctrl, HOLE, u)
            _bez_cache[name] = pos
            rest_pos = Vector(rest.translation)
            rot = Euler((u * 5.0, u * 3.0, u * 4.0)).to_matrix().to_4x4()
            thing.matrix_world = Matrix.Translation(Vector(pos)) @ rot @ Matrix.Translation(-rest_pos) @ rest
            if name == "keepers" and f > 192:  # vanishes into the mist at the hole
                s = max(0.05, 1.0 - 0.9 * fx.smooth(f, 192, 14))
                thing.scale = (s, s, s)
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
