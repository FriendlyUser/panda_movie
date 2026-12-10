"""Wake: 4,997 to 5,000 through the frosted lid, the twelve-frame melt, eyes opening (S049).

Overhead lock-off (Wake pattern): frost shader + brought-in readout from film/pao/shots/wake.py,
retimed to S049 cues: count f0/15/30/45, bell flash, power stutter-die f51-54, melt f51-62,
eyes snap f89, gasp fog bloom f161-224, readout ghost fading to black by f299.
"""
import math

import numpy as np

from kit import fx
from kit.panda import mf

from .. import props
from ..sets import vault as vaultset

FRAMES = 300
SET = "vault"
CUES = {"readout_tick": 0.000, "readout_tick_high": 1.250, "five_thousand_bell": 1.880, "pod_hum_dies": 2.500, "eyes_open_heartbeat": 3.750}
STILLS = (0.00, 1.25, 1.88, 2.50, 3.75)

MELTS = 0.5                                 # seconds the frost takes to melt back from the middle: 12 frames
CLEAR = 0.66                                # and how much of it is left round the edges when it has
GLINT = 0.08                                # how brightly its wet edge glints as it melts
FACE = (0.0, -0.82, 0.58)                   # the frost over his face, in the lid's own measurements (as vault's _rime)
DIM = 0.3                                   # how brightly the readout glows once the pod is dead, of what it did

# The frost, as this close look has it (see `_frost`): white crystals of ice on the inside of the
# glass, a crust of them round the edges of the picture, thinning over his face to a few fine ones
# with little between them, so that his eye patches and his ears are seen through it.
VEINS = ((8.0, 6.0, 0.06, 1.0, 0.0), (24.0, 4.0, 0.04, 0.85, 0.6), (70.0, 3.0, 0.03, 0.6, 1.0))   # each size of crystal: how many to a metre,
                                            # how finely branched, how thin, how strong, and how much of that over his face
FIRST = (1.4, 0.36)                         # how the melt runs out from his face: how much later it reaches a place for each metre
                                            # it is from his face, and how much sooner than the set's it is gone from over his face
THIN = (0.2, 0.36)                          # from over the middle of his face: where the frost is thinnest, and where it is a crust (metres)
SHEET = (0.0, 0.3)                          # how thick it is between the crystals, there and there
REACH = (0.35, 1.0)                         # and how thick the crystals are
RELIEF = 0.7                                # how far the crystals stand out, to catch the light that glances across them
GRAIN = (160.0, 0.3)                        # and the grains of the rime between them: how many to a metre, and how far they stand out
THROUGH = 0.15                              # how much light the frost lets through, of what falls on it from inside the pod
GLASS = (0.97, 0.985, 1.0)                  # what the lid's glass lets through, each time a look or a light crosses it: the set's
                                            # tint, crossed four times on the way to his face and back, made everything under the
                                            # lid teal, his white fur and all

# The camera: straight down on to his face, his crown at the top of the picture. Locked off.
CAMERA = dict(at=(0.2, -2.94, 2.75), look=(0.2, -2.81, 0.9), lens=50)

# Where the pod's screen is brought to for this shot: the middle of its face, and how big it is
# made (it is 0.66 m across as built). It is turned to face the camera, square on.
SCREEN_AT = (0.457, -2.932, 1.33)
SCREEN_SIZE = 0.65
TOP = 0.0                                   # watts, of the set's 400
GLANCE = dict(at=(-1.7, -1.6, 2.1), look=(0.3, -2.9, 1.3), strength=250.0, size=0.6)     # the light across the frost
FACE_LIGHT = dict(at=(-0.35, -1.95, 2.3), look=(0.05, -2.85, 0.95), strength=3.0, size=0.8)   # and on him
POD = (1.2, 2.0, 0.8)                       # watts of the pod's own lights while it works: on his face from the lid, up from the
                                            # foot of the rim, and up from the strip inside the rim on to the frost (the set's 4
                                            # lit the frost from behind, evenly, a cyan haze)
