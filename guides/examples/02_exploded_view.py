"""Exploded view driven by the object hierarchy, not by hand-placed keyframes.

Every part is parented to one root and carries two custom properties: the direction it
leaves in and its order. explode(root, t) reads them, so the same function works for a still,
a scrub or an animation (--frames 48 writes a PNG sequence). The module is original geometry.

  python 02_exploded_view.py --t 1.0
"""
import argparse, math, os, random, sys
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


def box(name, size, loc, m, parent, away=(0, 0, 0), order=0.0, bevel=.03):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name, o.parent = name, parent
    o.data.transform(Matrix.Diagonal((*size, 1)))
    b = o.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = bevel, 3
    o.data.materials.append(m)
    return tag(o, loc, away, order)


def tag(o, loc, away, order):
    o.location = o["home"] = loc
    o["away"], o["order"] = away, order
    return o


def cut(o, size, loc):
    """Boolean pocket."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    c = bpy.context.object
    c.scale, c.hide_render, c.parent = size, True, o
    m = o.modifiers.new("pocket", "BOOLEAN")
    m.object, m.solver = c, "EXACT"
    o.modifiers.move(len(o.modifiers) - 1, 0)


def screw(x, y, m, root):
    bpy.ops.mesh.primitive_cylinder_add(radius=.13, depth=.12, vertices=32)
    head = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(radius=.065, depth=1.0, vertices=24, location=(0, 0, -.5))
    shank = bpy.context.object
    head.data.materials.append(m), shank.data.materials.append(m)
    head.parent, shank.parent = root, head
    tag(head, (x, y, 1.02), (0, 0, 3.1), .0)


def explode(root, t):
    """t = 0 assembled, 1 fully apart. Parts with a lower order leave first."""
    for o in root.children:
        k = min(max((t * 1.6 - o["order"] * .6), 0), 1)
        k = k * k * (3 - 2 * k)
        o.location = Vector(o["home"]) + Vector(o["away"]) * k


def module():
    root = link(bpy.data.objects.new("module", None))
    alu, dark = mat("anodised", (.62, .64, .67), .32, .9), mat("chip", (.012, .013, .015), .38)
    green, gold = mat("mask", (.008, .10, .055), .3), mat("gold", (.95, .6, .2), .25, 1)
    orange, steel = mat("gasket", (.9, .2, .03), .5), mat("steel", (.55, .55, .57), .22, 1)
    base = box("base", (4.2, 3, .8), (0, 0, 0), alu, root, (0, 0, -1.3), .9, .09)
    cut(base, (3.6, 2.4, .7), (0, 0, .2))
    lid = box("lid", (4.2, 3, .22), (0, 0, .85), alu, root, (0, 0, 2.35), .2, .07)
    cut(lid, (1.5, 1.1, .3), (-.6, 0, .12))
    seal = box("seal", (3.95, 2.75, .08), (0, 0, .7), orange, root, (0, 0, 1.45), .45, .02)
    cut(seal, (3.55, 2.35, .4), (0, 0, 0))
    pcb = box("pcb", (3.5, 2.3, .1), (0, 0, .3), green, root, (0, 0, .1), .7, .015)
    for x, y, w, h, z in ((-.6, 0, .95, .95, .14), (.75, .5, .5, .5, .12), (.75, -.4, .6, .4, .16), (1.35, .5, .3, .4, .1)):
        box("ic", (w, h, z), (x, y, .35 + z / 2), dark, root, (0, 0, .62), .6, .015)
        for i in range(int(w / .1)):                                   # pads the package lands on
            for side in (-1, 1):
                p = box("pad", (.045, .1, .012), (x - w / 2 + .07 + i * .1, y + side * (h / 2 + .02), .055), gold, pcb, bevel=.002)
                p.location = p["home"]
    for i in range(9):
        box("pin", (.09, .3, .05), (-1.2 + i * .3, -.98, .06), gold, pcb, bevel=.005)
    random.seed(4)
    for i in range(26):
        x, y = random.uniform(-1.6, 1.6), random.choice((.85, -.72, .98))
        box("passive", (.12, .06, .05), (x, y, .07), random.choice((dark, steel)), pcb, bevel=.008)
    for x in (-1.93, 1.93):
        for y in (-1.33, 1.33):
            screw(x, y, steel, root)
    return root


if __name__ == "__main__":
    a = args(t=1.0, frames=0)
    s = scene(a.samples, (.30, .33, .38), .55)
    root = module()
    root.rotation_euler = (0, 0, math.radians(28))
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -2.2))
    bpy.context.object.data.materials.append(mat("floor", (.55, .56, .58), .7))
    camera((0, -19, 6.4), (0, 0, 1.2), 46, 2.4)
    area((-6, -5, 9), (0, 0, 1), 750, 4)
    area((7, 3, 4), (0, 0, 1), 450, 3, (1, .85, .7))
    if a.frames:
        s.render.image_settings.file_format = "PNG"
        for f in range(a.frames):
            explode(root, a.t * f / max(a.frames - 1, 1))
            render(s, f"{os.path.splitext(a.out)[0]}_{f:04d}.png")
    else:
        explode(root, a.t)
        render(s, a.out)
