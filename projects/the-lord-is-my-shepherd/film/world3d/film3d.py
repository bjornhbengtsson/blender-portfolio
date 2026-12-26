"""The LORD is my Shepherd, as a 3D world. python film3d.py still CAM T out.png [scale] [spp] | frames A B OUTDIR scale spp | blend out.blend"""
import sys, os, time, pickle; sys.path[:0] = ["/home/claude/bjornhbengtsson/blender-portfolio/toolkit/library", "/home/claude/world"]
import bpy, numpy as np
from flightkit import scene as fk
import env, flock
from env import mesh, height, Mat, C, SUN
from motion3 import gust
from nz import *
W0 = np.array([-1.05, 3.1]); HEAD = np.array([.16, .987]); FIG = np.load("figure.npz"); CYC, FPS = float(FIG["cyc"]), int(FIG["fps"]); SPEED = .33
def where(t): return W0 + HEAD * SPEED * t
# the flock, placed from the painting: x, y, heading (degrees, 0 = +X, 90 = away), size, what it does
FL = [(.75, 6.7, 75, 1.0, "graze"), (.95, 4.9, 80, 1.08, "walk"), (2.15, 4.9, 95, 1.12, "walk"), (3.35, 4.3, 196, 1.05, "graze"), (5.6, 7.2, 188, 1.0, "stand"), (6.3, 5.4, 205, .95, "graze"), (-.25, 9.6, 85, .95, "walk"), (1.2, 7.9, 215, 1.0, "look"), (2.5, 7.3, 60, 1.0, "graze"),
      (3.4, 7.6, 100, 1.0, "walk"), (4.6, 9.3, 75, 1.0, "walk"), (2.0, 10.2, 250, .95, "look"), (3.2, 10.6, 40, 1., "graze"), (1.0, 11.6, 70, 1., "walk"), (4.4, 11.8, 20, .95, "graze"), (6.6, 10.4, 100, 1., "walk"), (7.9, 11.4, 30, 1., "graze"), (7.2, 8.6, 10, .9, "stand"), (5.7, 13.6, 95, 1., "walk"), (8.6, 14.0, 60, 1., "walk"),
      (3.0, 13.9, 110, 1., "graze"), (9.8, 12.2, 170, .95, "graze"), (7.2, 16.4, 80, 1., "walk"), (4.6, 17.0, 60, .95, "graze"), (10.6, 16.6, 90, 1., "stand"), (1.6, 15.6, 80, .9, "walk"), (4.05, 5.35, 170, .60, "lamb"), (1.75, 6.3, 75, .55, "lamb")]
def clear(x, y):
    p = np.stack([x, y], -1); d = p - W0; u = d @ HEAD; v = np.abs(d @ np.array([HEAD[1], -HEAD[0]])); c = .75 * np.exp(-(v / .42) ** 2) * (u > -4) * (u < 16)
    for q in FL: c = np.maximum(c, .55 * np.exp(-((x - q[0]) ** 2 + (y - q[1]) ** 2) / .45 ** 2))
    return c
def cloth(name, lo, hi, weave=1., sheen=.25):
    m = Mat(name); co = m.n("TexCoord", 3); a = m.tex(3.2, 6, co, .6); s = m.tex(1., 3, m.n("Mapping", Vector=co, Scale=(26, 26, 1.6))); c = m.mix(m.math("ADD", m.math("MULTIPLY", a, .65), m.math("MULTIPLY", s, .35)), lo, hi); wv = m.math("ADD", m.n("TexWave", 1, set=dict(bands_direction="Z"), Vector=co, Scale=150. * weave, Distortion=1.2, Detail=1.), m.n("TexWave", 1, set=dict(bands_direction="X"), Vector=co, Scale=150. * weave, Distortion=1.2, Detail=1.)); bm = m.n("Bump", Strength=.35, Distance=.002, Height=m.math("ADD", wv, m.math("MULTIPLY", s, 3.)))
    d = m.n("BsdfPrincipled", Base_Color=c, Roughness=.88, Normal=bm, Sheen_Weight=sheen, Sheen_Roughness=.5); t = m.n("BsdfTranslucent", Color=c, Normal=bm); return m.out(m.blend(.22, d, t))
