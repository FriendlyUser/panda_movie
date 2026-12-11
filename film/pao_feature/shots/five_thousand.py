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

FRAMES = 360
SET = "loft"
CUES = {"readout_wakes": 2.000, "digits_five_thousand": 4.500, "eyes_reflected": 5.500, "heartbeat_begins": 11.250}
STILLS = (2.00, 4.50, 5.50, 11.25,)

PAO_AT = np.array([1.98, 1.5, 0.0])
HDG = -58.0
FWD = np.array([math.sin(math.radians(HDG)), -math.cos(math.radians(HDG)), 0.0])
RIGHT = np.array([math.cos(math.radians(HDG)), math.sin(math.radians(HDG)), 0.0])

def _held_pos(t):
    pose = act(t)
    core = {k: v for k, v in pose.items() if k not in acting.EXTRA and k not in ("at", "heading", "yaw")}
    model = mf.Model(core)
    sock = _P.sockets(model)
    mid = (np.array(sock["palm_l"], float) + np.array(sock["palm_r"], float)) / 2.0
    M = acting.placed(pose)
    return M[:3, :3] @ mid + M[:3, 3]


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
    """Almost imperceptible push, deeper into the glass than S087."""
    f = t * 24.0
    cap = _held_pos(t) + np.array([0.0, 0.0, 0.06])
    k = fx.smooth(f, 0, 350)
    at = cap + FWD * (0.36 - 0.05 * k) + np.array([0.0, 0.0, 0.09])  # wider macro: seed + readout + reflected eyes all read
    look = cap + FWD * 0.02 + np.array([0.0, 0.0, -0.01])
    blur = 0.55 + 0.25 * math.sin(f * 0.03)  # focus racking gently reflection<->readout
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=blur)


def dress(stage):
    kept = stage.kept
    try:
        props.years(stage, stage.kept["set"]["capsule"])  # big readout case (repositioned camera-relative in tick)
        props.shoot(stage, stage.kept["set"]["capsule"])
    except Exception:
        pass
    _eyem = props._chalky(stage.paint("s088_eyem", "#a8d8d0", rough=1.0), "#a8d8d0", glow=0.30, see=0.22, soft=True)  # translucent soft reflection (NEON spec)
    _catchm = props._chalky(stage.paint("s088_catchm", "#e8fff8", rough=1.0), "#e8fff8", glow=0.5, see=0.50, soft=True)
    kept["ghost_l"] = _ball(stage, "s088_ghost_l", (1.67, 1.31, 0.85), (0.009, 0.011, 0.003), _eyem)  # fits inside the open glass gap between paws
    kept["ghost_r"] = _ball(stage, "s088_ghost_r", (1.67, 1.31, 0.85), (0.009, 0.011, 0.003), _eyem)
    kept["catch_l"] = _ball(stage, "s088_catch_l", (1.67, 1.31, 0.85), (0.004, 0.005, 0.003), _catchm)
    kept["catch_r"] = _ball(stage, "s088_catch_r", (1.67, 1.31, 0.85), (0.004, 0.005, 0.003), _catchm)
    kept["ghost_l"].scale = kept["ghost_r"].scale = kept["catch_l"].scale = kept["catch_r"].scale = (0.001, 0.001, 0.001)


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
    except Exception:
        pass
    # big readout (props.years) brought square-on to camera lower-right, as seed.py does;
    # strip/readout/frost/glow breathe on the capsule's own built-ins, heartbeat from f240
    beat = 0.5 + 0.5 * math.sin(2 * math.pi * max(0.0, f - 240) / 30.0) if f >= 240 else 0.3
    try:  # reflected eye patches settle onto the glass from f110 (eyes_reflected cue f132)
        _pl2 = np.array(stage.socket("palm_l").translation, float)
        _pr2 = np.array(stage.socket("palm_r").translation, float)
        _cap2 = (_pl2 + _pr2) / 2.0 + np.array([0.0, 0.0, 0.06])
        _gs = max(0.001, fx.smooth(f, 110, 30))
        for _gk, _ck, _sgn in (("ghost_l", "catch_l", -1), ("ghost_r", "catch_r", 1)):
            _g = kept[_gk]
            _g.scale = (_gs, _gs, _gs)
            _gp = _cap2 + FWD * 0.078 + RIGHT * (0.014 * _sgn) + np.array([0.0, 0.0, 0.030])  # outer edge 0.025 < paw gap 0.028
            _g.location = tuple(_gp)
            _g.rotation_euler = (0.0, math.radians(90.0), math.radians(HDG - 90.0))  # local Z -> FWD (NEON verified)
            _c = kept[_ck]
            _c.scale = (_gs, _gs, _gs)
            _c.location = tuple(_gp + FWD * 0.006 + np.array([0.0, 0.0, 0.004]))
            _c.rotation_euler = _g.rotation_euler
    except Exception:
        pass
    try:
        _seed = stage.kept["set"]["capsule"]
        props.frost(stage, _seed, 0.15)
        props.readout(stage, _seed, k=0.4 + 0.8 * fx.smooth(f, 48, 60) + 0.5 * beat * fx.smooth(f, 240, 20))
        props.glow(stage, _seed, 1.8 + 0.9 * beat * fx.smooth(f, 240, 20))
        props.years(stage, _seed, k=fx.smooth(f, 48, 60))
        _cam = camera(t)
        _at = np.array(_cam["at"], float)
        _ahead = np.array(_cam["look"], float) - _at
        _ahead = _ahead / np.linalg.norm(_ahead)
        _right = np.cross(_ahead, np.array([0.0, 0.0, 1.0]))
        _right = _right / np.linalg.norm(_right)
        _up = np.cross(_right, _ahead)
        _wide = 0.20 * 36.0 / 50.0
        _high = _wide * 9.0 / 16.0
        _sw, _sh = props.YEARS_SCREEN[0] / 2, props.YEARS_SCREEN[1] / 2
        _rim = props.YEARS_CASE[0]
        _size = (0.98 - 0.47) * _wide / (2 * (_sw + _rim))
        _corner = _at + _ahead * 0.20 + _right * (0.47 - 0.5) * _wide + _up * (0.5 - 0.44) * _high  # READOUT_OFF 0.20 (seed.py): readout in FRONT of paws, top anchor raised
        _middle = _corner + _right * _size * (_sw + _rim) - _up * _size * (_sh + _rim)
        _put = np.eye(4)
        _put[:3, 0], _put[:3, 1], _put[:3, 2], _put[:3, 3] = _right * _size, _ahead * _size, _up * _size, _middle
        _case = _seed["years"]
        _case.parent = None
        _case.matrix_world = props._matrix(_put)
    except Exception:
        pass
