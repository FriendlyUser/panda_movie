"""The happy original of the grief beat: Pao snaps a fresh green stalk, juggles it, bites it, pats his belly, and flops down contented.

S003. 35 mm medium, three-quarter front and slightly low, room over his head for the
throw. He reaches to the clump at his right, snaps the stalk free at f12, turns it in his
paws like a treasure, tosses it paw to paw, throws it high and spinning, catches it, holds
it under his wide mouth, savours it, and bites at f192. He chews eyes-shut, pats his belly
twice, flops into a sit as a green leaf drifts past his nose, and sighs.

The stalk work follows the short's grove shot (film/pao/shots/grove.py): palm-socket
flights between baked frames (_Then/_held/_flight), props.grip's hold/bite arm poses, and
the flop into mf.sitting(). The stalk is fresh here: recolored green, and the bite takes
the top pieces off with a spray of green crumbs instead of stone ash.
"""
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from kit import acting, fx, panda
from kit.panda import mf

from .. import moves, props, world
from ..sets import valley_terrain as terrain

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
CUES = {"stalk_snap": 0.5, "toss_catch": 4.0, "big_bite": 8.0, "tummy_pat": 11.0, "contented_sigh": 13.5}
STILLS = (0.25, 1.5, 3.5, 4.0, 5.5, 6.8, 7.6, 8.0, 9.5, 11.0, 12.0, 13.5, 14.8)

G = terrain.ground
STAND = np.array([-3.4, -0.6, G(-3.4, -0.6)])
HERO = (STAND[0] + 1.05, STAND[1] + 0.35)
FACES = 20.0

TAKE, REL1, CATCH1, REL2, CATCH2, THROW, CATCH3, BITE = 12, 72, 96, 108, 132, 156, 167, 192
SAT = 316
THEN = (REL1, CATCH1, REL2, CATCH2, THROW, CATCH3, BITE, SAT)
HOLD_A = props.ARMS["stalk_hold"]
HOLD_B = dict(arm_l=HOLD_A["arm_r"], arm_r=HOLD_A["arm_l"])
REACH = dict(arm_l=mf.arm(10.0, 40.0, 15.0, 10.0), arm_r=mf.arm(35.0, 75.0, 25.0, 8.0))
FLING = dict(arm_l=mf.arm(62.0, 70.0, 30.0, 4.0), arm_r=mf.arm(62.0, 70.0, 30.0, 4.0))
BITING = props.ARMS["stalk_bite"]
PAT = dict(arm_l=HOLD_A["arm_l"], arm_r=mf.on_belly(1, 1.0))
TOSS, HIGH = 0.22, 0.95
UNDER = (0.17, props.BITE[1])
CHOMP = (BITE - 3.0, 3.0)

CAM_B = np.array([-1.5, -5.3, G(-1.5, -5.3) + 1.0])
LOOK_WIDE = STAND + np.array([0.0, 0.0, 1.1])
LOOK_CLOSE = STAND + np.array([0.0, 0.0, 0.72])
_DIR = LOOK_WIDE[:2] - CAM_B[:2]
_DIR = _DIR / np.linalg.norm(_DIR)


def camera(t):
    """Locked wide enough for the whole juggle to f149; then a slow push in of two
    metres for the bite, the sigh and the belly pats (medium close by the end)."""
    k = fx.smooth(t, 6.25, 8.75)
    at = CAM_B + np.array([_DIR[0] * 2.0 * k, _DIR[1] * 2.0 * k, -0.25 * k])
    look = LOOK_WIDE * (1.0 - k) + LOOK_CLOSE * k
    return dict(at=tuple(at), look=tuple(look), lens=35.0,
                focus=float(np.linalg.norm(STAND + np.array([0.0, 0.0, 0.75]) - at)), blur=1.7)


