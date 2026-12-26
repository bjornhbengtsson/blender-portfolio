"""Builds the land in Blender: terrain, grass, flowers, rocks, trees, valley, lake, sky and light."""
import bpy, numpy as np, os
from land import *
RS = np.random.RandomState(11)
def mesh(name, V, F, mats=(), smooth=True, attrs=None, mi=None, link=True):
    V = np.asarray(V, np.float32); F = np.asarray(F); me = bpy.data.meshes.new(name); n, k = F.shape
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(n * k); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n, dtype=np.int32) * k)
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(n, bool))
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    for a, v in (attrs or {}).items(): v = np.asarray(v, np.float32); vec = v.ndim == 2; me.attributes.new(a, "FLOAT_VECTOR" if vec else "FLOAT", "POINT").data.foreach_set("vector" if vec else "value", v.ravel())
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    if link: bpy.context.scene.collection.objects.link(o)
    return o
class Mat:
    """Tiny shader-node writer."""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.nt.nodes.clear()
    def n(s, t, out=0, set=None, **k):
        q = s.nt.nodes.new("ShaderNode" + t)
        for a, v in (set or {}).items(): setattr(q, a, v)
        for a, v in k.items():
            i = q.inputs[int(a[1:])] if a[0] == "i" and a[1:].isdigit() else q.inputs[a.replace("_", " ")]
            if hasattr(v, "is_output"): s.nt.links.new(v, i)
            else: i.default_value = v
        s.q = q; return q.outputs[out]
    def attr(s, a, inst=False, vec=False): return s.n("Attribute", "Vector" if vec else "Fac", set=dict(attribute_name=a, attribute_type="INSTANCER" if inst else "GEOMETRY"))
    def math(s, op, a, b=0., clamp=False): return s.n("Math", set=dict(operation=op, use_clamp=clamp), i0=a, i1=b)
    def mix(s, f, a, b): return s.n("Mix", 2, set=dict(data_type="RGBA"), i0=f, i6=a, i7=b)
    def ramp(s, f, *stops):
        o = s.n("ValToRGB", i0=f); e = s.q.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1)
        return o
    def tex(s, scale, detail=4., vec=None, rough=.55, dist=0.): v = vec if vec is not None else s.n("TexCoord", 3); return s.n("TexNoise", Vector=v, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist)
    def add(s, a, b): return s.n("AddShader", i0=a, i1=b)
    def blend(s, f, a, b): return s.n("MixShader", i0=f, i1=a, i2=b)
    def out(s, sh, disp=None):
        q = s.nt.nodes.new("ShaderNodeOutputMaterial"); s.nt.links.new(sh, q.inputs[0]); return s.m
def C(*c): return (*c, 1)
def leafy(name, colour_fn, trans=.45, rough=.55, spec=.25):
    m = Mat(name); c = colour_fn(m); d = m.n("BsdfPrincipled", Base_Color=c, Roughness=rough, **{"Specular_IOR_Level": spec}); t = m.n("BsdfTranslucent", Color=c); return m.out(m.blend(trans, d, t))
def haze(m, sh, L=2600., top=.9):
    """Warm air between us and the hills: brighter toward the sun."""
    d = m.n("CameraData", 1); f = m.math("MULTIPLY", m.math("SUBTRACT", 1., m.math("EXPONENT", m.math("DIVIDE", d, -L))), top)
    g = m.n("NewGeometry", 4); dt = m.n("VectorMath", 1, set=dict(operation="DOT_PRODUCT"), i0=g, i1=tuple(-SUN)); k = m.math("POWER", m.math("MAXIMUM", dt, 0.), 9.)
    e = m.n("Emission", Color=m.mix(k, C(.34, .20, .19), C(.98, .50, .17)), Strength=1.); return m.blend(f, sh, e)

