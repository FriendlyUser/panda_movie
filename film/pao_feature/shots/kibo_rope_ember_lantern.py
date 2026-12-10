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

KIBO_TOP = np.array([-3.0, 5.4, 6.6])
KIBO_LAND = np.array([-1.1, 5.8, 3.6])
EMBER_AT = (1.8, 6.8, 3.0)
LANTERN_HOME = np.array([-0.55, 6.0, 4.5])
PAO_STAND = np.array([0.2, 4.6, 0.5])
CAM_A = np.array([-0.8, 0.6, 1.9])
LOOK_A = np.array([-0.6, 5.7, 3.3])


def camera(t):
    """Locked to f99; tilt down following Kibo's zip (f100-f219); then track left two
    metres with Pao as he chases the beam."""
    zipk = fx.smooth(t, 4.2, 3.8)
    chase = fx.smooth(t, 9.2, 2.6)
    at = CAM_A + np.array([-1.8 * chase, 0.4 * chase, -0.5 * zipk - 0.3 * chase])
    look = LOOK_A + np.array([-2.0 * chase, 0.0, -2.2 * zipk - 0.6 * chase])
    return dict(at=tuple(at), look=tuple(look), lens=28.0, blur=0.6)


def dress(stage):
    kept = stage.kept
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
    kibo.place(at=tuple(KIBO_TOP), heading=168.0)
    kept["kibo"] = kibo
    ember = keepers.bring(stage, "ember")
    ember.place(at=EMBER_AT, heading=168.0)
    kept["ember"] = ember
    # The cargo rope: a long tube from the gantry top down-left across frame.
    rope_mat = stage.paint("s012_rope", "#857052", rough=1.0)
    a = KIBO_TOP + np.array([0.0, 0.3, 1.2])
    b = np.array([4.4, 6.6, 3.2])
    mid = (a + b) / 2 + np.array([0.0, 0.0, -0.7])
    pts = [tuple(a + (b - a) * (i / 10.0) + np.array([0.0, 0.0, -0.7 * math.sin(math.pi * i / 10.0)])) for i in range(11)]
    rope = stage.shape("s012_rope", np.zeros((3, 3)), np.array([[0, 1, 2]]), material=rope_mat)
    stage.hide(rope, True)
    kept["rope_pts"] = pts
    # The gold lantern (pao prop) hung centre, swinging in tick.
    kept["lantern"] = props._named(stage.bring(sets.made("pao_feature/props/lantern.sculta"), name="s012_lantern")) if hasattr(props, "_named") else None
    stage.glow("lantern_glass", world.GOLD, 2.5, lights=False)  # glow only: paint() would need a Principled node paint does not create after glow()
    kept["lantern_home"] = tuple(LANTERN_HOME)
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
        s = dict(mf.sitting(), yaw=0.0)
        base.update({k: s[k] for k in ("crouch", "plump", "foot_l", "foot_r")})
        pose = acting_blend(base, sit)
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
    pos = pos + np.array([0.0, -0.65 * math.sin(math.pi * zipk), -0.5 * math.sin(math.pi * zipk)])
    kibo.place(at=tuple(pos), heading=168.0 - 12.0 * zipk)
    kibo.tick(t, head_yaw=-14.0 * zipk, lean=-6.0 * zipk, bob=0.01 * math.sin(2 * math.pi * t / 2.6))
    # Ember: flame flicker (scale via rig bob), reaches to hang the lantern at f156.
    ember = kept["ember"]
    hang = fx.smooth(f, 132, 24)
    ember.tick(t, head_yaw=-18.0 * hang, lean=6.0 * hang, bob=0.008 * math.sin(2 * math.pi * 3.0 * t))
    # The lantern swings from above centre, settling by f276.
    swing = math.radians(14.0) * math.exp(-0.25 * max(0.0, t - 6.5)) * math.sin(2 * math.pi * (t - 6.5) / 2.4) if t > 6.5 else 0.0
    lantern = kept.get("lantern")
    if lantern:
        root = lantern.get("")
        home = kept["lantern_home"]
        if root is not None:
            before = root.location.copy()
            root.location = (home[0] + 3.2 * math.sin(swing), home[1], home[2] + 1.1 * (1.0 - math.cos(swing)))
            root.rotation_euler = (0.0, swing, 0.0)
            if abs(float(root.location.x) - before.x) < 1e-9 and abs(float(root.location.y) - before.y) < 1e-9 and abs(float(root.location.z) - before.z) < 1e-9:
                root.location = home
    pool = kept.get("pool")
    if pool is not None:
        pool.data.energy = 30.0 * (0.75 + 0.25 * math.sin(swing * 3.0)) * fx.smooth(f, 156, 20)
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