def _arms(t):
    f = t * 24.0
    k = lambda a, n: fx.smooth(f, a, n)
    out = acting.blend(REACH, HOLD_A, k(TAKE, 5))
    out = acting.blend(out, HOLD_B, k(REL1, 6))
    out = acting.blend(out, HOLD_A, k(REL2, 6))
    out = acting.blend(out, FLING, k(THROW - 4, 4))
    out = acting.blend(out, HOLD_A, k(THROW + 1, 4))
    out = acting.blend(out, {key: BITING[key] for key in ("arm_l", "arm_r")}, k(CATCH3 + 1, 10))
    out = acting.blend(out, PAT, k(BITE + 8, 12))
    out = acting.blend(out, {key: mf.sitting()[key] for key in ("arm_l", "arm_r")}, k(SAT - 6, 8))
    for key in ("arm_l", "arm_r"):
        arm = list(out[key])
        arm[0] += 7.0 * (mf.bump(f, REL1 - 3, 5) + mf.bump(f, REL2 - 3, 5)) - 6.0 * sum(mf.bump(f, c, 5) for c in (CATCH1, CATCH2, CATCH3))
        out[key] = tuple(arm)
    # The two belly pats, f264 and f288: right paw lifts off the belly and lands on it.
    pat = mf.bump(f, 264, 14) + mf.bump(f, 288, 14)
    if pat > 0.01:
        arm = list(out["arm_r"])
        want = mf.on_belly(1, 0.0)
        out["arm_r"] = tuple(arm[i] + (want[i] - arm[i]) * min(1.0, pat) for i in range(5))
    return out