def scatter(name, pts, scale, rot, idx, tint, protos):
    """Points with per-instance size, rotation, variant and tint; Blender instances the variants on them."""
    col = bpy.data.collections.new(name + " kinds")
    for i, p in enumerate(protos): p.name = f"{name}{i:02d}"; col.objects.link(p)
    me = bpy.data.meshes.new(name); me.vertices.add(len(pts)); me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    for a, t, v in (("scale", "FLOAT", scale), ("rot", "FLOAT_VECTOR", rot), ("tint", "FLOAT", tint)): me.attributes.new(a, t, "POINT").data.foreach_set("vector" if "VEC" in t else "value", np.asarray(v, np.float32).ravel())
    me.attributes.new("kind", "INT", "POINT").data.foreach_set("value", np.asarray(idx, np.int32)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, K = g.nodes.new, g.links.new; gi, go, ci, ip = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeCollectionInfo"), N("GeometryNodeInstanceOnPoints")
    ci.inputs[0].default_value = col; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; ip.inputs["Pick Instance"].default_value = True
    K(gi.outputs[0], ip.inputs["Points"]); K(ci.outputs[0], ip.inputs["Instance"])
    for a, t, s in (("scale", "FLOAT", "Scale"), ("rot", "FLOAT_VECTOR", "Rotation"), ("kind", "INT", "Instance Index")):
        q = N("GeometryNodeInputNamedAttribute"); q.data_type = t; q.inputs[0].default_value = a; src = q.outputs[0]
        if s == "Rotation": e = N("FunctionNodeEulerToRotation"); K(src, e.inputs[0]); src = e.outputs[0]
        K(src, ip.inputs[s])
    K(ip.outputs[0], go.inputs[0]); md = o.modifiers.new("scatter", "NODES"); md.node_group = g; return o

def lights(res=1600):
    sc = bpy.context.scene; f = f"sky{res}.npy"
    if not os.path.exists(f): np.save(f, sky(res))
    s = np.load(f); h, w = s.shape[:2]; im = bpy.data.images.new("sky", w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = "Linear Rec.709"
    # Blender's equirect puts -Y... rotate so +Y is the centre of our map
    im.pixels.foreach_set(np.concatenate([s, np.ones((h, w, 1), np.float32)], -1)[::-1].ravel()); im.pack()
    wd = bpy.data.worlds.new("sky"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    tc, mp, te, bg, ou = N("ShaderNodeTexCoord"), N("ShaderNodeMapping"), N("ShaderNodeTexEnvironment"), N("ShaderNodeBackground"), N("ShaderNodeOutputWorld"); te.image = im; mp.inputs["Rotation"].default_value = (0, 0, np.radians(-90)); K(tc.outputs["Generated"], mp.inputs[0]); K(mp.outputs[0], te.inputs[0])
    K(te.outputs[0], bg.inputs[0]); lp, ma = N("ShaderNodeLightPath"), N("ShaderNodeMapRange"); K(lp.outputs["Is Camera Ray"], ma.inputs[0]); ma.inputs[3].default_value = 1.75; ma.inputs[4].default_value = .80; K(ma.outputs[0], bg.inputs[1]); K(bg.outputs[0], ou.inputs[0]); sc["sky_map"] = mp.name
    wd.cycles.sampling_method = "MANUAL"; wd.cycles.sample_map_resolution = 512
    from mathutils import Vector
    d = bpy.data.lights.new("sun", "SUN"); d.energy = 9.5; d.color = (1, .66, .32); d.angle = np.radians(1.6); o = bpy.data.objects.new("sun", d); o.rotation_euler = Vector(SUN).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o); return mp

def ground_mat():
    m = Mat("earth"); co = m.n("TexCoord", 3); a = m.tex(1.3, 6, co); b = m.tex(9., 5, co); c = m.mix(a, C(.16, .085, .035), C(.36, .20, .07)); c = m.mix(m.math("MULTIPLY", b, .6), c, C(.09, .07, .03)); c = m.mix(m.attr("green"), c, C(.055, .07, .022))
    bm = m.n("Bump", Strength=.8, Distance=.03, Height=m.tex(40., 6, co)); return m.out(m.n("BsdfPrincipled", Base_Color=c, Roughness=.95, Normal=bm))
def rock_mat(name="limestone", cool=0.):
    m = Mat(name); co = m.n("TexCoord", 3); a = m.tex(1.6, 8, co, .62); b = m.tex(7., 8, co, .65); lo, hi = (C(.10, .095, .085), C(.46, .42, .35)) if not cool else (C(.05, .065, .085), C(.36, .42, .50)); c = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", a, .28), 2.2, True), lo, hi)
    c = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", b, .56), 5., True), c, C(.30, .17, .05)); up = m.n("SeparateXYZ", 2, i0=m.n("NewGeometry", 1)); mo = m.math("MULTIPLY", m.math("SUBTRACT", m.math("MULTIPLY", up, m.tex(3., 4, co)), .30), 5., True); c = m.mix(m.math("MULTIPLY", mo, .8), c, C(.13, .12, .035))
    bm = m.n("Bump", Strength=.9, Distance=.05, Height=m.math("ADD", m.tex(5., 10, co, .7), m.math("MULTIPLY", m.tex(26., 6, co, .7), .3))); return m.out(m.n("BsdfPrincipled", Base_Color=c, Roughness=.9, Normal=bm))

def greenness(x, y):
    p = np.stack([x, y], -1); return np.clip(.45 + 1.3 * fbm(p / 3.1, 3, 61) - .35 * sm(-x, 2, 8) + .45 * (1 - sm(y, 2.0, 5.5)) - .25 * sm(y, 9, 20), 0, 1)

def build(clear=None, density=1.0):
    """clear(x, y) -> 0..1 thins and shortens grass, for the path and under the sheep."""
    P = {}
    # near ground
    gx, gy = np.arange(-30, 40.01, .16), np.arange(-9, 62, .16); X, Y = np.meshgrid(gx, gy); Z = height(X, Y); P["earth"] = mesh("hillside", np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(*X.shape), [ground_mat()], attrs=dict(green=greenness(X, Y).ravel()))
    # valley, seen from the hill
    m = Mat("valley"); co = m.n("TexCoord", 3); a = m.tex(.012, 9, co, .62); b = m.tex(.09, 8, co, .7); c = m.ramp(m.math("ADD", m.math("MULTIPLY", a, .6), m.math("MULTIPLY", b, .4)), (.38, (.022, .024, .009)), (.50, (.075, .058, .018)), (.64, (.20, .115, .035))); bm = m.n("Bump", Strength=.6, Distance=2.5, Height=b); vm = m.out(haze(m, m.n("BsdfPrincipled", Base_Color=c, Roughness=1., Normal=bm), 2100.))
    az, r = np.radians(np.linspace(-95, 95, 420)), 34 * (1750 / 34) ** np.linspace(0, 1, 330); A, R = np.meshgrid(az, r); VX, VY = np.sin(A) * R, np.cos(A) * R; VZ = height(VX, VY) - .5 * (1 - sm(R, 36, 60)); mesh("valley", np.stack([VX, VY, VZ], -1).reshape(-1, 3), grid_faces(*A.shape), [vm])
    m = Mat("hills"); co = m.n("TexCoord", 3); c = m.ramp(m.tex(.0016, 10, co, .65), (.35, (.10, .06, .04)), (.62, (.30, .17, .09))); hm = m.out(haze(m, m.n("BsdfDiffuse", Color=c), 7000., .86))
    A, R = np.meshgrid(np.radians(np.linspace(-95, 95, 900)), np.linspace(5000, 9500, 90)); mesh("far hills", np.stack([np.sin(A) * R, np.cos(A) * R, far_hills(A, R)], -1).reshape(-1, 3), grid_faces(*A.shape), [hm])
    m = Mat("lake"); co = m.n("TexCoord", 3); bm = m.n("Bump", Strength=.25, Distance=1.2, Height=m.tex(.05, 6, co)); wm = m.out(haze(m, m.n("BsdfPrincipled", Base_Color=C(.02, .03, .035), Roughness=.16, Normal=bm), 9000., .8)); mesh("Sea of Galilee", [(-9e3, 120, LAKE), (9e3, 120, LAKE), (9e3, 9e3, LAKE), (-9e3, 9e3, LAKE)], [(0, 1, 2, 3)], [wm])
    # grasses
    def gold(m): t = m.attr("tint", True); h = m.attr("h"); b = m.mix(t, C(.50, .27, .065), C(.62, .42, .14)); return m.mix(h, C(.13, .09, .03), b)
    def green(m): t = m.attr("tint", True); h = m.attr("h"); b = m.mix(t, C(.10, .13, .028), C(.27, .25, .05)); return m.mix(h, C(.025, .035, .01), b)
    def oatc(m): return m.mix(m.attr("h"), C(.3, .2, .07), C(.72, .50, .20))
    G, E, O = leafy("dry grass", gold, .5), leafy("green grass", green, .45), leafy("wild oat", oatc, .55); protos = []
    def pr(v, f, t, mt): return mesh("p", v, f, [mt], attrs=dict(h=t), link=False)
    for i in range(6): protos.append(pr(*tuft(i, 34, .30, .10, .75), G))
    for i in range(6): protos.append(pr(*tuft(20 + i, 30, .24, .09, .95, .0055), E))
    for i in range(5): protos.append(pr(*oat(40 + i), O))
    m = Mat("anemone"); t = m.attr("tint", True); pet = m.ramp(t, (0., (.78, .030, .010)), (.66, (.80, .045, .012)), (.70, (.33, .09, .48)), (.86, (.30, .10, .52)), (.90, (.85, .74, .55))); m.q.color_ramp.interpolation = "CONSTANT"; h = m.attr("h"); eye = m.ramp(h, (0., (.05, .08, .02)), (.45, (.02, .008, .02))); c = m.mix(m.math("GREATER_THAN", h, .75), eye, pet)
    fm = m.out(m.blend(.5, m.n("BsdfPrincipled", Base_Color=c, Roughness=.5), m.n("BsdfTranslucent", Color=c)))
    for i in range(4): protos.append(pr(*anemone(60 + i), fm))
    def sow(n, x0, x1, y0, y1, falloff): x, y = RS.uniform(x0, x1, n), RS.uniform(y0, y1, n); k = RS.uniform(size=n) < falloff(np.hypot(x - .5, y - 1.)); return x[k], y[k]
    xs, ys = [], []
    for n, box, f in ((int(150000 * density), (-7, 7, -2, 9), lambda d: 1 - .55 * sm(d, 4, 10)), (int(170000 * density), (-24, 26, 6, 34), lambda d: 1.05 - .5 * sm(d, 10, 30))): x, y = sow(n, *box, f); xs.append(x); ys.append(y)
    x, y = np.concatenate(xs), np.concatenate(ys); far = np.r_[np.zeros(len(xs[0])), np.ones(len(xs[1]))]; g = greenness(x, y); n = len(x); clump = sm(fbm(np.stack([x, y], -1) / .8, 3, 77), -.35, .35)
    cl = clear(x, y) if clear else np.zeros(n); keep = RS.uniform(size=n) > cl * .72 + .35 * (1 - clump) * (1 - far); x, y, g, far, clump, cl = [q[keep] for q in (x, y, g, far, clump, cl)]; n = len(x)
    kind = np.where(RS.uniform(size=n) < sm(g, .30, .72), 6 + RS.randint(0, 6, n), RS.randint(0, 6, n)); u = RS.uniform(size=n); oa = (u < .022) & (cl < .3); kind[oa] = 12 + RS.randint(0, 5, oa.sum())
    patch = fbm(np.stack([x, y], -1) / 1.5, 3, 91) + .28 * np.exp(-((x + .6) / 1.6) ** 2 - ((y - 2.2) / 1.0) ** 2); fl = (u > .90) & (patch > .20) & (y < 16); kind[fl] = 17 + RS.randint(0, 4, fl.sum())
    sc = RS.uniform(.55, 1.2, n) * (.55 + .65 * clump) * (1 + .35 * far) * (1 - .62 * cl); sc[oa] = RS.uniform(.6, 1.15, oa.sum()); sc[fl] = RS.uniform(.85, 1.35, fl.sum()); z = height(x, y) - .015
    P["grass0"] = rot = np.stack([RS.normal(0, .10, n), RS.normal(0, .10, n), RS.uniform(0, 6.283, n)], -1); P["grass"] = scatter("grass", np.stack([x, y, z], -1), sc, rot, kind, RS.uniform(0, 1, n), protos); P["gpos"] = np.stack([x, y], -1); P["gstiff"] = np.where(oa, 1.5, np.where(fl, 1.2, 1.))
    # rocks: a limestone outcrop behind him on the left, the blue one in front, scattered stones
    RM, BM = rock_mat(), rock_mat("blue stone", 1.)
    for i, (rx, ry, s, dz, rz) in enumerate([(-4.4, 5.2, 1.25, .35, .3), (-5.6, 6.6, 1.9, .9, 1.2), (-6.9, 5.2, 1.7, .5, 2.2), (-4.5, 8.0, 1.05, .1, .7), (-7.6, 8.5, 2.3, 1.1, 3.), (-3.2, 10.8, .75, .05, 1.), (-2.4, 12.5, .6, .0, 2.), (-1.7, 13.2, .9, .1, 4.), (-3.3, 4.1, .5, .1, 1.), (-3.7, 6.6, .8, .2, 5.), (-2.9, 7.6, .42, .05, 2.), (8.2, 6.3, .7, .1, 1.), (9.6, 7.4, 1.1, .2, 2.4), (8.9, 9.1, .5, 0., .4), (5.2, 2.4, .42, .02, 3.)]):
        v, f = rock(100 + i); o = mesh(f"outcrop{i}", v * s, f, [RM]); o.location = (rx, ry, float(height(rx, ry)) + dz * .5); o.rotation_euler = (0, 0, rz)
    v, f = rock(131, 6, 12); o = mesh("blue rock", v * [.62, .5, .50], f, [BM]); o.location = (-.62, 2.05, float(height(-.62, 2.05)) + .10); o.rotation_euler = (0, 0, 2.2)
    pr2 = [mesh("s", rock(200 + i, 3, 12)[0], rock(200 + i, 3, 12)[1], [RM], link=False) for i in range(6)]; n = 1100; x, y = RS.uniform(-20, 24, n), RS.uniform(1.5, 34, n); s = .05 + .22 * RS.uniform(size=n) ** 4; k = (clear(x, y) < .1) if clear else np.ones(n, bool); x, y, s = x[k], y[k], s[k]; n = len(x)
    scatter("stones", np.stack([x, y, height(x, y)], -1), s, RS.uniform(0, 6.3, (n, 3)), RS.randint(0, 6, n), RS.uniform(size=n), pr2)
    # trees and scrub
    bark = Mat("bark"); bk = bark.out(bark.n("BsdfPrincipled", Base_Color=bark.mix(bark.tex(12., 6), C(.045, .032, .022), C(.17, .12, .08)), Roughness=.95, Normal=bark.n("Bump", Strength=1., Distance=.03, Height=bark.tex(18., 6))))
    lv = leafy("olive leaf", lambda m: m.mix(m.tex(2.), C(.045, .06, .025), C(.16, .17, .075)), .35, .45); sl = leafy("scrub leaf", lambda m: m.mix(m.tex(2.), C(.06, .055, .018), C(.22, .15, .045)), .4)
    v, f, mi = tree(3, 4.2, 5, 70000, .06); o = mesh("olive", v, f, [bk, lv], mi=mi, smooth=False); o.location = (-7.2, 16.5, float(height(-7.2, 16.5)) - .05)
    v, f, mi = tree(8, 3.6, 5, 60000, .06); o = mesh("olive2", v, f, [bk, lv], mi=mi, smooth=False); o.location = (-11.5, 13.5, float(height(-11.5, 13.5)) - .05); o.rotation_euler = (0, 0, 2)
    m = Mat('far scrub'); fs = m.out(haze(m, m.n('BsdfDiffuse', Color=m.mix(m.tex(2.), C(.05, .05, .018), C(.17, .13, .04))), 1500.))
    sp = [mesh("b", *(lambda q: (q[0], q[1]))(t := tree(30 + i, 1.3, 4, 7000, .04, .45)), [fs, fs], mi=t[2], smooth=False, link=False) for i in range(4)]; L_ = []
    n = 60; x, y = RS.uniform(-20, 26, n), RS.uniform(17, 36, n); L_.append((x, y, RS.uniform(.45, 1.1, n)))
    n = 5200; a, r = np.radians(RS.uniform(-75, 75, n)), 38 * (900 / 38) ** (RS.uniform(size=n) ** .8); x, y = np.sin(a) * r, np.cos(a) * r; k = fbm(np.stack([x, y], -1) / 70., 3, 13) > -.12; L_.append((x[k], y[k], (RS.uniform(.8, 2.6, n) * (1 + r / 400))[k])); x, y, s = [np.concatenate(q) for q in zip(*L_)]
    sg = leafy("sage leaf", lambda m: m.mix(m.tex(3.), C(.085, .105, .06), C(.30, .32, .19)), .35, .6); br = [mesh("b", *(lambda q: (q[0], q[1]))(t := tree(50 + i, 1.1, 4, 9000, .034, .40)), [bk, sg if i % 2 else sl], mi=t[2], smooth=False, link=False) for i in range(5)]
    nx, ny = np.r_[RS.uniform(-9, -2.6, 46), RS.uniform(7.5, 20, 30), RS.uniform(-3.5, 11, 26)], np.r_[RS.uniform(2.4, 15, 46), RS.uniform(1.5, 17, 30), RS.uniform(13, 24, 26)]; kk = (clear(nx, ny) < .06) if clear else np.ones(len(nx), bool); nx, ny = nx[kk], ny[kk]; nn = len(nx)
    scatter("bushes", np.stack([nx, ny, height(nx, ny) - .06], -1), RS.uniform(.35, 1.0, nn), np.stack([0 * nx, 0 * nx, RS.uniform(0, 6.3, nn)], -1), RS.randint(0, 5, nn), RS.uniform(size=nn), br)
    scatter("scrub", np.stack([x, y, height(x, y) - .1], -1), s, np.stack([0 * x, 0 * x, RS.uniform(0, 6.3, len(x))], -1), RS.randint(0, 4, len(x)), RS.uniform(size=len(x)), sp)
    P["sky"] = lights(); return P
