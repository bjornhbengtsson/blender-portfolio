"""The mantle, hung as in the painting: a plain wool rectangle laid over both shoulders, falling long down the back and caught up on the left arm. Its top edge is carried round the neck and down the chest, the rest falls by itself. python mantle.py"""
import sys, struct, time; sys.path.insert(0, ".")
import bpy, numpy as np, man, studio as S, stage
from scipy.interpolate import make_interp_spline
from scipy.spatial import cKDTree
z = np.load("tunic.npz"); body, TV, TF = z["body"].astype(float), z["V"].astype(float), z["F"]; B = man.base()[1]["body"]; N1, N2 = 56, 122; Q_ = 1.80 / 1.70; sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
W, Hh, d = 2.66, 1.16, .0136; nx, nv = int(W / d) + 1, int(Hh / d) + 1; s, v = np.linspace(-W / 2, W / 2, nx), np.linspace(0, Hh, nv); allp = np.concatenate([body[np.unique(B)], TV]); 
def topz(x, y): m = np.hypot(allp[:, 0] - x, allp[:, 1] - y) < .03; return allp[m][:, 2].max()
nk = body[np.unique(B)]; nk = nk[np.abs(nk[:, 2] - 1.45 * Q_) < .012]; nk = nk[np.abs(nk[:, 0]) < .082]; cy, back = nk[:, 1].mean(), nk[:, 1].max(); print("neck", cy, back, nk[:, 0].min(), nk[:, 0].max()); cx = (nk[:, 0].min() + nk[:, 0].max()) / 2
def surf(x, zz, front=True): m = (np.abs(allp[:, 0] - x) < .03) & (np.abs(allp[:, 2] - zz) < .03); return allp[m][:, 1].min() if front else allp[m][:, 1].max()
pts = []
for sg in (-1, 1):
    tz = lambda x, y, hi: min(topz(x, y), hi); f_ = lambda x, z: surf(cx + sg * x, z) - .016
    if sg > 0:
        import pose; rg = pose.Rig(np.load("body0.npy")); a_, _, _ = pose.figure(rg); Cc, Tt = rg(a_); zf_ = Cc[np.unique(B)][:, 2].min(); J = lambda k: (Tt[k] @ np.r_[rg.head[k], 1])[:3] - [0, 0, zf_]; el, wr = J("lowerarm01.L"), J("wrist.L"); fa = lambda u, dx, dz: tuple(el * (1 - u) + wr * u + [dx, 0, dz]); print("elbow", el.round(3), "wrist", wr.round(3))
    q = [(cx, back + .016, 1.542), (cx + sg * .066, back + .004, tz(cx + sg * .066, back, 1.530) + .009), (cx + sg * .102, cy + .012, tz(cx + sg * .102, cy + .012, 1.515) + .009), (cx + sg * .130, cy - .050, tz(cx + sg * .130, cy - .050, 1.50) + .010), (cx + sg * .155, f_(.155, 1.40), 1.40), (cx + sg * .172, f_(.172, 1.27), 1.27), (cx + sg * .186, f_(.186, 1.13), 1.13)]; q = q if sg < 0 else q[:4] + [(cx + .168, f_(.168, 1.42), 1.42), (cx + .205, f_(.200, 1.32) - .012, 1.31), fa(.22, -.045, .098), fa(.52, -.050, .066), fa(.74, -.046, .056)]; pts.append(np.array(q))
