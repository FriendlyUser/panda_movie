"""Meetings four and five: the lantern is the keepers' warm heart.

S012. 28 mm wide among the gantry struts: a cargo rope drops from the upper left, the
gold lantern swings at centre, the struts make a vertical cage. Kibo zips down the rope
left to right on her carabiner, lands on a strut with a bounce and a puff of dust;
Ember reaches from her hook and hangs the gold lantern; it swings, warm light washing
the gantry in moving bars. Pao chases the swinging beam on the floor, batting at it,
spinning himself round wobbling off balance, until the lantern steadies and he sits
down inside its warm pool breathing hard, Kibo perched above him tail curling.

Kibo and Ember are rigid Sculta Keeper rigs; the rope is a tube; the lantern is the
pao lantern prop swung in tick.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import keepers, moves, props, world

FRAMES = 330
SET = "ark_yard"
CUES = {"carabiner_click": 0.5, "kibo_zip": 3.0, "lantern_hung": 6.5, "pao_chase": 9.0}
STILLS = (0.5, 2.0, 3.0, 4.5, 6.5, 8.0, 9.0, 11.0, 13.0, 13.7)

KIBO_TOP = np.array([-1.9, 6.35, 7.4])
KIBO_LAND = np.array([2.6, 6.75, 3.55])
EMBER_AT = (1.15, 7.45, 3.14)
LANTERN_HOME = np.array([1.35, 6.35, 3.55])
PAO_STAND = np.array([0.2, 4.6, 0.5])
CAM_A = np.array([-1.4, -2.6, 2.2])
LOOK_A = np.array([-0.4, 6.2, 3.4])


def camera(t):
    """Locked to f99; tilt down following Kibo's zip (f100-f219); then track left two
    metres with Pao as he chases the beam."""
    zipk = fx.smooth(t, 4.2, 5.0)
    chase = fx.smooth(t, 9.2, 2.6)
    at = CAM_A + np.array([-0.9 * chase, 0.3 * chase, -0.4 * chase])
    look = LOOK_A + np.array([-0.2 * chase, -0.6 * chase, -1.3 * zipk - 0.6 * chase])
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.6)


def dress(stage):
    kept = stage.kept
    for _o in list(stage.scene.objects):
        if "pod_lid" in _o.name or "pod_strip" in _o.name or "pod_cradle" in _o.name or "pod_frame" in _o.name or "rack" in _o.name or "capsule" in _o.name:
            _o.hide_render = _o.hide_viewport = True
    _sun = stage.scene.objects.get("YardSun")
    if _sun is not None:
        _sun.data.energy = 1.1  # let the lantern pool read against the yard
    for _o in list(stage.scene.objects):
        if _o.type == "LIGHT" and _o.data.type == "POINT" and _o.data.energy > 200:
            _o.data.energy = 250.0  # cut the 2400 W yard fill so the gold pool reads
    stage.paint("kibo_charcoal", "#33353a", rough=0.9)
    stage.paint("kibo_pale", "#b8b4a8", rough=0.85)
    stage.paint("kibo_harness", "#bf7333", rough=0.8)
    stage.paint("kibo_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("ember_terra", "#cc6b33", rough=0.9)
    stage.paint("ember_dark", "#804226", rough=0.95)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.paint("ember_eye", "#141212", rough=0.5)
    stage.paint("ember_iron", "#383534", rough=0.6, metal=0.6)
    stage.glow("ember_lantern", "#ffc259", 2.0, lights=False)
    kibo = keepers.bring(stage, "kibo")
    kibo.place(at=tuple(KIBO_TOP + np.array([0.0, 0.0, -0.95])), heading=95.0)
    kept["kibo"] = kibo
    _box_local = stage.shape("s012_perch", np.array([[-0.45, -0.45, 0], [0.45, -0.45, 0], [0.45, 0.45, 0], [-0.45, 0.45, 0], [-0.45, -0.45, 0.08], [0.45, -0.45, 0.08], [0.45, 0.45, 0.08], [-0.45, 0.45, 0.08]], float),
                             np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]),
                             material=stage.paint("s012_perchm", "#5a6068", rough=0.55, metal=0.7))
    _box_local.location = (EMBER_AT[0], EMBER_AT[1], 3.06)
    ember = keepers.bring(stage, "ember")
    ember.place(at=EMBER_AT, heading=10.0)
    kept["ember"] = ember
    # The cargo rope: a long tube from the gantry top down-left across frame.
    rope_mat = stage.paint("s012_rope", "#857052", rough=1.0)
    a = KIBO_TOP.copy()
    b = KIBO_LAND.copy()
    mid = (a + b) / 2 + np.array([0.0, 0.0, -0.7])
    pts = [tuple(a + (b - a) * (i / 10.0) + np.array([0.0, 0.0, -0.7 * math.sin(math.pi * i / 10.0)])) for i in range(11)]
    _rcs, _rts = props._tube(pts, 0.045, around=8)
    rope = stage.shape("s012_rope", _rcs, _rts, material=rope_mat)
    kept["rope_pts"] = pts
    kept["rope"] = rope
    # Lantern strap from the rope down to the lantern hook.
    _sa = np.array([1.5, 6.55, 5.75])
    _sb = np.array([1.35, 6.35, 4.7])
    _scs, _sts = props._tube([tuple(_sa), tuple((_sa + _sb) / 2), tuple(_sb)], 0.02, around=6)
    stage.shape("s012_lanstrap", _scs, _sts, material=rope_mat)
    # The gold lantern (pao prop) hung centre, swinging in tick.
    _lan_raw = stage.bring(sets.made("pao_feature/props/lantern.sculta"), name="s012_lantern")
    kept["lantern"] = props._named(_lan_raw) if hasattr(props, "_named") else None
    for _k, _o in _lan_raw.items():
        if _k.split(".")[0] not in ("lantern", ""):
            _o.hide_render = _o.hide_viewport = True  # bracket/chain/post stay at the origin otherwise
    stage.glow("lantern_glass", world.GOLD, 2.5, lights=False)  # glow only: paint() would need a Principled node paint does not create after glow()
    kept["lantern_home"] = tuple(LANTERN_HOME)
    kept["rope_mat"] = rope_mat
    # Warm pool light under the lantern.
    stage.lamp(at=tuple(LANTERN_HOME + np.array([0.0, 0.0, -0.2])), strength=30, colour=world.GOLD, size=0.35, name="s012_pool")
    kept["pool"] = stage.thing("s012_pool")
    # Dust puff where Kibo lands.
    kept["puff"] = fx.burst(26, 13, tuple(KIBO_LAND + np.array([0.0, 0.0, 0.1])), speed=0.5, up=0.3,
                            spread=0.12, size=(0.01, 0.035), life=(0.8, 2.0))
    kept["puff_mat"] = props._chalky(stage.paint("s012_puff", "#c9b18a", rough=1.0), "#c9b18a", see=0.35, soft=True)


def act(t):
    """Small at the bottom: watches the zip, then chases the swinging beam batting at
    it, spins round wobbling, and sits down breathing hard in the warm pool."""
    f = t * 24.0
    chase = fx.smooth(f, 210, 24)
    sit = fx.smooth(f, 276, 16)
    if sit > 0.01:
        base = dict(moves.alive(t, seed=12), at=tuple(PAO_STAND), heading=185.0)
        pose = acting_blend(base, sit)  # blend from the UNMUTATED standing pose (no pop)
    else:
        pose = dict(moves.alive(t, seed=12), at=tuple(PAO_STAND), heading=185.0)
    # Watching Kibo zip: head tracks right.
    watch = fx.smooth(f, 54, 18) * (1.0 - fx.smooth(f, 132, 16))
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + 22.0 * watch
    pose["head_nod"] = pose.get("head_nod", 0.0) - 8.0 * watch
    # Chasing the beam: little dashes left-right batting, spin at f250.
    if chase > 0.01 and sit < 1.0:
        dash = math.sin(2 * math.pi * (f - 210) / 34.0)
        pose["at"] = (PAO_STAND[0] + 0.85 * dash * chase, PAO_STAND[1], PAO_STAND[2])
        pose["heading"] = 185.0 + 40.0 * dash * chase + 300.0 * mf.bump(f, 250, 18) * chase
        pose["arm_r"] = mf.arm(55.0 * chase, 40.0 * chase, 10.0, 12.0)
        pose["arm_l"] = mf.arm(30.0 * chase, 24.0 * chase, 8.0, 10.0)
        pose["rock"] = pose.get("rock", 0.0) + 4.0 * chase * math.sin(2 * math.pi * (f - 210) / 17.0)
        pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 1.1)
    if sit > 0.01:
        pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 1.0)
        pose["mouth"] = 0.35
        pose["head_nod"] = pose.get("head_nod", 0.0) + 8.0 * sit
        pose["heading"] = 185.0 - 175.0 * sit  # turns to face us as he settles in the warm pool
    return pose


def acting_blend(pose, k):
    from kit import acting as _a
    sit = dict(mf.sitting(), yaw=0.0)
    return _a.blend(pose, dict(pose, **{k2: sit[k2] for k2 in ("crouch", "plump", "foot_l", "foot_r")}), k)


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Kibo: at the rope top, zips down-left to right (f54-f131), lands, perches after.
    kibo = kept["kibo"]
    zipk = fx.smooth(f, 54, 77)
    pos = KIBO_TOP * (1.0 - zipk) + KIBO_LAND * zipk
    pos = pos + np.array([0.0, -0.35 * math.sin(math.pi * zipk), -0.5 * math.sin(math.pi * zipk)])
    kibo.place(at=tuple(pos + np.array([0.0, 0.0, -0.95 + 0.55 * zipk])), heading=95.0 - 10.0 * zipk)
    kibo.tick(t, head_yaw=-14.0 * zipk, lean=-6.0 * zipk, bob=0.01 * math.sin(2 * math.pi * t / 2.6))
    # Ember: flame flicker, reaches to hang the lantern at f156.
    ember = kept["ember"]
    hang = fx.smooth(f, 132, 24)
    ember.tick(t, head_yaw=-18.0 * hang, lean=6.0 * hang, bob=0.008 * math.sin(2 * math.pi * 3.0 * t),
               arm_r_swing=55.0 * hang, arm_l_swing=10.0 * hang)
    for _k, _o in ember.things.items():
        if "lantern" in _k.split(".")[0]:
            _o.hide_render = _o.hide_viewport = f >= 156  # Ember's own lantern until the hang; prop after
    flick = 1.0 + 0.18 * math.sin(2 * math.pi * 3.0 * t) + 0.08 * math.sin(2 * math.pi * 7.3 * t)
    for fname in ("flame_core", "flame_tip"):
        thing = ember.things.get(fname)
        if thing is not None:
            thing.scale = (flick, flick, flick)
    # The lantern swings from above centre, settling by f276.
    swing = math.radians(14.0) * math.exp(-0.25 * max(0.0, t - 6.5)) * math.sin(2 * math.pi * (t - 6.5) / 2.4) if t > 6.5 else 0.0
    lantern = kept.get("lantern")
    if lantern:
        bulb = lantern.get("lantern")
        home = kept["lantern_home"]
        if bulb is not None:
            # lantern.sculta offsets the bulb at +z inside its rig; place the bulb object itself.
            bulb.hide_render = bulb.hide_viewport = f < 156  # hung prop only after Ember hangs it
            bulb.location = (home[0] + 1.3 * math.sin(swing), home[1], home[2] + 0.18 * (1.0 - math.cos(swing)))
            # Strap follows the bulb: anchor on the rope (x=1.35 sag point) to lantern top.
            _anchor = np.array([1.35, 6.64, 4.09])
            _btop = np.array(bulb.location) + np.array([0.0, 0.0, 0.35])
            _scs, _sts = props._tube([tuple(_anchor), tuple((_anchor + _btop) / 2), tuple(_btop)], 0.02, around=6)
            stage.shape("s012_lanstrap", _scs, _sts, material=kept["rope_mat"])
            bulb.rotation_euler = (0.0, swing, 0.0)
    pool = kept.get("pool")
    if pool is not None:
        pool.data.energy = 380.0 * (0.75 + 0.25 * math.sin(swing * 3.0)) * fx.smooth(f, 156, 20)
        pool.location = (home[0] + 1.3 * math.sin(swing), home[1], home[2] - 0.2)
    # Dust puff on landing (f131).
    dt = t - 131 / 24.0
    places, there = fx.fly(kept["puff"], dt, pull=fx.EARTH, floor=KIBO_LAND[2])
    if np.any(there):
        thing = props._motes(stage, "s012_puff", places[there], fx.fade(kept["puff"], dt)[there],
                             material=kept["puff_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s012_puff", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                            np.array([[0, 1, 2]]), material=kept["puff_mat"])
        stage.hide(thing, True)