RIME = 0.05                                 # how brightly the frost's crust glows with the pod's cyan, of the set's 0.45
LEFT = 0.0                                  # and how much of that it keeps once the pod is dead
STRIP = 3.0                                 # and the strip along the bottom, of the set's 6: cyan, not white
READOUT = 1.6                               # watts of the readout's light on his face, at its brightest
MOTES = 14                                  # a few motes of dust over the lid

def _matrix(at=(0.0, 0.0, 0.0), turn=None, size=1.0):
    out = np.eye(4)
    if turn is not None:
        out[:3, :3] = turn
    out[:3, :3] *= size
    out[:3, 3] = at
    return out


def _facing(normal, up):
    """A turn that takes a thing's front (-y, as the screen was built) to `normal`, with its own up
    (+z) as near `up` as it can be."""
    n = np.asarray(normal, float)
    n /= np.linalg.norm(n)
    u = np.asarray(up, float) - n * (np.asarray(up, float) @ n)
    u /= np.linalg.norm(u)
    x = np.cross(-n, u)                     # its own +x: across, to the right as we face it
    return np.stack([x, -n, u], axis=1)


def _bring_screen(stage):
    """Brings the pod's screen, its hood, its lights and its words in from beside the pod to the
    lower right of the picture, square on to the camera."""
    from mathutils import Matrix
    pod = stage.kept["set"]["pod"]
    parts = [pod[name] for name in ("pod_readout", "pod_readout_hood", "pod_leds", "pod_readout_chin")]
    parts += [stage.thing("ReadoutBig"), stage.thing("ReadoutSmall")]
    stage.hide(pod["pod_readout_arm"])
    # As built: its middle, and its turn (tipped back, then turned to our right).
    built = vaultset._local((vaultset.SCREEN[0], vaultset.SCREEN[1], vaultset.SCREEN[2]))
    a, b = math.radians(vaultset.TILT), math.radians(vaultset.TURN)
    tip = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    turn = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    was = _matrix(built, turn @ tip)
    eye = np.asarray(CAMERA["at"], float)
    look = np.asarray(CAMERA["look"], float)
    up = np.cross(np.cross(look - eye, (0.0, 0.0, 1.0)), look - eye)       # the picture's own up
    now = _matrix(SCREEN_AT, _facing(eye - np.asarray(SCREEN_AT), up), SCREEN_SIZE)
    move = Matrix((now @ np.linalg.inv(was)).tolist())
    import bpy
    bpy.context.view_layer.update()
    for part in parts:
        part.matrix_world = move @ part.matrix_world


