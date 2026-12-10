"""The last pane: glass_up8_0 goes in, and the dome finds its voice.

S025. 14 mm extreme wide from a work gantry inside the dome at 30 m, looking across
the open crown. The final triangular pane hangs from four cables, frost-rimed, and
descends metre by metre while Twiga in her pressure suit steadies its lower edge
from the catwalk below; it seats with a tremor, sealant ribbon runs gold, the crown
indicator steps red to gold, the airlock pressurizes, and warm green mist rolls
across the valley floor for the first time.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import keepers, moves, props, world

FRAMES = 420
SET = "dome"
CUES = {"pane_hangs": 1.000, "seal_runs_gold": 7.500, "airlock_pressurized": 12.500, "mist_bloom": 17.000}
STILLS = (1.00, 4.00, 7.50, 12.50, 17.40)

SOCKET = np.array([6.5, 0.0, 41.5])
HOOK = np.array([0.0, 0.0, 47.6])
TWIGA_AT = (6.5, -1.2, 37.2)
CAM_A = np.array([16.0, -20.0, 30.0])  # east side: socket/Twiga in front of the tree, not behind it
LOOK_A = np.array([5.0, 0.0, 40.0])


def camera(t):
    """Slow crane up from the gantry, tilting with the descending pane, settling just
    under it as it seats."""
    k = fx.smooth(t, 0.0, 10.5)
    at = CAM_A + np.array([1.5 * k, 1.0 * k, 4.5 * k])
    look = LOOK_A + np.array([1.0 * k, 0.0, 3.5 * k])
    return dict(at=tuple(at), look=tuple(look), lens=14.0, blur=0.3)


def dress(stage):
    kept = stage.kept
    # Living dome light: hard sun pours through the open crown (the set is built dead).
    stage.sky("#a8c4e8", 1.1)
    stage.sun(at=(0.35, -0.25, 0.9), strength=4.2, colour=world.SUNLIGHT, soft=1.0, name="s025_sun")
    stage.paint("tree_bark", "#7a6248", rough=0.95)
    # Hide the set's own glass_up8 pane (ours descends and seats).
    for o in list(stage.scene.objects):
        if "glass_up8" in o.name:
            o.hide_render = o.hide_viewport = True
    # Catwalk beneath the socket + crane arm hint from the crown.
    steel = stage.paint("s025_steel", "#7d838c", rough=0.45, metal=0.8)
    catwalk = stage.shape("s025_catwalk", np.array([[-2.2, -0.55, 0], [2.2, -0.55, 0], [2.2, 0.55, 0], [-2.2, 0.55, 0], [-2.2, -0.55, 0.14], [2.2, -0.55, 0.14], [2.2, 0.55, 0.14], [-2.2, 0.55, 0.14]], float),
                          np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 0, 4]]), material=steel)
    catwalk.location = (6.5, -1.2, 37.0)
    catwalk.scale = (1.5, 1.6, 1.0)
    kept["catwalk"] = catwalk
    # The pane: frost-rimed glass triangle (parented cables rebuilt in tick).
    pane_mat = stage.glass("s025_pane", "#cfe6ff", kind="thin")
    pane = stage.shape("s025_pane", np.array([[-1.9, 0, -1.4], [1.9, 0, -1.4], [0.0, 0, 1.9]], float),
                       np.array([[0, 1, 2]]), material=pane_mat)
    pane.visible_shadow = False
    kept["pane"] = pane
    # Frosted edges so the glass triangle reads against the sky.
    _fm = props._chalky(stage.paint("s025_frostm", "#eef4ff", rough=1.0), "#eef4ff", see=0.65, soft=True)
    for _i, (_p1, _p2) in enumerate((((-1.9, 0, -1.4), (1.9, 0, -1.4)), ((1.9, 0, -1.4), (0.0, 0, 1.9)), ((0.0, 0, 1.9), (-1.9, 0, -1.4)))):
        _cs, _ts = props._tube([_p1, _p2], 0.09, around=6)
        _edge = stage.shape("s025_paneedge%d" % _i, _cs, _ts, material=_fm)
        _edge.parent = pane
        _edge.visible_shadow = False
    frost_mat = props._chalky(stage.paint("s025_frost", "#eef4ff", rough=1.0), "#eef4ff", see=0.5, soft=True)
    kept["frost_mat"] = frost_mat
    kept["cables"] = []
    cable_mat = stage.paint("s025_cablem", "#3c3f44", rough=0.5, metal=0.7)
    for i in range(3):
        c = stage.shape("s025_cable%d" % i, np.array([[0, 0, 0], [0.05, 0, 0], [0, 0.05, 0]], float),
                        np.array([[0, 1, 2]]), material=cable_mat)
        c.visible_shadow = False
        kept["cables"].append(c)
    kept["cable_mat"] = cable_mat
    # Sealant bead ring + crown indicator (red ring crossfades to gold).
    _ring = [(SOCKET[0] + 2.05 * math.cos(a), SOCKET[1] + 0.4 * math.sin(a), SOCKET[2] + 1.55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
    _cs, _ts = props._tube(_ring, 0.07, around=6)
    seal = stage.shape("s025_seal", _cs, _ts, material=stage.glow("s025_sealm", "#ffb347", 0.0, lights=False))
    seal.visible_shadow = False
    kept["seal"] = seal
    kept["seal_mat"] = seal.data.materials[0] if seal.data.materials else None
    _iring = [(3.4 * math.cos(a), 3.4 * math.sin(a), 46.8) for a in np.linspace(0, 2 * math.pi, 25)]
    _cs, _ts = props._tube(_iring, 0.14, around=6)
    ind_r = stage.shape("s025_indred", _cs, _ts, material=stage.glow("s025_indredm", "#ff4a3a", 1.6, lights=False))
    ind_g = stage.shape("s025_indgold", _cs, _ts, material=stage.glow("s025_indgoldm", "#ffb347", 0.0, lights=False))
    ind_r.visible_shadow = ind_g.visible_shadow = False
    kept["ind_red"] = ind_r.data.materials[0] if ind_r.data.materials else None
    kept["ind_gold"] = ind_g.data.materials[0] if ind_g.data.materials else None
    # Airlock gauge needle above the socket.
    needle = stage.shape("s025_needle", np.array([[-0.06, -0.06, 0], [0.06, -0.06, 0], [0.06, 0.06, 0], [-0.06, 0.06, 0], [0, 0, 0.85]], float),
                         np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]),
                         material=stage.paint("s025_needlem", "#e8e4da", rough=0.5))
    needle.location = (2.0, -2.2, 44.6)
    needle.visible_shadow = False
    kept["needle"] = needle
    # Twiga in her white pressure suit + bubble helmet, on the catwalk.
    stage.paint("twiga_gold", "#e8e6e0", rough=0.6)
    stage.paint("twiga_head", "#e0b363", rough=0.85)
    stage.paint("twiga_spot", "#8a7a5c", rough=0.9)
    stage.paint("twiga_dark", "#61442a", rough=0.9)
    twiga = keepers.bring(stage, "twiga")
    _suit = stage.paint("s025_suit", "#e8e6e0", rough=0.6)  # assign by slot: paint-by-name does not reach imported mats
    for _o in twiga.things.values():
        if _o.type != "MESH" or _o.data is None:
            continue
        for _si, _m in enumerate(list(_o.data.materials)):
            if _m is not None and ("twiga_gold" in _m.name or "twiga_spot" in _m.name):
                _o.data.materials[_si] = _suit
    twiga.place(at=TWIGA_AT, heading=100.0, lean=8.0)
    kept["twiga"] = twiga
    helmet = stage.shape("s025_helmet", np.array([(0.42 * math.cos(a) * math.sin(ph), 0.42 * math.sin(a) * math.sin(ph), 0.42 * math.cos(ph))
                                                    for ph in (0.5, 1.1, 1.7, 2.3) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], float),
                         np.array([[0, 1, 2]]), material=stage.glass("s025_helmetm", "#cfe6ff", kind="thin"))
    _head = twiga.things.get("head")
    if _head is not None:
        helmet.parent = _head
        helmet.location = (0.0, -1.02, 3.42)
        helmet.visible_shadow = False
    kept["helmet"] = helmet
    # Green mist humps rolling across the valley floor (bloom at f336+).
    mist_mat = props._chalky(stage.paint("s025_mist", "#bfe3c8", rough=1.0), "#bfe3c8", see=0.4, soft=True)
    kept["mists"] = []
    for i, p in enumerate(((-14.0, 2.0, 1.2), (4.0, -6.0, 1.0), (16.0, 4.0, 1.4), (-4.0, 12.0, 0.9))):
        m = stage.shape("s025_mist%d" % i, np.array([(5.0 * math.cos(a), 3.0 * math.sin(a) * math.sin(ph), 1.1 * math.cos(ph))
                                                      for ph in (0.4, 1.0, 1.6) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], float),
                        np.array([[0, 1, 2]]), material=mist_mat)
        m.location = p
        m.visible_shadow = False
        m.scale = (0.001, 0.001, 0.001)
        kept["mists"].append((m, p))


def tick(stage, t):
    kept = stage.kept
    f = t * 24.0
    twiga = kept["twiga"]
    # Twiga steadies the pane: lean + raised hoof, nod as it seats f156.
    guide = fx.smooth(f, 72, 30) * (1.0 - fx.smooth(f, 220, 30))
    nod = mf.bump(f, 180, 16)
    twiga.tick(t, head_yaw=-14.0 * nod, lean=8.0 + 14.0 * guide,
               bob=0.004 * math.sin(2 * math.pi * t / 3.8), arm_r_swing=55.0 * guide,
               neck_fold=18.0 * guide)
    # Pane descends f72-251 into the socket, tremor on seating.
    desc = fx.smooth(f, 72, 179)
    tremor = mf.bump(f, 251, 22)
    pane_pos = np.array([SOCKET[0], SOCKET[1], SOCKET[2] + 7.0 * (1.0 - desc)])
    pane_pos[2] += 0.05 * tremor * math.sin(f * 2.2)
    pane = kept["pane"]
    pane.location = tuple(pane_pos)
    pane.rotation_euler = (0.06 * math.sin(f * 0.05) * (1.0 - desc), 0.0, 0.04 * (1.0 - desc))
    # Cables from pane corners to the crane hook (rebuilt each frame).
    corners = [pane_pos + np.array([-1.9, 0, -1.4]), pane_pos + np.array([1.9, 0, -1.4]), pane_pos + np.array([0.0, 0, 1.9])]
    for i, c in enumerate(kept["cables"]):
        _cs, _ts = props._tube([tuple(corners[i]), tuple(HOOK)], 0.035, around=6)
        stage.shape("s025_cable%d" % i, _cs, _ts, material=kept["cable_mat"])
    # Sealant bead runs gold f156-251; indicator steps red -> gold.
    seal_k = fx.smooth(f, 156, 95)
    if kept.get("seal_mat") is not None:
        stage.glows(kept["seal_mat"], 2.2 * seal_k)
    gold = fx.smooth(f, 180, 40)
    if kept.get("ind_red") is not None:
        stage.glows(kept["ind_red"], 1.6 * (1.0 - gold))
    if kept.get("ind_gold") is not None:
        stage.glows(kept["ind_gold"], 2.0 * gold)
    # Gauge needle climbs to pressurized f252-335.
    kept["needle"].rotation_euler = (0.0, 0.0, math.radians(-120.0 + 230.0 * fx.smooth(f, 252, 83)))
    # Green mist blooms across the floor f336+.
    mist_k = fx.smooth(f, 336, 50)
    for i, (m, p0) in enumerate(kept["mists"]):
        s = max(0.001, mist_k * (0.8 + 0.2 * math.sin(f * 0.05 + i)))
        m.scale = (s, s, s)
        m.location = (p0[0] + 6.0 * mist_k * (0.5 + 0.2 * i), p0[1] + 2.0 * mist_k, p0[2])
