"""Standby: the pod open, beacon beating, Kibo's salute into the silence.

S045. 24 mm wide on the lunar ridge, slow arc around the single-seat escape pod
gleaming on its legs, hatch facing us, Earth low and blue beyond, Dome-04's glow
at the frame edge. Kibo in her full lunar pressure suit bounds softly up the
ridge, props the hatch wide on standby (cyan light spilling out), taps her cuff
checklist, sets the gold beacon on its roof mount alive in a thirty-frame
heartbeat, steps back and salutes behind her glass.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import keepers, moves, props, sky, world

FRAMES = 390
SET = "moon"
CUES = {"hatch_opens": 3.500, "standby_prop": 5.000, "beacon_set": 8.750, "salute": 12.500, "heartbeat_blink": 15.000}
STILLS = (3.50, 5.00, 8.75, 12.50, 15.00)

POD_AT = np.array([18.0, 16.0, -47.3])
POD_TURN = -25.0
KIBO_START = np.array([4.0, -8.0, -46.8])
KIBO_POD = np.array([14.8, 12.5, -47.2])
KIBO_BACK = np.array([19.5, 12.5, -47.2])  # SE of pod at readable distance: torso + saluting arm inside the end frame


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
    """Slow arc around the pod, ending behind helmeted Kibo as she salutes."""
    f = t * 24.0
    k = fx.smooth(f, 0, 389)
    ang = math.radians(200.0 - 62.0 * k)
    off = np.array([9.5 * math.sin(ang), 9.5 * math.cos(ang), 2.4])
    at = POD_AT + off + np.array([0.0, 0.0, 1.0])
    look = POD_AT + np.array([0.0, 0.0, 1.6])
    return dict(at=tuple(at), look=tuple(look), lens=24.0, blur=0.35)


def dress(stage):
    kept = stage.kept
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("top_", "rib", "glass_up", "glass_dn", "pane", "crown", "shard", "vap_", "pipe", "iris", "mast", "cabinet", "dish", "plume", "hatch", "foot_wall", "ruin_", "beacon_", "crack")):
            o.hide_render = o.hide_viewport = True  # late-film dressing of the home dome site
    try:
        g = stage.kept["set"]["earth"]
        g.location = tuple(np.array(sky.way(18.0, 0.0)) * 3600.0)
        g.scale = (0.8, 0.8, 0.8)  # Earth low beyond the pod, cropped by the top of frame
    except Exception:
        pass
    # Dome-04's warm flank at the frame edge (west-northwest).
    gold4 = stage.glow("s045_gold4", "#ffcf8a", 0.55, lights=False)
    shell = stage.bring(sets.made("pao_feature/sets/shell.sculta"), name="s045_dome4", at=(-38.0, 58.0, -48.0), turn=0.0, size=1.0)
    for o in shell.values():
        if o.type != "MESH" or o.data is None:
            continue
        for si, m in enumerate(list(o.data.materials)):
            if m is not None and "glass" in m.name.lower():
                o.data.materials[si] = gold4
    # The escape pod on its legs, hatch to camera; its own green beacon stays dark.
    pod = stage.bring(sets.made("pao_feature/props/escape_pod.sculta"), name="s045_pod", at=tuple(POD_AT), turn=POD_TURN)
    kept["pod"] = pod
    _off = stage.paint("s045_beaconoff", "#15181a", rough=0.6)
    hatch = None
    for k, o in pod.items():
        if k.endswith("pod_hatch") and "gasket" not in k.lower():
            hatch = o
        if o.type == "MESH" and o.data is not None:
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and "pod_beacon" in m.name:
                    o.data.materials[si] = _off
    kept["hatch"] = hatch
    if hatch is not None:
        kept["hatch_rest"] = hatch.matrix_world.copy()
        kept["hatch_hinge"] = hatch.matrix_world.translation.copy()
    # Cyan interior glow spilling from the open hatch.
    kept["inner_lamp"] = stage.lamp(at=tuple(POD_AT + np.array([-1.5, -1.0, 2.2])), strength=0, colour=world.CYAN, size=0.8, name="s045_inner")
    kept["inner_disc_mat"] = stage.glow("s045_innerm", world.CYAN, 0.0, lights=False)
    disc = _ball(stage, "s045_innerdisc", (18.35, 14.4, -45.05), (0.26, 0.26, 0.36), kept["inner_disc_mat"])  # deep inside hull: glow only through the opening  # doorway glow panel on the hull at the hatch opening  # inside the hull, seen through the hatch
    disc.visible_shadow = False
    # Gold beacon lamp on its roof mount (prop travels from Kibo's hand to the mount f174-210).
    beacon = _ball(stage, "s045_beacon", tuple(POD_AT + np.array([0.3, 0.3, 3.6])), (0.16, 0.16, 0.20),
                   stage.glow("s045_beaconm", "#ffc259", 0.0, lights=False))
    kept["beacon"] = beacon
    kept["beacon_mat"] = beacon.data.materials[0]
    kept["beacon_mount"] = np.array([18.2, 15.9, -43.0])  # rotated mast top (pod local (0.22,0,4.26) under turn -25)
    kept["beacon_lamp"] = stage.lamp(at=tuple(POD_AT + np.array([0.3, 0.3, 3.9])), strength=0, colour="#ffc259", size=0.5, name="s045_beaconlamp")
    # Kibo in her full lunar pressure suit + bubble helmet.
    for nm, col in (("kibo_charcoal", "#33353a"), ("kibo_pale", "#b8b4a8"), ("kibo_harness", "#bf7333"), ("kibo_steel", "#8c8f94")):
        stage.paint(nm, col, rough=0.85)
    kibo = keepers.bring(stage, "kibo")
    _suit = stage.paint("s045_suit", "#e8e6e0", rough=0.6)
    for _o in kibo.things.values():
        if _o.type != "MESH" or _o.data is None:
            continue
        for _si, _m in enumerate(list(_o.data.materials)):
            if _m is not None and ("kibo_charcoal" in _m.name or "kibo_pale" in _m.name):
                _o.data.materials[_si] = _suit
    kibo.place(at=tuple(KIBO_START), heading=150.0)
    kept["kibo"] = kibo
    helmet = _ball(stage, "s045_helmet", (0.0, 0.0, 0.0), (0.42, 0.42, 0.42), stage.glass("s045_helmetm", "#cfe6ff", kind="thin"))
    _head = kibo.things.get("head")
    if _head is not None:
        helmet.parent = _head
        helmet.location = (0.0, 0.0, 1.52)  # Kibo's own head-local frame (Twiga's 3.42 floats hers)
        helmet.visible_shadow = False
    kept["helmet"] = helmet
    # Tiny visor telemetry dots (flash during the cuff checklist f120-170).
    kept["tele"] = []
    for i in range(3):
        td = _ball(stage, "s045_tele%d" % i, (0.0, 0.0, 0.0), (0.035, 0.035, 0.035), stage.glow("s045_telem%d" % i, world.CYAN, 0.0, lights=False))
        td.parent = helmet
        td.location = (-0.12 + 0.12 * i, -0.38, 0.10)
        td.visible_shadow = False
        kept["tele"].append(td.data.materials[0])


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    kibo = kept["kibo"]
    # Bounds up the ridge f0-77 (soft vacuum hops), works at the pod, steps back to salute.
    bound = fx.smooth(f, 0, 77)
    back = fx.smooth(f, 282, 28)
    pos = KIBO_START * (1.0 - bound) + KIBO_POD * bound
    pos = pos * (1.0 - back) + KIBO_BACK * back
    hop = abs(math.sin(f * 0.55)) * 0.45 * bound * (1.0 - bound) * 4.0 * 0.25 + 0.35 * abs(math.sin(f * 0.55)) * (1.0 - bound)
    pos = pos + np.array([0.0, 0.0, hop])
    kibo.place(at=tuple(pos), heading=150.0 - 25.0 * bound + 106.0 * back)  # turns NW to Dome-04 for the salute
    # Hatch props wide on standby f78-173 (swing about its hinge line via matrix).
    hk = fx.smooth(f, 84, 89)
    hatch = kept.get("hatch")
    if hatch is not None and kept.get("hatch_rest") is not None:
        try:
            from mathutils import Matrix, Vector
            hinge = Vector(kept["hatch_hinge"])
            m = Matrix.Translation(hinge) @ Matrix.Rotation(-1.85 * hk, 4, "Z") @ Matrix.Translation(-hinge) @ kept["hatch_rest"]
            hatch.matrix_world = m
        except Exception:
            pass
    kept["inner_lamp"].data.energy = 26.0 * hk
    stage.glows(kept["inner_disc_mat"], 1.1 * hk)
    # Cuff checklist taps f120-170 + visor telemetry flashes.
    tap = fx.smooth(f, 120, 10) * (1.0 - fx.smooth(f, 164, 10))
    for i, tm in enumerate(kept["tele"]):
        stage.glows(tm, 3.0 * tap * mf.bump(f, 126 + 14 * i, 10))
    # Beacon set on its mount f174-210, then the thirty-frame heartbeat (peaks f210,240,...,360).
    bk = fx.smooth(f, 174, 36)
    hand_pos = pos + np.array([0.0, 0.0, 1.3])
    kept["beacon"].location = tuple(hand_pos * (1.0 - bk) + kept["beacon_mount"] * bk)
    if f >= 210:
        hb = max(0.0, math.sin(2 * math.pi * (f - 210) / 30.0 - math.pi / 2)) ** 2
        stage.glows(kept["beacon_mat"], 5.0 * hb + 0.3)
        kept["beacon_lamp"].data.energy = 46.0 * hb
    salute = fx.smooth(f, 300, 16)
    kibo.tick(t, head_yaw=-18.0 * salute, lean=6.0 * bound - 4.0 * salute,
              bob=0.012 * abs(math.sin(f * 0.55)) * (1.0 - bound),
              arm_r_swing=42.0 * tap * math.sin(f * 1.3) + 86.0 * salute,
              arm_l_swing=18.0 * bound + 10.0 * salute)