def _frost(stage):
    """The frost on the inside of the lid, made anew for this close look (the set's own reads, from
    straight above, as an even haze): white crystals of ice that branch like ferns, a crust of them
    round the edges of the picture, thinning over his face to a few fine ones with little between
    them (VEINS, THIN, SHEET, REACH), so that his eye patches and ears are seen through it. The
    crystals stand out (RELIEF), and so do the grains of rime between them (GRAIN), and catch the
    light that glances across the lid. Where it is a crust, a little of the pod's cyan glows in it
    ("Glow", which `power` and the tick set). It grows and melts as the set's does ("Grown", which
    `vaultset.frost` moves): from over his face first, and quickly, so that his face is clear as his
    eyes open (FIRST), and then outwards, with a ragged edge; that edge glints, wet, as it goes
    ("Melting"), but not over his face, where white blots hid his eyes as they opened. It casts no shadow: it is a film of ice on
    glass, and lets the light through (to the renderer a shadow ray is stopped by it, and once the
    pod was dead what was left of it laid dark blots on him). Only the face of it that looks at us
    is frost: a look through it crosses two."""
    tree = stage.kept["set"]["rime"].node_tree
    tree.nodes.clear()
    new, link = tree.nodes.new, tree.links.new

    def maths(how, a, b=0.0, c=0.0):
        node = new("ShaderNodeMath")
        node.operation = how
        for socket, x in zip(node.inputs, (a, b, c)):
            if isinstance(x, (int, float)):
                socket.default_value = x
            else:
                link(x, socket)
        return node.outputs[0]

    def ramp(x, low, high, to_low=0.0, to_high=1.0, name=None):
        node = new("ShaderNodeMapRange")
        node.clamp = True
        if name:
            node.name = name
        node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = low, high
        node.inputs["To Min"].default_value, node.inputs["To Max"].default_value = to_low, to_high
        link(x, node.inputs["Value"])
        return node.outputs["Result"]

    def noise(scale, detail, rough=0.5):
        node = new("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value, node.inputs["Detail"].default_value, node.inputs["Roughness"].default_value = scale, detail, rough
        link(where, node.inputs["Vector"])
        return node.outputs["Fac"]

    def shader(kind, colour=None, **inputs):
        node = new(kind)
        if colour is not None:
            node.inputs["Color"].default_value = (*colour, 1.0)
        for name, v in inputs.items():
            node.inputs[name.replace("_", " ")].default_value = v
        return node

    def mixed(factor, a, b):
        node = new("ShaderNodeMixShader")
        if isinstance(factor, (int, float)):
            node.inputs["Factor"].default_value = factor
        else:
            link(factor, node.inputs["Factor"])
        link(a, node.inputs[1])
        link(b, node.inputs[2])
        return node.outputs["Shader"]

    where = new("ShaderNodeTexCoord").outputs["Object"]
    far = new("ShaderNodeVectorMath")
    far.operation = "DISTANCE"
    far.inputs[1].default_value = FACE
    link(where, far.inputs[0])
    far = far.outputs["Value"]
    # Where it has grown, as the set's frost has it, so that vaultset.frost melts it the same way.
    # (Over his face it goes first, and quickly, so that it is gone as his eyes open.)
    grown = maths("MULTIPLY_ADD", noise(6.0, 3.0, 0.65), 0.7, maths("MULTIPLY_ADD", far, FIRST[0], -FIRST[1]))
    grown = maths("MULTIPLY_ADD", noise(38.0, 2.0), 0.14, grown)
    cover = ramp(grown, 0.0, 1.0, name="Grown")
    # The crystals: thin veins where noises cross their middles, at three sizes, the finer the
    # fainter, and nothing between them.
    crystals = None
    for scale, detail, thin, strong, near in VEINS:
        off = maths("ABSOLUTE", maths("MULTIPLY_ADD", noise(scale, detail, 0.62), 2.0, -1.0))
        vein = maths("MULTIPLY", ramp(off, 0.0, thin, strong, 0.0), ramp(far, THIN[0], THIN[1], near, 1.0))
        crystals = vein if crystals is None else maths("MAXIMUM", crystals, vein)
    # How much of it there is: a sheet between the crystals, and the crystals, both thinning over his face.
    sheet = ramp(far, THIN[0], THIN[1], SHEET[0], SHEET[1])
    amount = maths("MAXIMUM", sheet, maths("MULTIPLY", crystals, ramp(far, THIN[0], THIN[1], REACH[0], REACH[1])))
    front = maths("SUBTRACT", 1.0, new("ShaderNodeNewGeometry").outputs["Backfacing"])
    amount = maths("MULTIPLY", maths("MULTIPLY", amount, cover), front)
    # White ice, the crystals standing out, and letting light through.
    relief = new("ShaderNodeBump")
    relief.inputs["Strength"].default_value = RELIEF
    link(maths("MULTIPLY_ADD", noise(GRAIN[0], 2.0), GRAIN[1], crystals), relief.inputs["Height"])
    white = shader("ShaderNodeBsdfPrincipled", Roughness=0.35)
    white.inputs["Base Color"].default_value = (0.86, 0.93, 1.0, 1.0)
    link(relief.outputs["Normal"], white.inputs["Normal"])
    through = shader("ShaderNodeBsdfTranslucent", (0.62, 0.86, 1.0))
    ice = mixed(THROUGH, white.outputs["BSDF"], through.outputs["BSDF"])
    # The pod's cyan in the crust: seen, but lighting nothing (it would light him from all round).
    glow = shader("ShaderNodeEmission", (0.5, 0.88, 1.0), Strength=0.0)
    glow.name = "Glow"
    crust = ramp(far, THIN[0], THIN[1])
    lit = new("ShaderNodeLightPath")
    dark = shader("ShaderNodeBsdfTransparent", (0.0, 0.0, 0.0))
    seen = mixed(maths("MAXIMUM", lit.outputs["Is Diffuse Ray"], maths("SUBTRACT", 1.0, crust)), glow.outputs["Emission"], dark.outputs["BSDF"])
    # Its wet edge as it melts: a ragged line where it is going, not over his face.
    edge = maths("POWER", maths("MULTIPLY", maths("MULTIPLY", cover, maths("SUBTRACT", 1.0, cover)), 4.0), 2.0)
    edge = maths("MULTIPLY", edge, ramp(far, 0.17, 0.27))
    melting = new("ShaderNodeValue")
    melting.name = "Melting"
    wet = shader("ShaderNodeEmission", (0.8, 0.95, 1.0))
    link(maths("MULTIPLY", maths("MULTIPLY", edge, melting.outputs[0]), lit.outputs["Is Camera Ray"]), wet.inputs["Strength"])
    both = new("ShaderNodeAddShader")
    link(ice, both.inputs[0])
    link(seen, both.inputs[1])
    all_ = new("ShaderNodeAddShader")
    link(both.outputs[0], all_.inputs[0])
    link(wet.outputs["Emission"], all_.inputs[1])
    frost = mixed(amount, new("ShaderNodeBsdfTransparent").outputs["BSDF"], all_.outputs[0])
    out = mixed(lit.outputs["Is Shadow Ray"], frost, new("ShaderNodeBsdfTransparent").outputs["BSDF"])
    link(out, new("ShaderNodeOutputMaterial").inputs["Surface"])
    vaultset.frost(stage, 1.0)


def _clear_glass(stage):
    """The lid's glass, all but clear (see GLASS)."""
    import bpy
    for node in bpy.data.materials["pod_glass"].node_tree.nodes:
        if node.type == "BSDF_TRANSPARENT":
            node.inputs["Color"].default_value = (*GLASS, 1.0)


def _hoop(stage):
    """A cyan strip along the lid's near hoop, which crosses the bottom of the picture: it glows
    and dies with the pod's other strips (it is made of the same stuff)."""
    a = np.linspace(math.radians(8), math.radians(172), 60)
    rx, rz, r = 0.754 + 0.006, 0.624 + 0.006, 0.011
    ring = np.linspace(0, 2 * math.pi, 8, endpoint=False)
    corners, tris = [], []
    for i, u in enumerate(a):
        middle = np.array([rx * math.cos(u), -3.1, vaultset.HINGE[2] + rz * math.sin(u)])
        out_ = np.array([math.cos(u) / rx, 0.0, math.sin(u) / rz])
        out_ /= np.linalg.norm(out_)
        for v in ring:
            corners.append(middle + r * (math.cos(v) * out_ + math.sin(v) * np.array([0.0, 1.0, 0.0])))
    n = len(ring)
    for i in range(len(a) - 1):
        for j in range(n):
            p, q = i * n + j, i * n + (j + 1) % n
            tris += [(p, p + n, q), (q, p + n, q + n)]
    stage.shape("WakeHoop", np.array(corners), np.array(tris), material=stage.kept["set"]["strip"])


def _readout_light(stage):
    """The light of the readout on his face: dim and cold, from the lower right. It is what is
    left once the pod dies."""
    light = stage.panel(at=(0.62, -3.05, 1.35), look=(0.0, -2.75, 1.05), strength=0.0, colour="#9fe9ff", size=0.35, name="WakeReadout")
    return vaultset._unseen(light, glints=True)


def _only(stage, light, things, name):
    """A light that lights these things and nothing else (Cycles' light linking)."""
    import bpy
    lit = bpy.data.collections.new(name)
    for thing in things:
        lit.objects.link(thing)
    light.light_linking.receiver_collection = lit
    return lit


def _room_light(stage):
    """The room's light, as this shot has it (see TOP, GLANCE and FACE_LIGHT): a cold light that
    glances across the lid from low on the left and lights only the lid, so that the frost's
    crystals catch it and the floor round the pod stays black; and a faint cold light from over
    his head that lights only him (see `_lit_too`)."""
    stage.lit(stage.thing("Top"), TOP)
    glance = vaultset._unseen(stage.panel(colour="#dcecff", name="WakeGlance", **GLANCE), glints=False)
    _only(stage, glance, [stage.kept["set"]["lid"]], "WakeGlanceLit")
    face = vaultset._unseen(stage.panel(colour="#b9cfe8", name="WakeFace", **FACE_LIGHT), glints=False)
    stage.kept["face_lit"] = _only(stage, face, [], "WakeFaceLit")


def _lit_too(stage):
    """He is the one thing the faint light over his head lights, whatever frame he is in."""
    lit = stage.kept["face_lit"]
    if stage.pao is not None and stage.pao.name not in lit.objects:
        lit.objects.link(stage.pao)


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
    """Overhead lock-off straight down through the lid (Wake CAMERA), faintest focus creep as frost clears."""
    f = t * 24.0
    cam = dict(CAMERA)
    cam["blur"] = 0.55 - 0.25 * fx.smooth(f, 51, 80)
    return cam


def dress(stage):
    kept = stage.kept["set"]
    for one in kept["dead"]:
        stage.hide(one[""])
    for part in kept["door"].values():
        stage.hide(part)
    for thing in (kept["outside"], kept["blade"], kept["pour"], *kept["tub"], *kept["fog"], *kept["room"].values()):
        stage.hide(thing)
    try:
        vaultset.years_shown(stage)
        vaultset.years(stage, "4,997")
    except Exception:
        pass
    _bring_screen(stage)
    _frost(stage)
    _clear_glass(stage)
    _hoop(stage)
    try:
        stage.scene.cycles.transparent_max_bounces = 16
    except Exception:
        pass
    fog_mat = props._chalky(stage.paint("s049_fogm", "#eef4fa", rough=1.0), "#eef4fa", see=0.5, soft=True)
    stage.kept["fog1"] = _ball(stage, "s049_fog1", (0.0, -2.86, 1.15), (0.16, 0.13, 0.04), fog_mat)
    stage.kept["fog2"] = _ball(stage, "s049_fog2", (0.0, -2.86, 1.17), (0.24, 0.19, 0.05), fog_mat)
    stage.kept["fog1"].scale = stage.kept["fog2"].scale = (0.001, 0.001, 0.001)
    stage.kept["light"] = _readout_light(stage)
    _room_light(stage)
    stage.kept["motes"] = stage.paint("s049_dustm", "#b4c3d2", rough=1.0)
    stage.kept["ytext"] = "4,997"


def act(t):
    """Asleep breathing slow; ear twitch; lids squeeze then snap open f89 (tiny pupils widening); gasp f161."""
    f = t * 24.0
    pose = vaultset._lying(head_tilt=-14.0, head_yaw=6.0)
    breath = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.4 - 1.2)
    pose.update(breath=0.9 * breath, mouth=0.035 + 0.02 * breath, ears=((6.0, 4.0), (6.0, 4.0)))
    pose["ears"] = ((6.0 + 16.0 * mf.bump(f, 15, 14), 4.0), (6.0, 4.0))  # one ear twitches in sleep f15-29
    opens = 89 / 24.0
    squeeze = mf.bump(t, opens - 0.2, 0.22)
    shut = 1.0 - fx.smooth(t, opens - 0.03, 0.03)
    blink = max(mf.bump(f, 100, 6), mf.bump(f, 146, 8))  # one blink after opening, one as pupils widen
    pose["eyes"] = mf.lids(max(shut, blink), 0.0)
    small = fx.smooth(t, opens - 0.03, 0.03)
    wide = fx.smooth(t, opens + 0.17, 0.2)
    pose["pupil"] = 1.0 - 0.45 * small + 0.55 * wide
    ears_up = fx.smooth(t, opens + 0.25, 0.2) + 0.25 * mf.settle(t, opens + 0.45, 3.0, 6.0)
    base_ears = pose["ears"]
    pose["ears"] = tuple((base_ears[i][0] - 16.0 * ears_up, base_ears[i][1] - 12.0 * ears_up) for i in range(2))
    pose["head_nod"] = 2.5 * squeeze - 3.0 * fx.smooth(t, opens, 0.15) + 10.0 * mf.bump(f, 170, 54)  # squeeze, then tries to lift against lid
    gasp = 161 / 24.0
    takes = fx.smooth(t, gasp - 0.04, 0.1)
    pose["mouth"] = max(pose["mouth"], 0.3 * takes)  # small gasp, mouth 0.3, blooming on the glass
    pose["breath"] += 1.4 * takes
    pose["head_nod"] -= 3.0 * takes
    return pose


