"""Compositor finish: bloom, vignette and slight colour fringing on a rocket plume.

The plume is one emissive volume with a formula for its shock diamonds. The finish is three
node groups pushed onto the 5.3 compositor effect stack, so each can be reordered or switched
off. --raw 1 skips the stack, to compare. Illustration only, not a flow solution.

  python 09_compositor_plume.py
"""
import argparse, math, os, sys
import bpy
from mathutils import Matrix, Vector

NAME = os.path.splitext(os.path.basename(__file__))[0]


def args(**extra):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", NAME + ".jpg"))
    p.add_argument("--samples", type=int, default=32)
    for k, v in extra.items():
        p.add_argument("--" + k, type=type(v), default=v)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ([] if bpy.app.binary_path else sys.argv[1:])
    return p.parse_args(argv)

def scene(samples, bg=(.02, .022, .026), strength=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising, s.cycles.seed = "CYCLES", samples, True, 1
    s.render.resolution_x, s.render.resolution_y = 960, 540
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 85
    s.view_settings.view_transform = "AgX"
    s.world = bpy.data.worlds.new("w")
    b = s.world.node_tree.nodes["Background"].inputs
    b[0].default_value, b[1].default_value = (*bg, 1), strength
    return s

def mat(name, color, rough=.4, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    p = m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = (*color, 1)
    p["Roughness"].default_value, p["Metallic"].default_value = rough, metal
    p["Emission Color"].default_value, p["Emission Strength"].default_value = (*color, 1), emit
    return m

def link(o, m=None):
    bpy.context.collection.objects.link(o)
    if m:
        o.data.materials.append(m)
    return o

def aim(o, eye, target):
    o.location = eye
    o.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()

def camera(eye, target, lens=50, fstop=None):
    c = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")))
    aim(c, eye, target)
    c.data.lens = lens
    if fstop:
        c.data.dof.use_dof, c.data.dof.aperture_fstop = True, fstop
        c.data.dof.focus_distance = (Vector(target) - Vector(eye)).length
    bpy.context.scene.camera = c

def area(eye, target, power, size, color=(1, 1, 1)):
    d = bpy.data.lights.new("area", "AREA")
    d.energy, d.size, d.color = power, size, color
    aim(link(bpy.data.objects.new("area", d)), eye, target)

def render(s, out):
    s.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)


def plume_material():
    m = bpy.data.materials.new("plume")
    t = m.node_tree
    t.nodes.clear()
    N, L = t.nodes.new, t.links.new

    def f(op, *v):
        n = N("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate(v):
            L(x, n.inputs[i]) if isinstance(x, bpy.types.NodeSocket) else setattr(n.inputs[i], "default_value", x)
        return n.outputs[0]

    def gauss(r, width, sharp):
        return f("EXPONENT", f("MULTIPLY", f("POWER", f("DIVIDE", r, width), 2.0), -sharp))

    xyz = N("ShaderNodeSeparateXYZ")
    L(N("ShaderNodeTexCoord").outputs["Object"], xyz.inputs[0])
    x, y, z = xyz.outputs                                      # nozzle exit at x = 0, flow along +x
    r = f("SQRT", f("ADD", f("MULTIPLY", y, y), f("MULTIPLY", z, z)))
    cell = f("ABSOLUTE", f("COSINE", f("MULTIPLY", x, 2.35)))    # shock-cell pattern
    fade = f("EXPONENT", f("MULTIPLY", x, -.30))
    core = f("MULTIPLY", gauss(r, f("ADD", .13, f("MULTIPLY", cell, .19)), 2.2), fade)
    disc = f("MULTIPLY", gauss(r, .10, 1.0), f("POWER", f("SUBTRACT", 1.0, cell), 5.0))
    sheath = f("MULTIPLY", gauss(r, f("ADD", .36, f("MULTIPLY", x, .035)), 2.6), fade)
    out, prev = N("ShaderNodeOutputMaterial"), None
    for strength, gain, color in ((core, 3.0, (1, .20, .02)), (disc, 15.0, (1, .55, .2)), (sheath, .9, (.16, .14, 1))):
        e = N("ShaderNodeEmission")
        e.inputs[0].default_value = (*color, 1)
        L(f("MULTIPLY", strength, gain), e.inputs[1])
        if prev:
            add = N("ShaderNodeAddShader")
            L(prev, add.inputs[0]), L(e.outputs[0], add.inputs[1])
        prev = add.outputs[0] if prev else e.outputs[0]
    L(prev, out.inputs["Volume"])
    return m


def effect(s, name, build):
    """One node group = one entry on the stack. build(node, image) returns the result socket."""
    g = bpy.data.node_groups.new(name, "CompositorNodeTree")
    for io in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Image", in_out=io, socket_type="NodeSocketColor")

    def node(kind, **inputs):
        n = g.nodes.new(kind)
        for k, v in inputs.items():
            i = n.inputs[k.replace("_", " ")]
            g.links.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, "default_value", v)
        return n

    g.links.new(build(node, node("NodeGroupInput").outputs[0]), node("NodeGroupOutput").inputs[0])
    s.compositor_effects.new(name).node_group = g


def bloom(node, image):
    return node("CompositorNodeGlare", Image=image, Type="Bloom", Threshold=1.2, Strength=.55, Size=.62).outputs["Image"]


def vignette(node, image):
    mask = node("CompositorNodeEllipseMask", Size=(.95, .80))
    soft = node("CompositorNodeBlur", Image=mask.outputs[0], Size=(190, 150))
    keep = node("ShaderNodeMapRange", Value=soft.outputs[0], To_Min=.28, To_Max=1.0)
    mult = node("ShaderNodeMix")
    mult.data_type, mult.blend_type, mult.inputs[0].default_value = "RGBA", "MULTIPLY", 1
    for i, src in zip([i for i in mult.inputs if i.type == "RGBA"], (image, keep.outputs[0])):
        mult.id_data.links.new(src, i)
    return next(o for o in mult.outputs if o.type == "RGBA")


def fringe(node, image):
    return node("CompositorNodeLensdist", Image=image, Dispersion=.018, Fit=True).outputs[0]


if __name__ == "__main__":
    a = args(raw=0)
    s = scene(a.samples, (.010, .013, .02), 1)
    prof = [(-1.95, .30), (-1.45, .30), (-1.22, .17), (-1.0, .16), (-.7, .29), (-.35, .40), (0, .47), (0, .44), (-.35, .37), (-.7, .26), (-1.0, .13)]
    n = 96
    v = [(x, r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n)) for x, r in prof for i in range(n)]
    f = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new("nozzle")
    me.from_pydata(v, [], f)
    me.shade_smooth()
    steel = mat("steel", (.42, .40, .40), .28, 1)
    link(bpy.data.objects.new("nozzle", me), steel)
    for x, r, d in ((-1.95, .42, .12), (-1.45, .36, .08), (-2.6, .30, 1.2)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=96, location=(x, 0, 0), rotation=(0, math.pi / 2, 0))
        bpy.context.object.modifiers.new("b", "BEVEL").width = .015
        bpy.context.object.data.materials.append(steel)
    bpy.ops.mesh.primitive_cube_add(size=1)
    c = bpy.context.object
    c.data.transform(Matrix.Translation((4, 0, 0)) @ Matrix.Diagonal((8, 1.7, 1.7, 1)))
    c.data.materials.append(plume_material())
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -1.25))
    bpy.context.object.data.materials.append(mat("pad", (.09, .09, .095), .6))
    camera((.4, -9.0, 1.2), (.95, 0, -.1), 42)
    area((-4, -3, 4), (-1, 0, 0), 190, 1.5, (.6, .75, 1))
    area((-3, 4, 2), (-1, 0, 0), 160, 1.5, (.7, .8, 1))
    if not a.raw:
        for name, build in (("bloom", bloom), ("vignette", vignette), ("fringe", fringe)):
            effect(s, name, build)
    render(s, a.out)
