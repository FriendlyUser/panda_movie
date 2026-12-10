"""Pao's first look at him in his home: dew, a sniff, a pat, a chuff, and a reach for a high leaf.

S002. 50 mm medium close, low among the bamboo so the stalks cross the frame like the
bars of a bright cage, dew beads in the upper third, soft gold morning behind. He slides
in nose-first from frame right, sniffs his way in waddling, pats a stalk, chuffs at the
dew on his nose, and rises on tiptoe toward a high leaf, the small black-and-white shape
in a green world the whole film will spend itself removing.

The grove clearing is the valley_terrain GROVE ring's middle; the hero stalk he pats and
the foreground clump carrying the dew are copies of the set's own clump protos, dressed in.
"""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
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


FRAMES = 300
SET = "earth_valley"
CUES = {"dew_plink": 1.0, "pao_sniff": 4.0, "happy_chuff": 9.0}
STILLS = (0.5, 1.2, 2.5, 4.0, 6.2, 8.8, 9.0, 11.0, 12.4)

G = terrain.ground
STAND = np.array([-3.4, -0.6, G(-3.4, -0.6)])
PATH = [(-0.2, -1.5, G(-0.2, -1.5)), (-1.6, -1.1, G(-1.6, -1.1)),
        (STAND[0], STAND[1], STAND[2])]
FINAL_HEADING = 12.0
REACH_HEADING = -32.0
CAM_B = np.array([-2.2, -7.6, G(-2.2, -7.6) + 0.85])
LOOK_A = np.array([-3.2, 0.8, G(-3.2, 0.8) + 1.15])
LOOK_B = STAND + np.array([0.0, 0.0, 0.85])
_FWD = (LOOK_A - CAM_B)
_FWD = _FWD / np.linalg.norm(_FWD)


def camera(t):
    """Dolly in 1.5 m over the first four seconds; then a gentle follow right and down
    eight degrees as he enters, keeping his nose in the lower third and the dew above."""
    k = fx.smooth(t, 0.0, 3.96)
    follow = fx.smooth(t, 4.0, 6.0)
    at = CAM_B + _FWD * (1.5 * k) + np.array([0.7 * follow, 0.3 * follow, -0.15 * follow])
    look = LOOK_A * (1.0 - follow) + LOOK_B * follow
    return dict(at=tuple(at), look=tuple(look), lens=50.0)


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


