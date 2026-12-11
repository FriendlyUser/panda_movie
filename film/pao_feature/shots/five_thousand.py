"""Five thousand: deeper macro into the glass - the cyan readout resolves 5,000 under the frost-light, Pao's reflected eyes settle over it, heartbeat pulses in the light.

S088. Macro 50mm almost imperceptible push, focus drifting reflection<->
readout (loft set; capsule carried "up", readout parented to the capsule)."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf
import kit.panda as _P

from .. import moves, props
from ..sets import loft as loftset
from .pebble_seed_jars import _box

FRAMES = 360
SET = "loft"
CUES = {"readout_wakes": 2.000, "digits_five_thousand": 4.500, "eyes_reflected": 5.500, "heartbeat_begins": 11.250}
STILLS = (2.00, 4.50, 5.50, 11.25,)

PAO_AT = np.array([1.98, 1.5, 0.0])
HDG = -58.0
FWD = np.array([math.sin(math.radians(HDG)), -math.cos(math.radians(HDG)), 0.0])
RIGHT = np.array([math.cos(math.radians(HDG)), math.sin(math.radians(HDG)), 0.0])
SEGS = {
    "5": "afgcd", "0": "abcdef", ",": "",
}
SEG_POS = {
    "a": (0.0, 0.030, (0.038, 0.012)), "b": (0.020, 0.015, (0.012, 0.030)), "c": (0.020, -0.015, (0.012, 0.030)),
    "d": (0.0, -0.030, (0.038, 0.012)), "e": (-0.020, -0.015, (0.012, 0.030)), "f": (-0.020, 0.015, (0.012, 0.030)),
    "g": (0.0, 0.0, (0.038, 0.012)),
}  # thickened segments so digits read at macro distance


def _held_pos(t):
    pose = act(t)
    core = {k: v for k, v in pose.items() if k not in acting.EXTRA and k not in ("at", "heading", "yaw")}
    model = mf.Model(core)
    sock = _P.sockets(model)
    mid = (np.array(sock["palm_l"], float) + np.array(sock["palm_r"], float)) / 2.0
    M = acting.placed(pose)
    return M[:3, :3] @ mid + M[:3, 3]


def camera(t):
    """Almost imperceptible push, deeper into the glass than S087."""
    f = t * 24.0
    cap = _held_pos(t) + np.array([0.0, 0.0, 0.06])
    k = fx.smooth(f, 0, 350)
    at = cap + FWD * (0.27 - 0.05 * k) + np.array([0.0, 0.0, 0.09])
    look = cap + FWD * 0.02 + np.array([0.0, 0.0, -0.01])
    blur = 0.55 + 0.25 * math.sin(f * 0.03)  # focus racking gently reflection<->readout
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=blur)


def dress(stage):
    kept = stage.kept
    holder = stage.shape("s088_readout", np.array([[0, 0, 0], [0.01, 0, 0], [0, 0.01, 0]], float), np.array([[0, 1, 2]]), material=stage.paint("s088_readm", "#10151c", rough=0.6))
    holder.visible_shadow = False
    kept["holder"] = holder
    kept["digit_groups"] = []
    cyanm = stage.glow("s088_cyanm", "#39e6ff", 0.4, lights=False)
    text = "5,000"
    x0 = -0.062
    for di, ch in enumerate(text):
        grp = []
        if ch == ",":
            seg = _box(stage, "s088_seg_comma", (0.0, 0.0, 0.0), (0.009, 0.009, 0.003), cyanm)
            seg.parent = holder
            seg.location = (x0 + 0.018, -0.030, 0.004)
            seg.visible_shadow = False
            grp.append(seg)
        else:
            for sname in SEGS[ch]:
                dx, dy, (sx, sy) = SEG_POS[sname]
                seg = _box(stage, "s088_seg_%d%s" % (di, sname), (0.0, 0.0, 0.0), (sx, sy, 0.003), cyanm)
                seg.parent = holder
                seg.location = (x0 + dx, dy, 0.004)
                seg.visible_shadow = False
                grp.append(seg)
        kept["digit_groups"].append(grp)
        x0 += 0.042 if ch != "," else 0.020
    kept["greenlamp"] = stage.lamp(at=(1.67, 1.31, 0.80), strength=14, colour="#3dff7a", size=0.1, name="s088_green")
    kept["cyanlamp"] = stage.lamp(at=(1.67, 1.31, 0.72), strength=0, colour="#39e6ff", size=0.1, name="s088_cyanlamp")


def act(t):
    """Holds the capsule very still; blinks once at the number; ear twitch; eyes fill, do not spill."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=88), at=tuple(PAO_AT), heading=HDG)
    pose.update(props.ARMS["up"])
    pose["head_nod"] = pose.get("head_nod", 0.0) + 6.0 * fx.smooth(f, 30, 60)
    pose["eyes"] = mf.lids(max(0.85 * mf.bump(f, 148, 14), 0.9 * moves.blinks(t, seed=88, every=5.0)), 0.0)  # the one blink at the number
    pose["ears"] = ((4, 2), (4, 2))
    twitch = mf.bump(f, 200, 16)
    pose["ears"] = ((4 + 14 * twitch, 2 + 18 * twitch), (4, 2))  # one ear twitches
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.8)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        loftset.lantern(stage, 0.9, swing=0.7 * math.sin(2 * math.pi * t / 4.6))
        loftset.dust(stage, t)
        loftset.capsule(stage, False)
        seed = stage.kept["set"]["capsule"]
        props.carry(stage, seed, "up", t)
        props.glow(stage, seed, 2.8)
    except Exception:
        pass
    # readout parented to the capsule front base, digits resolving staggeredly
    try:
        pl = np.array(stage.socket("palm_l").translation, float)
        pr = np.array(stage.socket("palm_r").translation, float)
        cap = (pl + pr) / 2.0 + np.array([0.0, 0.0, 0.06])
        from mathutils import Matrix
        _m = Matrix.Identity(4)
        _m.col[0][:3] = RIGHT * 1.35
        _m.col[1][:3] = (0.0, 0.0, 1.35)
        _m.col[2][:3] = FWD
        _m.col[3][:3] = cap + FWD * 0.19 + np.array([0.0, 0.0, -0.045])  # in FRONT of the paws (paw fronts ~0.17)
        kept["holder"].matrix_world = _m
    except Exception:
        pass
    for gi, grp in enumerate(kept["digit_groups"]):
        ds = max(0.001, fx.smooth(f, 60 + gi * 16, 22))
        for seg in grp:
            seg.scale = (ds, ds, ds)
    beat = 0.5 + 0.5 * math.sin(2 * math.pi * max(0.0, f - 240) / 30.0) if f >= 240 else 0.3
    try:
        stage.glows("s088_cyanm", 0.8 + 7.0 * fx.smooth(f, 48, 40) + 3.0 * beat * fx.smooth(f, 240, 20))
        stage.lit(kept["greenlamp"], 14.0 + 10.0 * beat * fx.smooth(f, 240, 20))
        stage.lit(kept["cyanlamp"], 7.0 * fx.smooth(f, 48, 40))
    except Exception:
        pass
