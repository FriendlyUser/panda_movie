"""The cascade: cells blinking red and dying one by one down the vault row.

S038. 35 mm from behind Ember at a railing in the vault: her face and shoulders in
the foreground, her silhouette doubled in the nearest cell glass; six power cells
recede into the dark, status eyes blinking slower and dropping out in sequence;
only the far cyan cell stays dimly lit. Ember walks to the nearest glass and
presses a palm to it as the last cyan flickers once. Pao watches at the railing.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world
from .pebble_seed_jars import _box

FRAMES = 420
SET = "vault"
CUES = {"vault_hum": 1.500, "first_cell_dies": 6.000, "cascade_dark": 10.500, "last_cyan": 15.000, "palm_to_glass": 17.000}
STILLS = (1.50, 6.00, 10.50, 15.00, 17.00)

CAM_A = np.array([-2.2, -5.4, 2.1])
LOOK_A = np.array([5.5, 0.8, 1.0])  # aimed east: cell 0 (dies f138) inside the right edge from the first frame
EMBER_AT = (-0.6, -3.6, 0.0)
EMBER_GLASS = (5.65, -2.0, 0.0)  # at the second cell's glass, in the end frame with the far cyan cell
PAO_AT = (1.6, -3.4, 0.0)  # east end of the railing, clear of the push-past path
CELL_YS = (-3.8, -2.0, -0.2, 1.6, 3.4, 5.0)
DIE_F = (138.0, 166.0, 194.0, 222.0, 250.0, 99999.0)  # last cell (cyan) never dies; cues read on the stills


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
    """Slow push past Ember's shoulder, down the row of cells."""
    k = fx.smooth(t, 0.0, 17.0)
    at = CAM_A + np.array([4.7 * k, 0.2 * k, -0.3 * k])  # push east along the south aisle, past Ember's shoulder
    look = LOOK_A * (1.0 - k) + np.array([9.4, 2.0, 1.3]) * k  # pans east: Ember at the glass + far cyan cell share the end frame
    return dict(at=tuple(at), look=tuple(look), lens=35.0, blur=0.45)


def dress(stage):
    kept = stage.kept
    # House lights down: warm vault gloom, the cells' own eyes do the lighting.
    stage.lamp(at=(0.0, 0.0, 4.0), strength=16, colour="#c8a878", size=1.2, name="s038_overhead")
    stage.lamp(at=(-1.5, -3.0, 2.2), strength=7, colour="#ffd9a8", size=0.5, name="s038_emberkey")
    # The cryo-pods of the set are not in this beat (they belong to the sleep to come).
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if "pod" in n or "cryo" in n or any(s in n for s in ("readout", "vaultblade", "mist", "fog")):
            o.hide_render = o.hide_viewport = True
    try:
        from ..sets import vault as vaultset
        vaultset.power(stage, 0.0)
        vaultset.lamp(stage, 0.0)
    except Exception:
        pass
    # Railing in front of Ember/Pao.
    rail_mat = stage.paint("s038_rail", "#7d838c", rough=0.4, metal=0.85)
    cs, ts = props._tube([(-2.4, -3.1, 0.95), (1.8, -3.1, 0.95)], 0.045, around=8)
    stage.shape("s038_railbar", cs, ts, material=rail_mat)
    for i, rx in enumerate((-2.2, -0.4, 1.6)):
        _box(stage, "s038_railpost%d" % i, np.array([rx, -3.1, 0.48]), (0.07, 0.07, 0.95), rail_mat)
    # Six power cells along the +x wall, glass fronts facing the aisle (-x).
    cab_mat = stage.paint("s038_cab", "#3a4046", rough=0.55, metal=0.7)
    glass_mat = stage.paint("s038_glass", "#141c24", rough=0.35, metal=0.4)
    kept["eyes"] = []
    kept["cell_lamps"] = []
    for i, cy in enumerate(CELL_YS):
        _box(stage, "s038_cell%d" % i, np.array([6.9, cy, 1.3]), (1.05, 1.5, 2.6), cab_mat)
        stage.shape("s038_cellglass%d" % i, np.array([(6.34, cy - 0.6, 0.3), (6.34, cy + 0.6, 0.3), (6.34, cy + 0.6, 2.3), (6.34, cy - 0.6, 2.3)], float),
                    np.array([[0, 1, 2], [0, 2, 3]]), material=glass_mat)  # flat quad, flat normals
        _box(stage, "s038_celltop%d" % i, np.array([6.9, cy, 2.68]), (0.9, 1.3, 0.16), cab_mat)
        hue = world.CYAN if i == 5 else "#ff3a28"
        em = stage.glow("s038_eye%d" % i, hue, 2.0, lights=False)
        eye = _ball(stage, "s038_eye%d" % i, (6.22, cy, 2.18), (0.10, 0.10, 0.10), em)
        kept["eyes"].append((em, eye))
        kept["cell_lamps"].append(stage.lamp(at=(5.85, cy, 2.1), strength=10, colour=hue, size=0.35, name="s038_celllamp%d" % i))
    # Handprint fog disc on the nearest cell glass (appears at the palm press).
    kept["handprint"] = _ball(stage, "s038_handprint", (6.26, -2.0, 1.25), (0.02, 0.16, 0.20),
                              props._chalky(stage.paint("s038_handm", "#dfeaf2", rough=1.0), "#dfeaf2", see=0.65, soft=True))  # small soft palm fog at palm height
    kept["handprint"].scale = (0.001, 0.001, 0.001)
    # Ember + Pao at the railing.
    for nm, col in (("ember_terra", "#cc6b33"), ("ember_dark", "#804226"), ("ember_iron", "#383534"), ("ember_eye", "#141212")):
        stage.paint(nm, col, rough=0.85)
    stage.glow("ember_flame", "#ff8524", 3.0, lights=False)
    stage.glow("ember_flame_tip", "#ffcc4d", 3.5, lights=False)
    ember = keepers.bring(stage, "ember")
    ember.place(at=EMBER_AT, heading=65.0)
    kept["ember"] = ember
    kept["ember_flames"] = [stage.glow("s038_emberdim", "#ff8524", 3.0, lights=False)]