def tick(stage, t):
    kept = stage.kept["set"]
    f = t * 24.0
    try:
        _lit_too(stage)
    except Exception:
        pass
    # Pod power: whole, stutter-die f51-54, then out (readout outlives it dimly).
    if f < 51:
        pw = 1.0
    elif f < 55:
        pw = (0.35, 0.7, 0.15, 0.04)[int(f) - 51]
    else:
        pw = 0.0
    vaultset.power(stage, pw)
    for (light, _), watts in zip(kept["pod_lights"], POD):
        stage.lit(light, watts * pw)
    stage.glows(kept["rime"], RIME * pw)
    stage.glows(kept["strip"], STRIP * pw)
    stage.lit(kept["pod_lights"][3][0], 0.0)
    vaultset.lamp(stage, 0.0)
    vaultset.door(stage, 0.0)
    vaultset.lid(stage, 0.0)
    vaultset.vapour(stage, -1.0)
    places, sizes = fx.hang(MOTES, 5, (-0.25, -3.1, 1.45), (0.65, -2.6, 2.1), t, speed=0.02, size=(0.003, 0.006))
    stage.motes("s049_motes", places, sizes, material=stage.kept["motes"])
    txt = "4,997" if f < 15 else "4,998" if f < 30 else "4,999" if f < 45 else "5,000"
    if txt != stage.kept.get("ytext"):
        try:
            vaultset.years(stage, txt)
        except Exception:
            pass
        stage.kept["ytext"] = txt
    # Digits flash twice on 5,000 (f45-50), brighter as each count lands, dim ghost after death, black by f299.
    if f >= 45:
        k = f - 45
        glow = 1.7 if k < 2 else 0.08 if k < 3 else 1.7 if k < 5 else 0.08 if k < 6 else (1.0 if f < 60 else DIM)
    else:
        last = 0.0 if f < 15 else 15.0 if f < 30 else 30.0
        glow = 1.0 + 0.5 * math.exp(-(f - last) / 2.0)
    fade = 1.0 - fx.smooth(f, 225, 74)
    stage.glows(kept["text"], 5.0 * glow * fade)
    stage.glows(kept["screen"], 0.15 * min(1.0, max(glow, DIM)) * fade)
    try:
        stage.lit(stage.kept["light"], READOUT * glow * fade)
    except Exception:
        pass
    # The twelve-frame melt f51-62: frost retreats from the middle, wet edge glinting.
    vaultset.frost(stage, 1.0 - (1.0 - CLEAR) * fx.smooth(f, 51, 12))
    try:
        melting = fx.smooth(f, 51, 3) * (1.0 - fx.smooth(f, 58, 6))
        kept["rime"].node_tree.nodes["Melting"].outputs[0].default_value = GLINT * melting
    except Exception:
        pass
    # Breath fog on the inner glass: small patch f30-44, pulses as breath quickens, gasp bloom f165-235.
    s1 = max(0.001, mf.bump(f, 32, 16))
    stage.kept["fog1"].scale = (s1, s1, s1)
    s2 = max(0.001, 0.7 * mf.bump(f, 126, 18), fx.smooth(f, 165, 25) * (1.0 - fx.smooth(f, 230, 50)))
    stage.kept["fog2"].scale = (s2, s2, s2)
