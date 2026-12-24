"""A flight trajectory turned into geometry: curve coloured by speed, vehicle aligned to velocity.

The data is SYNTHETIC: a point mass with thrust, quadratic drag, gravity and a light crosswind,
integrated here. Swap simulate() for a CSV reader to plot a real log.

  python 04_flight_trajectory.py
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


def simulate(dt=.02):
    """Return [(time, position m, velocity m/s)]. Invented vehicle: 20 kg, 1.9 kN for 3.4 s."""
    p, v, t, log = Vector((0, 0, 0)), Vector((0, 0, 0)), 0.0, []
    rail = Vector((.42, .10, 1)).normalized()
    while p.z >= 0 or t < 1:
        log.append((t, p.copy(), v.copy()))
        rel = v - Vector((9, 2, 0))
        heading = v.normalized() if v.length > 20 else rail
        acc = (heading * (1900 if t < 3.4 else 0) - rel * rel.length * .006) / 20 + Vector((0, 0, -9.81))
        v += acc * dt
        p += v * dt
        t += dt
    return log


def ramp_color(k):
    stops = [(.02, .12, .8), (.0, .55, .7), (1, .5, .02), (1, .06, .01)]
    i = min(int(k * 3), 2)
    return Vector(stops[i]).lerp(Vector(stops[i + 1]), k * 3 - i)


def speed_material():
    m = mat("speed", (1, 1, 1), .5)
    t = m.node_tree
    at = t.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "speed_color"
    p = t.nodes["Principled BSDF"].inputs
    t.links.new(at.outputs["Color"], p["Emission Color"])
    t.links.new(at.outputs["Color"], p["Base Color"])
    p["Emission Strength"].default_value = .55
    return m


def tube(points, colors, radius, m, sides=10):
    """Sweep a circle along the points and store one colour per vertex."""
    verts, faces = [], []
    for i, p in enumerate(points):
        d = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        q = d.to_track_quat("Z", "Y")
        verts += [p + q @ Vector((math.cos(j * math.tau / sides), math.sin(j * math.tau / sides), 0)) * radius for j in range(sides)]
        if i:
            faces += [((i - 1) * sides + j, (i - 1) * sides + (j + 1) % sides, i * sides + (j + 1) % sides, i * sides + j) for j in range(sides)]
    me = bpy.data.meshes.new("path")
    me.from_pydata(verts, [], faces)
    at = me.attributes.new("speed_color", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", [c for col in colors for _ in range(sides) for c in (*col, 1)])
    return link(bpy.data.objects.new("path", me), m)


def rocket(body, trim):
    prof = [(0, 1.5), (.05, 1.38), (.11, 1.15), (.15, .85), (.16, .6), (.16, -1.2), (.13, -1.3), (0, -1.3)]
    n, v = 32, []
    for r, z in prof:
        v += [(r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z) for i in range(n)]
    f = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(len(prof) - 1) for i in range(n)]
    for i in range(4):
        c, s_, b = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2), len(v)
        for off in (-.012, .012):
            v += [(r * c - off * s_, r * s_ + off * c, z) for r, z in ((.15, -.65), (.5, -1.2), (.5, -1.45), (.15, -1.28))]
        f += [(b, b + 1, b + 2, b + 3), (b + 7, b + 6, b + 5, b + 4)] + [(b + j, b + 4 + j, b + 4 + (j + 1) % 4, b + (j + 1) % 4) for j in range(4)]
    me = bpy.data.meshes.new("rocket")
    me.from_pydata(v, [], f)
    me.materials.append(body), me.materials.append(trim)
    for p in me.polygons:
        p.material_index = 1 if p.center.z > .6 or p.index >= (len(prof) - 1) * n else 0
        p.use_smooth = p.index < (len(prof) - 1) * n
    return me


if __name__ == "__main__":
    a = args()
    s = scene(a.samples, (.012, .02, .04), 1)
    log = simulate()
    apogee = max(q[1].z for q in log)
    top = max(q[2].length for q in log)
    print(f"synthetic flight: apogee {apogee:.0f} m, max speed {top:.0f} m/s, {log[-1][0]:.0f} s")
    k = 10 / apogee                                              # metres to scene units
    pick = log[::12]
    tube([q[1] * k for q in pick], [ramp_color(q[2].length / top) for q in pick], .045, speed_material())
    white, red = mat("white", (.8, .8, .8), .3), mat("red", (.8, .08, .02), .35)
    mesh = rocket(white, red)
    apo = max(range(len(log)), key=lambda i: log[i][1].z)
    for i in (70, 260, 640, apo, apo + 520, apo + 880):
        if i < len(log):
            o = link(bpy.data.objects.new("vehicle", mesh))
            o.location, o.rotation_mode, o.scale = log[i][1] * k, "QUATERNION", [.62] * 3
            o.rotation_quaternion = log[i][2].to_track_quat("Z", "Y")        # nose (+Z) along velocity
    grid, dim = mat("grid", (.10, .22, .36), .5, 0, .5), mat("drop", (.25, .4, .55), .5, 0, .35)
    lines = [((x, -8, 0), (x, 12, 0)) for x in range(-8, 21, 2)] + [((-8, y, 0), (20, y, 0)) for y in range(-8, 13, 2)]
    for p, q in lines:
        tube([Vector(p), Vector(q)], [(0, 0, 0)] * 2, .012, grid, 6)
    for i in range(0, len(log), 100):                            # altitude drop lines
        p = log[i][1] * k
        tube([p, Vector((p.x, p.y, 0))], [(0, 0, 0)] * 2, .008, dim, 6)
    end = log[-1][1] * k
    mid = Vector((end.x / 2, end.y / 2, 4.9))
    camera(mid + Vector((2.5, -27, 3.4)), mid, 41)
    area((-8, -12, 14), mid, 2500, 8)
    area((14, 8, 10), mid, 1800, 6, (.6, .75, 1))
    render(s, a.out)