def dress(stage):
    _clear_corridor(stage, CAM_B, STAND, wide=1.2, keep_r=1.3)
    kept = stage.kept
    shapes = kept["set"]["shapes"]
    # The hero stalk he pats: a clump copy east of his stand, unhidden.
    hero = stage.copy(shapes["clump_culms"], at=(STAND[0] + 0.58, STAND[1] - 0.05, G(STAND[0] + 0.58, STAND[1] - 0.05) - 0.1),
                     turn=(0.0, 0.0, 25.0), name="s002_hero")
    stage.hide(hero, False)
    kept["hero"] = hero
    # A foreground clump carrying the dew, left of camera, blades in the upper third.
    fg = (-3.1, -5.9)
    kept["fg_culms"] = stage.copy(shapes["clump_culms"], at=(fg[0], fg[1], G(*fg) - 0.1), turn=(0.0, 0.0, 140.0), name="s002_fg")
    stage.hide(kept["fg_culms"], False)
    kept["fg_blades"] = stage.copy(shapes["clump_blades"], at=(fg[0], fg[1], G(*fg) - 0.1), turn=(0.0, 0.0, 140.0), name="s002_fg_blades")
    stage.hide(kept["fg_blades"], False)
    # Dew beads on the foreground blades (local spray-tip neighbourhoods, approximated).
    dew_mat = stage.glass("s002_dew", "#f4fbff", kind="thick", bend=1.33)
    kept["beads"] = []
    gz = G(*fg)
    for i, (bx, by, bz) in enumerate(((-2.85, -5.75, 1.35), (-3.05, -5.95, 1.15), (-2.65, -6.05, 1.45), (-2.95, -5.65, 1.05), (-3.25, -5.85, 1.25))):
        bead = _ball(stage, "s002_bead%d" % i, dew_mat)
        bead.location = (bx, by, gz + bz)
        bead.scale = (0.020, 0.020, 0.025)
        kept["beads"].append(bead)
    # The big bead: swells, lets go at the cue, plinks onto the springing leaf below.
    big = _ball(stage, "s002_bead_big", dew_mat)
    kept["bead_big"] = big
    kept["bead_top"] = np.array([-2.90, -5.80, gz + 1.30])
    kept["bead_land"] = np.array([-2.85, -5.72, gz + 0.85])
    leaf_mat = stage.paint("s002_leaf", "#6da84c", rough=0.6)
    leaf = stage.shape("s002_leaf", np.array([[-0.16, 0.0, 0.0], [0.16, 0.0, 0.0], [0.02, 0.30, 0.02], [-0.02, 0.30, 0.02]], float),
                       np.array([[0, 1, 2], [0, 2, 3]]), material=leaf_mat)
    leaf.visible_shadow = False
    leaf.location = tuple(kept["bead_land"] + np.array([0.0, 0.0, -0.04]))
    leaf.rotation_euler = (0.35, 0.0, 0.5)
    kept["leaf"] = leaf
    kept["leaf_rest"] = (0.35, 0.0, 0.5)
    # Breathing fog on the leaf he sniffs at the end (by his nose at STAND, facing -y).
    fog_mat = props._chalky(stage.paint("s002_fog", "#eef2e2", rough=1.0), "#eef2e2", see=0.14, soft=True)
    fog = _ball(stage, "s002_fog", fog_mat)
    fog.location = (STAND[0] + 0.30, STAND[1] - 0.45, STAND[2] + 0.72)
    fog.scale = (0.16, 0.05, 0.12)
    fog.rotation_euler = (0.9, 0.0, 0.0)
    kept["fog"] = fog
    # Morning god-rays through the bamboo.
    stage.shaft("s002_ray1", at=(STAND[0] - 2.5, STAND[1] + 3.0, STAND[2] + 5.5),
                look=(STAND[0] + 0.5, STAND[1] - 2.0, STAND[2] + 0.4), wide=0.85, strength=0.38, hue="#ffe6a8")
    stage.shaft("s002_ray2", at=(STAND[0] + 1.5, STAND[1] + 4.0, STAND[2] + 6.0),
                look=(STAND[0] - 0.5, STAND[1] - 2.5, STAND[2] + 0.3), wide=0.7, strength=0.30, hue="#ffe6a8")
    # Clear the sightline: set culm/blade copies standing in the camera-to-Pao corridor
    # would fence him off (the grove shot hides the stalks behind him the same way).
    ax, ay = CAM_B[0], CAM_B[1]
    bx, by = STAND[0], STAND[1]
    vx, vy = bx - ax, by - ay
    for culm, blade_copy in zip(kept["set"]["culms"], kept["set"]["blades"]):
        wx, wy = culm.location.x - ax, culm.location.y - ay
        tt = max(0.0, min(1.0, (wx * vx + wy * vy) / (vx * vx + vy * vy)))
        if math.hypot(wx - tt * vx, wy - tt * vy) < 0.85 or math.hypot(wx, wy) < 1.3:
            stage.hide(culm)
            stage.hide(blade_copy)


