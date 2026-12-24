"""Attitude interpolation: quaternion slerp against Euler angles, drawn on the unit sphere.

The nose of a vehicle traces a path while it turns between two attitudes. Slerp (orange) turns
at a constant rate about one fixed axis; interpolating yaw, pitch and roll separately (blue)
wanders. The slerp poses are also keyed and read back, to show the 5.x action API.

  python 08_quaternion_attitude.py --steps 7
"""
import argparse, math, os, sys
import bpy
from mathutils import Quaternion, Vector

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


from mathutils import Euler

START, END = (Euler([math.radians(x) for x in e]) for e in ((10, -8, -50), (150, 62, 95)))
R, NOSE = 3.0, Vector((1, 0, 0))


def slerp(t):
    return START.to_quaternion().slerp(END.to_quaternion(), t)


def euler_lerp(t):
    return Euler([p + (q - p) * t for p, q in zip(START, END)]).to_quaternion()


def curve(points, radius, m):
    c = bpy.data.curves.new("path", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", radius, 4, True
    sp = c.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for a_, p in zip(sp.points, points):
        a_.co = (*p, 1)
    link(bpy.data.objects.new("path", c), m)


def vehicle():
    """Dart with delta wings and one dorsal fin, nose along +X. One mesh, original."""
    n, prof = 20, [(1.0, 0), (.8, .05), (.5, .1), (0, .125), (-.75, .125), (-.85, .1), (-.85, 0)]
    v = [(x, r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n)) for x, r in prof for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    wing = [(.25, .1, 0), (-.6, .72, 0), (-.8, .72, 0), (-.75, .1, 0)]
    fin = [(-.2, 0, .1), (-.75, 0, .52), (-.92, 0, .52), (-.8, 0, .1)]
    for shape, t in ((wing, (0, 0, .014)), ([(x, -y, z) for x, y, z in wing], (0, 0, .014)), (fin, (0, .014, 0))):
        b = len(v)
        v += [tuple(Vector(p) + Vector(t)) for p in shape] + [tuple(Vector(p) - Vector(t)) for p in shape]
        f += [(b, b + 1, b + 2, b + 3), (b + 7, b + 6, b + 5, b + 4)] + [(b + j, b + 4 + j, b + 4 + (j + 1) % 4, b + (j + 1) % 4) for j in range(4)]
    me = bpy.data.meshes.new("vehicle")
    me.from_pydata(v, [], f)
    return me


if __name__ == "__main__":
    a = args(steps=7)
    s = scene(a.samples, (.03, .04, .06), 1)
    orange, blue = mat("slerp", (1, .27, .02), .4, 0, .7), mat("euler", (.03, .3, 1), .4, 0, .7)
    ts = [i / 160 for i in range(161)]
    curve([slerp(t) @ NOSE * R for t in ts], .035, orange)
    curve([euler_lerp(t) @ NOSE * R for t in ts], .035, blue)
    wire, turn = mat("graticule", (.30, .36, .45), .6), [i * math.tau / 96 for i in range(97)]
    for k in range(-2, 3):                                     # latitude circles
        z, r = math.sin(k * math.pi / 6), math.cos(k * math.pi / 6)
        curve([Vector((r * math.cos(u), r * math.sin(u), z)) * R * .985 for u in turn], .006, wire)
    for k in range(6):                                         # meridians
        q = Quaternion((0, 0, 1), k * math.pi / 6)
        curve([q @ Vector((math.cos(u), 0, math.sin(u))) * R * .985 for u in turn], .006, wire)
    body = mat("body", (.75, .77, .8), .3, .2)
    for q_of, m in ((slerp, orange), (euler_lerp, blue)):
        for i in range(a.steps):
            q = q_of(i / (a.steps - 1))
            o = link(bpy.data.objects.new("pose", vehicle()), body if i in (0, a.steps - 1) else m)
            o.rotation_mode, o.rotation_quaternion = "QUATERNION", q
            o.location, o.scale = q @ NOSE * (R + .05), [.62] * 3
    for i in range(a.steps):                                  # key the last vehicle, then read the curves back
        o.rotation_quaternion = slerp(i / (a.steps - 1))
        o.keyframe_insert("rotation_quaternion", frame=1 + i * 8)
    ad = o.animation_data                                     # Action.fcurves is gone since 5.0: go through the slot
    bag = ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    print(f"{len(bag.fcurves)} quaternion channels, {len(bag.fcurves[0].keyframe_points)} keys each")
    total = math.degrees(START.to_quaternion().rotation_difference(END.to_quaternion()).angle)
    steps = [math.degrees(euler_lerp(p).rotation_difference(euler_lerp(q)).angle) for p, q in zip(ts, ts[1:])]
    print(f"slerp turns {total:.1f} deg in all; the Euler path turns {sum(steps):.1f} deg")
    view = sum((slerp(t) @ NOSE for t in ts), Vector()).normalized()
    camera(view * 12 + Vector((0, 0, 1.5)), (0, 0, 0), 31)
    area(view * 9 + Vector((0, 0, 9)), (0, 0, 0), 1900, 4)
    area(view.cross(Vector((0, 0, 1))) * 10 + view * 4, (0, 0, 0), 700, 4, (.6, .75, 1))
    render(s, a.out)
