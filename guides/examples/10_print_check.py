"""3D-print check: find what a slicer would choke on, and mark it on the part.

check() uses bmesh to count open edges, edges shared by more than two faces, flipped normals,
zero-area faces and loose vertices, and reports size, volume and overhang area.
The left bracket is sound; the right one is the same part with three faults added on purpose.

  python 10_print_check.py --stl /tmp/bracket.stl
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


import bmesh
import json


def prism(name, pts, y0, y1):
    """Extrude a closed (x, z) outline along y."""
    bm = bmesh.new()
    a_, b_ = ([bm.verts.new((x, y, z)) for x, z in pts] for y in (y0, y1))
    bm.faces.new(a_), bm.faces.new(b_[::-1])
    for i in range(len(pts)):
        k = (i + 1) % len(pts)
        bm.faces.new((a_[i], b_[i], b_[k], a_[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    return link(bpy.data.objects.new(name, me))


def boolean(o, cutter, operation):
    m = o.modifiers.new("b", "BOOLEAN")
    m.object, m.operation, m.solver = cutter, operation, "EXACT"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter)


def bracket():
    """L bracket with a gusset and four 6.6 mm holes. Units: millimetres."""
    o = prism("bracket", [(0, 0), (60, 0), (60, 6), (6, 6), (6, 50), (0, 50)], 0, 40)
    boolean(o, prism("gusset", [(4, 4), (32, 4), (32, 6), (6, 32), (4, 32)], 17.5, 22.5), "UNION")
    for y in (10, 30):
        for loc, rot in (((48, y, 3), (0, 0, 0)), ((3, y, 40), (0, math.pi / 2, 0))):
            bpy.ops.mesh.primitive_cylinder_add(radius=3.3, depth=14, vertices=48, location=loc, rotation=rot)
            boolean(o, bpy.context.object, "DIFFERENCE")
    return o


def check(me, overhang=45):
    """Return (report dict, faulty edges as coordinate pairs)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    n = {e: len(e.link_faces) for e in bm.edges}
    open_, multi = [e for e in n if n[e] == 1], [e for e in n if n[e] > 2]
    flipped = [e for e in n if n[e] == 2 and not e.is_contiguous]
    size = [max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(3)]
    floor, limit = min(v.co.z for v in bm.verts) + .01, -math.cos(math.radians(overhang)) - 1e-4
    steep = sum(f.calc_area() for f in bm.faces if f.normal.z < limit and f.calc_center_median().z > floor)
    faults = {"open_edges": len(open_), "multi_face_edges": len(multi), "flipped_edges": len(flipped),
              "zero_area_faces": sum(f.calc_area() < 1e-6 for f in bm.faces), "loose_verts": sum(not v.link_edges for v in bm.verts)}
    rep = {"clean": not any(faults.values()), **faults, "size_mm": [round(x, 1) for x in size],
           "volume_cm3": round(bm.calc_volume() / 1000, 2), "overhang_mm2": round(steep, 1)}
    marks = [[tuple(v.co) for v in e.verts] for e in open_ + multi + flipped]
    bm.free()
    return rep, marks


def damage(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    big = sorted(bm.faces, key=lambda f: -f.calc_area())
    end, side = next(f for f in big if f.normal.x > .99), next(f for f in big if f.normal.y < -.99)
    side.normal_flip()                                         # fault 1: one face points inwards
    bmesh.ops.delete(bm, geom=[end], context="FACES_ONLY")       # fault 2: a hole
    top = max((e for e in bm.edges if len(e.link_faces) == 2), key=lambda e: sum(v.co.z for v in e.verts) + e.calc_length() * .01)
    a_, b_ = top.verts                                         # fault 3: a stray sheet
    bm.faces.new((a_, b_, *(bm.verts.new(v.co + Vector((0, 0, 14))) for v in (b_, a_))))
    bm.to_mesh(me)


if __name__ == "__main__":
    a = args(stl="")
    s = scene(a.samples, (.42, .46, .52), .55)
    good = bracket()
    bad = link(bpy.data.objects.new("damaged", good.data.copy()))
    damage(bad.data)
    if a.stl:
        bpy.ops.object.select_all(action="DESELECT")
        good.select_set(True)
        bpy.ops.wm.stl_export(filepath=a.stl, export_selected_objects=True)
    red = mat("fault", (1, .02, .0), .4, 0, .9)
    for o, x, color in ((good, -82, (.06, .30, .34)), (bad, 16, (.55, .53, .5))):
        rep, marks = check(o.data)
        print(o.name, json.dumps(rep))
        o.data.materials.clear()                              # booleans leave an empty slot behind
        o.data.materials.append(mat(o.name, color, .5))
        o.location.x = x
        for p, q in marks:
            c = bpy.data.curves.new("mark", "CURVE")
            c.dimensions, c.bevel_depth, c.use_fill_caps = "3D", .75, True
            sp = c.splines.new("POLY")
            sp.points.add(1)
            sp.points[0].co, sp.points[1].co = (*p, 1), (*q, 1)
            link(bpy.data.objects.new("mark", c), red).location.x = x
    bpy.ops.mesh.primitive_plane_add(size=3000)
    bpy.context.object.data.materials.append(mat("bed", (.30, .31, .33), .6))
    camera((120, -215, 135), (-2, 14, 20), 58)
    area((-120, -80, 200), (0, 0, 0), 420000, 80)
    area((160, 60, 120), (0, 0, 20), 180000, 60, (1, .88, .75))
    render(s, a.out)