def act(t):
    """Off-frame right; nose and ears slide in sniffing (f60); waddling in with head low;
    pats the hero stalk; sniffs a leaf and chuffs; up on tiptoe reaching for a high leaf."""
    sniff = fx.smooth(t, 3.8, 1.2) * (1.0 - fx.smooth(t, 6.4, 1.6))
    if t < 8.4:
        # Nose first: lead the whole body a paw's length ahead of its feet while sniffing in.
        lead = 0.16 * fx.smooth(t, 2.5, 1.0) * (1.0 - fx.smooth(t, 7.8, 1.0))
        pose = moves.walk(PATH, t, starts=2.5, speed=0.95)
        if lead > 0.01 and "at" in pose:
            h = math.radians(pose.get("heading", 0.0))
            pose["at"] = (pose["at"][0] - lead * math.sin(h), pose["at"][1] - lead * math.cos(h), pose["at"][2])
        pose.pop("far", None)
        walking = pose.pop("walking", 0.0)
        # Sniffing as he comes: head down and working, eyes half closed.
        head = mf.ramp(t, CUES["pao_sniff"], 1.5)
        pose = dict(pose, head_nod=pose.get("head_nod", 0.0) + 14.0 * head,
                    head_yaw=pose.get("head_yaw", 0.0) + 6.0 * math.sin(2 * math.pi * t / 0.9) * head,
                    eyes=mf.lids(max(0.45 * sniff, moves.blinks(t)), 0.05))
        if walking < 1.0 and t > 2.5:
            arrived = dict(moves.alive(t), at=tuple(STAND), heading=FINAL_HEADING)
            pose = acting.blend(pose, arrived, 1.0 - walking)
        elif t <= 2.5:
            # Before the slide-in: standing off-frame right, facing into the grove, sniffing the air.
            pose = dict(moves.alive(t), at=(PATH[0][0], PATH[0][1], PATH[0][2]), heading=-78.0,
                        head_nod=10.0 * sniff, eyes=mf.lids(max(0.45 * sniff, moves.blinks(t)), 0.05))
        return pose
    # Stood in the clearing: pat, sniff, chuff, tiptoe (turning three-quarter for the reach).
    reach = fx.smooth(t, 10.0, 1.2)
    pose = dict(moves.alive(t), at=tuple(STAND),
                heading=moves.turned(FINAL_HEADING, REACH_HEADING, reach))
    pat = fx.smooth(t, 8.2, 0.7) * (1.0 - fx.smooth(t, 9.6, 0.8))
    arm_r = mf.arm(58.0 * pat + 108.0 * reach, 42.0 * pat + 38.0 * reach, 12.0 * reach, 12.0)
    arm_l = mf.arm(70.0 * reach, 18.0 * reach, 4.0, 10.0)
    pose.update(arm_r=arm_r, arm_l=arm_l)
    chuff = mf.bump(t, CUES["happy_chuff"], 0.45)
    pose = moves.face(pose, "happy", 0.7)
    pose.update(head_nod=pose.get("head_nod", 0.0) + 10.0 * sniff - 16.0 * reach,
                head_tilt=pose.get("head_tilt", 0.0) + 5.0 * pat,
                mouth=pose.get("mouth", 0.0) + 0.45 * chuff + 0.18 * reach,
                crouch=pose.get("crouch", 0.0) - 8.0 * reach,
                y=0.0, foot_l=(0.0, 0.0, 0.0, -24.0 * reach, 0.0), foot_r=(0.0, 0.0, 0.0, -24.0 * reach, 0.0),
                squash=pose.get("squash", 0.0) - 0.04 * reach,
                tail=(0.35 * math.sin(2 * math.pi * 2.2 * t) * reach, 0.45 * reach),
                eyes=mf.lids(max(0.5 * sniff, moves.blinks(t)), 0.05))
    return pose


def tick(stage, t):
    kept = stage.kept
    # The big dew bead swells, trembles, lets go at its cue, and plinks onto the leaf,
    # which dips and springs under it.
    big = kept["bead_big"]
    top, land = kept["bead_top"], kept["bead_land"]
    u = t - CUES["dew_plink"]
    if u < 0.0:
        s = 0.016 + 0.010 * mf.ramp(t, 0.0, CUES["dew_plink"])
        tremble = 0.008 * math.sin(2 * math.pi * 9.0 * t) * mf.ramp(t, 0.7, 0.3)
        big.location = tuple(top + np.array([tremble, 0.0, 0.0]))
        big.scale = (s, s, s * 1.25)
        kept["leaf"].rotation_euler = kept["leaf_rest"]
        kept["leaf"].location = tuple(land + np.array([0.0, 0.0, -0.04]))
    elif u < 0.66:
        k = u / 0.66
        big.location = tuple(top * (1.0 - k) + land * k + np.array([0.0, 0.0, -0.3 * k * k]))
        big.scale = (0.026, 0.026, 0.033)
        kept["leaf"].rotation_euler = kept["leaf_rest"]
        kept["leaf"].location = tuple(land + np.array([0.0, 0.0, -0.04]))
    else:
        big.location = tuple(land)
        big.scale = (0.026, 0.026, 0.033)
    if u >= 0.66:
        v = u - 0.66
        dip = 0.20 * math.exp(-3.2 * v) * math.sin(2 * math.pi * 2.6 * v)
        rx, ry, rz = kept["leaf_rest"]
        kept["leaf"].rotation_euler = (rx + dip * 1.4, ry, rz)
        kept["leaf"].location = tuple(land + np.array([0.0, 0.0, -0.04 - 0.05 * dip * 3.0]))
    # Breathing fog on the sniffed leaf swells with each breath once he is in.
    fog = kept["fog"]
    vis = fx.smooth(t, 8.6, 0.35) * (1.0 - fx.smooth(t, 9.6, 0.7))
    puff = 0.75 + 0.35 * math.sin(2 * math.pi * t / 3.2)
    fog.scale = (0.16 * puff * vis + 0.001, 0.05 * puff * vis + 0.001, 0.12 * puff * vis + 0.001)