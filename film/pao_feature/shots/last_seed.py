"""The Earth seed's circle closes: pocket vial to cryo-capsule, readout 5,000.

S042. 60 mm medium close on the seed rack and Pebble's face in profile, lantern
amber on one cheek, the seed's green on the other. The rack's capsules are all
dark and spent; on the table sits Pao's cyan-trimmed pocket vial from Earth,
beside its tiny painted bamboo leaf, still glowing soft green. Pebble unscrews
it, lifts the lone surviving seed, breath fogging the empty centre capsule,
seats the seed inside, the lid seals, the readout locks to 5,000, and she holds
it to her chest before setting it back in its cradle.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 300
SET = "loft"
CUES = {"rack_dark": 1.000, "seed_lifted": 4.500, "lid_sealed": 8.500, "readout_5000": 12.000}
STILLS = (1.00, 4.50, 8.50, 12.00)

CAM_A = np.array([0.9, -2.85, 1.30])  # due south of Pebble, lower: profile, vial and centre shelf in frame
LOOK_A = np.array([1.15, 0.2, 1.0])  # aimed at Pebble face/table height (~1.0), not over her head
PEBBLE_AT = (0.9, -0.7, 0.0)
RACK_C = np.array([1.6, 0.8, 0.75])
VIAL_AT = np.array([1.30, 0.15, 0.78])  # vial base sits on the table (top z=0.755)
CENTRE = np.array([1.6, 0.8, 1.50])  # centre cradle capsule: base bottom at shelf top (1.34), never piercing it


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


def _cyl(stage, name, centre, r, h, material, axis="z"):
    verts = [(r * math.cos(a), r * math.sin(a), z) for z in (0.0, h) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    tris = [[i, (i + 1) % 12, i + 12] for i in range(12)] + [[(i + 1) % 12, (i + 1) % 12 + 12, i + 12] for i in range(12)]  # outward winding both bands
    o = stage.shape(name, np.array(verts, float), np.array(tris, int), material=material)
    o.location = centre
    if axis == "x":
        o.rotation_euler = (0.0, math.radians(90.0), 0.0)
    return o


def camera(t):
    """Slow push in on the seed in her palm."""
    k = fx.smooth(t, 0.0, 12.0)
    at = CAM_A + np.array([0.15 * k, 0.55 * k, -0.05 * k])  # gentle push in on the seed; Pebble stays in frame
    return dict(at=tuple(at), look=tuple(LOOK_A), lens=38.0, blur=0.4)  # 38mm: profile + vial + capsule + rack in one frame


def dress(stage):
    kept = stage.kept
    stage.lamp(at=(-0.5, -1.5, 2.2), strength=10, colour="#ffd9a8", size=0.6, name="s042_key")  # lantern amber on her cheek
    wood = stage.paint("s042_wood", "#8c6842", rough=0.9)
    darkm = stage.paint("s042_darkm", "#2a2e33", rough=0.6, metal=0.5)
    # Table the rack stands on.
    _box(stage, "s042_table", np.array([1.55, 0.45, 0.72]), (1.3, 1.5, 0.07), wood)
    _box(stage, "s042_tableleg", np.array([1.55, 0.45, 0.36]), (0.12, 0.12, 0.72), wood)
    # Seed rack: frame + three shelves of capsules, all dark and spent but the centre cradle.
    _box(stage, "s042_rackback", np.array([2.05, 0.8, 1.35]), (0.08, 1.3, 1.3), darkm)
    for si, sz in enumerate((0.92, 1.32, 1.72)):
        _box(stage, "s042_shelf%d" % si, np.array([1.75, 0.8, sz]), (0.55, 1.3, 0.05), wood)
    cap_glass = stage.paint("s042_capglass", "#3a444e", rough=0.25, metal=0.4)
    kept["caps"] = []
    for si, sz in enumerate((0.92, 1.32, 1.72)):
        for j in range(4):
            cy = 0.32 + 0.32 * j
            if si == 1 and j == 2:
                continue  # centre cradle: open, waiting
            c = _cyl(stage, "s042_cap%d_%d" % (si, j), (1.75, cy, sz + 0.03), 0.075, 0.30, cap_glass)
            kept["caps"].append(c)
    # Centre mini cryo-capsule: base in its cradle + curved lid (seals f156-204) + readout words.
    base = _cyl(stage, "s042_centrebase", (CENTRE[0], CENTRE[1], CENTRE[2] - 0.16), 0.095, 0.30, stage.paint("s042_centrem", "#565e66", rough=0.4, metal=0.7))
    kept["centrebase"] = base
    lid = _ball(stage, "s042_lid", (CENTRE[0], CENTRE[1], CENTRE[2] + 0.16), (0.105, 0.105, 0.13),
                props._chalky(stage.paint("s042_lidm", "#cfd8e2", rough=0.3), "#cfd8e2", see=0.35, soft=True))
    kept["lid"] = lid
    kept["lid_home"] = np.array(lid.location)
    kept["readout_mat"] = stage.glow("s042_readm", world.CYAN, 0.0, lights=False)
    try:
        kept["readout"] = stage.words("s042_readout", "5000", at=(CENTRE[0] - 0.14, CENTRE[1], CENTRE[2] + 0.02), size=0.055, material=kept["readout_mat"], turn=(90.0, 0.0, 0.0), font="mono")
    except Exception:
        kept["readout"] = None
    kept["readout_lamp"] = stage.lamp(at=(CENTRE[0] - 0.3, CENTRE[1], CENTRE[2]), strength=0, colour=world.CYAN, size=0.25, name="s042_readlamp")
    kept["pulse_lamp"] = stage.lamp(at=(CENTRE[0] - 0.2, CENTRE[1], 0.4), strength=0, colour=world.CYAN, size=0.4, name="s042_pulse")
    kept["centre_home"] = np.array([CENTRE[0], CENTRE[1], CENTRE[2] + 0.02])
    # Pao's pocket vial from Earth: cyan-trimmed glass, painted bamboo leaf, lone green seed inside.
    vial = _cyl(stage, "s042_vial", (VIAL_AT[0], VIAL_AT[1], VIAL_AT[2]), 0.055, 0.13, stage.glass("s042_vialm", "#bfe0f2", kind="thin"))
    vial.visible_shadow = False
    kept["vial"] = vial
    cap = _cyl(stage, "s042_vialcap", (VIAL_AT[0], VIAL_AT[1], VIAL_AT[2] + 0.13), 0.062, 0.05, stage.glow("s042_capm", world.CYAN, 0.8, lights=False))
    kept["vialcap"] = cap
    kept["cap_home"] = np.array(cap.location)
    leaf = _ball(stage, "s042_leaf", (VIAL_AT[0] + 0.02, VIAL_AT[1] - 0.055, VIAL_AT[2] + 0.06), (0.035, 0.012, 0.055),
                 stage.paint("s042_leafm", "#4c8a3f", rough=0.8))
    kept["leaf"] = leaf
    kept["seed"] = _ball(stage, "s042_seed", (VIAL_AT[0], VIAL_AT[1], VIAL_AT[2] + 0.06), (0.038, 0.038, 0.05),
                         stage.glow("s042_seedm", "#5da34e", 0.9, lights=False))
    kept["seed_home"] = np.array(kept["seed"].location)
    # Breath fog puff on the empty centre capsule (scales in/out f100-150).
    kept["fog"] = _ball(stage, "s042_fog", (CENTRE[0] - 0.13, CENTRE[1], CENTRE[2] + 0.05), (0.03, 0.11, 0.13),
                        props._chalky(stage.paint("s042_fogm", "#eef4fa", rough=1.0), "#eef4fa", see=0.5, soft=True))
    kept["fog"].scale = (0.001, 0.001, 0.001)
    # Pebble in profile at the table.
    for nm, col in (("pebble_navy", "#22304f"), ("pebble_white", "#eceae4"), ("pebble_orange", "#f2a633"), ("pebble_steel", "#8c8f94"), ("pebble_eye", "#0d0d0f")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("pebble_cyan", world.CYAN, 1.6, lights=False)
    stage.paint("pebble_crayon", "#3a78ff", rough=0.7)
    pebble = keepers.bring(stage, "pebble")
    pebble.place(at=PEBBLE_AT, heading=95.0)  # facing east to rack: profile (beak+cheek) to south camera
    kept["pebble"] = pebble
    for _k, _o in pebble.things.items():
        if _k.split(".")[0] == "tweezers":
            _o.hide_render = _o.hide_viewport = True
    stage.lamp(at=(0.6, -1.2, 1.6), strength=8, colour="#7fe0a8", size=0.4, name="s042_seedlight")  # the seed's green on her other cheek


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    pebble = kept["pebble"]
    # Hover trembling f0-71, unscrew+lift f72-155, seat the seed f156-204, hold to chest f240-280.
    hover = 1.0 - fx.smooth(f, 64, 14)
    hold = fx.smooth(f, 156, 30) * (1.0 - fx.smooth(f, 240, 24))
    tremble = 0.05 * math.sin(f * 0.9) * hover
    pebble.tick(t, head_yaw=4.0 * math.sin(f * 0.22), lean=14.0 * hover + 8.0 * hold,  # small yaw: face/eye stay to camera
                bob=0.005 * math.sin(2 * math.pi * t / 3.6),
                arm_r_swing=44.0 * hover + tremble * 30.0 + 30.0 * hold,
                arm_l_swing=18.0 * hold + 8.0 * hover)
    # Vial cap unscrews up and aside f72-110.
    ck = fx.smooth(f, 72, 38)
    kept["vialcap"].location = tuple(kept["cap_home"] + np.array([0.22 * ck, -0.18 * ck, -0.15 * ck]))  # cap set down on the table beside the vial
    kept["vialcap"].rotation_euler = (0.0, 0.0, 2.2 * ck)
    # The lone seed: vial -> palm -> centre capsule -> chest (held) -> cradle.
    seed = kept["seed"]
    palm = np.array([1.05, -0.45, 1.05])
    chest = np.array([1.0, -0.35, 1.05])
    k1 = fx.smooth(f, 84, 30)
    k2 = fx.smooth(f, 130, 30)
    k3 = fx.smooth(f, 232, 24)
    pos = kept["seed_home"] * (1.0 - k1) + palm * k1
    pos = pos * (1.0 - k2) + (CENTRE + np.array([0.0, 0.0, 0.02])) * k2
    pos = pos * (1.0 - fx.smooth(f, 212, 20) * 0.0)
    hug = fx.smooth(f, 212, 20) * (1.0 - fx.smooth(f, 276, 12))  # fully back in cradle by f288: capsule never hovers mid-air in a still
    pos = pos * (1.0 - hug) + chest * hug
    seed.location = tuple(pos)
    # The WHOLE sealed capsule (base+lid+readout) lifts to her chest with the seed, then back.
    coff = (chest - kept["centre_home"]) * hug  # capsule offset = seed offset: seed stays inside it all hug
    kept["centrebase"].location = tuple(np.array([CENTRE[0], CENTRE[1], CENTRE[2] - 0.16]) + coff)
    kept["readout_lamp"].location = tuple(np.array([CENTRE[0] - 0.3, CENTRE[1], CENTRE[2]]) + coff)
    # Breath fog blooms on the empty centre capsule f100-150.
    fogk = fx.smooth(f, 100, 16) * (1.0 - fx.smooth(f, 140, 16))
    kept["fog"].scale = (max(0.001, fogk),) * 3
    # Lid seals f156-204; readout wakes and locks to 5000.
    lk = fx.smooth(f, 156, 48)
    kept["lid"].location = tuple(kept["lid_home"] + np.array([0.0, 0.0, -0.10 * lk]) + coff)
    if kept.get("readout") is not None:
        try:
            kept["readout"].location = tuple(np.array([CENTRE[0] - 0.14, CENTRE[1], CENTRE[2] + 0.02]) + coff)
        except Exception:
            pass
    stage.glows(kept["readout_mat"], 3.0 * fx.smooth(f, 196, 24))
    kept["readout_lamp"].data.energy = 12.0 * fx.smooth(f, 196, 24)
    # Link pulse sinks toward the vault below f240-290.
    pk = fx.smooth(f, 240, 20) * (1.0 - fx.smooth(f, 284, 16))
    kept["pulse_lamp"].data.energy = 16.0 * pk * (0.6 + 0.4 * math.sin(f * 0.8))
    kept["pulse_lamp"].location = (CENTRE[0] - 0.2, CENTRE[1], 1.2 - 0.85 * fx.smooth(f, 240, 50))
