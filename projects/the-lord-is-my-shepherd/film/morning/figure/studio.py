"""Grey clay studio: soft key, cool fill, strong rim; views that expose bad form."""
import bpy, numpy as np, os
from mathutils import Vector
def reset(w=900, h=1100, spp=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
    wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes["Background"]; b.inputs[0].default_value = (.045, .047, .052, 1); b.inputs[1].default_value = 1.; return sc
def clay(name="clay", col=(.42, .40, .38), rough=.62, bump=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Specular IOR Level"].default_value = .3; return m
def mesh(name, V, F, mat=None, sub=0, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V, float).tolist(), [], [list(map(int, f)) for f in F]); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if mat: me.materials.append(mat)
    if sub: s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = sub
    return o
def wire(name, V, F, t=.0006, col=(.02, .02, .02)):
    o = mesh(name, V, F, clay(name + "m", col, .9)); w = o.modifiers.new("w", "WIREFRAME"); w.thickness = t; w.use_even_offset = False; return o
def light(kind, loc, at, size, power, col=(1, 1, 1)):
    d = bpy.data.lights.new(kind, "AREA"); d.size = size; d.energy = power; d.color = col; o = bpy.data.objects.new(kind, d); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
def rig(at, r=1.):
    """Key from upper left, weak cool fill, warm-white rim. r = subject radius in metres."""
    a = np.array(at); s = r * r
    light("key", a + r * np.array([-2.6, -3.0, 3.0]), at, 1.1 * r, 210 * s, (1, .97, .93)); light("fill", a + r * np.array([3.8, -2.6, .3]), at, 3.5 * r, 42 * s, (.82, .90, 1)); light("rim", a + r * np.array([2.4, 3.2, 2.6]), at, 1.2 * r, 230 * s, (1, .98, .95)); light("rim2", a + r * np.array([-3., 2.8, 1.]), at, 1. * r, 70 * s, (.9, .95, 1))
def shot(path, at, az, el, dist, lens=85):
    """az 0 = front, 90 = his left side, 180 = back."""
    sc = bpy.context.scene; a, e = np.radians(az), np.radians(el); p = np.array(at) + dist * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
def sheet(paths, out, cols, w=None):
    import cv2; a = [cv2.imread(p) for p in paths]; h = min(x.shape[0] for x in a); a = [x if x.shape[0] == h else cv2.resize(x, (int(x.shape[1] * h / x.shape[0]), h), interpolation=cv2.INTER_AREA) for x in a]; r = [np.hstack(a[i:i + cols]) for i in range(0, len(a), cols)]; o = np.vstack(r)
    if w: o = cv2.resize(o, (w, int(o.shape[0] * w / o.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.imwrite(out, o, [cv2.IMWRITE_JPEG_QUALITY, 93])
