"""The tunic: one loose woven shape, open at neck and arms, dropped over the body in a T pose, belted, then the arms come down. python tunic.py"""
import sys, struct, time; sys.path.insert(0, ".")
import bpy, numpy as np, man, pose, studio as S, stage
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
V0 = np.load("body0.npy"); B = man.base()[1]["body"]; rig = pose.Rig(V0); END = pose.figure(rig)[0]; ub = np.unique(B); N1, N2, N3 = 14, 62, 128
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); fr = []
for f in range(1, N3 + 1): v, T = rig(pose.blend(pose.TPOSE, END, float(sm(f, N1, N2)))); v[:, 2] -= v[ub][:, 2].min(); fr.append(v)
fr = np.stack(fr).astype(np.float32); T0 = fr[0]
def rib(v, z, ref):
    """Waist outline of the trunk at height z: centre and radius by angle."""
    p = v[ub]; p = p[(np.abs(p[:, 2] - z) < .022) & (np.abs(p[:, 0] - ref) < .19)]; c = np.array([(p[:, 0].min() + p[:, 0].max()) / 2, (p[:, 1].min() + p[:, 1].max()) / 2]); an = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0]); R = np.hypot(p[:, 0] - c[0], p[:, 1] - c[1]); A = np.linspace(-np.pi, np.pi, 73); q = np.array([(lambda m_: R[m_].max() if m_.any() else np.nan)(np.abs((an - x + np.pi) % (2 * np.pi) - np.pi) < .22) for x in A]); q = np.interp(A, A[~np.isnan(q)], q[~np.isnan(q)]); return c, A, gaussian_filter(np.r_[q[:-1], q[:-1], q[:-1]], 2)[72:145]
BELT, CUT = 1.052, 1.005
g = 1.18; nx, nz_ = 107, 138; xs = np.linspace(-g / 2, g / 2, nx); P = T0[ub]; near = lambda x0: P[(np.abs(P[:, 0] - x0) < .03) & (P[:, 2] > 1.10)]; top = np.array([near(x)[:, 2].max() if len(near(x)) else 1.4 for x in xs]); top = np.where(np.abs(xs) < .12, np.interp(xs, [-.12, .12], [np.interp(-.12, xs, top), np.interp(.12, xs, top)]), top); top = gaussian_filter(top, 2.5) + .016; hem = .075; t = np.linspace(0, 1, nz_)[:, None]; Z = top[None] + (hem - top[None]) * t; dd_ = top[None] - Z; hw_ = np.interp(dd_, [0, .235, .275, .315, .36, .50, 1.5], [1, 1, .88, .70, .64, .66, .92]); X = xs[None] * hw_
tr = cKDTree(P[:, [0, 2]]); F_, K_ = np.zeros((nz_, nx)), np.zeros((nz_, nx))
for j in range(nz_):
    for i in range(nx):
        q = tr.query_ball_point((X[j, i], Z[j, i]), .045)
        if q: F_[j, i], K_[j, i] = P[q][:, 1].min(), P[q][:, 1].max()
        else: F_[j, i] = K_[j, i] = np.nan
c0 = np.nanmean((F_ + K_) / 2); F_, K_ = np.where(np.isnan(F_), c0 - .03, F_), np.where(np.isnan(K_), c0 + .03, K_); F_, K_ = np.minimum(gaussian_filter(F_, 3), F_) - .014, np.maximum(gaussian_filter(K_, 3), K_) + .014; e = np.minimum(1, (g / 2 * hw_ - np.abs(X)) / .05); s_ = 1 - (1 - e) ** 2; sew = Z < top[None] - .245; yc = (F_ + K_) / 2; low = sm(1.1 - Z, 0, .3)
hd = (K_ - F_) / 2 + .02 * low; YF, YK = yc - hd * np.where(sew, s_, np.maximum(s_, .6)), yc + hd * np.where(sew, s_, np.maximum(s_, .6))
idF = np.arange(nx * nz_).reshape(nz_, nx); idK = idF + nx * nz_; V = np.concatenate([np.stack([X, YF, Z], -1).reshape(-1, 3), np.stack([X, YK, Z], -1).reshape(-1, 3)]); par = np.arange(len(V)); neck = np.abs(xs) < .128
for i in range(nx):
    if not neck[i]: par[idK[0, i]] = idF[0, i]
    V[idF[0, i], 1] = V[idK[0, i], 1] = (V[idF[0, i], 1] + V[idK[0, i], 1]) / 2 if not neck[i] else V[idF[0, i], 1]
    if neck[i]: V[idK[0, i], 1] = yc[0, i] + .045
for j in range(nz_):
    for i in (0, nx - 1):
        if sew[j, i]: par[idK[j, i]] = idF[j, i]
