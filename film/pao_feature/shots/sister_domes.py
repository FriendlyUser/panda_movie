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

from .. import props, world

FRAMES = 330
SET = "moon"
CUES = {"earth_hangs": 1.000, "pipeline_pulses": 7.500, "pod_gleams": 11.000, "windless_chime": 13.000}
STILLS = (1.00, 4.50, 7.50, 11.00, 13.70)

CAM_A = np.array([-24.0, -40.0, -34.0])
LOOK_A = np.array([6.0, 80.0, -22.0])  # raised look: Earth disc inside the upper frame
DOME_XS = (-150.0, -50.0, 50.0, 150.0)  # 100 m spacing: beads on a wire, no overlap
DOME_Y = 95.0


def camera(t):
    """Slow lateral dolly to the right: the domes slide past like a lit train."""
    f = t * 24.0
    k = fx.smooth(f, 0, 330)
    at = CAM_A + np.array([26.0 * k, 0.0, 1.5 * k])
    look = LOOK_A + np.array([18.0 * k, 0.0, 0.0])
    return dict(at=tuple(at), look=tuple(look), lens=18.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    # Hide the late-film crown dressing; the open plain + sky Earth/stars stay.
    for o in list(stage.scene.objects):
        n = o.name.lower()
        if any(s in n for s in ("top_", "rib", "glass_up", "glass_dn", "pane", "crown", "shard", "vap", "pipe", "iris", "pod", "mast", "cabinet", "dish", "plume", "hatch", "foot_wall", "ruin_", "beacon_", "crack")):
            o.hide_render = o.hide_viewport = True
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
    pipe_mat = stage.paint("s031_pipe", "#b9bcc0", rough=0.35, metal=0.85)
    _cs, _ts = props._tube([(x, 40.0, -47.2) for x in np.linspace(-160, 160, 13)], 1.1, around=10)  # in FRONT of the domes: bead reads against the plain
    stage.shape("s031_pipeline", _cs, _ts, material=pipe_mat)
    bead = stage.shape("s031_bead", np.array([(2.2 * math.cos(a) * math.sin(ph), 2.2 * math.sin(a) * math.sin(ph), 2.2 * math.cos(ph)) for ph in (0.6, 1.2, 1.8) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)], float),
                       np.array([[0, 1, 2]]), material=stage.glow("s031_beadm", "#ffe9b0", 2.4, lights=False))
    bead.visible_shadow = False
    kept["bead"] = bead
    # Vapour feather at the Dome-02/03 joint.
    vap = stage.shape("s031_vap", np.array([(2.2 * math.cos(a), 0.0, 2.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)] + [(0, 0, 5.5)], float),
                      np.array([[i, (i + 1) % 10, 10] for i in range(10)]),
                      material=props._chalky(stage.paint("s031_vapm", "#e8eef6", rough=1.0), "#e8eef6", see=0.4, soft=True))
    vap.location = (0.0, 40.0, -47.0)  # at the Dome-02/03 midpoint joint, in front
    vap.visible_shadow = False
    kept["vap"] = vap
    # The escape pod on its legs near the ridge, frame right; beacon dark for now.
    pod = stage.bring(sets.made("pao_feature/props/escape_pod.sculta"), name="s031_pod", at=(24.0, 14.0, -47.2), turn=-25.0)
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
    bead.location = (-150.0 + 300.0 * bead_k, 40.0, -47.2)
    bead.scale = (max(0.001, fx.smooth(f, 150, 12) * (1.0 - fx.smooth(f, 250, 40))),) * 3
    vap = kept["vap"]
    _vs = 0.6 + 0.4 * math.sin(2 * math.pi * t / 3.0)
    vap.scale = (_vs, _vs, (0.7 + 0.5 * bead_k) * _vs)
    vap.rotation_euler = (0.0, 0.0, 0.3 * math.sin(2 * math.pi * t / 5.0))
