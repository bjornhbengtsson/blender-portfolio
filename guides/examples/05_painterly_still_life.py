"""Painterly still life: loose brush noise in the shading, then a Kuwahara filter in the compositor.

Two steps make it read as paint. Each material shifts hue and value in broad strokes and
bumps the normal, so light breaks up; the anisotropic Kuwahara node then pulls neighbouring
pixels into directional dabs. Objects are lathed from original profiles.

  python 05_painterly_still_life.py --stroke 9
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


def paint(name, dark, light, scale=3.0, accent=None):
    m = mat(name, light, .55)
    t, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    co, mp = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = (1, .28, .5), (.4, .3, .7)
    nz, r = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 5
    nz.inputs["Distortion"].default_value = 1.2
    e = r.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = .36, .62, (*dark, 1), (*light, 1)
    if accent:
        e.new(.68).color = (*accent, 1)
    b = t.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = .55, .12
    for x, y in ((co.outputs["Object"], mp.inputs[0]), (mp.outputs[0], nz.inputs["Vector"]), (nz.outputs[0], r.inputs[0]),
                 (r.outputs[0], p.inputs["Base Color"]), (nz.outputs[0], b.inputs["Height"]), (b.outputs[0], p.inputs["Normal"])):
        t.links.new(x, y)
    return m


def lathe(name, prof, loc, m, squash=0.0):
    n, v = 48, []
    for r, z in prof:
        v += [(r * math.cos(i * math.tau / n) * (1 + squash * math.sin(i * math.tau / n)), r * math.sin(i * math.tau / n), z) for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.shade_smooth()
    o = link(bpy.data.objects.new(name, me), m)
    o.modifiers.new("s", "SUBSURF").render_levels = 2
    o.location = loc
    return o


def paint_filter(s, size):
    g = bpy.data.node_groups.new("paint", "CompositorNodeTree")
    for io in ("INPUT", "OUTPUT"):
        g.interface.new_socket("Image", in_out=io, socket_type="NodeSocketColor")
    rl, k, out = (g.nodes.new(x) for x in ("NodeGroupInput", "CompositorNodeKuwahara", "NodeGroupOutput"))
    k.inputs["Type"].default_value = "Anisotropic"
    for key, v in (("Size", size), ("Uniformity", 4), ("Sharpness", .8), ("Eccentricity", 1.6)):
        k.inputs[key].default_value = v
    g.links.new(rl.outputs["Image"], k.inputs["Image"])
    g.links.new(k.outputs[0], out.inputs[0])
    s.compositor_effects.new("paint").node_group = g          # 5.3 effect stack; 5.0-5.2: s.compositing_node_group


if __name__ == "__main__":
    a = args(stroke=9.0)
    s = scene(a.samples, (.20, .26, .38), .45)
    bottle = [(0, 0), (.62, 0), (.68, .08), (.68, 1.7), (.62, 2.05), (.3, 2.5), (.2, 2.75), (.2, 3.35), (.26, 3.38), (.26, 3.52), (.17, 3.55), (0, 3.5)]
    bowl = [(0, .02), (.5, .02), (.52, .14), (.9, .4), (1.28, .95), (1.36, 1.0), (1.3, .92), (.9, .5), (.4, .3), (0, .28)]
    pear = [(0, 0), (.3, .03), (.56, .3), (.6, .62), (.44, 1.0), (.27, 1.32), (.2, 1.5), (.08, 1.58), (0, 1.58)]
    orange = [(0, 0), (.28, .05), (.52, .3), (.58, .56), (.5, .84), (.26, 1.07), (0, 1.1)]
    lathe("bottle", bottle, (-1.35, .7, 0), paint("glass", (.01, .07, .06), (.04, .22, .16), 1.6, (.25, .5, .3)))
    lathe("bowl", bowl, (.75, .75, 0), paint("glaze", (.03, .08, .3), (.12, .28, .62), 1.8, (.6, .7, .8)))
    fruit = paint("orange", (.6, .10, .01), (.95, .33, .03), 2.2, (1, .62, .2))
    ochre = paint("pear", (.38, .27, .02), (.75, .6, .10), 2.2, (.5, .55, .12))
    lathe("o1", orange, (.42, .65, .42), fruit), lathe("o2", orange, (1.25, .95, .46), fruit)
    lathe("o3", orange, (-.35, -.75, 0), fruit)
    lathe("p1", pear, (.95, -.85, 0), ochre, .06)
    p = lathe("p2", pear, (1.75, -.55, .55), ochre, .05)
    p.rotation_euler = (math.radians(82), 0, math.radians(125))
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(paint("cloth", (.42, .30, .2), (.8, .7, .55), .9, (.95, .9, .8)))
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 5, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(paint("wall", (.05, .09, .12), (.13, .2, .23), .5))
    camera((.2, -11.5, 3.5), (.2, 0, 1.62), 55)
    area((-6, -4, 6.5), (0, 0, .8), 900, 1.8, (1, .86, .66))
    paint_filter(s, a.stroke)
    render(s, a.out)
