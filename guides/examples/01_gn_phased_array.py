"""Geometry nodes built entirely from Python: a steered phased-array antenna tile.

One node group makes a grid, computes each element's phase for a chosen beam angle,
lifts the element by that phase and instances a patch on it. The phase is stored as an
instance attribute, so one material colours all of them. Geometry and data are synthetic.

  python 01_gn_phased_array.py --az 35 --el 20 --n 22
"""
import argparse, math, os, sys
import bpy
from mathutils import Vector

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


def build_group(patch, n, pitch, kx, ky):
    g = bpy.data.node_groups.new("phased_array", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    kvec = g.interface.new_socket("Beam", in_out="INPUT", socket_type="NodeSocketVector")
    kvec.default_value = (kx, ky, 0)
    N, L = g.nodes.new, g.links.new

    def node(kind, inputs=(), **props):
        x = N(kind)
        for k, v in props.items():
            setattr(x, k, v)
        for i, v in inputs:
            L(v, x.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(x.inputs[i], "default_value", v)
        return x

    size = pitch * (n - 1)
    grid = node("GeometryNodeMeshGrid", [("Size X", size), ("Size Y", size), ("Vertices X", n), ("Vertices Y", n)])
    pos = node("GeometryNodeInputPosition")
    beam = node("NodeGroupInput")
    dot = node("ShaderNodeVectorMath", [(0, pos.outputs[0]), (1, beam.outputs[0])], operation="DOT_PRODUCT")
    phase = node("ShaderNodeMath", [(0, dot.outputs["Value"])], operation="FRACT")            # phase in turns, 0..1
    lift = node("ShaderNodeCombineXYZ", [("Z", node("ShaderNodeMath", [(0, phase.outputs[0]), (1, .55)],
                                                    operation="MULTIPLY").outputs[0])])
    move = node("GeometryNodeSetPosition", [("Geometry", grid.outputs[0]), ("Offset", lift.outputs[0])])
    info = node("GeometryNodeObjectInfo", [("Object", patch), ("As Instance", True)])
    inst = node("GeometryNodeInstanceOnPoints", [("Points", move.outputs[0]), ("Instance", info.outputs["Geometry"])])
    store = node("GeometryNodeStoreNamedAttribute", [("Geometry", inst.outputs[0]), ("Name", "phase")],
                 data_type="FLOAT", domain="INSTANCE")
    # fields are evaluated where they are used: capture on the points, then store on the instances
    cap = node("GeometryNodeCaptureAttribute", [("Geometry", move.outputs[0])], domain="POINT")
    cap.capture_items.new("FLOAT", "phase")
    L(phase.outputs[0], cap.inputs["phase"])
    L(cap.outputs["Geometry"], inst.inputs["Points"])
    L(cap.outputs["phase"], store.inputs["Value"])
    L(store.outputs[0], node("NodeGroupOutput").inputs[0])
    return g


def phase_material():
    m = mat("element", (1, 1, 1), .28, .55)
    t = m.node_tree
    a = t.nodes.new("ShaderNodeAttribute")
    a.attribute_type, a.attribute_name = "INSTANCER", "phase"
    r = t.nodes.new("ShaderNodeValToRGB").color_ramp
    r.elements[0].color, r.elements[1].color = (.012, .05, .16, 1), (1, .42, .06, 1)
    e = r.elements.new(.55)
    e.color = (.05, .38, .48, 1)
    ramp = t.nodes[-1]
    t.links.new(a.outputs["Fac"], ramp.inputs[0])
    t.links.new(ramp.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


if __name__ == "__main__":
    a = args(az=35.0, el=20.0, n=22)
    s = scene(a.samples, (.05, .06, .08), .6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.3, depth=1.1, location=(0, 0, -50))
    patch = bpy.context.object
    b = patch.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = .045, 3
    patch.data.materials.append(phase_material())
    d, az, el = .16, math.radians(a.az), math.radians(a.el)      # cycles of phase per element at end-fire
    k = Vector((math.cos(az), math.sin(az))) * d * math.cos(el) / .62
    host = link(bpy.data.objects.new("array", bpy.data.meshes.new("array")))
    host.modifiers.new("array", "NODES").node_group = build_group(patch, a.n, .62, k.x, k.y)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.6))
    bpy.context.object.data.materials.append(mat("floor", (.02, .022, .027), .5))
    camera((10.5, -12.5, 8.8), (.3, .1, -.3), 58, 1.2)
    area((-9, 4, 9), (0, 0, 0), 1500, 5, (.75, .86, 1))
    area((9, 6, 5), (0, 0, 0), 900, 3, (1, .8, .6))
    render(s, a.out)
