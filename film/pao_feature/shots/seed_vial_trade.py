"""The exact seed that will wait five thousand years enters Pao's keeping.

S007. 50 mm medium close two-shot at the workshop table: paws and faces in the lower
two-thirds, the rack of frosted jars soft behind. Symmetrical around the exchange:
stalk frame left, vial frame right, the two meeting at centre. Pao offers his fresh
stalk with both paws, solemn as an offering; Pebble takes it, smells it, eyes softening,
and tucks it behind one ear like a feather. She draws a small cyan-trimmed vial from
her band pocket, a tiny painted bamboo leaf on its cap, one seed glowing inside, and
presses it into Pao's paw, folding his fingers around it. He lifts the vial to his ear:
the tick sounds, fifteen frames to a beat; a slow blink, then a smile. The two sit
quietly together, the vial pulsing at his chest.

The painted bamboo leaf on the cap is a small green quad; the vial's glow pulses on the
96 bpm beat from the first tick onwards.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from ..sets import valley_terrain as terrain
from .pebble_seed_jars import CAM_A, LOOK_A, PEBBLE_AT, PAO_STAND, TABLE, WS, _box, _jar

def _clear_corridor(stage, cam_at, target, wide=1.1, keep_r=0.0):
    """Hide set bamboo copies standing in the camera-to-target corridor (or within
    keep_r of the camera), so foreground stalks never fence the subject off.
    Copies share the prototype meshes, so the copies themselves are hidden."""
    ax, ay = float(cam_at[0]), float(cam_at[1])
    vx = float(target[0]) - ax
    vy = float(target[1]) - ay
    vv = vx * vx + vy * vy
    kept = stage.kept.get("set", {})
    for culm, blades in zip(kept.get("culms", []), kept.get("blades", [])):
        wx = float(culm.location.x) - ax
        wy = float(culm.location.y) - ay
        tt = 0.0 if vv <= 0 else max(0.0, min(1.0, (wx * vx + wy * vy) / vv))
        near = math.hypot(wx - tt * vx, wy - tt * vy) < wide
        if keep_r > 0 and math.hypot(wx, wy) < keep_r:
            near = True
        if near:
            stage.hide(culm)
            stage.hide(blades)


FRAMES = 360
SET = "earth_valley"
CUES = {"stalk_offered": 0.5, "vial_given": 8.0, "first_tick": 11.0, "shared_quiet": 14.0}
STILLS = (0.5, 4.0, 7.0, 8.0, 10.0, 11.0, 12.5, 14.0, 14.9)

G = terrain.ground


def camera(t):
    """Locked on the exchange to f119; then a slow push in of a metre and a half,
    ending close on the glowing vial against Pao's chest fur."""
    k = fx.smooth(t, 5.0, 9.5)
    at = CAM_A + (LOOK_A - CAM_A) * (0.32 * k)
    look = LOOK_A * (1.0 - 0.5 * k) + (PAO_STAND + np.array([0.35, 0.25, 0.95])) * (0.5 * k)
    return dict(at=tuple(at), look=tuple(look), lens=50.0, blur=0.7)


