"""Procedural circuit-board material: traces, vias and solder mask from shader maths only.

No image textures. Each grid cell draws a random number and routes a 45 degree or straight
trace pair to its neighbours (a Truchet tile), so copper joins up at the cell edges.
The same masks drive colour, metalness and bump. It is a look, not a real layout.

  python 07_pcb_material.py --cells 34
"""
import argparse, os, sys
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


class Graph:
    """Tiny helper so shader maths reads like maths."""
    def __init__(self, tree):
        self.t = tree

    def node(self, kind, *inputs, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for i, v in enumerate(inputs):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            elif v is not None:
                n.inputs[i].default_value = v
        return n

    def m(self, op, *v):
        return self.node("ShaderNodeMath", *v, operation=op).outputs[0]

    def v(self, op, *v):
        return self.node("ShaderNodeVectorMath", *v, operation=op)

    def band(self, dist, width):                              # 1 inside the width, soft edge
        return self.node("ShaderNodeMapRange", dist, width, width + .025, 1.0, 0.0).outputs[0]

    def mix(self, k, a, b):
        n = self.node("ShaderNodeMix", k, data_type="RGBA")
        for s_, v in zip([i for i in n.inputs if i.type == "RGBA"], (a, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, s_)
            else:
                s_.default_value = (*v, 1)
        return next(o for o in n.outputs if o.type == "RGBA")


def pcb_material(cells):
    m = mat("pcb", (0, .1, .05), .3)
    g = Graph(m.node_tree)
    p = m.node_tree.nodes["Principled BSDF"]
    pos = g.v("MULTIPLY", g.node("ShaderNodeTexCoord").outputs["UV"], (cells, cells, 0)).outputs[0]
    cell = g.v("FLOOR", pos).outputs[0]
    f = g.node("ShaderNodeSeparateXYZ", g.v("FRACTION", pos).outputs[0])
    x, y = f.outputs[0], f.outputs[1]
    rnd = g.node("ShaderNodeTexWhiteNoise", cell, noise_dimensions="2D")
    r, r2 = rnd.outputs["Value"], g.node("ShaderNodeSeparateColor", rnd.outputs["Color"]).outputs[1]
    xy = g.m("ADD", g.m("ABSOLUTE", g.m("SUBTRACT", x, g.m("GREATER_THAN", r, .5))), y)      # mirror half of the cells
    diag = g.m("MULTIPLY", g.m("MINIMUM", g.m("ABSOLUTE", g.m("SUBTRACT", xy, .5)), g.m("ABSOLUTE", g.m("SUBTRACT", xy, 1.5))), .7071)
    straight = g.m("MINIMUM", g.m("ABSOLUTE", g.m("SUBTRACT", x, .5)), g.m("ABSOLUTE", g.m("SUBTRACT", y, .5)))
    zone = g.m("GREATER_THAN", g.node("ShaderNodeTexNoise", cell, None, .13, 1.0, noise_dimensions="2D").outputs[0], .56)
    d = g.m("ADD", g.m("MULTIPLY", zone, straight), g.m("MULTIPLY", g.m("SUBTRACT", 1.0, zone), diag))
    trace = g.band(d, .085)
    radius = g.v("DISTANCE", g.node("ShaderNodeCombineXYZ", x, y).outputs[0], (.5, .5, 0)).outputs["Value"]
    has_via = g.m("GREATER_THAN", r2, .86)
    pad, hole = g.m("MULTIPLY", has_via, g.band(radius, .27)), g.m("MULTIPLY", has_via, g.band(radius, .12))
    mask = g.mix(trace, (.002, .045, .028), (.006, .17, .085))
    color = g.mix(hole, g.mix(pad, mask, (.95, .58, .2)), (.004, .004, .004))
    weave = g.node("ShaderNodeTexNoise", pos, None, 9.0, 2.0).outputs[0]
    height = g.m("ADD", g.m("MAXIMUM", trace, g.m("MULTIPLY", pad, 1.3)), g.m("ADD", g.m("MULTIPLY", hole, -2.5), g.m("MULTIPLY", weave, .06)))
    bump = g.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .5, .02
    for a_, b_ in ((height, bump.inputs["Height"]), (bump.outputs[0], p.inputs["Normal"]), (color, p.inputs["Base Color"]),
                   (g.m("MULTIPLY", pad, g.m("SUBTRACT", 1.0, hole)), p.inputs["Metallic"])):
        m.node_tree.links.new(a_, b_)
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = .5, .12
    return m


if __name__ == "__main__":
    a = args(cells=34.0)
    s = scene(a.samples, (.06, .075, .10), .7)
    bpy.ops.mesh.primitive_plane_add(size=9)
    bpy.context.object.data.materials.append(pcb_material(a.cells))
    camera((-1.4, -5.6, 2.5), (.05, -.7, 0), 62, .55)
    area((-4, 5, 3.2), (0, 0, 0), 520, 2.5, (.8, .9, 1))
    area((5, 1, 2.6), (0, -.5, 0), 260, 1.2, (1, .8, .55))
    render(s, a.out)