def act(t):
    """REACH and snap; turn the stalk over; juggle eyes-shut smiling; savour and bite;
    chew; two pats; flop to a sit; sigh at the drifting leaf."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=3), at=tuple(STAND), heading=FACES)
    pose.update(_arms(t))
    # The snap tug, and a bob at each catch; down and up for the throw.
    tug = mf.bump(f, TAKE - 1, 4)
    pose["crouch"] = pose.get("crouch", 0.0) + 4.0 * tug
    pose["bow"] = pose.get("bow", 0.0) - 3.0 * tug
    for c in (CATCH1, CATCH2, CATCH3):
        pose["crouch"] += 4.0 * mf.bump(f, c - 0.5, 4)
    pose["crouch"] += 6.0 * mf.bump(f, THROW - 6, 5)
    side = fx.smooth(f, REL1, 6) - fx.smooth(f, REL2, 6)
    juggling = fx.smooth(f, 18, 6) * (1.0 - fx.smooth(f, CATCH3 + 2, 8))
    pose["head_tilt"] = pose.get("head_tilt", 0.0) + juggling * (5.0 - 10.0 * side)
    pose["head_nod"] = pose.get("head_nod", 0.0) + juggling * (4.0 - 20.0 * mf.bump(f, THROW, CATCH3 - THROW + 2))
    pose["rock"] = pose.get("rock", 0.0) + juggling * 2.5 * math.sin(2 * math.pi * (f - 18) / 26.0)
    # Face: hungry for the reach, happy eyes-shut for the juggle, wide mouth for the bite.
    pose = moves.face(pose, "hungry", 1.0 - fx.smooth(f, 16, 6))
    happy = fx.smooth(f, 20, 5) * (1.0 - fx.smooth(f, BITE + 1, 2))
    pose = moves.face(pose, "happy", happy)
    pose["eyes"] = acting.blend(dict(eyes=pose["eyes"]), dict(eyes=mf.lids(0.15, 1.0)), happy)["eyes"]
    down = fx.smooth(f, BITE + 8, 12)
    bitten = fx.smooth(f, CATCH3 + 1, 10) * (1.0 - down)
    pose["head_yaw"] = pose.get("head_yaw", 0.0) + BITING.get("head_yaw", 0.0) * bitten
    pose["head_nod"] += BITING.get("head_nod", 0.0) * bitten
    relish = fx.smooth(f, CATCH3 + 8, CHOMP[0] - CATCH3 - 8)
    wide = (0.27 * fx.smooth(f, CATCH3 + 2, 6) + 0.1 * relish) * (1.0 - fx.smooth(f, BITE - 1.5, 1.5))
    pose["mouth"] = max(pose.get("mouth", 0.0), BITING.get("mouth", 0.3) * bitten + wide)
    pose["head_nod"] += -(4.0 * fx.smooth(f, CATCH3 + 3, 5) + 5.0 * relish) * (1.0 - fx.smooth(f, *CHOMP)) + 3.0 * mf.bump(f, BITE - 1.0, 4.0)
    if f >= BITE - 1.5:
        chomp = fx.smooth(f, BITE - 1.5, 1.5)
        pose["mouth"] = pose["mouth"] * (1.0 - chomp) + 0.12 * chomp
    # Chewing: eyes shut, jaw working, a swallow, then the pats.
    chewing = fx.smooth(f, BITE + 2, 6) * (1.0 - fx.smooth(f, 258, 10))
    if chewing > 0.01:
        pose["eyes"] = mf.lids(0.94, 0.0)
        pose["head_nod"] += 3.5 * chewing * math.sin(2 * math.pi * (f - BITE) / 11.0)
        pose["mouth"] = 0.18 + 0.14 * chewing * (0.5 + 0.5 * math.sin(2 * math.pi * (f - BITE) / 11.0))
        pose["plump"] = pose.get("plump", 0.0) + 0.04 * chewing
    pose["bow"] = pose.get("bow", 0.0) + 5.0 * mf.bump(f, 252, 10)          # the swallow
    for patf in (264, 288):
        wob = mf.bump(f, patf, 12)
        pose["plump"] = pose.get("plump", 0.0) + 0.16 * wob
        pose["squash"] = pose.get("squash", 0.0) + 0.03 * wob
    pose = moves.face(pose, "tender", fx.smooth(f, 250, 12) * (1.0 - fx.smooth(f, SAT, 6)))
    # The flop into a sit, landing with a bump.
    u = min(1.0, max(0.0, (f - (SAT - 5.0)) / 5.0))
    sit = dict(mf.sitting(), yaw=0.0)
    pose = acting.blend(pose, dict(pose, **{key: sit[key] for key in ("crouch", "plump", "foot_l", "foot_r", "yaw")}), u * u)
    pose["squash"] = pose.get("squash", 0.0) + 0.06 * mf.settle(t, SAT / 24.0, 3.0, 7.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 4.0 * mf.settle(t, SAT / 24.0 + 0.04, 2.5, 6.0)
    # The sigh, and his eyes following the drifting leaf past his nose.
    sigh = mf.bump(f, 324, 18)
    pose["mouth"] = max(pose.get("mouth", 0.0), 0.30 * sigh)
    pose["head_nod"] += 5.0 * sigh
    leaf_at = _leaf_pos(t)
    look = fx.smooth(f, SAT, 10)
    if look > 0.01:
        pose = moves.look_at(pose, leaf_at, head=0.5)
        # look_at sets from the base pose he had; keep the sigh dip on top.
        pose["head_nod"] += 5.0 * sigh * (1.0 - look) + 2.0 * look
    return pose


def _leaf_pos(t):
    """The drifting leaf: past his nose from f318, left to right, at head height."""
    u = max(0.0, min(1.0, (t - 13.25) / 1.6))
    h = math.radians(FACES)
    fwd = np.array([-math.sin(h), -math.cos(h), 0.0])
    right = np.array([math.cos(h), -math.sin(h), 0.0])
    base = STAND + fwd * 0.55 + np.array([0.0, 0.0, 0.98])
    return tuple(base + right * (-0.45 + 0.9 * u) + np.array([0.0, 0.0, 0.06 * math.sin(2 * math.pi * u * 2)]))


# ---------------------------------------------------------------- the stalk, frame by frame

class _Then:
    """Pao as he is in another frame (or this one), as much of him as props._held asks for."""

    def __init__(self, take, place, swapped=False):
        from mathutils import Matrix
        self.take, self.swapped = take, swapped
        self.pao = SimpleNamespace(matrix_world=Matrix(np.asarray(place, float).tolist()))

    def socket(self, name):
        from kit.stage import Stage
        if self.swapped:
            name = {"palm_l": "palm_r", "palm_r": "palm_l"}.get(name, name)
        return Stage.socket(self, name)


def _then(stage):
    """The flight-endpoint frames' meshes and places, from the shot's own bake.

    shoot() bakes (with springs) every frame it renders; stills leave THEN frames
    out, so those are made here: by name, in this process, one at a time. A second
    acting.bake() inside dress() (the grove shot's way) spawns a worker pool inside
    the live Blender stage on this machine and corrupts the Panda mesh it then
    builds (verified by bisect: the wedge vanishes when this bake does not run).
    """
    shot = stage.shot
    folder = stage.film.build / "meshes"
    folder.mkdir(parents=True, exist_ok=True)
    poses = shot.poses()
    acted = acting.sprung(poses)
    out = {}
    for i in THEN:
        pose = acted[i]
        fine = float(pose.get("cell", shot.cell or panda.CELL))
        path = folder / (acting.name_of(pose, fine) + ".npz")
        if not path.exists():
            acting._bake_one((pose, fine, str(path)))
        out[i] = (acting.load(path), acting.placed(dict(at=pose.get("at", (0.0, 0.0, 0.0)),
                                                        heading=float(pose.get("heading", 0.0)))))
    print("DBG33 then keys", sorted(out.keys()))
    print("DBG34 then built", sorted(out.keys()))
    return out


def _held(stage, frame=None, swapped=False):
    if frame is None:
        return props._held(_Then(stage.take, props._np(stage.pao.matrix_world), swapped))
    return props._held(_Then(*stage.kept["then"][frame], swapped))


def _under(f):
    return UNDER[0] + (UNDER[1] - UNDER[0]) * fx.smooth(f, *CHOMP)


def _hold(then, under):
    """props._held with the stalk held low under his open mouth, rising into the bite."""
    a = props._np(then.socket("palm_l"))[:3, 3]
    b = props._np(then.socket("palm_r"))[:3, 3]
    head = props._np(then.socket("head"))
    bite = props._np(then.socket("lips"))[:3, 3] - head[:3, 1] * props.BITE[0] - head[:3, 2] * under
    up = props._unit(b - a)
    off = bite - a
    near = float(np.linalg.norm(off - (off @ up) * up))
    biting = 1.0 - fx.smooth(near, 0.04, 0.06)
    guide = b + (bite - b) * biting
    up = props._unit(guide - a)
    foot = guide + up * (props.OVER - props.STALK)
    floor = float(props._np(then.socket("ground"))[2, 3])
    lift = floor + 0.1 - foot[2]
    if lift > 0.0 and up[2] > 0.1:
        foot = foot + up * (lift / up[2])
    across = props._unit(np.cross(props._np(then.pao.matrix_world)[:3, 1], up))
    place = np.eye(4)
    place[:3, 0], place[:3, 1], place[:3, 2], place[:3, 3] = across, np.cross(up, across), up, foot
    return dict(at=place, floor=floor, paws=(float((a - foot) @ up), float((b - foot) @ up)),
                mouth=float((bite - foot) @ up) if biting > 0.5 else None)


def _flight(a, b, u, high=0.0, spin=0.0, axis=(0.0, 0.0, 1.0)):
    """The stalk in the air, u of the way from a to b: centre on an arc, turning, spin more."""
    from mathutils import Matrix, Quaternion
    half = props.STALK / 2
    c = (a[:3, 3] + a[:3, 2] * half) * (1.0 - u) + (b[:3, 3] + b[:3, 2] * half) * u
    c[2] += high * 4.0 * u * (1.0 - u)
    q = Matrix(a[:3, :3].tolist()).to_quaternion().slerp(Matrix(b[:3, :3].tolist()).to_quaternion(), u)
    if spin:
        q = Quaternion(axis, spin * u) @ q
    out = np.eye(4)
    out[:3, :3] = np.array(q.to_matrix())
    out[:3, 3] = c - out[:3, 2] * half
    return out


def _put(stage, at, hold=None, t=0.0):
    """The stalk whole at a place; a little green sift from his paws if it is in them."""
    s = stage.kept["stalk"]
    s["stalk"].matrix_world = props._matrix(at)
    for piece, rest in zip(s["pieces"], s["rest"]):
        piece.matrix_basis = props._matrix(rest)
    stage.hide(s["stalk"], False)
    for key in ("stalk_dust", "stalk_haze", "stalk_chips"):
        if key in s:
            stage.hide(s[key], True)
    if hold is not None:
        pass  # fresh stalk: no dead chalk sift (NEON ruling)
    stage.hide(s["stalk_sift"], True)


def _ground_place():
    """Where the bitten stalk comes to rest: lying on the ground front-left of him."""
    from mathutils import Matrix
    h = math.radians(FACES + 140.0)
    at = STAND + np.array([0.55 * math.sin(h), 0.55 * math.cos(h), 0.0])
    at[2] = G(at[0], at[1]) + 0.07
    m = Matrix.Translation(at) @ Matrix.Rotation(math.radians(FACES + 40.0), 4, "Z") @ Matrix.Rotation(math.radians(82.0), 4, "X")
    return np.array(m)


def _stalk(stage, t):
    f = t * 24.0
    if f < TAKE:
        _put(stage, stage.kept["on_hero"])
    elif f < TAKE + 6:
        _put(stage, _flight(stage.kept["on_hero"], _held(stage)["at"], fx.smooth(f, TAKE, 6)))
    elif f <= REL1 or CATCH2 <= f <= THROW:
        hold = _held(stage)
        _put(stage, hold["at"], hold, t)
    elif CATCH1 <= f <= REL2:
        hold = _held(stage, swapped=True)
        _put(stage, hold["at"], hold, t)
    elif f < CATCH1:
        _put(stage, _flight(_held(stage, REL1)["at"], _held(stage, CATCH1, True)["at"], (f - REL1) / (CATCH1 - REL1), TOSS))
    elif f < CATCH2:
        _put(stage, _flight(_held(stage, REL2, True)["at"], _held(stage, CATCH2)["at"], (f - REL2) / (CATCH2 - REL2), TOSS))
    elif f < CATCH3:
        facing = math.radians(FACES)
        _put(stage, _flight(_held(stage, THROW)["at"], _held(stage, CATCH3)["at"], (f - THROW) / (CATCH3 - THROW),
                            HIGH, 2 * math.pi, (math.sin(facing), -math.cos(facing), 0.0)))
    elif f < BITE:
        hold = _hold(_Then(stage.take, props._np(stage.pao.matrix_world)), _under(f))
        _put(stage, hold["at"], hold, t)
    elif f < SAT + 16:
        # Bitten: the top pieces are gone (dress hides them from BITE on), held low.
        hold = _hold(_Then(stage.take, props._np(stage.pao.matrix_world)), 0.5)
        _put(stage, hold["at"], hold, t)
        if f >= BITE:
            for piece in stage.kept["stalk"]["pieces"][-3:]:
                stage.hide(piece)
    else:
        _put(stage, _flight(_hold(_Then(*stage.kept["then"][SAT]), 0.5)["at"], stage.kept["ground_place"],
                            fx.smooth(f, SAT + 16, 14)))


def dress(stage):
    from mathutils import Matrix
    kept = stage.kept
    shapes = kept["set"]["shapes"]
    hero = stage.copy(shapes["clump_culms"], at=(HERO[0], HERO[1], G(*HERO) - 0.1), turn=(0.0, 0.0, 25.0), name="s003_hero")
    hero.rotation_mode = "XYZ"
    stage.hide(hero, False)
    hero_blades = stage.copy(shapes["clump_blades"], at=(HERO[0], HERO[1], G(*HERO) - 0.1), turn=(0.0, 0.0, 25.0), name="s003_hero_blades")
    hero_blades.rotation_mode = "XYZ"
    stage.hide(hero_blades, False)
    stage.hide(hero_blades, True)   # culms only: the blade fan swamps the frame edge
    kept["hero"] = hero
    # Copies share the set prototype's mesh, so hiding the copy cannot clear the
    # corridor: the set's own clump instances standing in it are hidden instead.
    ax, ay = CAM_B[0], CAM_B[1]
    bx, by = STAND[0], STAND[1]
    vx, vy = bx - ax, by - ay
    for culm, blade_copy in zip(kept["set"]["culms"], kept["set"]["blades"]):
        wx, wy = culm.location.x - ax, culm.location.y - ay
        tt = max(0.0, min(1.0, (wx * vx + wy * vy) / (vx * vx + vy * vy)))
        if math.hypot(wx - tt * vx, wy - tt * vy) < 1.1:
            stage.hide(culm)
            stage.hide(blade_copy)
    # The fresh stalk, brought and painted green (the short's dead stalk, alive again).
    kept["stalk"] = props.stalk(stage)
    # Its mote clouds start as unit specks at the origin; keep them hidden until the bite.
    _s = kept["stalk"]
    for _k in ("stalk_dust", "stalk_haze", "stalk_chips", "stalk_sift"):
        if _k in _s:
            stage.hide(_s[_k], True)
    _bone = kept["stalk"]["bone"]
    _tree = _bone.node_tree
    _bsdf_old = _tree.nodes.get("Principled BSDF")
    if _bsdf_old is not None:
        _tree.nodes.remove(_bsdf_old)
    _bsdf = _tree.nodes.new("ShaderNodeBsdfPrincipled")
    _out = _tree.nodes.get("Material Output")
    _tree.links.new(_bsdf.outputs["BSDF"], _out.inputs["Surface"])
    stage.paint(_bone.name, "#488c40", rough=0.52)
    stage.mottle(_bone, "#6da84c", scale=6.0, detail=5.0, stretch=(1.0, 1.0, 7.0), sharp=0.35, rough=0.68)
    props._each_its_own(_bone)
    # Leaning on the hero clump within his reach, top towards him: where it is before the snap.
    at = np.array([HERO[0] - 0.45, HERO[1] + 0.1, G(HERO[0], HERO[1]) + 0.02])
    kept["on_hero"] = np.array(Matrix.Translation(at) @ Matrix.Rotation(math.radians(28.0), 4, "Y")
                               @ Matrix.Rotation(math.radians(-115.0), 4, "Z"))
    kept["then"] = _then(stage)
    kept["broke"] = _hold(_Then(*kept["then"][BITE]), _under(BITE))
    kept["ground_place"] = _ground_place()
    # Green crumbs from the bite, and the dust puff as he flops down.
    hold = kept["broke"]
    foot, up = hold["at"][:3, 3], hold["at"][:3, 2]
    mouth_at = foot + up * (hold["mouth"] if hold["mouth"] is not None else 1.1)
    kept["crumbs"] = fx.burst(42, 31, tuple(mouth_at), speed=0.55, up=0.3, spread=0.06,
                              size=(0.006, 0.018), life=(0.7, 1.5))
    kept["crumb_mat"] = props._chalky(stage.paint("s003_crumb", "#6d8a4a", rough=0.9), "#6d8a4a", see=0.5, soft=True)
    kept["puffs"] = fx.burst(60, 9, (STAND[0], STAND[1], STAND[2] + 0.06), speed=0.7, up=0.12,
                             spread=(0.22, 0.22, 0.02), size=(0.015, 0.045), life=(2.5, 3.5))
    kept["puff_mat"] = props._chalky(stage.paint("s003_puff", world.ASH, rough=1.0), world.ASH, see=0.3, soft=True)
    # The drifting leaf: a small green blade past his nose at the end.
    leaf_mat = stage.paint("s003_leaf", "#57a84b", rough=0.7)
    leaf = _ball(stage, "s003_leaf", leaf_mat)
    leaf.scale = (0.16, 0.055, 0.012)
    kept["leaf"] = leaf


def _ball(stage, name, material):
    """A unit sphere as a shape at the origin; place and scale it where it lives."""
    rings, segs = 8, 12
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs])
            tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.visible_shadow = False
    return obj


def tick(stage, t):
    kept = stage.kept
    _stalk(stage, t)
    f = t * 24.0
    # Bite crumbs and the flop puff: signed dt (negative = not born yet), sizes from
    # fx.fade, hidden when nothing is there (fx.fly returns a visibility mask).
    for key, burst, born_f, mat, floor in (
            ("s003_crumbs", kept["crumbs"], BITE, kept["crumb_mat"], STAND[2] + 0.02),
            ("s003_puff", kept["puffs"], SAT, kept["puff_mat"], STAND[2])):
        dt = t - born_f / 24.0
        places, there = fx.fly(burst, dt, pull=fx.EARTH, floor=floor)
        if np.any(there):
            thing = props._motes(stage, key, places[there], fx.fade(burst, dt)[there], material=mat, round_=True)
            stage.hide(thing, False)
        else:
            thing = stage.shape(key, np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                                np.array([[0, 1, 2]]), material=mat)
            stage.hide(thing, True)
    # The leaf drifts past his nose and settles on the ground.
    u = max(0.0, min(1.0, (t - 13.25) / 1.6))
    leaf = kept["leaf"]
    base = np.array(_leaf_pos(t))
    leaf.location = tuple(base + np.array([0.0, 0.0, -0.85 * u * u]))
    leaf.rotation_euler = (u * 4.0, 0.3 * math.sin(2 * math.pi * u * 2), u * 5.0)
    leaf.scale = (0.16, 0.055, 0.012) if f >= 318 else (0.001, 0.001, 0.001)