def dress(stage):
    _clear_corridor(stage, CAM_A, TABLE, wide=1.6, keep_r=1.4)
    kept = stage.kept
    wood = stage.paint("s007_wood", "#7a5a3c", rough=0.9)
    dark = stage.paint("s007_dark", "#4a3a28", rough=0.95)
    _box(stage, "s007_table", TABLE + np.array([0.0, 0.0, -0.03]), (1.7, 0.7, 0.06), wood)
    for dx, dy in ((-0.75, -0.28), (0.75, -0.28), (-0.75, 0.28), (0.75, 0.28)):
        _box(stage, "s007_tleg", TABLE + np.array([dx, dy, -0.34]), (0.07, 0.07, 0.62), dark)
    crate_at = np.array([PEBBLE_AT[0], PEBBLE_AT[1], PEBBLE_AT[2] - 0.21])
    _box(stage, "s007_crate", crate_at, (0.52, 0.52, 0.42), wood, turn_z=0.2)
    stage.paint("pebble_navy", "#22304f", rough=0.9)
    stage.paint("pebble_white", "#eceae4", rough=0.9)
    stage.paint("pebble_orange", "#f2a633", rough=0.8)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    stage.paint("pebble_eye", "#0d0d0f", rough=0.35)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=-18.0)
    kept["pebble"] = pebble
    # Jar row and rack, as S006 (soft behind).
    for i in range(5):
        at = TABLE + np.array([-0.55 + 0.28 * i, 0.12, 0.03])
        _jar(stage, "s007_jar%d" % i, at, at)
    rail_at = TABLE + np.array([0.55, 0.45, 0.85])
    _box(stage, "s007_rail", rail_at, (1.5, 0.05, 0.05), dark)
    for i in range(4):
        at = rail_at + np.array([-0.55 + 0.36 * i, 0.0, -0.28])
        _jar(stage, "s007_rackjar%d" % i, at, at)
    lamp_at = TABLE + np.array([0.85, 0.25, 0.0])
    _box(stage, "s007_lamppost", lamp_at + np.array([0.0, 0.0, 0.22]), (0.05, 0.05, 0.44), dark)
    shade = stage.shape("s007_shade", np.array([[0.16, 0, 0], [0, 0.16, 0], [-0.16, 0, 0], [0, -0.16, 0], [0.05, 0, 0.14], [0, 0.05, 0.14], [-0.05, 0, 0.14], [0, -0.05, 0.14]], float),
                        np.array([[0, 1, 4], [1, 2, 5], [2, 3, 6], [3, 0, 7], [4, 5, 6], [4, 6, 7]]),
                        material=stage.glow("s007_shade_g", world.GOLD, 2.2, lights=False))
    shade.location = tuple(lamp_at + np.array([0.0, 0.0, 0.48]))
    shade.visible_shadow = False
    stage.lamp(at=tuple(lamp_at + np.array([0.0, 0.0, 0.44])), strength=26, colour=world.GOLD, size=0.12, name="s007_lamp")
    # The offered stalk: the fresh green prop, in both paws at centre frame.
    kept["stalk"] = props.stalk(stage)
    _bone = kept["stalk"]["bone"]
    _tree = _bone.node_tree
    _old = _tree.nodes.get("Principled BSDF")
    if _old is not None:
        _tree.nodes.remove(_old)
    _bsdf = _tree.nodes.new("ShaderNodeBsdfPrincipled")
    _tree.links.new(_bsdf.outputs["BSDF"], _tree.nodes.get("Material Output").inputs["Surface"])
    stage.paint(_bone.name, "#488c40", rough=0.52)
    stage.mottle(_bone, "#6da84c", scale=6.0, detail=5.0, stretch=(1.0, 1.0, 7.0), sharp=0.35, rough=0.68)
    props._each_its_own(_bone)
    # The vial: small glass cylinder, cyan trim rings, painted leaf cap, glowing seed.
    vial_at0 = TABLE + np.array([9.0, 9.0, -60.0])
    vial = _jar(stage, "s007_vial", vial_at0, vial_at0)
    vial.scale = (0.55, 0.55, 0.55)
    kept["vial"] = vial
    trim_mat = stage.glow("s007_trim", world.CYAN, 1.4, lights=False)
    th = np.linspace(0, 2 * math.pi, 12, endpoint=False)
    ring_c = [(0.05 * math.cos(a), 0.05 * math.sin(a), z) for z in (0.02, 0.20) for a in th]
    ring_t = []
    for i in range(12):
        a, b = i, (i + 1) % 12
        ring_t.append([a, b, a + 12])
        ring_t.append([b, b + 12, a + 12])
    trim = stage.shape("s007_trim", np.array(ring_c, float), np.array(ring_t), material=trim_mat)
    trim.scale = (0.55, 0.55, 0.55)
    trim.visible_shadow = False
    kept["trim"] = trim
    leaf_cap_mat = stage.paint("s007_capleaf", "#57a84b", rough=0.6)
    cap_leaf = stage.shape("s007_capleaf", np.array([[-0.02, 0, 0], [0.02, 0, 0], [0, 0.045, 0.01]], float),
                           np.array([[0, 1, 2]]), material=leaf_cap_mat)
    cap_leaf.visible_shadow = False
    kept["cap_leaf"] = cap_leaf
    seed_glow = stage.glow("s007_seedglow", world.GREEN, 2.0, lights=False)
    seed = stage.shape("s007_seed", np.array([[0, 0, 0], [0.02, 0, 0], [0.01, 0.015, 0.012]], float),
                       np.array([[0, 1, 2]]), material=seed_glow)
    seed.scale = (0.55, 0.55, 0.55)
    seed.visible_shadow = False
    kept["seed"] = seed
    kept["vial_seed_mat"] = seed_glow


