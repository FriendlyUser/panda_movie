"""Meeting Frankie: the Ark stops being scenery and becomes something Pao can touch.

S010. 40 mm medium two-shot in the cryo bay: Frankie kneeling at frame right beside a
cryo-pod frame, Pao peeking around a crate at frame left. The pod's curved lid stands
open between them, un-frosted and dark inside. Frankie's wrench arcs down, bolts bite,
the cyan strip lights in segments; Pao watches, lifts a tiny imaginary wrench, and nods
in Frankie's rhythm exactly. Frankie notices, grins, offers the real wrench; Pao grips
it two-pawed and gives one solemn tap. He rises on tiptoe to peek inside the pod at the
white emptiness and his own reflection; Frankie pats the pod twice, Pao echoes once.

Frankie is the rigid Sculta Keeper rig; the wrench is a small prop shape Frankie holds.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import keepers, moves, props, world

FRAMES = 360
SET = "ark_yard"
CUES = {"wrench_arc": 0.5, "mock_nod": 4.0, "lid_peek": 10.0, "two_pats": 13.0}
STILLS = (0.5, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0, 13.0, 14.5)

POD = np.array([-4.45, 2.5, 0.55])
FRANKIE_AT = (-3.05, 1.35, 0.5)
PAO_STAND = np.array([-4.95, 1.25, 0.5])
CRATE_AT = (-5.45, 1.45, 0.5)
CAM_A = np.array([-5.6, -4.8, 2.0])
LOOK_A = POD + np.array([0.0, 0.0, 0.9])


def camera(t):
    """Locked to f119; then a small handheld drift following Pao's peek, pushing in
    eighty centimetres on the open lid."""
    k = fx.smooth(t, 5.0, 13.0)
    drift = 0.05 * math.sin(2 * math.pi * (t * 24.0) / 47.0) * k
    at = CAM_A + np.array([-0.5 * k + drift, 0.75 * k, -0.1 * k])
    look = LOOK_A + np.array([-0.3 * k, 0.0, -0.15 * k])
    return dict(at=tuple(at), look=tuple(look), lens=40.0, blur=0.7)


def _box(stage, name, centre, size, material, turn_z=0.0):
    x, y, z = centre
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    cs = [(x + dx, y + dy, z + dz) for dx, dy, dz in
          ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
           (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz))]
    if turn_z:
        ca, sa = math.cos(turn_z), math.sin(turn_z)
        cs = [(x + (px - x) * ca - (py - y) * sa, y + (px - x) * sa + (py - y) * ca, pz) for px, py, pz in cs]
    tris = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1),
            (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 0, 4)]
    return stage.shape(name, np.array(cs, float), np.array(tris), material=material)


def dress(stage):
    kept = stage.kept
    stage.paint("frankie_sage", "#7a8c6a", rough=0.9)
    stage.paint("frankie_head", "#8c9a7a", rough=0.85)
    stage.paint("frankie_steel", "#8c8f94", rough=0.35, metal=0.85)
    stage.paint("frankie_dark", "#403e38", rough=0.8)
    stage.paint("frankie_wood", "#8c6842", rough=0.9)
    stage.glow("yard_cyan", world.CYAN, 1.8, lights=False)
    frankie = keepers.bring(stage, "frankie")
    frankie.place(at=FRANKIE_AT, heading=-55.0, lean=15.0)
    kept["frankie"] = frankie
    for _k, _o in frankie.things.items():
        if _k.split(".")[0] == "brush":
            _o.hide_render = _o.hide_viewport = True  # brush stays holstered; only the wrench arm works
    for _o in list(stage.scene.objects):
        if "rack" in _o.name or "capsule" in _o.name:
            _o.hide_render = _o.hide_viewport = True  # slate bay backdrop; no green leak in this shot
    # The crate Pao peeks around, and the wrench prop (real one, offered at f144).
    wood = stage.paint("s010_wood", "#7a5c3d", rough=0.9)
    stage.mottle(wood, "#5e4630", scale=2.5, detail=5, bump=0.15, sharp=0.45)
    crate = _box(stage, "s010_crate", CRATE_AT + np.array([0.0, 0.0, 0.28]), (0.62, 0.55, 0.56), wood, turn_z=0.15)
    kept["crate"] = crate
    steel = stage.paint("s010_wrench", "#9a9da2", rough=0.35, metal=0.85)
    wrench = _box(stage, "s010_wrench", (0.0, 0.0, 0.0), (0.09, 0.05, 0.50), steel)
    _whead = _box(stage, "s010_wrenchhead", (0.0, 0.0, 0.28), (0.15, 0.05, 0.15), steel)
    _whead.parent = wrench
    wrench.visible_shadow = False
    _whead.visible_shadow = False
    kept["wrench"] = wrench
    # Segmented cyan window lights along the pod frame, lighting f0-f71 with the wrench beats.
    kept["pod_segs"] = []
    for i in range(4):
        seg_mat = stage.glow("s010_podseg%d" % i, world.CYAN, 0.0, lights=False)
        seg = _box(stage, "s010_podseg%d" % i, POD + np.array([-0.80 + 0.53 * i, -0.79, 0.62]), (0.42, 0.05, 0.12), seg_mat)
        seg.visible_shadow = False
        kept["pod_segs"].append(seg_mat)
    # Hide the set's solid pod drum in this bay view; the articulated cryopod below reads instead.
    for _o in list(stage.scene.objects):
        if "pod_lid" in _o.name or "pod_cradle" in _o.name or "pod_strip" in _o.name:
            _o.hide_render = _o.hide_viewport = True
    pod = stage.bring(sets.made("pao_feature/props/cryopod.sculta"), name="s010_pod", at=tuple(POD + np.array([0.0, 0.0, -0.05])), turn=90.0)
    kept["pod"] = pod
    if isinstance(pod, dict):
        for _k, _o in pod.items():
            if "frost" in _k or "crust" in _k or "snow" in _k:
                _o.hide_render = _o.hide_viewport = True  # this pod is un-frosted, lid open
    if isinstance(pod, dict):
        from mathutils import Euler, Matrix
        for _k, _o in pod.items():
            if "lid" in _k:  # glTF imports use quaternion mode: Euler pokes are ignored, compose instead
                _o.matrix_basis = Matrix.Translation(_o.location.copy()) @ Euler((math.radians(-72.0), 0.0, 0.0)).to_matrix().to_4x4()
    # The pod's soft interior light (after lid_peek the hum rises; visually a warm fill).
    stage.lamp(at=tuple(POD + np.array([0.0, 0.0, 2.4])), strength=2.0, colour="#ffe9c4", size=0.18, name="s010_podlight")


def act(t):
    """Peeking from behind the crate; imaginary-wrench nod in Frankie's rhythm; receives
    the real wrench two-pawed, one solemn tap; tiptoe peek into the pod; one echo pat."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=10), at=tuple(PAO_STAND), heading=32.0)
    peek = fx.smooth(f, 40, 24) * (1.0 - fx.smooth(f, 144, 20))
    pose = moves.look_at(pose, tuple(POD + np.array([0.0, 0.0, 1.0])), head=0.85)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 10.0 * peek
    pose["crouch"] = pose.get("crouch", 0.0) + 9.0 * (1.0 - peek)
    # Mock wrench: both paws up at f72-f143, nodding in rhythm (0.9 s cycle).
    mock = fx.smooth(f, 70, 14) * (1.0 - fx.smooth(f, 140, 14))
    if mock > 0.01:
        nod = math.sin(2 * math.pi * (f - 72) / 22.0)
        pose["arm_l"] = mf.arm(34.0 * mock + 6.0, 40.0 * mock + 10.0, 10.0, 14.0)
        pose["arm_r"] = mf.arm(34.0 * mock + 6.0, 40.0 * mock + 10.0, 10.0, 14.0)
        pose["head_nod"] = pose.get("head_nod", 0.0) + 7.0 * mock * nod
        pose["crouch"] = pose.get("crouch", 0.0) + 3.0 * mock * nod
    # Grip and tap (f144-f215): both paws forward, one solemn downward tap at f192.
    grip = fx.smooth(f, 144, 14) * (1.0 - fx.smooth(f, 216, 14))
    tap = mf.bump(f, 192, 12)
    if grip > 0.01:
        pose["arm_l"] = mf.arm(18.0 * grip + 6.0, 56.0 * grip + 8.0, 24.0, 18.0)
        pose["arm_r"] = mf.arm(18.0 * grip + 6.0, 56.0 * grip + 8.0, 24.0, 18.0)
        pose["heading"] = 32.0 + 43.0 * grip  # turns toward the rim to grip and tap
        pose["head_nod"] = pose.get("head_nod", 0.0) + 9.0 * tap
        pose["crouch"] = pose.get("crouch", 0.0) + 6.0 * tap
    # Tiptoe peek inside (f216-f287): rise and peer in.
    tiptoe = fx.smooth(f, 216, 20) * (1.0 - fx.smooth(f, 288, 18))
    if tiptoe > 0.01:
        pose["crouch"] = pose.get("crouch", 0.0) - 7.0 * tiptoe
        pose["squash"] = pose.get("squash", 0.0) - 0.04 * tiptoe
        pose["foot_l"] = (0.0, 0.0, 0.0, -22.0 * tiptoe, 0.0)
        pose["foot_r"] = (0.0, 0.0, 0.0, -22.0 * tiptoe, 0.0)
        pose["head_nod"] = pose.get("head_nod", 0.0) + 12.0 * tiptoe
        pose["arm_l"] = mf.arm(30.0 * tiptoe + 6.0, 36.0 * tiptoe + 8.0, 8.0, 10.0)
        pose["arm_r"] = mf.arm(30.0 * tiptoe + 6.0, 36.0 * tiptoe + 8.0, 8.0, 10.0)
    # One echo pat at f312.
    pat = mf.bump(f, 312, 14)
    if pat > 0.01:
        pose["arm_r"] = mf.arm(20.0 + 26.0 * pat, 50.0 + 18.0 * pat, 24.0, 16.0)
        pose["plump"] = pose.get("plump", 0.0) + 0.08 * pat
    pose = moves.face(pose, "wonder", 0.5 * fx.smooth(f, 216, 24))
    pose["eyes"] = mf.lids(max(0.3 * peek, moves.blinks(t)), 0.05)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    frankie = kept["frankie"]
    # Wrench arcs: down-up cycle 0.9 s; pauses to notice Pao (f144), grins (lean back), offers.
    work = 1.0 - fx.smooth(f, 140, 10) + fx.smooth(f, 216, 12)
    arc = math.sin(2 * math.pi * (f - 12) / 22.0) * work
    grin = fx.smooth(f, 144, 14) * (1.0 - fx.smooth(f, 216, 16))
    pat = mf.bump(f, 288, 12) + mf.bump(f, 300, 12)
    frankie.tick(t, head_yaw=6.0 * arc - 20.0 * grin, lean=15.0 + 5.0 * arc - 5.0 * grin - 3.0 * pat,
                 bob=0.006 * math.sin(2 * math.pi * t / 2.9), arm_r_swing=16.0 * arc + 22.0 * pat,
                 arm_l_swing=4.0 * arc)
    # Segmented cyan train lighting along the pod rim on the wrench beats (f0-f71), steady after.
    for _i, _mat in enumerate(kept.get("pod_segs", [])):
        _on = fx.smooth(f, _i * 18, 6)
        stage.glows(_mat, 0.15 + 2.4 * _on)
    # The real wrench: Frankie's rig wrench swings in his paw until f144; after the offer
    # the SAME rig part is re-placed into Pao's palm each tick (after frankie.tick) for the tap.
    wrench = kept["wrench"]
    rig_wrench = frankie.things.get("wrench")
    if rig_wrench is not None:
        rig_wrench.hide_render = rig_wrench.hide_viewport = f >= 144
    if f < 144:
        wrench.scale = (0.001, 0.001, 0.001)  # rig wrench reads in Frankie's paw until the offer
    elif f < 220:
        if stage.pao is not None:
            _pl = props._np(stage.socket("palm_l"))[:3, 3]
            _pr = props._np(stage.socket("palm_r"))[:3, 3]
            _mid = (_pl + _pr) / 2.0
            _rim = POD + np.array([-0.2, -0.79, 0.74])
            _dir = _rim - _mid
            _dir = _dir / max(1e-6, float(np.linalg.norm(_dir)))
            _tap = mf.bump(f, 192, 12)
            wrench.location = tuple(_mid + _dir * 0.16 + np.array([0.0, 0.0, 0.03]))  # anchored in both palms
            wrench.rotation_euler = (math.radians(35.0 - 25.0 * _tap), 0.0, math.radians(-15.0))
    else:
        wrench.scale = (0.001, 0.001, 0.001)
        return
    wrench.scale = (1.0, 1.0, 1.0) if f >= 144 else (0.001, 0.001, 0.001)
