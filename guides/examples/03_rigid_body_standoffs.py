"""Rigid-body simulation run headless: anodised hex standoffs poured into a tray.

A background render never plays the timeline, so the script steps the frames itself and
renders the frame where the parts have settled. A fixed seed makes the pile repeatable.

  python 03_rigid_body_standoffs.py --count 84 --frame 190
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


COLORS = [(.85, .10, .03), (.02, .16, .55), (.75, .42, .05), (.42, .44, .47), (.02, .30, .22)]


def standoff():
    """Hex body with a stub: one mesh, shared by every copy."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=.3, radius2=.3, depth=1.3)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.15, radius2=.15, depth=.5,
                          matrix=Matrix.Translation((0, 0, .9)))
    me = bpy.data.meshes.new("standoff")
    bm.to_mesh(me)
    return me


def body(o, kind="ACTIVE", shape="CONVEX_HULL"):
    bpy.context.view_layer.objects.active = o
    bpy.ops.rigidbody.object_add(type=kind)
    r = o.rigid_body
    r.collision_shape, r.friction, r.restitution, r.use_margin, r.collision_margin = shape, .6, .0, True, .004
    return r


if __name__ == "__main__":
    a = args(count=84, frame=190)
    s = scene(a.samples, (.5, .55, .62), .5)
    bpy.ops.rigidbody.world_add()
    s.rigidbody_world.substeps_per_frame, s.rigidbody_world.solver_iterations = 20, 20
    s.rigidbody_world.point_cache.frame_end = a.frame
    tray = mat("tray", (.035, .037, .042), .45)
    for size, loc in (((9, 6, .4), (0, 0, -.2)), ((9.4, .3, 1.5), (0, 3.1, .45)), ((9.4, .3, 1.5), (0, -3.1, .45)),
                      ((.3, 6, 1.5), (4.6, 0, .45)), ((.3, 6, 1.5), (-4.6, 0, .45))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = bpy.context.object
        o.data.transform(Matrix.Diagonal((*size, 1)))
        o.modifiers.new("b", "BEVEL").width = .06
        o.data.materials.append(tray)
        body(o, "PASSIVE", "BOX")
    mats = [mat(f"anodise{i}", c, .27, .85) for i, c in enumerate(COLORS)]
    random.seed(7)
    base = standoff()
    for i in range(a.count):
        o = link(bpy.data.objects.new("standoff", base.copy()), mats[i % len(mats)])
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = .025, 2
        o.location = (random.uniform(-2.9, 2.9), random.uniform(-1.4, 1.4), 1.2 + i * .4)
        o.rotation_euler = [random.uniform(0, math.tau) for _ in range(3)]
        body(o)
    for f in range(1, a.frame + 1):
        s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    z = [o.evaluated_get(dg).matrix_world.translation.z for o in s.objects if o.name.startswith("standoff")]
    print(f"settled: {sum(0 < q < 3 for q in z)} of {len(z)} parts inside the tray")
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.41))
    bpy.context.object.data.materials.append(mat("bench", (.32, .33, .35), .6))
    camera((5.6, -10.5, 7.6), (.1, -.1, .1), 52, 1.4)
    area((-6, 3, 9), (0, 0, 0), 1100, 4)
    area((7, -4, 6), (0, 0, 0), 350, 2.5, (1, .85, .7))
    render(s, a.out)