def build():
    P = env.build(clear); sc = bpy.context.scene; S = pickle.load(open("sheep.pkl", "rb"))
    m = Mat("skin"); sk = m.out(m.n("BsdfPrincipled", Base_Color=m.mix(m.tex(14., 4), C(.36, .17, .09), C(.52, .28, .17)), Roughness=.5, Subsurface_Weight=.15, Subsurface_Scale=.02))
    m = Mat("hair"); hv = m.attr("s"); hc = m.mix(hv, C(.030, .014, .008), C(.13, .058, .026)); hr = m.out(m.blend(.25, m.n("BsdfPrincipled", Base_Color=hc, Roughness=.62, Specular_IOR_Level=.18), m.n("BsdfTranslucent", Color=m.mix(hv, C(.12, .045, .015), C(.32, .13, .045)))))
    cap = np.maximum(FIG["hw"], 0); b0 = FIG["body"][0]; scalp = (cap > .8) & (b0[:, 2] > 1.60); fm = (scalp[FIG["bf"]].mean(1) > .5) & (b0[FIG["bf"]].mean(1)[:, 1] < b0[scalp][:, 1].max() - .06)
    m = Mat("scalp"); sc_ = m.out(m.n("BsdfDiffuse", Color=C(.022, .011, .007))); P["body"] = mesh("shepherd body", b0, FIG["bf"], [sk, sc_], mi=fm); P["body"].data.attributes.new("s", "FLOAT", "POINT")
    P["tunic"] = mesh("tunic", FIG["tunic"][0], FIG["tf"], [cloth("linen", C(.50, .37, .22), C(.80, .67, .47))]); P["mantle"] = mesh("mantle", FIG["mantle"][0], FIG["mf"], [cloth("wool mantle", C(.13, .17, .14), C(.36, .42, .34), .7, .4)])
    for k in ("tunic", "mantle"): md = P[k].modifiers.new("thick", "SOLIDIFY"); md.thickness = .006; md = P[k].modifiers.new("sub", "SUBSURF"); md.levels = md.render_levels = 1
    ff = FIG["bf"][(FIG["up"][FIG["bf"]] > .55).all(1)]; ui = np.unique(ff); re = -np.ones(len(b0), int); re[ui] = np.arange(len(ui)); P["ui"], P["sf"] = ui, re[ff]; P["shirt"] = mesh("undershirt", b0[ui], P["sf"], [P["tunic"].data.materials[0]]); md = P["shirt"].modifiers.new("sub", "SUBSURF"); md.levels = md.render_levels = 1
    P["hair"] = mesh("hair", FIG["hair"], FIG["hf"], [hr], attrs=dict(s=FIG["hs"])); hm = FIG["hw"] > .9; P["hm"] = hm
    # staff
    t = np.linspace(0, 1, 60); k = np.arange(10) * 2 * np.pi / 10; cx = .012 * np.sin(t * 9) + .03 * sm(t, .82, 1.) ; r = .0145 * (1 + .18 * noise(np.stack([t * 22, 0 * t], -1), 3)) * (1 - .15 * t); V = np.stack([cx[:, None] + r[:, None] * np.cos(k), .01 * np.cos(t * 7)[:, None] + r[:, None] * np.sin(k), np.broadcast_to((t * 1.78)[:, None], (60, 10))], -1)
    m = Mat("olive wood"); wd = m.out(m.n("BsdfPrincipled", Base_Color=m.mix(m.tex(1., 6, m.n("Mapping", Vector=m.n("TexCoord", 3), Scale=(40, 40, 5))), C(.07, .032, .014), C(.27, .14, .06)), Roughness=.55, Normal=m.n("Bump", Strength=.5, Distance=.004, Height=m.tex(60., 5)))); P["staff"] = mesh("staff", V.reshape(-1, 3), grid_faces(60, 10, True), [wd])
    # sheep
    def wool(nm, a, b): m = Mat(nm); tp = m.attr("tip"); lk = m.attr("lock"); c = m.mix(tp, a, b); c = m.mix(m.math("MULTIPLY", lk, .35), c, C(.40, .27, .14)); return m.out(m.blend(.30, m.n("BsdfPrincipled", Base_Color=c, Roughness=.95, Sheen_Weight=.3), m.n("BsdfTranslucent", Color=c)))
    WL = [wool("fleece", C(.40, .29, .18), C(.90, .78, .58)), wool("fleece grey", C(.27, .23, .18), C(.70, .63, .51))]
    def face(nm, lo, hi): m = Mat(nm); kd = m.attr("kind"); c = m.mix(m.tex(22., 5), lo, hi); c = m.mix(m.n("Math", set=dict(operation="GREATER_THAN"), i0=kd, i1=1.5), c, C(.03, .022, .016)); return m.out(m.n("BsdfPrincipled", Base_Color=c, Roughness=.75, Normal=m.n("Bump", Strength=.4, Distance=.004, Height=m.tex(130., 3))))
    FC = [face("pale face", C(.42, .31, .21), C(.68, .55, .40)), face("dark face", C(.018, .014, .013), (.06, .045, .038, 1))]
    q = np.concatenate([np.c_[S["tri"], S["tri"][:, 2]]]); nb = S["tri"].max() + 1; P["S"] = S; P["flock"] = []; rs = np.random.RandomState(4); em = Mat("eye"); em = em.out(em.n("BsdfPrincipled", Base_Color=C(.02, .012, .006), Roughness=.08)); ef = None
    for i, (x, y, hd, s, act) in enumerate(FL):
        dark = i in (3, 7, 13, 18); g = i in (3, 5, 12, 17, 21); sb = mesh(f"sheep{i:02d}", S["V"][:nb], S["tri"], [FC[int(dark)]], attrs=dict(kind=S["kind"][:nb])); wl = mesh(f"fleece{i:02d}", S["V"], S["quad"], [WL[int(g)]], attrs=dict(tip=S["tip"], lock=S["shade"])); P["flock"].append((sb, wl, x, y, np.radians(hd), s, act, rs.uniform(0, 6.28), rs.uniform(.85, 1.15)))
    # dust and seeds in the light
    n = 900; rs2 = np.random.RandomState(8); p = np.stack([rs2.uniform(-5, 9, n), rs2.uniform(1, 16, n), rs2.uniform(.2, 3.2, n)], -1); P["mote0"] = p; mm = Mat("mote"); mt = mm.out(mm.add(mm.n("BsdfTranslucent", Color=C(1, .8, .5)), mm.n("BsdfDiffuse", Color=C(1, .8, .5)))); v, f = env.rock(1, 1, 0); P["motes"] = env.scatter("mote", p, rs2.uniform(.0018, .0045, n), 0 * p, np.zeros(n), np.zeros(n), [mesh("m", v, f, [mt], link=False)])
    return P
