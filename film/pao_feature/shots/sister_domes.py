"""Four domes like beads on a wire, and the pod waiting dark.

S031. 18 mm extreme wide from the lunar ridge outside the domes: ash-grey cratered
plain, Earth huge and blue upper left, Sanctuary Domes 01-04 glowing gold and green
along the horizon joined by silver pipelines, the escape pod on its legs at frame
right with its beacon dark. Slow lateral dolly right: the domes slide past like a
lit train, a flow bead travels the pipeline, vapour feathers at a joint.
"""
import math

import numpy as np

from kit import fx, sets
from kit.panda import mf

from .. import props, sky, world
from ..sets import moon_terrain as land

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


FRAMES = 330
SET = "moon"
CUES = {"earth_hangs": 1.000, "pipeline_pulses": 7.500, "pod_gleams": 11.000, "windless_chime": 13.000}
STILLS = (1.00, 4.50, 7.50, 11.00, 13.70)

CAM_A = np.array([-34.0, -55.0, -32.0])
LOOK_A = np.array([0.0, 80.0, -18.0])  # raised look: Earth disc inside the upper frame, all four domes along the horizon
DOME_XS = (-150.0, -50.0, 50.0, 150.0)  # 100 m spacing: beads on a wire, no overlap
DOME_Y = 95.0


def camera(t):
    """Slow lateral dolly to the right: the domes slide past like a lit train."""
    f = t * 24.0
    k = fx.smooth(f, 0, 330)
    at = CAM_A + np.array([26.0 * k, 0.0, 1.5 * k])
    look = LOOK_A + np.array([18.0 * k, 0.0, 0.0])
    return dict(at=tuple(at), look=tuple(look), lens=16.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    # Hide the late-film crown dressing; the open plain + sky Earth/stars stay.
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("top_", "rib", "glass_up", "glass_dn", "pane", "crown", "shard", "vap", "pipe", "iris", "pod", "mast", "cabinet", "dish", "plume", "hatch", "foot_wall", "ruin_", "beacon_", "crack")):
            o.hide_render = o.hide_viewport = True
    # Raise the set's Earth clear of Dome-02's crown from the first frame.
    try:
        _g2 = stage.kept["set"]["earth"]  # moon build dict key (dome build calls it "globe")
        _g2.location = tuple(np.array(sky.way(-16.0, 17.0)) * 3600.0)
        _g2.scale = (0.85, 0.85, 0.85)
    except Exception:
        pass
    # Four glowing domes along the horizon (shell brought 4x, gold-green glass).
    gold = stage.glow("s031_dome", "#ffcf8a", 0.75, lights=False)
    green = stage.glow("s031_dome_g", "#7fe0a8", 0.5, lights=False)
    for i, dx in enumerate(DOME_XS):
        shell = stage.bring(sets.made("pao_feature/sets/shell.sculta"), name="s031_dome%d" % i,
                            at=(dx, DOME_Y, -48.0), turn=0.0, size=1.0)
        for o in shell.values():
            if o.type != "MESH" or o.data is None:
                continue
            for si, m in enumerate(list(o.data.materials)):
                if m is not None and ("glass" in m.name.lower()):
                    o.data.materials[si] = gold if i % 2 == 0 else green
    # Silver pipelines joining them along the plain + travelling flow bead.
    pipe_mat = stage.paint("s031_pipe", "#d6dade", rough=0.25, metal=0.9)
    _cs, _ts = props._tube([(float(x), 40.0, float(land.height(x, 40.0)) + 1.6) for x in np.linspace(-160, 160, 17)], 1.4, around=10)  # raised on the plain, in FRONT of the domes
    stage.shape("s031_pipeline", _cs, _ts, material=pipe_mat)
    bead = _ball(stage, "s031_bead", (-150.0, 40.0, float(land.height(-150.0, 40.0)) + 1.6), (2.5, 2.5, 2.5),
                 stage.glow("s031_beadm", "#ffe9b0", 2.4, lights=False))
    kept["bead"] = bead
    kept["bead_lamp"] = stage.lamp(at=(-150.0, 40.0, float(land.height(-150.0, 40.0)) + 1.6), strength=0, colour="#ffe9b0", size=2.0, name="s031_beadlamp")
    # Vapour feather at the Dome-02/03 midpoint joint: soft recycled mote puffs.
    kept["vap_burst"] = fx.burst(36, 17, (0.0, 40.0, float(land.height(0.0, 40.0)) + 2.2), speed=0.8, up=1.5,
                                  spread=(1.5, 1.0, 1.0), size=(0.5, 1.4), life=(1.8, 3.0))
    kept["vap_mat"] = props._chalky(stage.paint("s031_vapm", "#e8eef6", rough=1.0), "#e8eef6", see=0.4, soft=True)
    # The escape pod on its legs near the ridge, frame right; beacon dark for now.
    pod = stage.bring(sets.made("pao_feature/props/escape_pod.sculta"), name="s031_pod", at=(24.0, 14.0, -47.2), turn=-25.0)
    _off = stage.paint("s031_beaconoff", "#15181a", rough=0.6)  # beacon DARK until S045 (prop defaults to a lit green)
    for _o in pod.values():
        if _o.type == "MESH" and _o.data is not None:
            for _si, _m in enumerate(list(_o.data.materials)):
                if _m is not None and "pod_beacon" in _m.name:
                    _o.data.materials[_si] = _off
    kept["pod"] = pod


def act(t):
    return dict(at=(24.0, 14.0, -46.0), heading=0.0)  # crew inside the pod (hidden), checker keeps Panda framed


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    # Flow bead travels the pipeline f150-239, vapour feather breathes with it.
    k = (f - 150) / 89.0
    bead_k = fx.smooth(f, 150, 89)
    bead = kept["bead"]
    _bx = -150.0 + 300.0 * bead_k
    _bz = float(land.height(_bx, 40.0)) + 1.6
    bead.location = (_bx, 40.0, _bz)
    _bk = fx.smooth(f, 150, 12) * (1.0 - fx.smooth(f, 250, 40))
    bead.scale = (max(0.001, _bk),) * 3
    _bl = kept.get("bead_lamp")
    if _bl is not None:
        _bl.location = (_bx, 40.0, _bz)
        _bl.data.energy = 80.0 * _bk
    # Vapour puffs at the joint, stronger as the bead passes it (bead_k ~0.5).
    dt = t % 3.0
    places, there = fx.fly(kept["vap_burst"], dt, pull=-0.3, floor=float(land.height(0.0, 40.0)) + 1.6)
    if np.any(there):
        thing = props._motes(stage, "s031_vap", places[there], fx.fade(kept["vap_burst"], dt)[there] * (0.5 + 0.5 * bead_k),
                             material=kept["vap_mat"], round_=True)
        stage.hide(thing, False)
    else:
        thing = stage.shape("s031_vap", np.zeros((3, 3)) + np.array([0.0, 0.0, -200.0]),
                            np.array([[0, 1, 2]]), material=kept["vap_mat"])
        stage.hide(thing, True)
