"""The last whole moment: six silhouettes, a river of silver, Earth above.

S032. 35 mm wide across the flowing river beside Dome-04. The six sit on a blanket in
the foreground, backs to camera, cups steaming, the gold lantern between them; heads
tilt up together as Earth fills the glass; Pao eats the last dumpling in two bites,
takes Twiga's second anyway, yawns enormously and pats his full belly twice while
the dome dims by a degree.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import keepers, moves, props, sky, world
from ..sets import dome_terrain as terrain
from .pebble_seed_jars import _box

FRAMES = 420
SET = "dome"
CUES = {"twilight_crickets": 2.000, "heads_lift": 6.500, "last_dumpling": 11.500, "pao_yawns": 16.500}
STILLS = (2.00, 6.50, 11.50, 16.50, 17.40)

CAM_A = np.array([-1.0, -29.0, 4.0])  # pulled back south: silhouettes lower-third, trunk/Earth behind, none cropped
LOOK_A = np.array([1.0, -12.0, 2.8])  # elevation ~-4 deg: Earth (top) and Pao's belly (lower third) share the frame
BLANKET = np.array([1.0, -14.0, 0.12])  # south root gap: clear of trunk flare/roots


def camera(t):
    """Very slow push in, almost imperceptible, ending on the back of Pao's head."""
    k = fx.smooth(t, 0.0, 17.0)
    at = CAM_A + np.array([0.8 * k, 3.5 * k, -0.5 * k])  # push ending on the back of Pao's head, nothing cropped
    look = LOOK_A + np.array([0.0, 0.6 * k, -0.2 * k])
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.45)


