"""The lantern wakes: the gold pool that means someone was here.

S029. 50 mm from inside the loft, looking out of its round window. Ember climbs into
view past the glass with the gold lantern on her wrist, sets it on its iron bracket
(the cyan sensor band blinks once, an eye waking), the filament blooms and a warm
pool washes the wooden wall inside, over the drawing pins; she swings gently on the
bracket and pats the band twice as the light steadies.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, props, world

FRAMES = 330
SET = "loft"
CUES = {"ladder_creak": 1.500, "band_blinks": 4.500, "lantern_set": 5.500, "lantern_lit": 7.000, "light_steadies": 12.500}
STILLS = (1.50, 4.50, 7.00, 12.50, 13.70)

EMBER_AT = (0.1, -3.55, 1.55)
CAM_A = np.array([0.3, 0.8, 1.9])  # window + bracket lantern span both framed at 50 mm
LOOK_A = np.array([0.05, -3.1, 1.95])


def camera(t):
    """Near-locked from inside the loft, breathing slightly with the lantern's sway."""
    at = CAM_A + np.array([0.03 * math.sin(2 * math.pi * t / 4.8), 0.0, 0.025 * math.sin(2 * math.pi * t / 4.8 + 1.0)])
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=50.0, blur=0.5)


def dress(stage):
    kept = stage.kept
    for nm, col in (("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.glow("ember_lantern", "#ffc259", 2.0, lights=False)
    ember = keepers.bring(stage, "ember")
    ember.place(at=(EMBER_AT[0], EMBER_AT[1], 0.55), heading=4.0)
    kept["ember"] = ember
    kept["lantern_lamp"] = stage.lamp(at=(-0.6, -1.6, 2.2), strength=0, colour=world.GOLD, size=0.5, name="s029_pool")
    kept["wrist_lamp"] = stage.lamp(at=(0.45, -3.3, 2.0), strength=14, colour="#ffd9a0", size=0.25, name="s029_wrist")
    stage.lamp(at=(0.0, -1.2, 2.3), strength=12, colour="#ffe9c4", size=0.5, name="s029_fill")  # dim interior before the wake
    # Dust motes turning in the gold pool.
    kept["motes"] = fx.burst(40, 17, (0.0, -2.2, 2.0), speed=0.12, up=0.05, spread=(0.9, 0.5, 0.5),
                              size=(0.008, 0.02), life=(2.0, 3.5))
    kept["mote_mat"] = props._chalky(stage.paint("s029_mote", "#ffe9c4", rough=1.0), "#ffe9c4", see=0.5, soft=True)


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    from ..sets import loft as loftset
    ember = kept["ember"]
    # Ember climbs into view f0-53, settles the lantern f54-137, swings + pats the band.
    climb = fx.smooth(f, 0, 53)
    settle = fx.smooth(f, 54, 40) * (1.0 - fx.smooth(f, 150, 30))
    swing = fx.smooth(f, 150, 40)
    pat = mf.bump(f, 240, 12) + mf.bump(f, 272, 12)
    ember.place(at=(0.0, EMBER_AT[1], 0.55 + 0.75 * climb), heading=4.0)
    ember.tick(t, head_yaw=-10.0 * settle + 8.0 * pat, lean=10.0 * settle - 8.0 * swing * math.sin(2 * math.pi * t / 4.8),
               bob=0.008 * math.sin(2 * math.pi * 3.0 * t),
               arm_r_swing=46.0 * settle + 30.0 * pat, arm_l_swing=20.0 * settle)
    flick = 1.0 + 0.15 * math.sin(2 * math.pi * 3.0 * t)
    for _fn in ("flame_core", "flame_tip"):
        th = ember.things.get(_fn)
        if th is not None:
            th.scale = (flick, flick, flick)
    for _k, _o in ember.things.items():
        if "lantern" in _k.split(".")[0]:
            _o.hide_render = _o.hide_viewport = f >= 132  # wrist lantern until she sets it on the bracket
    wrist = stage.thing("s029_wrist")
    if wrist is not None:
        wrist.data.energy = 14.0 * (1.0 - settle)
    # The loft lantern: band blinks f108, filament blooms f138-221, steadies by f300.
    band = mf.bump(f, 108, 8)
    wake = fx.smooth(f, 138, 60)
    steady = fx.smooth(f, 260, 40)
    k = 0.12 + (0.35 + 0.65 * wake) * (0.75 + 0.25 * steady) + 0.5 * band * wake
    try:
        loftset.lantern(stage, min(1.4, k), swing=7.0 * swing * math.sin(2 * math.pi * t / 4.8))
    except Exception:
        pass
    pool = kept.get("lantern_lamp")
    if pool is not None:
        pool.data.energy = 55.0 * wake * (0.8 + 0.2 * steady)
    # Dust motes turning in the pool once lit.
    dt = (t - 138 / 24.0) % 3.5
    if wake > 0.05:
        places, there = fx.fly(kept["motes"], dt, pull=0.02, floor=1.2)
        if np.any(there):
            thing = props._motes(stage, "s029_motes", places[there], fx.fade(kept["motes"], dt)[there] * wake,
                                 material=kept["mote_mat"], round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape("s029_motes", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=kept["mote_mat"])
            stage.hide(thing, True)
