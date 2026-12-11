"""Gold beacon face: warm golden light trembles across half his ash-dusted face, then the reverse finds the lone beacon high in the dead tree, and back to his profile as he rises and steps toward it.

S072. Close-up and reverse 65mm: slow push-in on his face, gentle reverse arc
over his shoulder to the coiled trunk and beacon, back to his profile. Ends
the act on hope; dip transition hands the question to Act IV."""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import moves, props, world
from ..sets import dome as domeset
from ..sets import dome_terrain as terrain

FRAMES = 450
SET = "dome"
CUES = {"gold_light_tremble": 1.000, "celesta_theme": 4.000, "pushes_up": 7.000, "wipes_nose": 9.000, "looks_up": 11.000}
STILLS = (1.00, 4.00, 7.00, 9.00, 11.00,)

PAO_AT = np.array([-9.85, -18.1, terrain.ground(-9.85, -18.1)])
STEP_AT = np.array([-8.6, -16.7, terrain.ground(-8.6, -16.7)])
LANTERN = np.array(world.LANTERN, float)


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
    """Push-in on his face, reverse arc over his shoulder to the beacon, back to his profile as he rises."""
    f = t * 24.0
    push = fx.smooth(f, 0, 160)
    at_a = np.array([-9.6, -19.2, PAO_AT[2] + 2.2]) * (1.0 - push) + np.array([-8.8, -20.2, PAO_AT[2] + 1.85]) * push  # over/beside his head down at upturned eyes, easing low-front for the wipe
    rise_c = fx.smooth(f, 161, 40)
    look_a = PAO_AT + np.array([-0.4 * (1.0 - rise_c), 0.25 * (1.0 - rise_c), 0.42 + 0.5 * rise_c])
    rev = fx.smooth(f, 238, 42) * (1.0 - fx.smooth(f, 320, 50))  # camera swings back first...
    rev_look = fx.smooth(f, 242, 45) * (1.0 - fx.smooth(f, 320, 50))  # ...look lags camera only 4f (diag-verified far>=0.47)
    at_b = np.array([-9.9, -22.0, PAO_AT[2] + 1.6])  # stalk-free sightline over shoulder to trunk+beacon
    look_b = np.array([-0.8, -5.2, 41.0])  # lantern squarely in frame by f264
    at = at_a * (1.0 - rev) + at_b * rev
    look = look_a * (1.0 - rev_look) + look_b * rev_look
    prof = fx.smooth(f, 330, 50)
    at_c = np.array([-7.8, -19.8, PAO_AT[2] + 1.2])  # west-shifted: stalk-free profile sightline
    look_c = STEP_AT + np.array([0.0, 0.0, 0.85])
    at = at * (1.0 - prof) + at_c * prof
    look = look * (1.0 - prof) + look_c * prof
    return dict(at=tuple(at), look=tuple(look), lens=65.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    stage.sky("#54627c", 1.25)
    stage.lamp(at=(-7.4, -22.8, 3.5), strength=35, colour="#c8d4e2", size=1.2, name="s072_key")  # cool fill dropped: gold must dominate one half of his face
    kept["gold_lamp"] = stage.lamp(at=tuple(PAO_AT + np.array([1.5, 1.2, 1.8])), strength=200, colour="#ffc878", size=0.35, name="s072_gold")
    _ball(stage, "s072_ashbed", tuple(PAO_AT + np.array([0.0, 0.0, 0.03])), (0.85, 0.75, 0.10), stage.paint("s072_ashm", "#8d8f94", rough=1.0))
    kept["wipe"] = fx.burst(14, 72, tuple(PAO_AT + np.array([0.30, -0.42, 0.95])), speed=0.25, up=0.2, spread=(0.15, 0.15, 0.15), life=(0.7, 1.2), size=(0.05, 0.11))  # at his nose/muzzle when sat up
    kept["wipe_mat"] = props._chalky(stage.paint("s072_wipem", "#a3a5a8", rough=1.0), "#a3a5a8", see=0.5, soft=True)


def act(t):
    """Lying in ash under trembling gold: fingers twitch, pushes himself up, wipes ash from his nose, looks up the coiled trunk, steps toward the tree, stares up hopeful."""
    f = t * 24.0
    pose = dict(mf.sitting(), **moves.alive(t, seed=72), at=tuple(PAO_AT))
    pose.pop("yaw", None)
    pose["heading"] = 35.0
    rise = fx.smooth(f, 161, 40)
    pose["tip"] = -88.0 * (1.0 - rise)
    pose["pivot"] = 118.0 * (1.0 - rise)
    pose["arm_l"] = mf.arm(18, 55, -18, 10)
    pose["arm_r"] = mf.arm(18, 55, -18, 10)
    twitch = mf.bump(f, 121, 40)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(24, 48, -12, 16), twitch)
    pose["arm_l"] = mf.mix(pose["arm_l"], mf.arm(24, 48, -12, 16), twitch)
    nose = mf.bump(f, 201, 40)
    pose["arm_r"] = mf.mix(pose["arm_r"], mf.arm(100, 10, 60, 28, -30), nose)  # diag-verified: palm lands on muzzle (0.22 m from nose target)
    pose["head_nod"] = pose.get("head_nod", 0.0) + 8.0 * nose
    up = fx.smooth(f, 241, 40)
    pose["head_nod"] = pose.get("head_nod", 0.0) - 16.0 * up
    step = fx.smooth(f, 321, 40)
    at = PAO_AT * (1.0 - step) + STEP_AT * step
    bob = 0.04 * math.sin(f * 1.4) * step if f > 321 else 0.0
    pose["at"] = tuple(at + np.array([0.0, 0.0, bob]))
    pose["heading"] = moves.turned(35.0, 135.0, step)
    crouch0 = pose.get("crouch", 0.0)
    pose["crouch"] = crouch0 * (1.0 - 0.85 * step)
    pose["mouth"] = 0.22 * fx.smooth(f, 401, 30)
    pose["pupil"] = 1.25
    pose["eyes"] = mf.lids(0.05, 0.0)
    pose["breath"] = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.6)
    return pose


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    tremble = 0.78 + 0.16 * math.sin(f * 0.9) + 0.10 * math.sin(f * 2.3 + 1.7)
    try:
        domeset.lantern(stage, 0.55 + 0.35 * tremble, swing=1.2 * math.sin(2 * math.pi * t / 5.0))
        domeset.door(stage, 1.0)
        stage.lit(kept["gold_lamp"], 340.0 * tremble)
    except Exception:
        pass
    if f >= 216:
        dtf = (t - 216 / 24.0) % 1.1
        places, there = fx.fly(kept["wipe"], dtf, pull=0.4, floor=PAO_AT[2] + 0.2)
        if np.any(there):
            thing = props._motes(stage, "s072_wipe", places[there], fx.fade(kept["wipe"], dtf)[there] * mf.bump(f, 201, 40), material=kept["wipe_mat"], round_=True)
            stage.hide(thing, False)
