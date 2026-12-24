"""Blueprint sheet: one quadcopter model, three orthographic views, drawn by Freestyle.

Freestyle finds silhouettes, borders and creases and strokes them over a flat blue fill.
It runs on the CPU, so it works with no display. Views are copies of the same parts rotated
in front of one orthographic camera; the dimension comes from the model.

  python 06_blueprint_drone.py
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

def render(s, out):
    s.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)


BLUE, INK = (.012, .055, .16), (.72, .86, 1)


def flat(name, color):
    m = bpy.data.materials.new(name)
    t = m.node_tree
    t.nodes.clear()
    e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (*color, 1)
    t.links.new(e.outputs[0], o.inputs[0])
    return m


def drone(m):
    """Return the parts of an original X-frame quadcopter. Units: decimetres, +Z up."""
    parts, ops = [], bpy.ops.mesh

    def keep(bevel=0.0):
        o = bpy.context.object
        bpy.ops.object.transform_apply(location=False)
        if bevel:
            b = o.modifiers.new("b", "BEVEL")
            b.width, b.segments = bevel, 1
        o.data.materials.append(m)
        parts.append(o)

    for z, sx, sy, h in ((0, 1.1, 1.5, .08), (.32, .95, 1.3, .06), (.5, .5, .95, .28)):
        ops.primitive_cube_add(size=1, location=(0, 0, z), scale=(sx, sy, h))
        keep(.05)
    ops.primitive_cylinder_add(radius=.13, depth=.2, vertices=24, location=(0, -.78, .16), rotation=(math.pi / 2, 0, 0))
    keep()
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s_ = math.cos(a), math.sin(a)
        ops.primitive_cube_add(size=1, location=(c * .95, s_ * .95, .02), rotation=(0, 0, a), scale=(1.75, .17, .1))
        keep()
        x, y = c * 1.75, s_ * 1.75
        for r, d, z in ((.2, .26, .16), (.07, .12, .35), (.05, .62, -.28)):
            ops.primitive_cylinder_add(radius=r, depth=d, vertices=32, location=(x, y, z))
            keep()
        for k in (0, math.pi):
            b = a + .9 + k
            ops.primitive_cube_add(size=1, location=(x + math.cos(b) * .46, y + math.sin(b) * .46, .38),
                                   rotation=(.12, 0, b), scale=(.92, .13, .02))
            keep()
    return parts


def place(parts, yaw, tilt, at, scale):
    M = Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(scale, 4)
    for p in parts:
        link(p.copy()).matrix_world = M @ p.matrix_world


def text(body, at, m, size=.2, align="CENTER"):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.align_x = body, size, align
    link(bpy.data.objects.new("t", c), m).location = (*at, 3)


def line(p, q, m, w=.012, z=3):
    p, q = Vector(p), Vector(q)
    n = Vector((p.y - q.y, q.x - p.x)).normalized() * w
    me = bpy.data.meshes.new("line")
    me.from_pydata([(*v, z) for v in (p + n, p - n, q - n, q + n)], [], [(0, 1, 2, 3)])
    link(bpy.data.objects.new("line", me), m)


if __name__ == "__main__":
    a = args()
    s = scene(min(a.samples, 8), BLUE)
    s.view_settings.view_transform, s.cycles.use_denoising = "Standard", False
    fill, ink, faint = flat("fill", (.018, .075, .21)), flat("ink", INK), flat("faint", (.022, .085, .22))
    parts = drone(fill)
    bpy.context.view_layer.update()
    place(parts, 0, 0, (-3.9, .75, 0), 1.0)                       # top
    place(parts, 0, -math.pi / 2, (-3.9, -2.75, 0), 1.0)          # front
    place(parts, math.radians(28), -math.radians(58), (2.75, .55, 0), 1.75)
    for p in parts:
        bpy.data.objects.remove(p)
    for i in range(-16, 17):                                    # sheet grid behind the parts
        line((i * .5, -4.5), (i * .5, 4.5), faint, .004, -12)
        line((-8, i * .5), (8, i * .5), faint, .004, -12)
    span = 2 * 1.75 * math.cos(math.pi / 4)
    x0, x1 = -3.9 - span / 2, -3.9 + span / 2
    line((x0, 3.2), (x1, 3.2), ink)
    for x in (x0, x1):
        line((x, 3.08), (x, 3.32), ink)
    text(f"{span * 100:.0f} mm motor to motor", (-3.9, 3.35), ink, .17)
    text("TOP", (-6.9, .7), ink), text("FRONT", (-6.9, -2.8), ink)
    text("QUADCOPTER, X FRAME", (7.35, -3.55), ink, .3, "RIGHT")
    text("concept drawing, one unit = 100 mm", (7.35, -3.9), ink, .17, "RIGHT")
    corners = [(-7.7, -4.2), (7.7, -4.2), (7.7, 4.2), (-7.7, 4.2)]
    for p, q in zip(corners, corners[1:] + corners[:1]):
        line(p, q, ink, .015)
    s.render.use_freestyle = True
    fs = s.view_layers[0].freestyle_settings
    fs.crease_angle = math.radians(140)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("ink")
    ls.linestyle = ls.linestyle or bpy.data.linestyles.new("ink")
    ls.linestyle.color, ls.linestyle.thickness = INK, 1.5
    ls.select_by_collection, ls.collection = True, bpy.data.collections.new("drawn")
    for o in s.objects:
        if o.type == "MESH" and not o.name.startswith("line"):
            ls.collection.objects.link(o)
    camera((0, 0, 20), (0, 0, 0))
    s.camera.data.type, s.camera.data.ortho_scale = "ORTHO", 16
    render(s, a.out)
