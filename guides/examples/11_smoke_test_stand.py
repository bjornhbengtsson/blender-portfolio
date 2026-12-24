"""Smoke without the built-in fluid solver: a small NumPy solver, saved as OpenVDB, rendered in Cycles.

A nozzle fires at a pad and the smoke rolls outwards. The solver is semi-Lagrangian advection,
buoyancy, vorticity confinement and an FFT pressure solve on one grid. It is for looks, not CFD.
Written because Blender's own fluid bake aborts inside the bpy module (tested on 5.3.1).

  python 11_smoke_test_stand.py --steps 70
"""
import argparse, math, os, random, sys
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


import tempfile
import numpy as np

SHAPE = (112, 112, 60)                                        # x, y, z cells
CELL = .06                                                    # metres per cell


def sample(fields, X):
    """Trilinear lookup of several fields at positions X (3, nx, ny, nz)."""
    i, w, n = [], [], SHAPE
    for a_ in range(3):
        q = np.clip(X[a_], 0, n[a_] - 1.001)
        i.append(q.astype(np.int32))
        w.append(q - i[a_])
    base = (i[0] * n[1] + i[1]) * n[2] + i[2]
    out = [np.zeros(n, np.float32) for _ in fields]
    for c in range(8):
        dx, dy, dz = c >> 2, (c >> 1) & 1, c & 1
        k = (w[0] if dx else 1 - w[0]) * (w[1] if dy else 1 - w[1]) * (w[2] if dz else 1 - w[2])
        idx = base + (dx * n[1] + dy) * n[2] + dz
        for o, f in zip(out, fields):
            o += k * f.ravel()[idx]
    return out


def simulate(steps):
    grid = np.stack(np.meshgrid(*[np.arange(n, dtype=np.float32) for n in SHAPE], indexing="ij"))
    freq = np.meshgrid(*[np.fft.fftfreq(n) * math.tau for n in SHAPE[:2]], np.fft.rfftfreq(SHAPE[2]) * math.tau, indexing="ij")
    k2 = sum(f * f for f in freq)
    k2[0, 0, 0] = 1
    u, dens = [np.zeros(SHAPE, np.float32) for _ in range(3)], np.zeros(SHAPE, np.float32)
    r = np.hypot(grid[0] - SHAPE[0] / 2, grid[1] - SHAPE[1] / 2)
    jet = (r < 6) & (grid[2] > 20) & (grid[2] < 27)
    angle = np.arctan2(grid[1] - SHAPE[1] / 2, grid[0] - SHAPE[0] / 2)
    rng = np.random.default_rng(3)
    for step in range(steps):
        *u, dens = sample([*u, dens], grid - np.stack(u))
        dens[jet] = 1
        u[2][jet] = -3.2
        gust = sum(rng.normal(0, .5) * np.cos(m * angle + rng.uniform(0, math.tau)) for m in range(1, 8))
        ring = (r > 5) & (r < 22) & (grid[2] < 14)            # uneven gusts break the ring into billows
        for a_, trig in ((0, np.cos), (1, np.sin)):
            u[a_][ring] += (gust * trig(angle))[ring] * .42
            u[a_][jet] = rng.normal(0, .5, int(jet.sum()))
        u[2] += dens * .035
        g = [np.gradient(c) for c in u]                        # curl, then confinement keeps the small eddies alive
        w = np.stack([g[2][1] - g[1][2], g[0][2] - g[2][0], g[1][0] - g[0][1]])
        N = np.stack(np.gradient(np.sqrt((w * w).sum(0))))
        N /= np.sqrt((N * N).sum(0)) + 1e-5
        push = np.cross(N, w, axis=0) * .55
        u = [(c + p).astype(np.float32) for c, p in zip(u, push)]
        for _ in range(2):                                    # project to divergence-free, keep the floor solid
            u[2][:, :, :2] = 0
            U = [np.fft.rfftn(c) for c in u]
            P = sum(f * c for f, c in zip(freq, U)) / k2
            u = [np.fft.irfftn(c - f * P, SHAPE).astype(np.float32) for f, c in zip(freq, U)]
        dens *= .994
    return np.clip(dens, 0, 1)


if __name__ == "__main__":
    try:
        import openvdb                                        # on the path inside the Blender app
    except ModuleNotFoundError:                               # the pip module bundles it one level down
        sys.path.append(os.path.join(bpy.utils.resource_path("LOCAL"), "python", "lib", "python%d.%d" % sys.version_info[:2], "site-packages"))
        import openvdb
    a = args(steps=70)
    dens = simulate(a.steps)
    vdb = openvdb.FloatGrid()
    vdb.copyFromArray(dens, tolerance=.004)
    vdb.name, vdb.transform = "density", openvdb.createLinearTransform(CELL)
    path = os.path.join(tempfile.mkdtemp(), "smoke.vdb")
    openvdb.write(path, grids=[vdb])
    s = scene(a.samples, (.10, .13, .19), .8)
    s.cycles.volume_bounces = 2
    vol = bpy.data.volumes.new("smoke")
    vol.filepath = path
    o = link(bpy.data.objects.new("smoke", vol))
    o.location = (-SHAPE[0] * CELL / 2, -SHAPE[1] * CELL / 2, 0)
    m = bpy.data.materials.new("smoke")
    t = m.node_tree
    t.nodes.remove(t.nodes["Principled BSDF"])                # a surface shader would render the bounding box
    p = t.nodes.new("ShaderNodeVolumePrincipled")
    p.inputs["Color"].default_value, p.inputs["Density"].default_value = (.86, .85, .84, 1), 9
    noise, ramp = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeMapRange")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 3.4, 6
    for k, v in (("From Min", .40), ("From Max", .60), ("To Min", 1.0), ("To Max", 24.0)):
        ramp.inputs[k].default_value = v
    t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"])
    t.links.new(noise.outputs[0], ramp.inputs["Value"])
    t.links.new(ramp.outputs[0], p.inputs["Density"])
    t.links.new(p.outputs[0], next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL").inputs["Volume"])
    vol.materials.append(m)
    steel = mat("steel", (.5, .5, .52), .3, 1)
    for z, r1, r2, d in ((1.95, .44, .2, .9), (2.75, .36, .36, .75), (3.6, .5, .5, 1.0)):      # bell, chamber, tank stub
        bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r1, radius2=r2, depth=d, location=(0, 0, z))
        bpy.ops.object.shade_smooth_by_angle(angle=.6)
        bpy.context.object.data.materials.append(steel)
    red = mat("stand", (.55, .07, .02), .45)
    for x in (-1.5, 1.5):
        for size, loc in (((.16, .16, 4.4), (x, 0, 2.2)), ((1.3, .12, .12), (x / 1.6, 0, 3.5))):
            bpy.ops.mesh.primitive_cube_add(size=1, location=loc, scale=size)
            bpy.context.object.data.materials.append(red)
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(mat("pad", (.16, .16, .165), .7))
    camera((1.6, -12, 2.6), (0, 0, 1.6), 46)
    area((-6, 2, 6), (0, 0, 1), 1900, 2, (1, .82, .62))
    area((7, -4, 5), (0, 0, 1), 380, 4, (.6, .75, 1))
    render(s, a.out)
