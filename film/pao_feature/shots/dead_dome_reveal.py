"""The dead dome reveal: doorway extreme wide, 96m cathedral, dead tree, cracked panel plume high right.

S057. 15mm from the blast doorway looking out and up (tilt ~18deg+, crane at the
end to hold the panel); Pao small at the threshold in back view, head tilting
back, steps out late. Panel geometry from moon._pane socket (as S048)."""
import math

import numpy as np

from kit import acting, fx
from kit.panda import mf

from .. import moves, props
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain
from ..sets.moon import _pane as _socket_pane

FRAMES = 480
SET = "dome"
CUES = {"door_grind_dies": 0.000, "dome_room_tone": 2.500, "low_string_chord": 5.000, "leak_whistle_under": 12.500}
STILLS = (0.00, 2.50, 5.00, 12.50,)

CORNERS, MID_MOON, OUT = _socket_pane()
SOCKET = np.array(MID_MOON) + np.array([0.0, 0.0, 48.0])
OUTV = np.array(OUT, float)
LOCAL = [tuple(np.array(c) - np.array(MID_MOON)) for c in CORNERS]
IMPACT = SOCKET + (np.array(LOCAL[0]) + np.array(LOCAL[1]) + np.array(LOCAL[2])) / 3.0
GZ = terrain.ground(0.0, -34.5)  # threshold spot ~6m inside the doorway so Pao stays in the tilted frame


def camera(t):
    """From the doorway looking out and up; slow crane up in the last third to hold the panel."""
    f = t * 24.0
    k = fx.smooth(f, 320, 160)
    at = np.array([0.8, -40.3, 2.4]) + np.array([0.0, 0.3, 1.0]) * k
    look = np.array([2.0, -13.0, 9.0]) + np.array([1.0, -3.0, 6.0]) * k  # base tilt keeps threshold Pao in frame (checker-verified); crane lifts to panel late
    return dict(at=tuple(at), look=tuple(look), lens=15.0, blur=0.3)


def _ball(stage, name, centre, radii, material):
    rings, segs = 8, 16
    verts = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        for i in range(segs):
            th = 2 * math.pi * i / segs
            verts.append((radii[0] * math.sin(phi) * math.cos(th), radii[1] * math.sin(phi) * math.sin(th), radii[2] * math.cos(phi)))
    tris = []
    for j in range(rings):
        for i in range(segs):
            a = j * segs + i
            b = j * segs + (i + 1) % segs
            tris.append([a, b, b + segs]); tris.append([a, b + segs, a + segs])
    obj = stage.shape(name, np.array(verts, float), np.array(tris), material=material)
    obj.location = centre
    obj.visible_shadow = False
    return obj


def dress(stage):
    kept = stage.kept
    try:
        domeset.door(stage, 1.0)  # wide open (150deg back against its wall)
    except Exception:
        pass
    # Cracked panel star + resin patch + plume cone at glass_up8_0 (small at this distance)
    pane = stage.shape("s057_pane", np.array(LOCAL, float), np.array([[0, 1, 2]]),
                       material=stage.glass("s057_panem", "#b9d9f2", kind="thin", bend=1.05))
    pane.location = tuple(SOCKET - OUTV * 0.05)
    pane.visible_shadow = False
    hair_mat = stage.glow("s057_hairm", "#ffffff", 0.7, lights=False)
    T1 = np.array([-0.7071, 0.7071, 0.0])
    T2 = np.cross(OUTV, T1); T2 = T2 / np.linalg.norm(T2)
    base = IMPACT - OUTV * 0.4
    for i in range(9):
        ang = i * math.pi / 4.5 + 0.35
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        reach = (1.25 + 0.45 * ((i * 37) % 3)) * 0.26 * (0.7 + 0.3 * ((i * 53) % 4) / 3.0) * 3.0
        cs, ts = props._tube([tuple(base), tuple(base + dirv * reach)], 0.05, around=5)
        h = stage.shape("s057_hair%d" % i, cs, ts, material=hair_mat)
        h.visible_shadow = False
    kept["plume_mat"] = props._chalky(stage.paint("s057_plumem", "#eef4fa", rough=1.0), "#eef4fa", see=0.35, soft=True)
    kept["plume_i"] = IMPACT.copy()
    kept["plume_out"] = OUTV.copy()
    kept["plume_t1"] = T1
    kept["plume_t2"] = T2


def act(t):
    """Small at the threshold: head tilts back, steps out onto the floor, slow blink, arms lift and sink, looks up-left."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=57), at=(0.0, -34.5, GZ), heading=180.0, yaw=0.0)  # back to camera looking out: heading alone (yaw would double-turn)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 24.0 * fx.smooth(f, 41, 60)  # head tilts back at the ribs
    pose["head_yaw"] = 32.0 * fx.smooth(f, 441, 30)  # looks up and left at the end
    blink = mf.bump(f, 412, 26)
    if blink > 0.25:
        pose["eyes"] = mf.lids(0.85 * blink, 0.0)  # slow blink
    lift = mf.bump(f, 408, 36)
    pose["arm_l"] = mf.arm(26.0 * lift + 8.0, 14.0 * lift + 8.0, 8.0, 14.0)  # arms lift a little and sink
    pose["arm_r"] = mf.arm(26.0 * lift + 8.0, 14.0 * lift + 8.0, 8.0, 14.0)
    walk = moves.walk([(0.0, -34.5, GZ), (0.3, -32.6, terrain.ground(0.3, -32.6))], t, starts=341 / 24.0, speed=0.35)
    walk.pop("far", None)
    walking = walk.pop("walking", 0.0)
    if walking > 0.0 or f >= 341:
        pose = acting.blend(pose, walk, fx.smooth(f, 341, 18))
        pose["head_nod"] = -24.0 * fx.smooth(f, 41, 60)
        pose["head_yaw"] = 32.0 * fx.smooth(f, 441, 30)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    try:
        domeset.lantern(stage, 0.0)  # loft dark
        domeset.door(stage, 1.0)
    except Exception:
        pass
    # Plume streaming from the crack into black space (motes along OUTV, fresher = brighter)
    IMPACTp = kept["plume_i"]; OUTp = kept["plume_out"]; T1 = kept["plume_t1"]; T2 = kept["plume_t2"]
    n = 42
    places = []
    sizes = []
    for i in range(n):
        u = ((t * 0.11 + i / float(n)) % 1.0)
        wob = 1.6 * u
        places.append(IMPACTp + OUTp * (u * 16.0) + T1 * (wob * math.sin(u * 9.0 + i)) + T2 * (wob * math.cos(u * 7.0 + i * 1.7)))
        sizes.append(0.35 + 1.5 * u)
    stage.motes("s057_plume", np.array(places), np.array(sizes), material=kept["plume_mat"])
