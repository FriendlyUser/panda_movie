"""The decision in looks: pod, seed, sleeping panda -- then nods, and quiet.

S040. 32 mm wide inside the loft at table height, locked off with a slow push.
Five keepers round the table under a turning projection of dusty Earth; hard
cyan letters resolve: 5,000 YEARS. One by one their eyes go to the single
powered cryo-pod icon on the table, then to the green seed in its capsule, then
to Pao asleep curled beneath the keepers drawing. Nobody speaks. Twiga nods,
the others nod in turn; Ember wipes her eyes; the projection dims; the lantern
holds.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 600
SET = "loft"
CUES = {"projection_wakes": 2.500, "horizon_resolves": 4.000, "gaze_to_pod": 10.000, "gaze_to_pao": 17.500, "consensus_nod": 24.500}
STILLS = (2.50, 4.00, 10.00, 17.50, 24.50)

CAM_A = np.array([-2.0, -2.7, 1.9])
LOOK_A = np.array([1.2, 1.2, 1.35])
TABLE = np.array([0.0, 0.2, 0.78])
POD_ICON = np.array([0.25, 0.45, 0.95])  # table shifted west: sightline to capsule + sleeping Pao opens
SEED_AT = np.array([1.55, 1.2, 0.9])
PAO_AT = (1.7, 1.86, 0.30)
# (keeper, place, heading, yaw to pod, yaw to seed, yaw to pao)
CREW = (
    ("twiga", (0.2, 1.6, 0.0), 8.0, 18.0, 35.0, 42.0),
    ("frankie", (-0.9, 0.9, -0.30), 55.0, -15.0, -38.0, -48.0),
    ("kibo", (1.7, -0.9, 0.0), 250.0, 12.0, -8.0, -18.0),
    ("ember", (0.9, -1.3, -0.30), 232.0, -20.0, -42.0, -55.0),  # three-quarter to camera for the wrist-wipe
    ("pebble", (1.15, -0.15, 0.0), 235.0, 15.0, -20.0, -35.0),  # east gap between table corner and Kibo, clear of Frankie/tabletop
)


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
    """Locked off with a slow imperceptible push; the glances do the cutting."""
    k = fx.smooth(t, 0.0, 24.5)
    at = CAM_A + np.array([0.5 * k, 0.5 * k, -0.05 * k])
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=24.0, blur=0.4)  # widened from the spec 32: five keepers + projection + Pao in one deep frame


def dress(stage):
    kept = stage.kept
    # Patch the ruined +x wall corner with vertical planks (this loft is intact tonight).
    _patchm = stage.paint("s040_patchm", "#7a5c3e", rough=0.95)
    for i, py in enumerate(np.arange(0.65, 3.05, 0.215)):
        _box(stage, "s040_vpatch%d" % i, np.array([2.58, float(py), 1.375]), (0.06, 0.20, 2.75), _patchm)
    for i, px in enumerate(np.arange(0.7, 2.75, 0.215)):
        _box(stage, "s040_bpatch%d" % i, np.array([float(px), 3.05, 1.55]), (0.20, 0.06, 3.1), _patchm)
    for o in list(stage.scene.objects):
        if "loftdust" in o.name.lower():
            o.hide_render = o.hide_viewport = True
    # The seed capsule IS present tonight (S042's charge, already standing on its table).
    try:
        from ..sets import loft as loftset
        loftset.capsule(stage, True)
        kept["loftset"] = loftset
    except Exception:
        pass
    # Council table + projector + pod icon.
    wood = stage.paint("s040_tablem", "#8c6842", rough=0.85)
    _box(stage, "s040_tabletop", np.array([-0.3, 0.2, 0.76]), (2.3, 1.5, 0.08), wood)
    _box(stage, "s040_tableleg", np.array([-0.3, 0.2, 0.37]), (0.18, 0.18, 0.74), wood)
    _box(stage, "s040_projector", np.array([-0.3, 0.2, 0.88]), (0.42, 0.42, 0.18), stage.paint("s040_projm", "#3c4046", rough=0.5, metal=0.7))
    kept["proj_mat"] = stage.glow("s040_projm2", world.CYAN, 1.2, lights=False)
    _ball(stage, "s040_projlens", (-0.3, 0.2, 0.99), (0.13, 0.13, 0.06), kept["proj_mat"])
    _box(stage, "s040_podicon", POD_ICON - np.array([0.0, 0.0, 0.02]), (0.52, 0.30, 0.20), stage.paint("s040_podiconm", "#7d838c", rough=0.4, metal=0.7))
    kept["podstrip_mat"] = stage.glow("s040_podstripm", world.CYAN, 0.4, lights=False)
    _box(stage, "s040_podstrip", POD_ICON + np.array([0.0, 0.0, 0.11]), (0.44, 0.10, 0.04), kept["podstrip_mat"])
    # Stools for the seated keepers.
    for i, (sx, sy) in enumerate(((-0.9, 0.9), (0.9, -1.3))):
        _box(stage, "s040_stool%d" % i, np.array([sx, sy, 0.22]), (0.55, 0.5, 0.44), wood)
    # Holographic dusty Earth above the table, turning slowly, beam from the projector.
    kept["earth_mat"] = stage.glow("s040_earthm", "#7a94b8", 0.5, lights=False)
    earth = _ball(stage, "s040_earth", (-0.3, 0.2, 1.68), (0.30, 0.30, 0.30), kept["earth_mat"])
    kept["earth"] = earth
    cont_mat = stage.glow("s040_contm", "#9a8668", 0.3, lights=False)
    kept["cont_mat"] = cont_mat
    for i, (dx, dy, dz) in enumerate(((0.17, -0.20, 0.16), (-0.21, -0.14, 0.10), (0.03, -0.28, -0.07), (-0.09, -0.24, 0.21), (0.24, -0.09, -0.17))):
        c = _ball(stage, "s040_cont%d" % i, (dx, dy, dz), (0.10, 0.08, 0.06), cont_mat)
        c.parent = earth
    cone_v = [(0.0, 0.0, 0.0)] + [(0.85 * math.cos(a), 0.85 * math.sin(a), 1.0) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    cone_t = [[0, 1 + i, 1 + (i + 1) % 14] for i in range(14)]
    beam = stage.shape("s040_beam", np.array(cone_v, float), np.array(cone_t, int),
                       material=stage.glow("s040_beamm", world.CYAN, 0.10, lights=False))
    beam.location = (-0.3, 0.2, 0.98)
    beam.scale = (0.34, 0.34, 0.80)
    beam.visible_shadow = False
    kept["beam"] = beam
    kept["beam_mat"] = beam.data.materials[0]
    # Hard cyan readout above the projection.
    kept["text_mat"] = stage.glow("s040_textm", world.CYAN, 0.0, lights=False)
    try:
        txt = stage.words("s040_years", "5,000 YEARS", at=(-0.3, -0.8, 2.16), size=0.22, material=kept["text_mat"], turn=(90.0, 0.0, 0.0), font="mono")  # south of the bunk shelf, clear of the push-in top crop
        kept["years"] = txt
    except Exception:
        kept["years"] = None
    kept["holo_lamp"] = stage.lamp(at=(0.0, 0.2, 2.0), strength=0, colour=world.CYAN, size=0.7, name="s040_holo")
    # Keeper colours + rigs round the table.
    for nm, col in (("twiga_gold", "#d9a84d"), ("twiga_head", "#e0b363"), ("twiga_spot", "#734d29"), ("twiga_dark", "#61442a"),
                    ("frankie_sage", "#7a8c6a"), ("frankie_head", "#8c9a7a"), ("frankie_steel", "#8c8f94"), ("frankie_dark", "#403e38"), ("frankie_wood", "#8c6842"),
                    ("kibo_charcoal", "#33353a"), ("kibo_pale", "#b8b4a8"), ("kibo_harness", "#bf7333"), ("kibo_steel", "#8c8f94"),
                    ("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212"),
                    ("pebble_navy", "#22304f"), ("pebble_white", "#eceae4"), ("pebble_orange", "#f2a633"), ("pebble_steel", "#8c8f94"), ("pebble_eye", "#0d0d0f")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    kept["crew"] = {}
    for nm, at, hd, _yp, _ys, _ya in CREW:
        rig = keepers.bring(stage, nm)
        rig.place(at=at, heading=hd)
        kept["crew"][nm] = rig
        if nm == "pebble":
            for _k, _o in rig.things.items():
                if _k.split(".")[0] == "tweezers":
                    _o.hide_render = _o.hide_viewport = True


def act(t):
    """Pao asleep curled on the floor beneath the keepers drawing, paw under cheek."""
    f = t * 24.0
    breath = 0.02 * math.sin(2 * math.pi * t / 3.2)
    pose = dict(moves.alive(t, seed=40), at=(PAO_AT[0], PAO_AT[1], 0.05), heading=245.0)
    pose["crouch"] = 38.0  # curled asleep against the wall under the drawing
    pose["head_nod"] = 30.0
    pose["eyes"] = mf.lids(0.95, 0.05)
    pose["plump"] = 0.10 + breath
    pose["arm_r"] = mf.arm(24.0, 44.0, 30.0, 18.0)  # paw tucked up under his cheek
    pose["arm_l"] = mf.arm(6.0, 12.0, 10.0, 12.0)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Projection wakes f60, readout resolves f96; everything dims at the consensus f480+.
    wake = fx.smooth(f, 60, 30)
    dim = 1.0 - 0.92 * fx.smooth(f, 510, 70)  # projection dies right down; the lantern holds
    kept["earth"].hide_render = kept["earth"].hide_viewport = wake < 0.03  # no black ball before the wake cue
    kept["beam"].hide_render = kept["beam"].hide_viewport = wake < 0.03
    for _co in list(stage.scene.objects):  # continent blobs ride with the globe, on and off
        if _co.name.startswith("s040_cont"):
            _co.hide_render = _co.hide_viewport = wake < 0.03
    if kept.get("years") is not None:
        try:
            kept["years"].hide_render = kept["years"].hide_viewport = fx.smooth(f, 96, 24) < 0.05
        except Exception:
            pass
    kept["earth"].rotation_euler = (0.35, 0.0, 0.14 * t)
    stage.glows(kept["earth_mat"], 0.55 * wake * dim)
    stage.glows(kept["beam_mat"], 0.22 * wake * dim)
    stage.glows(kept["text_mat"], 5.0 * fx.smooth(f, 96, 24) * dim)
    kept["holo_lamp"].data.energy = 20.0 * wake * dim
    stage.glows(kept["proj_mat"], 1.2 * wake * dim)
    stage.glows(kept["cont_mat"], 0.3 * wake * dim)
    # Pod icon strip pulses from the gaze shift on.
    stage.glows(kept["podstrip_mat"], 0.4 + 2.2 * fx.smooth(f, 120, 30) * (0.75 + 0.25 * math.sin(2 * math.pi * t / 1.4)))
    # The lantern holds its gold pool through everything.
    try:
        kept["loftset"].lantern(stage, 0.8, swing=1.5 * math.sin(2 * math.pi * t / 5.0))
    except Exception:
        pass
    # Gazes: pod icon f120-239, seed f240-359, Pao f360-479 (staggered per keeper).
    for idx, (nm, at, hd, yp, ys, ya) in enumerate(CREW):
        rig = kept["crew"][nm]
        stagger = idx * 14.0
        g1 = fx.smooth(f, 120 + stagger, 30) * (1.0 - fx.smooth(f, 240 + stagger, 24))
        g2 = fx.smooth(f, 240 + stagger, 30) * (1.0 - fx.smooth(f, 360 + stagger, 24))
        g3 = fx.smooth(f, 360 + stagger, 34) * (1.0 - fx.smooth(f, 480, 30))
        nod = mf.bump(f, 480 + idx * 15, 14)
        extra = {}
        if nm == "ember":
            wipe = fx.smooth(f, 480, 20) * (1.0 - fx.smooth(f, 560, 30))
            extra = dict(arm_r_swing=64.0 * wipe, head_yaw=-10.0 * wipe)
            flick = 1.0 + 0.12 * math.sin(2 * math.pi * 3.0 * t)
            for _fn in ("flame_core", "flame_tip"):
                th = rig.things.get(_fn)
                if th is not None:
                    th.scale = (flick, flick, flick)
        rig.tick(t, head_yaw=yp * g1 + ys * g2 + ya * g3 + extra.get("head_yaw", 0.0),
                 lean=3.0 * g3 - 5.0 * g2, bob=0.004 * math.sin(2 * math.pi * t / 4.0 + idx),
                 neck_fold=18.0 * nod + 8.0 * g3, arm_r_swing=extra.get("arm_r_swing", 6.0))