def _ball(stage, name, centre, radii, material):
    rings, segs = 7, 14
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
    # Twilight living light (the set is built dead).
    stage.sky("#16223d", 1.0)  # darker twilight glass so the gold rim and silver river read
    stage.sun(at=(0.3, -0.3, 0.75), strength=2.2, colour="#ffb98a", soft=1.4, name="s032_sun")
    _wf = stage.paint("s032_warmfloor", "#8a7a5c", rough=1.0)
    for _o in list(stage.scene.objects):
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and "dome_silt" in _m.name:
                    _o.data.materials[_si] = _wf
    _bark32 = stage.paint("s032_bark", "#6b4f36", rough=0.95)  # living warm brown, slot-assigned
    for _o in list(stage.scene.objects):
        n = _o.name.lower()
        if any(s in n for s in ("ramp", "spiral")):
            _o.hide_render = _o.hide_viewport = True  # no ramp band behind the heads
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and "tree_bark" in _m.name:
                    _o.data.materials[_si] = _bark32
    _gb32 = stage.paint("s032_grovebone", "#5da34e", rough=0.8)
    _gg32 = stage.paint("s032_grovegrey", "#4c7a3f", rough=0.85)
    for _o in list(stage.scene.objects):
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and "grove_bone" in _m.name:
                    _o.data.materials[_si] = _gb32
                elif _m is not None and "grove_grey" in _m.name:
                    _o.data.materials[_si] = _gg32
    # River north of the blanket, built grid-by-grid hugging the terrain (no floating plank).
    _xs = np.linspace(-8.0, 10.0, 19)
    _verts = []
    for _y in (-9.3, -6.7):
        for _x in _xs:
            _verts.append((float(_x), _y, float(terrain.ground(_x, _y)) + 0.16))
    _tris = []
    for _i in range(len(_xs) - 1):
        _tris.append([_i, _i + 1, _i + 19]); _tris.append([_i + 1, _i + 20, _i + 19])
    river = stage.shape("s032_river", np.array(_verts, float), np.array(_tris, int),
                        material=stage.glow("s032_riverm", "#7d9cc4", 0.25, lights=False))
    river.visible_shadow = False
    kept["river"] = river
    # Blanket + basket + cups + dumplings.
    _box(stage, "s032_blanket", BLANKET + np.array([0.0, 0.0, -0.02]), (3.6, 1.7, 0.1),
         stage.paint("s032_blanketm", "#a86a4a", rough=1.0))
    _box(stage, "s032_basket", BLANKET + np.array([-0.4, 0.3, 0.18]), (0.55, 0.4, 0.3),
         stage.paint("s032_basketm", "#8c6842", rough=0.9))
    kept["dumplings"] = []
    for i, off in enumerate(((-0.12, 0.05), (0.1, -0.08), (0.0, 0.14))):
        kept["dumplings"].append(_ball(stage, "s032_dumpling%d" % i,
                                       tuple(BLANKET + np.array([-0.4 + off[0], 0.3 + off[1], 0.38])),
                                       (0.11, 0.11, 0.09), stage.paint("s032_dumplingm", "#e8dcc0", rough=0.8)))
    cup_mat = stage.paint("s032_cup", "#d8d2c4", rough=0.6)
    kept["cups"] = []
    for i, off in enumerate(((-1.3, 0.25), (-0.75, -0.3), (-0.2, 0.4), (0.45, -0.35), (1.0, 0.3), (1.45, -0.2))):
        kept["cups"].append(_ball(stage, "s032_cup%d" % i, tuple(BLANKET + np.array([off[0], off[1], 0.16])),
                                  (0.09, 0.09, 0.11), cup_mat))
    # Steam curls from the cups (recycled motes).
    kept["steam"] = fx.burst(36, 19, tuple(BLANKET + np.array([0.0, 0.1, 0.3])), speed=0.16, up=0.28,
                              spread=(1.4, 0.5, 0.15), size=(0.03, 0.08), life=(1.4, 2.6))
    kept["steam_mat"] = props._chalky(stage.paint("s032_steamm", "#eef2f8", rough=1.0), "#eef2f8", see=0.4, soft=True)
    # The six silhouettes, backs to camera (heading 180 = facing the river/Earth).
    kept["crew"] = {}
    for nm, col in (("twiga_gold", "#d9a84d"), ("twiga_head", "#e0b363"), ("twiga_spot", "#734d29"), ("twiga_dark", "#61442a"),
                    ("frankie_sage", "#7a8c6a"), ("frankie_head", "#8c9a7a"), ("frankie_steel", "#8c8f94"), ("frankie_dark", "#403e38"), ("frankie_wood", "#8c6842"),
                    ("kibo_charcoal", "#33353a"), ("kibo_pale", "#b8b4a8"), ("kibo_harness", "#bf7333"), ("kibo_steel", "#8c8f94"),
                    ("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212"),
                    ("pebble_navy", "#22304f"), ("pebble_white", "#eceae4"), ("pebble_orange", "#f2a633"), ("pebble_steel", "#8c8f94"), ("pebble_crayon", "#3a78ff"), ("pebble_eye", "#0d0d0f")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    for nm, at, hd in (("twiga", (-0.55, -13.8, -0.55), 182.0),
                       ("frankie", (0.05, -14.1, -0.35), 176.0),
                       ("pebble", (0.65, -14.5, -0.20), 180.0),
                       ("kibo", (1.85, -14.0, -0.20), 184.0), ("ember", (2.45, -13.8, -0.45), 178.0)):
        rig = keepers.bring(stage, nm)
        rig.place(at=at, heading=hd)
        kept["crew"][nm] = rig
    # The gold lantern ON the blanket between them: the rig origin sits ~2 m below its body,
    # so place it low; bracket and chain are hidden (it stands, not hangs).
    _box(stage, "s032_log", np.array([0.95, -13.5, 0.33]), (0.45, 0.4, 0.66), stage.paint("s032_logm", "#7a5c3e", rough=0.95))
    _raw = stage.bring(sets.made("pao_feature/props/lantern.sculta"), name="s032_lantern", at=(0.05, -13.5, -1.03))  # body on the stump, in the Pebble/Pao gap, glowing above their shoulders
    for _k, _o in _raw.items():
        if any(s in _k.lower() for s in ("bracket", "chain")):
            _o.hide_render = _o.hide_viewport = True
    kept["lantern_raw"] = _raw
    kept["lantern_mat"] = stage.glow("s032_lanternm", "#ffc259", 2.2, lights=False)
    for _o in _raw.values():
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and ("lantern_flame" in _m.name or "lantern_glass" in _m.name):
                    _o.data.materials[_si] = kept["lantern_mat"]
    stage.lamp(at=(0.95, -13.5, 0.95), strength=7, colour=world.GOLD, size=0.35, name="s032_lanternlamp")
    # Earth above through the glass: the dome set's own textured globe, framed cleanly
    # north-east of the trunk (own small blue sphere removed).
    try:
        _globe = stage.kept["set"]["globe"]
        stage.hide(_globe, False)
        _globe.location = tuple(np.array(sky.way(14.0, 4.0)) * 3600.0)
        _globe.scale = (0.6, 0.6, 0.6)
        kept["earth"] = _globe
    except Exception:
        kept["earth"] = _ball(stage, "s032_earth", (16.0, 42.0, 20.0), (5.5, 5.5, 5.5),
                              stage.glow("s032_earthm", "#4a86e8", 0.4, lights=False))


def act(t):
    """Seated centre, backs to us: eats the last dumpling in two bites, takes Twiga's
    second anyway, yawns enormously, pats his full belly twice."""
    f = t * 24.0
    base = moves.alive(t, seed=32)
    sit = dict(mf.sitting(), yaw=0.0)
    for kk in ("crouch", "plump", "foot_l", "foot_r"):
        base[kk] = sit[kk]
    pose = dict(base, at=(1.25, -14.2, 0.02), heading=180.0)  # centre of the spread six: head/ears clear between Pebble and Kibo
    eat = mf.bump(f, 264, 18) + mf.bump(f, 288, 18)
    if eat > 0.01:
        pose["arm_r"] = mf.arm(48.0 * eat + 8.0, 36.0 * eat + 10.0, 18.0, 14.0)
        pose["mouth"] = 0.7 * eat
        pose["plump"] = pose.get("plump", 0.0) + 0.06 * eat
    yawn = mf.bump(f, 396, 24)
    if yawn > 0.01:
        pose["mouth"] = max(pose.get("mouth", 0.0), 0.95 * yawn)
        pose["head_nod"] = pose.get("head_nod", 0.0) - 22.0 * yawn
        pose["eyes"] = mf.lids(0.9 * yawn, 0.05)
    pat = mf.bump(f, 400, 12) + mf.bump(f, 412, 12)
    if pat > 0.01:
        pose["arm_r"] = mf.arm(20.0 * pat + 6.0, 48.0 * pat + 8.0, 16.0, 14.0)
        pose["plump"] = pose.get("plump", 0.0) + 0.10 * pat
    pose["head_nod"] = pose.get("head_nod", 0.0) - 18.0 * fx.smooth(f, 156, 40)  # heads lift together earlier (crew tick too)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    lift = fx.smooth(f, 156, 40)
    for nm, rig in kept["crew"].items():
        yaw = 8.0 * math.sin(2 * math.pi * t / 6.0 + len(nm))
        rig.tick(t, head_yaw=yaw * (1.0 - lift), lean=-7.0 * lift, bob=0.004 * math.sin(2 * math.pi * t / 4.2))
    # Ember's refill gesture toward Pao's cup f84-179 (arm forward, eyes up).
    ember = kept["crew"]["ember"]
    refill = fx.smooth(f, 84, 24) * (1.0 - fx.smooth(f, 170, 24))
    ember.tick(t, head_yaw=-6.0, lean=-7.0 * lift + 5.0 * refill, bob=0.006 * math.sin(2 * math.pi * 3.0 * t),
               arm_l_swing=44.0 * refill)
    flick = 1.0 + 0.15 * math.sin(2 * math.pi * 3.0 * t)
    for _fn in ("flame_core", "flame_tip"):
        th = ember.things.get(_fn)
        if th is not None:
            th.scale = (flick, flick, flick)
    # Dumplings vanish bite by bite (scale down at the two eats + Twiga's offer).
    for i, d in enumerate(kept["dumplings"]):
        gone = fx.smooth(f, 264 + 24 * i, 10)
        d.scale = (max(0.001, 1.0 - gone),) * 3
    # Steam curls from the cups (recycled).
    dt = t % 2.6
    places, there = fx.fly(kept["steam"], dt, pull=-0.05, floor=0.3)
    if np.any(there):
        thing = props._motes(stage, "s032_steam", places[there], fx.fade(kept["steam"], dt)[there],
                             material=kept["steam_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s032_steam", np.zeros((3, 3)) + np.array([0.0, 0.0, -60.0]),
                            np.array([[0, 1, 2]]), material=kept["steam_mat"])
        stage.hide(thing, True)
    # The dome dims by a degree at the end; lantern steadies gold.
    sun = stage.thing("s032_sun")
    if sun is not None:
        sun.data.energy = 2.2 * (1.0 - 0.35 * fx.smooth(f, 288, 120))
    stage.glows(kept.get("lantern_mat"), 2.2) if kept.get("lantern_mat") else None
