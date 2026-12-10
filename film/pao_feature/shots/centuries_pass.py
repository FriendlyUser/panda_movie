"""Five thousand years in one drift: ash, bone, silt -- then the counter climbing.

S048. 20 mm wide, drifting slowly through Dome-04's interior, each era cross-
fading into the next in the same camera move: leaves fall and vanish, terraces
grey, the tree dries to ash-brown and sheds its bark, bamboo petrifies to bone,
the river cracks to silt, the lantern dies dark; in the final century the amber
resin patch on glass_up8_0 cracks and flakes loose and the mist thread returns.
The last span cuts softly to the black vault, where frost thickens on the pod
readout as the digits climb 4,993... 4,994... 4,995... 4,996 and Pao sleeps on.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import props, world
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain
from ..sets.moon import _pane as _socket_pane
from .pebble_seed_jars import _box

FRAMES = 420
SET = "dome"
CUES = {"leaves_vanish": 2.500, "tree_dries": 6.500, "lantern_dark": 10.000, "resin_flakes": 12.000, "readout_climbs": 17.000}
STILLS = (2.50, 6.50, 10.00, 12.00, 17.00)

CORNERS, MID_MOON, OUT = _socket_pane()
SOCKET = np.array(MID_MOON) + np.array([0.0, 0.0, 48.0])
OUTV = np.array(OUT, float)
LOCAL = [tuple(np.array(c) - np.array(MID_MOON)) for c in CORNERS]
T1 = np.array([-0.7071, 0.7071, 0.0])
T2 = np.cross(OUTV, T1)
T2 = T2 / np.linalg.norm(T2)
IMPACT = SOCKET + (np.array(LOCAL[0]) + np.array(LOCAL[1]) + np.array(LOCAL[2])) / 3.0
POD_AT = np.array([0.0, -3.0, -14.68])  # mini-vault sunk 15 m below the valley floor
SCREEN_AT = np.array([1.19, -2.75, -13.64])


def _g(x, y):
    return float(terrain.ground(x, y))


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


def camera(t):
    """One continuous slow drift through the dome; final gentle push to the readout in the vault."""
    f = t * 24.0
    k = fx.smooth(f, 0, 330)
    at = np.array([-2.0, -22.0, 3.5]) * (1.0 - k) + np.array([6.0, -8.0, 22.0]) * k  # east drift, clear of grove/ramp/trunk
    lk = fx.smooth(f, 240, 36)  # aimed at the pane by f276 (resin_flakes cue)
    look = np.array([0.0, 0.0, 14.0]) * (1.0 - lk) + (SOCKET + np.array([0.0, 0.0, -1.0])) * lk
    vb = fx.smooth(f, 348, 45)  # soft cut to the vault
    at = at * (1.0 - vb) + np.array([-1.1, -5.9, -12.9]) * vb  # above lid height: soft cut down, looking through top glass
    look = look * (1.0 - vb) + np.array([0.3, -2.95, -13.95]) * vb  # Pao through top glass (left) + readout (right)
    lens = 20.0 * (1.0 - vb) + 42.0 * vb
    return dict(at=tuple(at), look=tuple(look), lens=lens, blur=0.4)


def _set_base(mat, rgb):
    try:
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = tuple(rgb) + (1.0,)
    except Exception:
        pass


def dress(stage):
    kept = stage.kept
    stage.sky("#5a6575", 0.85)
    stage.sun(at=(0.35, -0.25, 0.85), strength=1.1, colour="#d8cbb2", soft=1.8, name="s048_sun")
    kept["bark_mat"] = stage.paint("s048_bark", "#6a5138", rough=0.95)
    kept["silt_mat"] = stage.paint("s048_silt", "#8a7a5c", rough=1.0)
    kept["bone_mat"] = stage.paint("s048_bone", "#a89a7c", rough=0.9)
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("bridge", "tree_vines", "hero_stalk")):
            o.hide_render = o.hide_viewport = True
        if o.type == "MESH" and o.data is not None:
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "tree_bark" in m.name:
                    o.data.materials[si] = kept["bark_mat"]
                elif m is not None and "dome_silt" in m.name:
                    o.data.materials[si] = kept["silt_mat"]
                elif m is not None and "grove_bone" in m.name:
                    o.data.materials[si] = kept["bone_mat"]
    # The river strip, dulling to grey silt.
    xs = np.linspace(6.0, 16.0, 19)  # east reach near RIVER_BENDS (stride 19 matches tris below)
    verts = []
    for yy in (-9.9, -8.1):
        for xx in xs:
            verts.append((float(xx), yy, _g(float(xx), yy) + 0.07))
    tris = []
    for i in range(len(xs) - 1):
        tris.append([i, i + 1, i + 19]); tris.append([i + 1, i + 20, i + 19])
    kept["river_mat"] = stage.paint("s048_rivm", "#7d9cc4", rough=0.35, metal=0.3)
    river = stage.shape("s048_river", np.array(verts, float), np.array(tris, int), material=kept["river_mat"])
    river.visible_shadow = False
    # The resin patch + hairline star on glass_up8_0 (from S036/S037, clamped in-pane).
    pane = stage.shape("s048_pane", np.array(LOCAL, float), np.array([[0, 1, 2]]),
                       material=stage.glass("s048_panem", "#b9d9f2", kind="thin"))
    pane.location = tuple(SOCKET - OUTV * 0.05)
    pane.visible_shadow = False
    kept["hair_mat"] = stage.glow("s048_hairm", "#ffffff", 0.5, lights=False)
    base = IMPACT - OUTV * 0.32
    for i in range(9):
        ang = i * math.pi / 4.5 + 0.35
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        reach = (1.25 + 0.45 * ((i * 37) % 3)) * 0.26 * (0.7 + 0.3 * ((i * 53) % 4) / 3.0)
        cs, ts = props._tube([tuple(base), tuple(base + dirv * reach)], 0.016, around=5)
        h = stage.shape("s048_hair%d" % i, cs, ts, material=kept["hair_mat"])
        h.visible_shadow = False
    patch = stage.shape("s048_patch", np.array([(1.1 * math.cos(a), 0.0, 1.1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)] + [(0, 0, 0)], float),  # r=1.1 reads at drift distance
                        np.array([[16, j, (j + 1) % 16] for j in range(16)]),
                        material=stage.glow("s048_patchm", "#d88f2e", 0.55, lights=False))
    try:
        from mathutils import Matrix
        _pm = Matrix.Identity(4)
        _pm.col[0][:3] = tuple(T1); _pm.col[1][:3] = tuple(OUTV); _pm.col[2][:3] = tuple(T2)
        _pm.translation = tuple(IMPACT - OUTV * 0.30)
        patch.matrix_world = _pm
    except Exception:
        patch.location = tuple(IMPACT - OUTV * 0.30)
    patch.visible_shadow = False
    kept["patch"] = patch
    kept["patch_mat"] = patch.data.materials[0]
    kept["shards"] = []
    shard_mat = stage.paint("s048_shardm", "#c47f2e", rough=0.6)
    for i in range(6):
        ang = i * 1.05 + 0.4
        dirv = T1 * math.cos(ang) + T2 * math.sin(ang)
        sh = _ball(stage, "s048_shard%d" % i, tuple(IMPACT + dirv * 0.5 - OUTV * 0.32), (0.22, 0.26, 0.07), shard_mat)
        sh.scale = (0.001, 0.001, 0.001)
        kept["shards"].append((sh, dirv))
    kept["mist_mat"] = stage.glow("s048_mistm", "#dfeaf6", 1.4, lights=False)
    kept["mist"] = stage.shape("s048_mist", np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                               np.array([[0, 1, 2]]), material=kept["mist_mat"])
    kept["mist"].visible_shadow = False
    # Vanishing leaves + trunk bark flakes + loft dust (recycled motes).
    kept["leaves"] = fx.burst(40, 19, (0.0, 0.0, 26.0), speed=0.3, up=-0.5, spread=(4.0, 4.0, 3.0),
                               size=(0.06, 0.14), life=(1.8, 3.2))
    kept["leaf_mat"] = stage.paint("s048_leafm", "#7a8a4e", rough=1.0)
    kept["flakes"] = fx.burst(36, 19, (0.0, 0.0, 9.0), speed=0.3, up=-0.4, spread=(2.6, 2.6, 5.0),
                               size=(0.05, 0.12), life=(1.6, 3.0))
    kept["flake_mat"] = stage.paint("s048_flakem", "#5b4a3c", rough=1.0)
    kept["dust"] = fx.burst(40, 19, (0.0, 0.0, 43.5), speed=0.10, up=0.02, spread=(2.2, 2.2, 0.8),
                             size=(0.02, 0.06), life=(2.5, 4.5))
    kept["dust_mat"] = props._chalky(stage.paint("s048_dustm", "#cbbfa8", rough=1.0), "#cbbfa8", see=0.5, soft=True)
    # The dark vault corner below: floor/walls/ceiling + Pod 02 with Pao asleep + climbing readout.
    conc = stage.paint("s048_vaultm", "#3a3e44", rough=0.95)
    _box(stage, "s048_vfloor", np.array([0.0, -3.0, -14.78]), (6.0, 5.5, 0.2), conc)
    _box(stage, "s048_vwallN", np.array([0.0, 0.4, -13.4]), (6.0, 0.3, 2.8), conc)
    _box(stage, "s048_vwallW", np.array([-2.6, -2.2, -13.4]), (0.3, 5.0, 2.8), conc)
    _box(stage, "s048_vwallE", np.array([2.6, -2.2, -13.4]), (0.3, 5.0, 2.8), conc)
    _box(stage, "s048_vceil", np.array([0.0, -2.2, -12.25]), (6.0, 5.5, 0.2), conc)
    pod = stage.bring(sets.made("pao_feature/props/cryopod.sculta"), name="s048_pod", at=tuple(POD_AT), turn=0.0)
    kept["pod"] = pod
    for _k, _o in pod.items():  # crust/rime off, lid glass truly transparent: Pao reads inside
        if "crust" in _k.lower() or "rime" in _k.lower():
            _o.hide_render = _o.hide_viewport = True
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and ("glass" in _m.name.lower() or ("lid" in _k.lower() and any(w in _m.name.lower() for w in ("rime", "frost", "liner")))):  # clear every lid shell layer
                    _o.data.materials[_si] = stage.glass("s048_lidglass", "#cfe6ff", kind="thin", bend=1.05)  # IOR~1: fresnel mirror ~0, interior reads clear
    kept["years_mat"] = stage.glow("s048_yearsm", world.CYAN, 1.8, lights=False)
    try:
        kept["years"] = stage.words("s048_years", "4,993", at=tuple(SCREEN_AT), size=0.13, material=kept["years_mat"], turn=(90.0, 0.0, 0.0), font="mono")
    except Exception:
        kept["years"] = None
    try:
        stage.words("s048_yearssmall", "YEARS ASLEEP", at=(SCREEN_AT[0] + 0.45, SCREEN_AT[1] - 0.10, SCREEN_AT[2] - 0.22), size=0.045, material=kept["years_mat"], turn=(90.0, 0.0, 0.0), font="mono")  # EAST of the digits: fully clear of the pod dome curve
    except Exception:
        pass
    kept["frosts"] = []
    # readout-corner frost balls dropped: they floated off the tilted screen; dome frost carries the cue
    stage.lamp(at=(0.7, -5.0, -13.4), strength=6, colour=world.CYAN, size=0.5, name="s048_podlamp")
    _pl = stage.lamp(at=(0.0, -3.5, -13.35), strength=45, colour="#cfe8ff", size=0.08, name="s048_paolamp")  # tiny bulb above his face inside the lid: lit Pao reads through clear glass
    try:
        _pl.visible_glossy = False  # no giant specular disc on the lid glass
    except Exception:
        pass


def act(t):
    """Pao asleep in Pod 02 below, unchanged across the millennia (seen only in the final span)."""
    f = t * 24.0
    if f < 348:
        return None  # sealed below the valley floor during the dome drift; only the vault span sees him
    breath = 0.015 * math.sin(2 * math.pi * t / 3.4)
    pose = dict(at=(0.0, -3.07, -14.28), heading=0.0, tip=-90.0, pivot=120.0, eyes=mf.lids(1.0, 0.02))
    pose["plump"] = 0.08 + breath
    pose["arm_r"] = mf.arm(24.0, 44.0, 28.0, 16.0)
    pose["arm_l"] = mf.arm(8.0, 14.0, 12.0, 12.0)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Terraces fade to grey; the river dulls to silt.
    gk = fx.smooth(f, 0, 167)
    _set_base(kept["silt_mat"], tuple((0.40, 0.35, 0.25)[i] * (1 - gk) + (0.55, 0.56, 0.58)[i] * gk for i in range(3)))
    rk = fx.smooth(f, 84, 180)
    _set_base(kept["river_mat"], tuple((0.49, 0.61, 0.77)[i] * (1 - rk) + (0.55, 0.56, 0.58)[i] * rk for i in range(3)))
    # Green leaves fall and vanish before they touch the ground (first centuries).
    if f < 84:
        dtl = (t % 3.2)
        places, there = fx.fly(kept["leaves"], dtl, pull=fx.EARTH, floor=2.0)
        if np.any(there):
            thing = props._motes(stage, "s048_leaves", places[there], fx.fade(kept["leaves"], dtl)[there] * (1.0 - fx.smooth(f, 60, 23)),
                                 material=kept["leaf_mat"], round_=True)
            stage.hide(thing, False)
    # Tree dries ash-brown; bark curls and drops; bamboo petrifies to bone in a slow wave.
    bk = fx.smooth(f, 84, 83)
    _set_base(kept["bark_mat"], tuple((0.42, 0.32, 0.22)[i] * (1 - bk) + (0.36, 0.29, 0.24)[i] * bk for i in range(3)))
    if 120 <= f < 220:
        dtf = (t - 120 / 24.0) % 3.0
        places, there = fx.fly(kept["flakes"], dtf, pull=fx.EARTH, floor=0.4)
        if np.any(there):
            thing = props._motes(stage, "s048_flakes", places[there], fx.fade(kept["flakes"], dtf)[there] * fx.smooth(f, 120, 20) * (1.0 - fx.smooth(f, 200, 20)),
                                 material=kept["flake_mat"], round_=True)
            stage.hide(thing, False)
    ok = fx.smooth(f, 84, 180)
    _set_base(kept["bone_mat"], tuple((0.66, 0.60, 0.49)[i] * (1 - ok) + (0.81, 0.78, 0.71)[i] * ok for i in range(3)))
    # Dust films the loft; the lantern goes completely dark into deep sleep at f240.
    if t >= 168 / 24.0:
        dtd = (t - 168 / 24.0) % 4.5
        places, there = fx.fly(kept["dust"], dtd, pull=0.01, floor=42.5)
        if np.any(there):
            thing = props._motes(stage, "s048_dust", places[there], fx.fade(kept["dust"], dtd)[there] * fx.smooth(f, 168, 90),
                                 material=kept["dust_mat"], round_=True)
            stage.hide(thing, False)
    try:
        domeset.lantern(stage, 0.55 * (1.0 - fx.smooth(f, 200, 40)), swing=0.0)
    except Exception:
        pass
    # Final century: the resin patch cracks and flakes loose; the mist thread and whistle return.
    fk = fx.smooth(f, 264, 36)  # ~0.74 by f288 resin_flakes still: patch cracked, shards out
    kept["patch"].scale = (max(0.05, 1.0 - 0.25 * fk), 1.0, max(0.05, 1.0 - 0.25 * fk))  # cracked patch still reads, shards carry the flaking
    stage.glows(kept["patch_mat"], 0.9 * (1.0 - 0.5 * fk))
    stage.glows(kept["hair_mat"], 0.5 + 1.3 * fx.smooth(f, 300, 47))
    for i, (sh, dirv) in enumerate(kept["shards"]):
        sk = fx.smooth(f, 256 + 5 * i, 26)  # shards spawned and outside r=0.85 by f288
        sh.scale = (max(0.001, sk),) * 3
        sh.location = tuple(IMPACT + dirv * (0.55 + 0.75 * sk) - OUTV * (0.32 + 0.9 * sk * sk) + np.array([0.0, 0.0, -0.5 * sk]))
    if fk > 0.02:
        base = IMPACT - OUTV * 0.32
        pts = []
        for j in range(13):
            u = j / 12.0 * fk
            wob = 0.10 * math.sin(f * 0.35 + u * 9.0) * u
            pts.append(tuple(base - OUTV * (2.6 * u) + T1 * (wob + 0.35 * u * u) + T2 * (0.12 * math.cos(u * 7.0) * u)))  # longer mist thread reads at drift distance
        cs, ts = props._tube(pts, 0.085, around=5)
        stage.shape("s048_mist", cs, ts, material=kept["mist_mat"])
    # Vault span: frost thickens on the readout as the digits climb 4,993...4,996.
    if f >= 348:
        n = 4993 + round(3 * fx.smooth(f, 348, 71))  # 4,996 by f408
        if kept.get("years") is not None:
            try:
                kept["years"].data.body = f"{n:,}"
            except Exception:
                pass
        stage.glows(kept["years_mat"], 1.8 * fx.smooth(f, 348, 30))
    for i, fb in enumerate(kept["frosts"]):
        s = max(0.001, fx.smooth(f, 348 + 8 * i, 50))
        fb.scale = (s, s, s)
