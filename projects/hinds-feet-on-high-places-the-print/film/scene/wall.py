"""The print on a sunlit wall, 19 to 30 s. Metres; the print is 18 x 24 in, as sold: white border, no frame.

    blender -b -P wall.py -- OUT_FOLDER [FIRST LAST [STEP]] [--rough]        frames are numbered from the start of the video
"""
import sys
from math import pi, sin
from pathlib import Path
import bpy
import numpy as np

HERE = Path(__file__).resolve().parent; FPS, T0, T1 = 30, 19.0, 30.0
args = sys.argv[sys.argv.index("--") + 1:]; rough = "--rough" in args; args = [a for a in args if a != "--rough"]
out = Path(args[0]).resolve(); out.mkdir(parents=True, exist_ok=True); first, last, step = (list(map(int, args[1:])) + [int(T0 * FPS), int(T1 * FPS) - 1, 1][len(args) - 1:])[:3]
W, H, B = .4572, .6096, .052                                               # border: the same share of each side, measured on the shop's picture
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
rs = np.random.RandomState(7)


def mat(name, rgb, rough_=.9, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough_; b.inputs["Metallic"].default_value = metal; b.inputs["Specular IOR Level"].default_value = .25
    return m, b


def mesh(name, v, f, m, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.materials.append(m)
    if uv is not None:
        l = me.uv_layers.new().data
        for p in me.polygons:
            for k in p.loop_indices: l[k].uv = uv[me.loops[k].vertex_index]
    o = bpy.data.objects.new(name, me); C.objects.link(o); return o


# ---- wall: warm plaster, trowelled
m, b = mat("plaster", (.70, .635, .555)); nt = m.node_tree; n1, n2, bump, tc, add = (nt.nodes.new(k) for k in ("ShaderNodeTexNoise", "ShaderNodeTexNoise", "ShaderNodeBump", "ShaderNodeTexCoord", "ShaderNodeMath"))
n1.inputs["Scale"].default_value = 7; n1.inputs["Detail"].default_value = 6; n2.inputs["Scale"].default_value = 160; n2.inputs["Detail"].default_value = 3; add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = .08
bump.inputs["Strength"].default_value = .35; bump.inputs["Distance"].default_value = .012
for n in (n1, n2): nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
nt.links.new(n2.outputs["Fac"], add.inputs[0]); nt.links.new(n1.outputs["Fac"], add.inputs[2]); nt.links.new(add.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs[0], b.inputs["Normal"])
mesh("wall", [(-3, 0, -3), (3, 0, -3), (3, 0, 3), (-3, 0, 3)], [(0, 1, 2, 3)], m)

# ---- the print: paper that hangs from two pins and lifts a little at its lower corners
m, b = mat("print", (1, 1, 1), .95); nt = m.node_tree; img = nt.nodes.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(str(HERE / "painting.jpg")); img.extension = "CLIP"; img.interpolation = "Cubic"
mp, mix, tc = (nt.nodes.new(k) for k in ("ShaderNodeMapping", "ShaderNodeMix", "ShaderNodeTexCoord")); s = 1 / (1 - 2 * B); mp.inputs["Scale"].default_value = (s, s, 1); mp.inputs["Location"].default_value = (-B * s, -B * s, 0)
mix.data_type = "RGBA"; mix.inputs[6].default_value = (.90, .89, .87, 1)
nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], img.inputs[0]); nt.links.new(img.outputs["Alpha"], mix.inputs[0]); nt.links.new(img.outputs["Color"], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs["Base Color"])
nu, nv = 60, 80; U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); lift = .0025 + .010 * (1 - V) ** 2.2 * (.35 + .65 * np.abs(2 * U - 1) ** 2) + .0012 * np.sin(pi * U) * V
v = np.stack([(U - .5) * W, -lift, (V - .5) * H], -1).reshape(-1, 3); i = (np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)).ravel()
p = mesh("print", v, np.stack([i, i + 1, i + nu + 2, i + nu + 1], 1), m, np.stack([U, V], -1).reshape(-1, 2)); p.data.shade_smooth();
brass, _ = mat("brass", (.62, .43, .18), .28, 1.)
for x in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.0034, location=(x * (W / 2 - .011), -.0045, H / 2 - .011)); o = bpy.context.object; o.scale.y = .6; o.data.materials.append(brass); o.data.shade_smooth()

