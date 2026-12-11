"""Warning groan: lantern swings sharp, seismic groan shudders the room, dust threads fall; Pao eyes his still belly, then the window; glass ticks quicken behind him as he clutches the seed.

S092. Medium 35mm, slow tilt toward the window then snap back to Pao
(loft set; capsule at chest)."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props
from ..sets import loft as loftset

FRAMES = 360
SET = "loft"
CUES = {"lantern_swings": 1.000, "seismic_groan": 4.000, "eyes_to_belly": 7.000, "glass_ticks_quicken": 12.000}
STILLS = (1.00, 4.00, 7.00, 12.00,)

PAO_AT = np.array([2.12, 1.59, 0.0])  # stepped clear of table, back clear of +x wall (2.50)
WIN = np.array([2.6, 2.7, 2.35])  # broken corner / failing pane direction (not the front window)


def camera(t):
    """Slowly tilting toward the window, then snapping back to Pao."""
    f = t * 24.0
    at = np.array([0.2, -0.5, 1.18])  # lowered: baseline pitch ~+1deg puts PANE cracks inside frame top  # on the broken-corner -> PANE diagonal (loft VIEWS crack): cracks read behind him
    tilt = mf.bump(f, 30, 170)  # toward window f30-200, snapped back by f228
    look_pao = PAO_AT + np.array([-0.1, -0.05, 1.25])
    look = look_pao * (1.0 - 0.28 * tilt) + WIN * (0.28 * tilt)  # moderate tilt; baseline already holds pane+cracks behind him
    shake = 2.5 * math.sin(f * 0.9) * fx.smooth(f, 48, 20) * (1.0 - fx.smooth(f, 150, 60))
    at = at + np.array([0.01 * shake, 0.008 * math.cos(f * 0.8) * shake, 0.01 * shake])
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    kept["greenlamp"] = stage.lamp(at=(1.9, 1.45, 0.85), strength=12, colour="#3dff7a", size=0.12, name="s092_green")
    kept["threads"] = fx.burst(20, 92, (0.8, -0.5, 2.3), speed=0.05, up=-0.15, spread=(1.4, 1.8, 0.2), life=(2.5, 4.0), size=(0.02, 0.05))
    kept["thread_mat"] = props._chalky(stage.paint("s092_threadm", "#cbbfa8", rough=1.0), "#cbbfa8", see=0.45, soft=True)


def act(t):
    """Still at the groan's start; eyes slide to his still belly; ears up at the ticking; clutches the seed tighter."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=92), at=tuple(PAO_AT), heading=-58.0)
    pose.update(props.ARMS["chest"])
    belly = mf.bump(f, 150, 90)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 16.0 * belly  # waryб eyes down to his belly
    pose["head_yaw"] = 16.0 * fx.smooth(f, 200, 40)  # then toward the window
    ears_up = fx.smooth(f, 228, 40)
    pose["ears"] = ((4 - 6 * ears_up, 2 - 2 * ears_up), (4 - 6 * ears_up, 2 - 2 * ears_up))
    clutch = fx.smooth(f, 240, 50)
    pose["bow"] = pose.get("bow", 0.0) + 8.0 * clutch
    pose["crouch"] = pose.get("crouch", 0.0) + 4.0 * clutch + 1.2 * math.sin(f * 0.8) * mf.bump(f, 80, 80)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.2)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        swing = 13.0 * math.sin(2 * math.pi * t / 1.9) * (1.0 - fx.smooth(f, 47, 80)) + 2.5 * math.sin(2 * math.pi * t / 4.6)
        loftset.lantern(stage, 1.0, swing=swing)  # swings SHARPLY at f0-47, settling after
        loftset.crack(stage, 0.30 + 0.55 * fx.smooth(f, 180, 110))  # creeping cracks visible behind him by f288
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "chest", t)
        props.frost(stage, seed, 0.15)
        props.glow(stage, seed, 2.4)
        _pl = np.array(stage.socket("palm_l").translation, float)
        _pr = np.array(stage.socket("palm_r").translation, float)
        kept["greenlamp"].location = tuple((_pl + _pr) / 2.0 + np.array([0.0, 0.0, 0.10]))
    except Exception:
        pass
    if f >= 48:  # dust falls from the beams in soft threads during the groan
        dtf = (t - 96 / 24.0) % 3.4
        places, there = fx.fly(kept["threads"], dtf, pull=fx.EARTH, floor=0.05)
        if np.any(there):
            thing = props._motes(stage, "s092_threads", places[there], fx.fade(kept["threads"], dtf)[there] * fx.smooth(f, 60, 30) * (1.0 - fx.smooth(f, 200, 60)), material=kept["thread_mat"], round_=True)
            stage.hide(thing, False)