q = lambda I, flip: np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]][::-1 if flip else 1], -1).reshape(-1, 4); Q = np.concatenate([q(idF, True), q(idK, False)]); cx, cz = V[Q].mean(1)[:, 0], (top.max() - V[Q].mean(1)[:, 2]); isF = Q.min(1) < nx * nz_; drop = np.where(isF, .052, .012) * np.sqrt(np.maximum(0, 1 - (cx / .128) ** 2)); Q = Q[~((cz < drop + .006) & (np.abs(cx) < .128))]; Q = par[Q]; u = np.unique(Q); re = -np.ones(len(V), int); re[u] = np.arange(len(u)); gid = u; V, Q = V[u], re[Q]
nn = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]); print("tunic", V.shape, "outward", ((nn[:, 1] < 0) == (V[Q].mean(1)[:, 1] < c0)).mean())
if ((nn[:, 1] < 0) == (V[Q].mean(1)[:, 1] < c0)).mean() < .5: Q = Q[:, ::-1]
if __name__ == "__main__":
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True); sc = bpy.context.scene; sc.render.fps = 24; sc.frame_end = N3
    fing = rig.W[:, [i for i, k in enumerate(rig.order) if k.startswith(("finger", "toe", "tongue", "eye", "oris", "levator", "orbic", "oculi"))]].sum(1); keep = (fing[B] < .3).all(1)
    def pc2(path, A):
        with open(path, "wb") as h: h.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, A.shape[1], 1., 1., len(A))); h.write(A.astype("<f4").tobytes())
    pc2("/tmp/b.pc2", fr); b = S.mesh("body", T0, B[keep]); 
    # validate keeps vertex order; unused points stay so the cache matches
    m = b.modifiers.new("mc", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = "/tmp/b.pc2"; m.frame_start = 1; b.modifiers.new("c", "COLLISION"); b.collision.thickness_outer = .007; b.collision.thickness_inner = .04; b.collision.cloth_friction = 8; b.collision.damping = .4
    o = S.mesh("tunic", V, Q); w = o.vertex_groups.new(name="belt")
    
    # the belt row is carried by hand: gathered evenly round the waist and lifted, so cloth blouses over it
    rows = np.abs(V[:, 2] - CUT) < .0085; bi = np.flatnonzero(rows); [w.add([int(i)], 1., "REPLACE") for i in bi]; drv = np.repeat(V[None], N3, 0).astype(np.float32); c0_, A_, R0 = rib(fr[0], CUT, 0.); an = np.arctan2(V[bi, 1] - c0_[1], V[bi, 0] - c0_[0]); od = np.argsort(an)
    front = V[bi, 1] < c0_[1]; key = np.where(front, V[bi, 0], 10 - V[bi, 0]); od = np.argsort(key); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[bi[od]][:, :2], axis=0), axis=1))]; tot = arc[-1] + .011; a0 = an[od[0]]; ptc = a0 + arc / tot * 2 * np.pi
    for f in range(N3):
        z_ = CUT + (BELT - CUT) * sm(f, 20, N2 + 14); hx = float(np.median(fr[f][ub][(np.abs(fr[f][ub][:, 2] - 1.047) < .02) & (np.abs(fr[f][ub][:, 0]) < .25)][:, 0])); c, A, R = rib(fr[f], z_, hx); aa = (ptc + np.pi) % (2 * np.pi) - np.pi; k = sm(f, 6, N2 + 14); rr = np.interp(aa, A, R) + .012 + .0075 * np.sin(np.arange(len(od)) * np.pi * .5); tgt = np.stack([c[0] + rr * np.cos(aa), c[1] + rr * np.sin(aa), z_ - .105 * k * rr * np.cos(aa) - .008 * (np.sin(aa) < -.3)], -1); st = V[bi[od]] + np.r_[c - c0_, 0]; drv[f, bi[od]] = st * (1 - k) + tgt * k
    pc2("/tmp/d.pc2", drv); m = o.modifiers.new("mc", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = "/tmp/d.pc2"; m.frame_start = 1
    m = o.modifiers.new("cloth", "CLOTH"); s = m.settings; s.quality = 7; s.mass = .14; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = .7; s.tension_damping = s.compression_damping = 6; s.shear_damping = 5; s.bending_damping = 1.5; s.air_damping = 1.; s.vertex_group_mass = "belt"; s.pin_stiffness = 1.
    c = m.collision_settings; c.collision_quality = 3; c.distance_min = .006; c.use_self_collision = True; c.self_distance_min = .0022; c.self_friction = 4; m.point_cache.frame_end = N3
    t0 = time.time(); a = np.zeros(len(V) * 3, np.float32)
    for f in range(1, N3 + 1):
        sc.frame_set(f); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", a)
        if f in (1, 30, 62, 90, N3): stage.keep(f"tunic_f{f:03d}", "tunic settling on", tunic=(a.reshape(-1, 3), Q), body=(fr[f - 1], B)); print(f, round(time.time() - t0), a.reshape(-1, 3).min(0).round(2), a.reshape(-1, 3).max(0).round(2), flush=True)
    np.savez("tunic.npz", V=a.reshape(-1, 3), F=Q, body=fr[-1], belt=rows)