P = np.concatenate([pts[0][::-1], pts[1][1:]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; mid = L[len(pts[0]) - 1]; sp = make_interp_spline(L - mid, P, k=2); print(P.round(3).tolist(), "half", mid)
GA = .885; s_ = s * GA; smax = (np.where(s < 0, mid, L[-1] - mid) - .01) / GA; pin = np.abs(s) < smax; z0 = allp[:, 2][np.abs(allp[:, 0]) > .1].max() + .05; X, Vv = np.meshgrid(s, v); Vv = Vv * np.interp(s, [-1.2, -.75, 0, .55, 1.2], [.92, 1.06, 1.03, .80, .62])[None];      # folded over more on the left, so the hem rakes down to his right
V0 = np.stack([X + cx, back + .035 + Vv, np.full(X.shape, z0) - .05 * np.abs(X)], -1); F = np.arange(nx * nv).reshape(nv, nx); F = np.stack([F[:-1, :-1], F[:-1, 1:], F[1:, 1:], F[1:, :-1]], -1).reshape(-1, 4)
idx = np.flatnonzero(pin); goal = sp(s_[idx]); tg_ = sp(s_[idx] + .002) - sp(s_[idx] - .002); no_ = np.stack([tg_[:, 1], -tg_[:, 0], 0 * tg_[:, 0]], -1); no_ /= np.linalg.norm(no_, axis=1, keepdims=True); no_ *= np.sign((no_[:, :2] * (goal[:, :2] - [cx, cy])).sum(1))[:, None]; up_ = np.clip((.40 - np.abs(s[idx])) / .08, 0, 1); lam_ = .118 + .012 * np.sin(s[idx] * 9)
rp = .5 * (1 - np.cos(2 * np.pi * (s[idx] + .02) / lam_)) * up_; goal = goal + no_ * (.013 * rp)[:, None] + np.array([0, 0, .006]) * rp[:, None]; fr = np.repeat(V0.reshape(1, -1, 3), N2, 0).astype(np.float32); G = V0.reshape(-1, 3)
for f in range(N2):
    a = sm(f, 4, N1); st = V0[0, idx]; p = st * (1 - a) + goal * a; p[:, 2] += .07 * np.sin(np.pi * a); r = 0; lead = 1.; 
    for row, off in ((0, 0), (1, 1), (2, 2)): fr[f, row * nx + idx] = p + (V0[row, idx] - V0[0, idx]) * (1 - a) + a * np.c_[np.sign(s[idx]) * .5 * row * d, np.full(len(idx), 0), np.full(len(idx), -.6 * row * d)] * 1.0
if __name__ == "__main__":
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True); sc = bpy.context.scene; sc.render.fps = 24; sc.frame_end = N2
    def col(n, V, F, t): o = S.mesh(n, V, F); o.modifiers.new("c", "COLLISION"); c = o.collision; c.thickness_outer = t; c.thickness_inner = .04; c.cloth_friction = 14; c.damping = .5; return o
    far = lambda P, f: f[~((P[f][:, :, 0] > cx + .19) & (P[f][:, :, 2] > el[2] - .16) & (P[f][:, :, 2] < 1.40)).all(1)]; col("body", body, far(body, B), .007); col("tunic", TV, far(TV, TF), .008)
    # smooth forms the wool slides over: arm and flank as one, so nothing snags behind the elbow
    from scipy.spatial import ConvexHull
    ap = allp; fo = ap[(ap[:, 0] > cx + .20) & (ap[:, 1] < el[1] + .06) & (ap[:, 1] > wr[1] - .04) & (ap[:, 2] < el[2] + .10) & (ap[:, 2] > wr[2] - .09)]
    ua = ap[(ap[:, 0] > cx + .06) & (ap[:, 2] > el[2] - .07) & (ap[:, 2] < 1.46) & (ap[:, 1] > el[1] - .10)]; HU = (("hull", ua), ("fore", fo))
    for nm_, ua in HU:
        h_ = ConvexHull(ua); hu, inv_ = np.unique(h_.simplices, return_inverse=True); hf = inv_.reshape(-1, 3); hv = ua[hu]; c_ = hv.mean(0); fl = np.einsum("ij,ij->i", np.cross(hv[hf[:, 1]] - hv[hf[:, 0]], hv[hf[:, 2]] - hv[hf[:, 0]]), hv[hf].mean(1) - c_) < 0; hf[fl] = hf[fl][:, ::-1]
        hm = bpy.data.meshes.new("hull"); hm.from_pydata(hv.tolist(), [], hf.tolist()); ho = bpy.data.objects.new(nm_, hm); sc.collection.objects.link(ho); mm = ho.modifiers.new("r", "REMESH"); mm.mode = "VOXEL"; mm.voxel_size = .018; ho.modifiers.new("c", "COLLISION"); ho.collision.thickness_outer = .004; ho.collision.thickness_inner = .03; ho.collision.cloth_friction = 6
    with open("/tmp/m.pc2", "wb") as h: h.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, fr.shape[1], 1., 1., N2)); h.write(fr.astype("<f4").tobytes())
    o = S.mesh("mantle", V0.reshape(-1, 3), F); g = o.vertex_groups.new(name="pin")
    for i in idx:
        w = 1. if abs(s[i]) < .30 else float(1 - .75 * (abs(s[i]) - .30) / max(smax[i] - .30, .01))
        for row, k in ((0, 1.), (1, .6)): g.add([int(row * nx + i)], w * k, "REPLACE")
    m = o.modifiers.new("mc", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = "/tmp/m.pc2"; m.frame_start = 1
    m = o.modifiers.new("cloth", "CLOTH"); c = m.settings; c.quality = 8; c.mass = .34; c.tension_stiffness = c.compression_stiffness = 26; c.shear_stiffness = 9; c.bending_stiffness = 3.5; c.tension_damping = c.compression_damping = 10; c.shear_damping = 8; c.bending_damping = 3.; c.air_damping = 1.5; c.vertex_group_mass = "pin"; c.pin_stiffness = 1.
    q = m.collision_settings; q.collision_quality = 3; q.distance_min = .006; q.use_self_collision = True; q.self_distance_min = .0028; q.self_friction = 8; m.point_cache.frame_end = N2; sc.gravity = (-1.6, .12, -9.7); t0 = time.time(); a = np.zeros(nx * nv * 3, np.float32)
    for f in range(1, N2 + 1):
        sc.frame_set(f); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", a)
        if f in (1, 14, 28, 42, 56, 80, 100, N2): stage.keep(f"mantle_f{f:03d}", "mantle falling into place", mantle=(a.reshape(-1, 3), F)); print(f, round(time.time() - t0), a.reshape(-1, 3).min(0).round(2), a.reshape(-1, 3).max(0).round(2), flush=True); np.savez("mantle.npz", V=a.reshape(-1, 3), F=F, nx=nx, nv=nv)