def act(t):
    """Pao offers the stalk two-pawed and solemn; receives the vial into his paw;
    lifts it to his ear at the first tick; slow blink, smile, quiet."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=8), at=tuple(PAO_STAND), heading=42.0)
    receive = fx.smooth(f, 168, 24)
    offer = 1.0 - receive
    # Both paws out holding the stalk; then the right paw takes the vial to his ear.
    pose["arm_l"] = mf.arm(18.0 + 8.0 * offer, 58.0 * offer, 18.0, 12.0)
    pose["arm_r"] = mf.arm(18.0 + 8.0 * offer, 58.0 * offer, 18.0, 12.0)
    ear = mf.bump(f, 264, 30)
    if ear > 0.01:
        pose["arm_r"] = mf.arm(28.0 * ear + 10.0, 44.0 * ear + 30.0, 16.0, 20.0 + 8.0 * ear)
        pose["head_tilt"] = pose.get("head_tilt", 0.0) + 8.0 * ear
    gaze_p = fx.smooth(f, 60, 20)
    pose = moves.look_at(pose, tuple(PEBBLE_AT), head=0.45)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 6.0 * gaze_p
    # The ear-lift blink and smile.
    blink = mf.bump(f, 272, 16)
    pose["eyes"] = mf.lids(max(0.85 * blink, moves.blinks(t)), 0.05)
    pose = moves.face(pose, "happy", 0.5 * fx.smooth(f, 280, 20))
    pose["mouth"] = max(pose.get("mouth", 0.0), 0.22 * fx.smooth(f, 268, 12) * (1.0 - fx.smooth(f, 330, 20)))
    pose["head_nod"] = pose.get("head_nod", 0.0) - 3.0 * fx.smooth(f, 320, 20)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    # Pebble: takes the stalk (lean in f72-f167), smells it (head dip), eyes soften (lean back),
    # tucks it behind her ear (head tilt), then presents the vial (f168-f263), quiet after.
    take = fx.smooth(f, 66, 18) * (1.0 - fx.smooth(f, 168, 16))
    smell = mf.bump(f, 110, 30)
    tuck = fx.smooth(f, 150, 16) * (1.0 - fx.smooth(f, 240, 20))
    present = fx.smooth(f, 168, 20) * (1.0 - fx.smooth(f, 300, 20))
    pebble.tick(t, head_yaw=-10.0 * take + 8.0 * tuck, lean=5.0 * take - 3.0 * fx.smooth(f, 150, 16) + 2.0 * present,
                bob=0.004 * math.sin(2 * math.pi * t / 3.1))
    # The stalk: offered centre from f0; taken by Pebble's flipper f72-f167 (moves to her
    # side, tucked by her ear); then rests against the crate.
    stalk = kept["stalk"]
    held = fx.smooth(f, 66, 18)
    root = stalk["stalk"]
    if stage.pao is not None:
        a = props._np(stage.socket("palm_l"))[:3, 3]
        b = props._np(stage.socket("palm_r"))[:3, 3]
        up = b - a
        n = float(np.linalg.norm(up))
        up = up / n if n > 1e-6 else np.array([0.0, 0.0, 1.0])
        if held < 0.5:
            root.location = tuple(a - up * 0.55)
            # Orient stalk +z along the palm-to-palm axis via quaternion.
            from mathutils import Quaternion, Vector
            q = Vector((0.0, 0.0, 1.0)).rotation_difference(Vector(tuple(up)))
            root.rotation_mode = "QUATERNION"
            root.rotation_quaternion = q
        else:
            p_pebble = np.array(PEBBLE_AT) + np.array([-0.35, -0.30, 0.72])
            root.location = tuple(p_pebble + np.array([-0.55, -0.15, -0.35]))
            root.rotation_mode = "XYZ"
            root.rotation_euler = (0.15, 0.35, math.radians(-115.0 + 30.0 * held))
    else:
        root.location = tuple(PAO_STAND + np.array([0.1, 0.3, 0.3]))
    # The vial: hidden until presented; pressed into Pao's paw f168-f263; at his ear
    # f264-f323 for the first tick; then pulsing at his chest to the end.
    vial, trim, seed, cap = kept["vial"], kept["trim"], kept["seed"], kept["cap_leaf"]
    chest = PAO_STAND + np.array([0.42, 0.30, 0.78])
    pres = PAO_STAND + np.array([0.72, 0.38, 0.72])
    ear = PAO_STAND + np.array([0.30, 0.05, 1.02])
    if f < 168:
        for o in (vial, trim, seed, cap):
            o.scale = (0.001, 0.001, 0.001)
    else:
        if stage.pao is not None:
            pres = props._np(stage.socket("palm_r"))[:3, 3] + np.array([0.05, -0.05, 0.05])
            chest = props._np(stage.socket("chest"))[:3, 3] + np.array([0.0, -0.28, -0.05])
            ear = props._np(stage.socket("head"))[:3, 3] + np.array([0.28, -0.10, 0.02])
        pos_v = pres * (1.0 - fx.smooth(f, 192, 24)) + chest * fx.smooth(f, 192, 24)
        lift = mf.bump(f, 264, 30)
        pos_v = pos_v * (1.0 - lift) + ear * lift
        settle = fx.smooth(f, 324, 18)
        pos_v = pos_v * (1.0 - settle) + chest * settle
        for o in (vial, trim, seed, cap):
            o.location = tuple(pos_v)
            o.scale = (0.8, 0.8, 0.8)
        cap.location = tuple(pos_v + np.array([0.0, -0.035, 0.16]))
        cap.rotation_euler = (0.9, 0.0, 0.0)
        # The 96 bpm pulse from the first tick (f264) on.
        tick_on = fx.smooth(f, 264, 6)
        pulse = 0.75 + 0.45 * math.exp(-3.0 * ((f - 264) % 15) / 15.0)
        stage.glows(kept["vial_seed_mat"], 2.0 * tick_on * pulse)