# ---- sun through leaves that are never in the picture
L = np.array([-.62, -.62, .60]); L /= np.linalg.norm(L)                      # towards the sun
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.2; sun.color = (1, .925, .82); sun.angle = .017; o = bpy.data.objects.new("sun", sun); C.objects.link(o)
from mathutils import Vector
o.rotation_euler = Vector(L).to_track_quat("Z", "Y").to_euler()
world = bpy.data.worlds.new("w"); S.world = world; world.use_nodes = True; world.node_tree.nodes["Background"].inputs[0].default_value = (.96, .96, 1, 1); world.node_tree.nodes["Background"].inputs[1].default_value = .62
leafm, _ = mat("leaf", (.10, .2, .05)); a = np.linspace(0, 2 * pi, 13)[:-1]; oval = np.stack([np.cos(a), .42 * np.sin(a) * (1 - .35 * np.cos(a)), 0 * a], -1)
side = np.cross(L, [0, 0, 1]); side /= np.linalg.norm(side); up = np.cross(side, L); twigs = []
for k, (cx, cz, d) in enumerate(((-.30, .42, .9), (-.40, .16, 1.2), (-.02, .48, 1.1), (.24, .40, 1.5), (-.36, -.14, .9), (-.26, -.46, 1.3), (-.40, -.62, 1.0), (.33, -.40, 1.6), (.36, .16, 1.7), (-.12, .30, 1.6), (.16, -.72, 1.4))):
    v, f = [], []; way = rs.uniform(-1.1, -.1); ax = np.array([np.cos(way), np.sin(way)])
    for j in range(19):
        r = (j - 3) * .026; q = ax * r + np.array([-ax[1], ax[0]]) * (.030 * (-1) ** j) + rs.normal(0, .006, 2); t = way + (-1) ** j * .8 + rs.normal(0, .25); z = rs.uniform(.026, .044); e = oval * z
        e = np.stack([e[:, 0] * np.cos(t) - e[:, 1] * np.sin(t) + q[0], e[:, 0] * np.sin(t) + e[:, 1] * np.cos(t) + q[1]], -1); f.append(np.arange(12) + len(v)); v += list(e[:, :1] * side + e[:, 1:] * up + L * rs.normal(0, .02))
    w0 = np.array([-ax[1], ax[0]]) * .0016; n = len(v)
    for r, g in ((-.10, 1), (.38, 1), (.38, -1), (-.10, -1)): c = ax * r + w0 * g; v.append(c[0] * side + c[1] * up)
    f.append([n, n + 1, n + 2, n + 3]); o = mesh(f"twig{k}", v, f, leafm); o["home"] = (np.array([cx, 0, cz]) + L * d).tolist(); o.visible_camera = False; twigs.append(o)

cam = bpy.data.cameras.new("cam"); cam.lens = 70; cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36; co = bpy.data.objects.new("cam", cam); C.objects.link(co); S.camera = co; co.rotation_euler = (pi / 2, 0, 0)
ease = lambda a, b, t: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(max((t - a) / (b - a), 0), 1))


def pose(t):
    """Starts exactly over the painting as the 2D cut leaves it, draws back to show paper and wall, then drifts in."""
    seen = W * (1 - 2 * B) * (1.83 / 1) ** ease(19.5, 21.9, t); seen *= 1 - .09 * ease(21.1, 31.5, t)            # width of wall in the picture
    low = 240 / 1080 * seen + (.150 - 240 / 1080) * seen * ease(19.5, 21.9, t)
    co.location = (0, -seen * 70 / 36, -low)
    for k, o in enumerate(twigs):
        g = .55 + .45 * sin(.55 * t + .6); s = .010 * g * sin(1.7 * t + k * 1.9) + .004 * sin(3.9 * t + k * 2.7) + .012 * g
        o.location = Vector(o["home"]) + Vector(side * s + up * s * .5); o.rotation_mode = "AXIS_ANGLE"; o.rotation_axis_angle = (2.2 * s, *L)


R = S.render; R.engine = "CYCLES"; R.resolution_x, R.resolution_y = 1080, 1920; R.resolution_percentage = 50 if rough else 100; R.image_settings.file_format = "PNG"; S.view_settings.view_transform = "Standard"
S.cycles.samples = 32 if rough else 96; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.denoising_use_gpu = True; S.cycles.max_bounces = 4; R.use_persistent_data = True
P = bpy.context.preferences.addons["cycles"].preferences
try: P.compute_device_type = "OPTIX"; P.get_devices(); [setattr(d, "use", d.type != "CPU") for d in P.devices]; S.cycles.device = "GPU"
except Exception as e: print("no graphics card:", e)
for f in range(first, last + 1, step):
    path = out / f"{f:05d}.png"
    if path.exists() and not rough: continue
    pose(f / FPS); R.filepath = str(path.with_suffix(".part.png")); bpy.ops.render.render(write_still=True); Path(R.filepath).replace(path)
print("wall: done")