def put(o, V): o.data.vertices.foreach_set("co", np.asarray(V, np.float32).ravel()); o.data.update()
def pose(P, t):
    i = min(t * FPS, len(FIG["body"]) - 1.001); a = int(i); fr = i - a; lp = lambda k: FIG[k][a] * (1 - fr) + FIG[k][a + 1] * fr if fr > 1e-3 else FIG[k][a]
    global _c
    x, y = where(t); z = float(height(x, y)); yaw = -np.arctan2(HEAD[0], HEAD[1]); body = lp("body")
    for k in ("tunic", "mantle"): put(P[k], lp(k))
    put(P["body"], body); q, f = body[P["ui"]], P["sf"]; n = np.zeros_like(q); fn = np.cross(q[f[:, 2]] - q[f[:, 0]], q[f[:, 3]] - q[f[:, 1]]); [np.add.at(n, f[:, i], fn) for i in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; r0 = FIG["body"][0][P["ui"]]; put(P["shirt"], q + n * (.014 + .007 * noise(r0 * [26, 26, 9], 2))[:, None]); hm = P["hm"]; A, B = FIG["body"][0][hm], body[hm]; ca, cb = A.mean(0), B.mean(0); U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb)); R = (U @ Vt); h = (FIG["hair"] - ca) @ R + cb; rt = FIG["ht"]; g = float(gust(t, x)); hp = FIG["hair"]; h[:, 0] += rt ** 2 * g * (.014 + .012 * np.sin(2 * np.pi * (t / 1.3 + hp[:, 2] * 2 + FIG["hs"]))); h[:, 1] -= rt ** 2 * g * (.012 + .010 * np.sin(2 * np.pi * (t / .9 + FIG["hs"] * 2))); q = h - cb; rr = np.hypot(q[:, 0], q[:, 1] ) + 1e-6; lo = .034 * sm(cb[2] - .07 - h[:, 2], 0, .09); h[:, 0] += q[:, 0] / rr * lo; h[:, 1] += q[:, 1] / rr * lo - lo * .35 * (q[:, 1] < .02); put(P["hair"], h)      # hair lies over the mantle
    for k in ("body", "shirt", "tunic", "mantle", "hair"): P[k].location = (x, y, z); P[k].rotation_euler = (0, 0, yaw)
    hx = body[FIG_HAND].mean(0); c, s = np.cos(yaw), np.sin(yaw); hw = np.array([x + c * hx[0] - s * hx[1], y + s * hx[0] + c * hx[1], z + hx[2]]); ph = 2 * np.pi * t / CYC; lean = .10 * np.sin(ph + .5) + .03
    P["staff"].location = hw - np.array([.0, lean * 1.12 * .0, 1.15]); P["staff"].rotation_euler = (lean * .5, .05, 0); P["staff"].location = tuple(hw - np.array([np.sin(.05) * 1.15, -np.sin(lean * .5) * 1.15, 1.15 * np.cos(lean * .5)]))
    S = P["S"]; nb = S["tri"].max() + 1
    for sb, wl, x0, y0, hd, s, act, p0, sp in P["flock"]:
        u = t * sp; gt = None; mv = 0; tr = .10 * np.sin(u * .5 + p0)
        if act == "graze": nk, hdn = -1.32 + .10 * np.sin(u * 1.1 + p0), -.10 + .09 * np.sin(u * 5.2 + p0); 
        elif act == "walk": gt = 2 * np.pi * u / 1.55 + p0; mv = .30 * u; nk, hdn = -.22 + .05 * np.sin(gt * 2), .02
        elif act == "look": nk, hdn, tr = .02 + .03 * np.sin(u + p0), .06, .45 + .15 * np.sin(u * .6 + p0)
        elif act == "lamb": gt = 2 * np.pi * u / 1.1 + p0; mv = .16 * u; nk, hdn = .05, .05
        else: nk, hdn = -.35 + .12 * np.sin(u * .8 + p0), .0
        V = flock.pose(S, nk, hdn, tr, gt, .30, 2 * np.pi * u / 2.8 + p0); w = S["tip"]; q = S["V"]; V[:, 1] += w * .010 * gust(t, x0) * np.sin(2 * np.pi * (t / .8 + q[:, 0] * 2.5 + q[:, 2] * 1.5) + p0)
        put(sb, V[:nb]); put(wl, V); x_, y_ = x0 + np.cos(hd) * mv, y0 + np.sin(hd) * mv; e = .3; sl = np.arctan2(height(x_ + e * np.cos(hd), y_ + e * np.sin(hd)) - height(x_ - e * np.cos(hd), y_ - e * np.sin(hd)), 2 * e)
        for o in (sb, wl): o.location = (x_, y_, float(height(x_, y_)) - .01); o.rotation_euler = (0, -float(sl), hd); o.scale = (s, s, s * (1.05 if act == "lamb" else 1))
    gx, gy = P["gpos"].T; r = P["grass0"].copy(); g = gust(t, gx - .3 * gy); fl = .10 * np.sin(2 * np.pi * (gx / 1.6 + gy / 3.1 - t / 1.25)) + .055 * np.sin(2 * np.pi * (gx / .45 + gy / .8 - t / .55) + 3 * r[:, 2]); bend = P["gstiff"] * g * (.16 + fl); r[:, 1] += bend * np.cos(r[:, 2]) ; r[:, 0] += bend * np.sin(r[:, 2])
    # the bend must lean downwind (+X, a little toward us) whatever way the tuft faces
    P["grass"].data.attributes["rot"].data.foreach_set("vector", _lean(P["grass0"], bend).astype(np.float32).ravel()); P["grass"].data.update()
    m = P["mote0"].copy(); m[:, 0] = (m[:, 0] + 5 + t * .35) % 14 - 5; m[:, 2] += .12 * np.sin(t * .7 + m[:, 1] * 3); m[:, 2] += height(m[:, 0], m[:, 1]) * .0; P["motes"].data.vertices.foreach_set("co", m.astype(np.float32).ravel()); P["motes"].data.update()
    P["sky"].inputs["Rotation"].default_value = (0, 0, np.radians(-90))