def act(t):
    """Pao at the railing beside Ember, watching the row die one eye at a time."""
    f = t * 24.0
    pose = dict(moves.alive(t, seed=38), at=PAO_AT, heading=62.0)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 8.0
    flinch = mf.bump(f, 140, 10) + mf.bump(f, 250, 10)
    pose["crouch"] = pose.get("crouch", 0.0) + 10.0 * flinch
    pose["head_yaw"] = pose.get("head_yaw", 0.0) - 30.0 * fx.smooth(f, 290, 30)  # turns as Ember passes him to the glass
    pose["mouth"] = 0.3 * fx.smooth(f, 264, 40)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Cell eyes: blink slower and slower, then drop to dark in sequence; last stays cyan.
    for i, (em, eye) in enumerate(kept["eyes"]):
        if i == 5:
            inten = 0.55 * (1.0 - 0.75 * mf.bump(f, 404, 12))  # flickers once at the palm press
            stage.glows(em, 2.2 * inten + 0.3)
            kept["cell_lamps"][i].data.energy = 14.0 * inten
            continue
        die = DIE_F[i]
        if f >= die:
            inten = 0.0
        else:
            prog = fx.smooth(f, die - 80, 80)  # blink period stretches as the cell weakens
            blink = 0.55 + 0.45 * math.sin(2 * math.pi * t / (1.1 + 2.0 * prog))
            alive = 1.0 - fx.smooth(f, die - 8, 8)
            inten = blink * alive
        stage.glows(em, 2.4 * inten)
        kept["cell_lamps"][i].data.energy = 16.0 * inten
        eye.scale = (max(0.15, inten),) * 3 if inten > 0.01 else (0.001, 0.001, 0.001)
    # Ember: vigil at the railing, walks to the nearest glass f264-347, palm press f348+.
    ember = kept["ember"]
    wk = fx.smooth(f, 264, 80)
    epos = np.array(EMBER_AT) * (1.0 - wk) + np.array(EMBER_GLASS) * wk
    ember.place(at=tuple(epos), heading=65.0 + 30.0 * wk)
    palm = fx.smooth(f, 348, 20)
    close_eyes = fx.smooth(f, 408, 20)
    ember.tick(t, head_yaw=6.0 * math.sin(2 * math.pi * t / 6.0) * (1.0 - wk) - 14.0 * palm,
               lean=4.0 * (1.0 - wk) + 12.0 * palm,
               bob=0.006 * math.sin(2 * math.pi * t / 4.0),
               arm_r_swing=58.0 * palm, arm_l_swing=10.0 * (1.0 - wk))
    # Her own flame dims as the row dies (face darkening with each cell).
    dim = 1.0 - 0.75 * fx.smooth(f, 84, 260)
    for _fn in ("flame_core", "flame_tip"):
        th = ember.things.get(_fn)
        if th is not None:
            fl = (1.0 + 0.15 * math.sin(2 * math.pi * 3.0 * t)) * dim
            th.scale = (fl, fl, fl)
    # Handprint fog blooms on the glass under her palm.
    hp = fx.smooth(f, 388, 20)  # fog already blooming when the f408 cue hits
    kept["handprint"].scale = (max(0.001, hp), max(0.001, hp), max(0.001, hp))
