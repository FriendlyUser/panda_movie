"""The Earth valley (Act I): the last green valley under an ochre sky, quietly failing.

    valley_terrain.py   the ground itself: bowl, rim, stream channel, water ribbon, and
                        where the bamboo, logs and rocks stand (ground(x, y) for feet)
    earth_valley.sculta the living bamboo clumps, fallen dead trunks, lip rocks (prototypes)

Built to NEON's tour ruling: one continuous terrain mesh with vertex colours (rich
green bowl to ochre rim, wet mud in the carved stream bed), a directional sun with
long parallel shadows, soft sky fill, and air that starts further out so the grove
keeps its Act I saturation. Mist, dust sheets and the skittering leaf are per-shot
dressing (fx), as the act scripts describe them.
"""
import math

from kit import sets

from .. import sky, world
from . import valley_terrain as terrain


def _soften(things, sharp=55.0):
    """Makes round things look round (as dome.py): joins Sculta's split corners and
    shades smooth across every edge but those sharper than sharp degrees."""
    import bmesh
    for thing in things:
        me = thing.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        for edge in bm.edges:
            edge.smooth = not edge.is_manifold or edge.calc_face_angle(0.0) < math.radians(sharp)
        for face in bm.faces:
            face.smooth = True
        bm.to_mesh(me)
        bm.free()
        if "custom_normal" in me.attributes:
            me.attributes.remove(me.attributes["custom_normal"])


def _lay(stage, protos, laid, name):
    """Copies of the protos (by kind, the fourth element of each laid entry) at their
    places, sized and turned. The protos themselves are hidden."""
    out = []
    for proto in protos:
        proto.rotation_mode = "XYZ"          # Sculta things come turned by quaternions
    for n, (at, size, turn, kind) in enumerate(laid):
        out.append(stage.copy(protos[int(kind)], at=tuple(float(v) for v in at),
                              turn=tuple(float(v) for v in turn), size=size, name="%s_%d" % (name, n)))
    for proto in protos:
        proto.hide_render = proto.hide_viewport = True   # copies keep their own visibility
    return out


def _ground_material(stage):
    """The floor material: vertex colours broken by a large patch drift and a fine
    grain (NEON tour ruling), with bump from the grain so close ground has tooth."""
    m = stage.paint("valley_ground", "#f5efe4", rough=1.0)
    tree = m.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    link = tree.links.new
    vc = tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    where = tree.nodes.new("ShaderNodeTexCoord")
    drift = tree.nodes.new("ShaderNodeTexNoise")
    drift.inputs["Scale"].default_value = 0.35
    drift.inputs["Detail"].default_value = 3.0
    link(where.outputs["Object"], drift.inputs["Vector"])
    patches = tree.nodes.new("ShaderNodeMapRange")
    patches.inputs["From Min"].default_value, patches.inputs["From Max"].default_value = 0.45, 0.62
    patches.inputs["To Min"].default_value, patches.inputs["To Max"].default_value = 0.82, 1.0
    link(drift.outputs["Fac"], patches.inputs["Value"])
    times = tree.nodes.new("ShaderNodeMix")
    times.data_type, times.blend_type = "RGBA", "MULTIPLY"
    times.inputs["Factor"].default_value = 1.0
    link(vc.outputs["Color"], times.inputs["A"])
    link(patches.outputs["Result"], times.inputs["B"])
    grain = tree.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 9.0
    grain.inputs["Detail"].default_value = 6.0
    link(where.outputs["Object"], grain.inputs["Vector"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.3
    bump.inputs["Distance"].default_value = 0.08
    link(grain.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], bsdf.inputs["Normal"])
    link(times.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def build(stage):
    shapes = stage.bring(sets.made("pao_feature/sets/earth_valley.sculta"), name="earth_valley")
    _soften([shapes[k] for k in ("clump_culms", "clump_blades", "fallen_log")])
    _soften([shapes[k] for k in ("rock_a", "rock_b", "rock_c")], sharp=38.0)
    corners, triangles, colours = terrain.mesh()
    floor = stage.shape("valley_floor", corners, triangles, colours=colours, material=_ground_material(stage))
    wc, wt = terrain.water()
    water = stage.shape("valley_water", wc, wt,
                        material=stage.paint("valley_stream", "#2c3f39", rough=0.05))
    stage.mottle("valley_stream", "#3e544c", scale=6.0, detail=4, bump=0.03, sharp=0.3)
    places = terrain.clumps()
    culms = _lay(stage, [shapes["clump_culms"]], places, "bamboo")
    blades = _lay(stage, [shapes["clump_blades"]], places, "leaves")
    logs = _lay(stage, [shapes["fallen_log"]], terrain.logs(), "log")
    rocks = _lay(stage, [shapes["rock_a"], shapes["rock_b"], shapes["rock_c"]], terrain.rocks(), "liprock")

    stage.paint("valley_bamboo", "#4a7a44", rough=0.6)
    stage.mottle("valley_bamboo", "#6d8a4a", scale=3.0, detail=4, bump=0.05, stretch=(1, 1, 6), sharp=0.45)
    stage.paint("valley_leaf", "#5da34e", rough=0.7)
    stage.mottle("valley_leaf", "#8aa844", scale=4.0, detail=4, sharp=0.4)
    stage.paint("valley_bark", world.BARK, rough=1.0)
    stage.mottle("valley_bark", "#3a2d20", scale=2.0, detail=5, bump=0.3, stretch=(6, 1, 1), sharp=0.5)
    stage.paint("valley_rock", "#6f6e68", rough=1.0)
    stage.mottle("valley_rock", "#57554f", scale=2.5, detail=5, bump=0.55, sharp=0.5)

    # Light: a low directional sun (long parallel shadows), a soft warm sky fill,
    # and the ochre sky kept as backdrop only so shadow sides keep depth.
    stage.sun(at=tuple(100.0 * v for v in sky.way(-115.0, 18.0)), strength=4.2,
              colour=world.SUNLIGHT, soft=1.5, name="Sun")
    stage.sun(at=(0.15, -0.25, 1.0), strength=0.5, colour="#e8d9b8", soft=120.0, name="Skyfill")
    stage.sky("#caa26e", 0.55, lights=False)
    stage.air("#b98f5e", start=16.0, depth=70.0, thick=0.75)
    stage.bloom(0.3)
    return dict(shapes=shapes, floor=floor, water=water, culms=culms, blades=blades, logs=logs, rocks=rocks)


VIEWS = {
    "ridge": dict(at=(11, -18, terrain.ground(11, -18) + 2.2), look=(-4, 6, 0.8), lens=24),
    "grove": dict(at=(-4, -7, 1.8), look=(-3.4, 2, 1.2), lens=35,
                  pao=dict(at=(-3.4, -1.5, terrain.ground(-3.4, -1.5)), heading=15.0)),
    "stream": dict(at=(3, -3, 1.2), look=(1, 3, 0.3), lens=40),
}