def _lean(r0, b):
    """Euler XYZ for: turn about Z first (r0), then tilt by b toward (+.95, -.3)."""
    cz, sz = np.cos(r0[:, 2]), np.sin(r0[:, 2]); ax = np.array([.3, .95, 0.]); c, s = np.cos(b), np.sin(b); k = 1 - c; T = np.empty((len(b), 3, 3)); T[:, 0, 0] = c + ax[0] ** 2 * k; T[:, 0, 1] = T[:, 1, 0] = ax[0] * ax[1] * k; T[:, 1, 1] = c + ax[1] ** 2 * k; T[:, 2, 2] = c; T[:, 0, 2] = ax[1] * s; T[:, 2, 0] = -ax[1] * s; T[:, 1, 2] = -ax[0] * s; T[:, 2, 1] = ax[0] * s
    Z = np.zeros_like(T); Z[:, 0, 0] = cz; Z[:, 0, 1] = -sz; Z[:, 1, 0] = sz; Z[:, 1, 1] = cz; Z[:, 2, 2] = 1; M = np.einsum("nij,njk->nik", T, Z); return np.stack([np.arctan2(M[:, 2, 1], M[:, 2, 2]) + r0[:, 0], np.arcsin(np.clip(-M[:, 2, 0], -1, 1)) + r0[:, 1], np.arctan2(M[:, 1, 0], M[:, 0, 0])], -1)
_h = __import__("shepherd").load(); _i = [i for i, k in enumerate(_h["order"]) if k.startswith("finger") and k.endswith("-1.R")]; FIG_HAND = _h["W"][:, _i].sum(1) > .7
def camera(name, t=0., dur=8.):
    u = float(sm(np.array(t / dur))); z = lambda x, y: float(height(x, y))
    if name == "painting": p, q, l = np.array([.15, -.65, z(.15, -.65) + 1.62]), np.array([1.15, 8., z(1.15, 8) + 1.08]), 34
    elif name == "side": p, q, l = np.array([5.6, 1.0, z(5.6, 1.0) + 1.75]), np.array([-1.2, 6.8, z(-1.2, 6.8) + .85]), 32
    elif name == "high": p, q, l = np.array([-3.4, -2.2, z(-3.4, -2.2) + 3.6]), np.array([2.4, 9, z(2.4, 9) + .2]), 30
    elif name == "ram": p, q, l = np.array([2.6, 2.35, z(2.6, 2.35) + .55]), np.array([2.75, 5.2, z(2.75, 5.2) + .62]), 40
    elif name == "move":      # starts low behind him at the painting's viewpoint, then swings right and rises to open the valley
        a = np.radians(-4 + 46 * u); c = np.array([.35, 6.4]) + HEAD * SPEED * t * .55; R = 7.1 + .5 * u; p2 = c + R * np.array([np.sin(a), -np.cos(a)]); p = np.array([*p2, max(z(*p2), z(.2, 0)) + 1.35 + 1.0 * u]); q = np.array([c[0] + .75 - .9 * u, c[1] + 1.5, z(*c) + 1.12 - .12 * u]); l = 33
    fk.camera(tuple(p), tuple(q), lens=l); d = bpy.context.scene.camera.data; d.clip_end = 30000; d.clip_start = .05; d.dof.use_dof = True; d.dof.focus_distance = float(np.linalg.norm(np.array([*where(t), 1.]) - p)) if name != "ram" else 2.6; d.dof.aperture_fstop = 3.2 if name != "ram" else 2.2
def setup(scale, spp):
    fk.new_scene("still"); sc = bpy.context.scene; r = sc.render; P = build(); r.resolution_x, r.resolution_y = int(1920 * scale), int(1080 * scale); c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 3; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = .25; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "ZIP"; r.use_persistent_data = True; return P
if __name__ == "__main__":
    a = sys.argv; T0 = time.time()
    if a[1] == "still":
        P = setup(float(a[5]), int(a[6])); print("built", round(time.time() - T0)); 
        for job in a[2].split(","): 
            t = float(a[3]); pose(P, t); camera(job, t); bpy.context.scene.render.filepath = a[4].replace("%", job); s = time.time(); bpy.ops.render.render(write_still=True); print(job, round(time.time() - s), "s")
    elif a[1] == "frames":
        P = setup(float(a[5]), int(a[6])); os.makedirs(a[4], exist_ok=True)
        for i in range(int(a[2]), int(a[3])):
            f = f"{a[4]}/{i:04d}.exr"
            if os.path.exists(f): continue
            t = i / 24; pose(P, t); camera("move", t); bpy.context.scene.render.filepath = f[:-4] + ".part.exr"; bpy.ops.render.render(write_still=True); os.replace(f[:-4] + ".part.exr", f)
