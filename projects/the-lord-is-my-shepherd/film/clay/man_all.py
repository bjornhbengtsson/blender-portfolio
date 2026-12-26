"""Puts the Shepherd together: body, head, hair over cloth, tunic, mantle, staff."""
import sys; sys.path.insert(0, ".")
import folds, numpy as np, man, pose, gnmh as g, head as H, hair as R, locks as K, eyes, os
n1 = lambda v: v / np.linalg.norm(v); sm = K.sm
def slope(P):
    """Lets the shoulders and collar hang lower, so the neck shows. Hands stay on the staff."""
    P = np.asarray(P, float).copy(); ax = np.abs(P[..., 0] - .015); d = .008 + .006 * sm(ax, .03, .11); P[..., 2] -= d * sm(P[..., 2], 1.16, 1.48) * (1 - sm(-P[..., 1], .16, .34)); return P
RAISE = .010
def neckline(V, F):
    """The cut edge at the neck, evened out and finished with a rolled hem."""
    V = V.astype(float).copy(); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); k, c = np.unique(np.sort(e, 1), axis=0, return_counts=True); b = k[c == 1]; b = b[(V[b][:, :, 2] > 1.42).all(1) & (np.abs(V[b][:, :, 0]) < .20).all(1)]; nb = {}
    for x, y in b: nb.setdefault(x, []).append(y); nb.setdefault(y, []).append(x)
    lp = [b[0, 0]]; pv = None
    while True:
        n_ = [q for q in nb[lp[-1]] if q != pv]
        if not n_ or n_[0] == lp[0]: break
        pv = lp[-1]; lp.append(n_[0])
    P = V[lp]; Q = P.copy(); print("neck loop", len(lp), len(b))
    for _ in range(60): Q = (np.roll(Q, 1, 0) + 2 * Q + np.roll(Q, -1, 0)) / 4
    Q = Q.mean(0) + (Q - Q.mean(0)) * 1.03; from scipy.spatial import cKDTree; d, i = cKDTree(P).query(V); V += (Q - P)[i] * np.exp(-(d / .016) ** 2)[:, None]; return V, Q
def build(cache="figure.npz", fresh=False, wool=False):
    if os.path.exists(cache) and not fresh: z = np.load(cache); return {k: z[k] for k in z.files}
    V0 = np.load("body0.npy"); G = man.base()[1]; B = G["body"]; rig = pose.Rig(V0); a, c0, ax = pose.figure(rig); C, T = rig(a); zf = C[np.unique(B)][:, 2].min(); C[:, 2] -= zf; o = {}
    # left sole flat on the ground, the shin takes up the difference
    up0 = np.unique(B)
    for sg_ in (1, -1):
        md = (T["foot.L"][:3, 3] * 0 + (T["foot.L"] @ np.r_[rig.head["foot.L"], 1])[:3] + (T["foot.R"] @ np.r_[rig.head["foot.R"], 1])[:3])[0] / 2; q = C[up0]; q = q[(q[:, 2] < .3) & (np.sign(q[:, 0] - md) == sg_)]; ys = np.linspace(q[:, 1].min() + .008, q[:, 1].max() - .008, 13); lo = np.array([q[np.abs(q[:, 1] - y) < .014][:, 2].min() for y in ys]); arch = np.interp(np.linspace(0, 1, 13), [0, .25, .5, .75, 1], [0, 0, .006, .001, 0]); lf = np.sign(C[:, 0] - md) == sg_; C[:, 2] -= lf * (np.interp(C[:, 1], ys, lo - arch) - .001) * (1 - sm(C[:, 2], .08, .42))
    C = slope(C); import flesh; FV, FF = flesh.apply(C, flesh.sculpt(V0))
    hw = rig.W[:, [i for i, k in enumerate(rig.order) if k in ("head", "jaw", "neck01", "neck02", "neck03") or k.startswith(("oris", "levator", "orbic", "oculi", "special", "temporalis", "tongue", "risorius", "eye"))]].sum(1); from scipy.spatial import cKDTree as KT; bi_ = np.unique(B); hf_ = hw[bi_][KT(C[bi_]).query(FV)[1]]; o["body_v"], o["body_f"] = FV, FF[(hf_[FF] < .62).all(1)]
    # head: eyes to eyes, then follow the neck and head bones
    V = H.base(); e = np.mean([H.eye(V, s)[0] for s in ("left", "right")], 0); m = np.mean([c for c, _ in eyes.centres(V0).values()], 0); Th, Tn = T["head"], T["neck01"]
    def seat(P, soft=False):
        sh = np.shape(P); P0 = np.reshape(P, (-1, 3)); X = np.c_[P0 - e + m, np.ones(len(P0))]; r = (X @ Th.T)[:, :3] + [0, 0, RAISE]
        if soft: w = sm(P0[:, 2], .095, .20)[:, None]; r = r * w + (X @ Tn.T)[:, :3] * (1 - w)
        r[:, 2] -= zf
        if soft: k = sm(r[:, 2], 1.48, 1.58)[:, None]; r = r * k + slope(r) * (1 - k)
        return r.reshape(sh)
    inv = np.linalg.inv(Th)
    def unseat(P): r = (np.c_[P + [0, 0, zf - RAISE], np.ones(len(P))] @ inv.T)[:, :3] - m + e; r[:, 2] += .0059 * (1 - sm(r[:, 2], .18, .29)); return r
    t, w = dict(np.load("tunic.npz")), dict(np.load("mantle.npz")); t["V"], w["V"] = slope(t["V"]), slope(w["V"]); t["V"], hem_ = neckline(t["V"], t["F"]); bn = sm(t["V"][:, 1], .0, .04) * sm(t["V"][:, 2], 1.44, 1.52) * (np.abs(t["V"][:, 0]) < .16); t["V"][:, 2] -= bn * .034; t["V"][:, 1] -= bn * .008
    import head as _H0; up_ = np.unique(B); bodyN = _H0.normals(C, B); tn_ = _H0.normals(t["V"], t["F"]); chk = (tn_ * (t["V"] - [0, 0, 1.2]))[(t["V"][:, 2] > 1.1)][:, :2].sum(); tn_ = tn_ if chk > 0 else -tn_; bh = C[up_][:, 2] > 1.30; bN = bodyN[up_]; bN = bN if (bN * (C[up_] - C[up_].mean(0))).sum() > 0 else -bN; th_ = t["V"][:, 2] > 1.25; w = folds.sculpt(w, (np.concatenate([C[up_][bh], t["V"][th_]]), np.concatenate([bN[bh], tn_[th_]])))
    o["tunic_v"], o["tunic_f"], o["mantle_v"], o["mantle_f"] = t["V"], t["F"], w["V"], w["F"]
    v, f, _ = H.compact(V, g.faces("skin")); v, f = H.subdivide(v, f, 2); c = H.Clay(v, f); H.secondary(c); H.stylize(c); H.asymmetry(c); H.tertiary(c, .8)
    # a labourer's neck and a fuller cheek
    z_ = c.V[:, 2]; k_ = 1 - sm(z_, .148, .205); c.V[:, 0] *= 1 + .15 * k_ * sm(z_, .06, .12); my = c.V[(z_ > .13) & (z_ < .15)][:, 1].mean(); c.V[:, 1] = my + (c.V[:, 1] - my) * (1 + .07 * k_ * sm(z_, .06, .12)); mm_ = lambda *p: np.array(p, float) / 1000; c.refresh(); c.push(mm_(48, -92, 252), 15, 2.4, None, True); c.push(np.array([mm_(60, -44, 224), mm_(52, -64, 206)]), 10, 2.6, None, True); c.refresh(); sk = R.Skin(c.V, f)
    mv = unseat(w["V"].astype(float)); mf = w["F"]; nn = np.cross(mv[mf[:, 2]] - mv[mf[:, 0]], mv[mf[:, 3]] - mv[mf[:, 1]]); top = mv[mf].mean(1)[:, 2] > np.percentile(mv[:, 2], 80); mf = mf if nn[top][:, 2].sum() > 0 else mf[:, ::-1]; tv = unseat(t['V'].astype(float)); tf = t['F']; kt = (tv[tf][:, :, 2] > -.10).all(1); cloth = R.Skin(np.concatenate([mv, tv]), np.concatenate([mf, tf[kt] + len(mv)]))
    E_ = [eyes.ball(*(lambda x, r: (x + [0, .0008, 0], r * .99))(*H.eye(V, s)), look=(-.04, -1, -.10)) for s in ("left", "right")]; W = lambda P: seat(H.warp(P));  o["eyes_v"] = W(np.concatenate([E_[0][0], E_[1][0]])); o["eyes_f"] = np.concatenate([E_[0][1], E_[1][1] + len(E_[0][0])])
    lm = H.lm(V); hv, hf, _ = K.head_locks(sk, cloth, **(dict(n=135, accents=95, length=(.25, .345), style=1) if int(wool) == 3 else dict(n=215, accents=170, length=(.27, .36), style=2) if int(wool) == 4 else {})); bv, bf, _ = K.beard_locks(sk); o["hairL_v"], o["hairL_f"], o["beardL_v"], o["beardL_f"] = W(hv), hf, W(bv), bf
    HP = K.strands(sk, body=cloth)
    WP = {1: dict(), 2: dict(turn=(.044, .070), rad=(.0052, .0088), tight=.52, stray_=.15, shrink=.06), 3: dict(turn=(.085, .150), rad=(.0060, .0120), tight=.44, stray_=.18, ramp=(.025, .13), shrink=.0, crimp=.0019), 4: dict(turn=(.085, .135), rad=(.0045, .0085), tight=.30, stray_=.16, ramp=(.03, .13), shrink=.0, crimp=.0006)}.get(int(wool), {})
    rp_ = HP[:, 0]; near_ = np.flatnonzero((np.abs(rp_[:, 0] - .003) < .020) & (rp_[:, 1] > -.050) & (rp_[:, 1] < .050) & (rp_[:, 2] > .355)); tt_ = np.linspace(0, 1, HP.shape[1])[None, :, None]; ex = HP[near_].copy(); shf = np.zeros((len(near_), 1, 3)); shf[:, 0, 0] = -(ex[:, 0, 0] - .003) * 1.25; shf[:, 0, 1] = -.006; ex = ex + shf * (1 - tt_) ** 5 + np.array([0, 0, .0012]) * np.sin(np.pi * np.minimum(tt_ * 5, 1)); HP = np.concatenate([HP, ex]); sk.own = np.r_[sk.own, sk.own[near_]]; print("crown hairs", len(near_))
    if wool:
        HP = K.woolly(HP, sk.own, np.array([0, -.01, .29]), sk.lk["G"], **WP).astype(float); sh0 = HP.shape; x0_ = HP.reshape(-1, 3)
        for c0_ in range(0, len(x0_), 2000000): sd0, N0_, fa0 = sk.dist(x0_[c0_:c0_ + 2000000]); x0_[c0_:c0_ + 2000000] += N0_ * (np.maximum(.0006 - sd0, 0) * (fa0 < .04))[:, None]
        HP = x0_.reshape(sh0)
    o["hair"] = W(HP).astype(np.float32); o["hair_own"] = np.asarray(sk.own, np.int32); del HP; BP = K.beard_strands(sk)
    if wool and int(wool) != 4:
        am = np.where(sk.bl["mus"], .45, 1.) * np.clip(sk.bl["L"] / .026, .45, 1.15); BP = K.woolly(BP, sk.bown, np.array([0, -.05, .22]), sk.bl["G"], seed=31, turn=(.0125, .0205) if wool >= 2 else (.009, .015), rad=(.0017, .0030), K=44, tight=.50, ramp=(.002, .014), stray_=.22, amp_=am, shrink=.0).astype(float); bs_ = BP.shape; xb = BP.reshape(-1, 3); sdb, Nb0, fab = sk.dist(xb); xb += Nb0 * (np.maximum(.0004 - sdb, 0) * (fab < .02))[:, None]; BP = xb.reshape(bs_)
    o["beard"] = W(BP).astype(np.float32); o["brow"] = W(R.brows(sk, n=480)).astype(np.float32); o["lash"] = W(np.concatenate(R.lashes(c.V, lm))).astype(np.float32); o["head_v"], o["head_f"] = seat(H.warp(c.V), True), f[(c.V[f][:, :, 2] > .088).all(1)]
    # the head's neck runs into the body's own neck, no seam
    bt = KT(FV); w_ = 1 - sm(c.V[:, 2], .096, .150); q_ = o["head_v"]; dd, qi = bt.query(q_, k=6); wt = 1 / (dd + 1e-4); import head as _H; Nb_ = _H.normals(FV, FF); near = (FV[qi] * wt[..., None]).sum(1) / wt.sum(1)[:, None] - Nb_[qi[:, 0]] * (.0025 * sm(w_, .6, 1.))[:, None]; o["head_v"] = q_ * (1 - w_[:, None]) + near * w_[:, None]
    # long hair gathers on the back and shoulders instead of standing out from them
    hx, hy = T["neck02"][:3, :3] @ rig.head["neck02"] + T["neck02"][:3, 3], 0; cw = R.Skin(np.concatenate([w["V"].astype(float), t["V"]]), np.concatenate([w["F"], t["F"][(t["V"][t["F"]][:, :, 2] > 1.2).all(1)] + len(w["V"])])); hh = o["hair"]; rg_ = np.random.RandomState(3); bk2 = hh[:, 0, 1] > hx[1] - .035; zc = 1.536 + .018 * np.sin(hh[:, 0, 0] * 70) + rg_.uniform(-.014, .016, len(hh)); lowz = hh[..., 2] < zc[:, None]; first = np.where(lowz.any(1), lowz.argmax(1), hh.shape[1] - 1); kk_ = np.arange(hh.shape[1]) / (hh.shape[1] - 1); pf = np.where(bk2, np.maximum(first, 4), hh.shape[1] - 1)[:, None] * kk_[None]; i0 = np.minimum(pf.astype(int), hh.shape[1] - 2); fr2 = (pf - i0)[..., None]; rw = np.arange(len(hh))[:, None]; hh = hh[rw, i0] * (1 - fr2) + hh[rw, i0 + 1] * fr2
    rx_, ry_ = hh[..., 0] - hx[0], hh[..., 1] - hx[1]; rr = np.hypot(rx_, ry_ * .85); k_ = 1 - sm(hh[..., 2], 1.52, 1.61); lim = .088; r2 = np.where(rr > lim, lim + .30 * (rr - lim), rr); sc_ = 1 + (r2 / np.maximum(rr, 1e-6) - 1) * k_; hh[..., 0] = hx[0] + rx_ * sc_; hh[..., 1] = hx[1] + ry_ * sc_; sh_ = hh.shape; x_ = hh.reshape(-1, 3); m_ = x_[:, 2] < 1.61
    if m_.any():
        Fm = w["F"]; Vm = w["V"].astype(float); nn_ = np.cross(Vm[Fm[:, 2]] - Vm[Fm[:, 0]], Vm[Fm[:, 3]] - Vm[Fm[:, 1]]); bk_ = Vm[Fm].mean(1)[:, 1] > np.percentile(Vm[:, 1], 80); Fm = Fm if nn_[bk_][:, 1].sum() > 0 else Fm[:, ::-1]; cm = R.Skin(Vm, Fm); Ft = t["F"][(t["V"][t["F"]][:, :, 2] > 1.2).all(1)]; ct = R.Skin(t["V"], Ft)
        idx_ = np.flatnonzero(m_); sd_t, N_t, far_t = ct.dist(x_[idx_]); x_[idx_] += N_t * (np.maximum(.003 - sd_t, 0) * (far_t < .05))[:, None]
        pass
    hs = R.Skin(o["head_v"], f); up2 = (x_[:, 2] > 1.745) & (int(wool) not in (3, 4)); sd2, N2_, far2 = hs.dist(x_[up2]); x_[up2] -= N2_ * (np.maximum(sd2 - .0105, 0) * .92 * sm(x_[up2][:, 2], 1.745, 1.785))[:, None]
    o["hair"] = x_.reshape(sh_).astype(np.float32)
    # staff: exactly where the hand was closed on it
    pc = c0 - [0, 0, zf]; pc = slope(pc[None])[0]; bot, L = pc - ax * pc[2] / ax[2], 1.90
    from sys import path; path.insert(0, "."); from nz import noise, grid_faces
    u = np.linspace(0, 1, 90); th = np.arange(20) * 2 * np.pi / 20; s1 = n1(np.cross(ax, [0, 1, 0])); s2 = np.cross(ax, s1); held = np.exp(-((u * L - np.linalg.norm(pc - bot)) / .16) ** 2); by = (.010 * np.sin(u * 7 + 1) + .005 * np.sin(u * 17)) * (1 - held); r = .0165 * (1 - .10 * u + .10 * noise(np.stack([u * 11, 0 * u], -1), 4)) + .0035 * sum(np.exp(-((u - k) / .010) ** 2) for k in (.18, .37, .81, .93)) * (1 - held); bend = np.maximum(u - .78, 0) ** 2; c3 = bot + ax * (u * L)[:, None] + s1 * (by * (1 - sm(u, .7, .8)))[:, None] + s1 * (1.05 * bend)[:, None] - ax * (.9 * bend)[:, None]; rr = r[:, None] * (1 + .07 * noise(np.stack([np.cos(th)[None] * 1.4 + 0 * u[:, None], np.sin(th)[None] * 1.4 + 0 * u[:, None], u[:, None] * 26 + 0 * th[None]], -1), 8)); SV = c3[:, None] + (np.cos(th)[None] * rr)[..., None] * s1 + (np.sin(th)[None] * rr)[..., None] * s2; o["staff_v"], o["staff_f"] = SV.reshape(-1, 3), grid_faces(90, 20, True)
    # fingertips: even out the joint rings the subdivision leaves on the open hand
    tj = lambda k_: (T[k_] @ np.r_[rig.head[k_], 1])[:3] - [0, 0, zf]; tips = [tj(f"finger{i_}-{j_}.L") for i_ in (1, 2, 3, 4, 5) for j_ in (2, 3)] + [(T[f"finger{i_}-3.L"] @ np.r_[(rig.head[f"finger{i_}-3.L"] * .5 + rig.tail[f"finger{i_}-3.L"] * .5), 1])[:3] - [0, 0, zf] for i_ in (1, 2, 3, 4, 5)]; from scipy.spatial import cKDTree as K3; ws_ = np.exp(-(K3(np.array(tips)).query(o["body_v"])[0] / .019) ** 4)[:, None]; e_ = np.concatenate([FF[:, [0, 1]], FF[:, [1, 2]], FF[:, [2, 3]], FF[:, [3, 0]]]); import scipy.sparse as sp_; n_ = len(o["body_v"]); A_ = sp_.coo_matrix((np.ones(2 * len(e_)), (np.r_[e_[:, 0], e_[:, 1]], np.r_[e_[:, 1], e_[:, 0]])), shape=(n_, n_)).tocsr(); A_.data[:] = 1; A_ = sp_.diags(1 / np.maximum(np.asarray(A_.sum(1)).ravel(), 1)) @ A_
    # belt: a flat woven sash wound twice at the waist, tied at the front, ends hanging
    nx, nv = int(w["nx"]), int(w["nv"]); MV = w["V"].reshape(nv, nx, 3); fr_ = int(nx * .52); mb = MV[:, fr_:].reshape(-1, 3); zb = t["V"][t["belt"]][:, 2].mean(); bz = t["V"][np.abs(t["V"][:, 2] - zb) < .016]; cb = t["V"][t["belt"]].mean(0); bz = bz[np.abs(bz[:, 0] - cb[0]) < .20]; mb = mb[(np.abs(mb[:, 2] - zb) < .02) & (mb[:, 0] < cb[0])]; A = np.linspace(-np.pi, np.pi, 241)[:-1]
    def ring(P, pc_): an = np.arctan2(P[:, 1] - cb[1], P[:, 0] - cb[0]); R_ = np.hypot(P[:, 0] - cb[0], P[:, 1] - cb[1]); return np.array([np.percentile(R_[k], pc_) if (k := np.abs((an - x + np.pi) % (2 * np.pi) - np.pi) < .10).any() else 0 for x in A])
    ker = np.exp(-(np.arange(-14, 15) / 5.) ** 2); ker /= ker.sum(); wrap = lambda q: np.convolve(np.r_[q[-14:], q, q[:14]], ker, "valid"); ra = wrap(ring(t["V"][t["belt"]], 85)) + .002; ra = wrap(ra); # the shepherd's club lies along his left hip, pushed slantwise through the sash and pressed into the cloth
    tv_ = t["V"]; tan_ = np.arctan2(tv_[:, 1] - cb[1], tv_[:, 0] - cb[0]); tr2 = np.hypot(tv_[:, 0] - cb[0], tv_[:, 1] - cb[1]); zh = lambda an_: zb - .105 * np.interp(an_, A, ra) * np.cos(an_)
    def on(an_, z0_, cl): k__ = (np.abs(tan_ - an_) < .13) & (np.abs(tv_[:, 2] - z0_) < .025) & (tr2 < .30); rr__ = np.percentile(tr2[k__], 65) + cl; return np.array([cb[0] + rr__ * np.cos(an_), cb[1] + rr__ * np.sin(an_), z0_])
    kA, kB = -.98, -.50; pt, pl = on(kA, zh(kA) + .070, .010), on(kB, zh(kB) - .215, .010); axr = (pt - pl) / np.linalg.norm(pt - pl); RR0 = .0115; d_ = tv_ - pl; al = d_ @ axr; off = d_ - al[:, None] * axr; di = np.linalg.norm(off, axis=1); o3 = np.array([np.cos(-.74), np.sin(-.74), 0]); near_ = (di < .05) & (al > -.10) & (al < .36) & (tr2 < .30); hh_ = off @ o3; lat = np.sqrt(np.maximum(di ** 2 - hh_ ** 2, 0)); want_ = -RR0 * .55 + np.maximum(lat - RR0, 0) * .9; push = np.maximum(hh_ - want_, 0) * near_ * np.exp(-(lat / .030) ** 4); t["V"] = tv_ - o3 * push[:, None]
    sb = (zb - pl[2]) / axr[2]; pc_ = pl + axr * sb; ka_ = np.arctan2(pc_[1] - cb[1], pc_[0] - cb[0]); rk_ = np.hypot(pc_[0] - cb[0], pc_[1] - cb[1]); ra = ra + max(rk_ + RR0 + .0035 - float(np.interp(ka_, A, ra)), 0) * 1.25 * np.exp(-(np.abs(A - ka_) / .135) ** 2.2);  at_ = np.arctan2(t["V"][:, 1] - cb[1], t["V"][:, 0] - cb[0]); rt_ = np.hypot(t["V"][:, 0] - cb[0], t["V"][:, 1] - cb[1]); lim_ = np.interp(at_, np.r_[A, np.pi], np.r_[ra, ra[0]]) - .004; k_ = (rt_ < .26) * (1 - sm(np.abs(t["V"][:, 2] - zb + .105 * (t["V"][:, 0] - cb[0])), .026, .036)); rn_ = rt_ - k_ * np.maximum(rt_ - lim_, 0); t["V"][:, 0] = cb[0] + rn_ * np.cos(at_); t["V"][:, 1] = cb[1] + rn_ * np.sin(at_); o["tunic_v"] = t["V"]
    ra = wrap(ra); BV, BF = [], []; nb = 0; print("belt girth cm", round(float((ra * 2 * np.pi / 240).sum() * 100), 1), "height", round(float(zb), 3))
    def add(V_, F_): nonlocal nb; BV.append(V_.reshape(-1, 3)); BF.append(F_ + nb); nb += V_.size // 3
    from sys import path as pth; pth.append("."); from nz import grid_faces as gfc
    prof = [(-1, 0), (-1, .7), (-.86, 1.15), (-.5, 1.), (0, 1.08), (.5, 1.), (.86, 1.15), (1, .7), (1, 0), (0, 0)]
    for dz, hh, th_, off, tilt in ((-.004, .0255, .0030, 0, .0), (.006, .0235, .0030, .0026, .009)):
        zz = zb - .105 * ra * np.cos(A) - .006 * (np.sin(A) < 0) * np.abs(np.sin(A)) + dz + tilt * np.cos(A - 1.1); RR = ra + off + .0012 * np.sin(A * 7 + off * 900) ; V_ = np.stack([np.stack([cb[0] + (RR + th_ * b_ + .0016 * np.sin(A * 5 + a_ * 7) * abs(b_) + .0008 * np.sin(A * 13 - a_ * 9)) * np.cos(A), cb[1] + (RR + th_ * b_ + .0016 * np.sin(A * 5 + a_ * 7) * abs(b_) + .0008 * np.sin(A * 13 - a_ * 9)) * np.sin(A), zz + hh * a_], -1) for a_, b_ in prof], 1); F_ = gfc(240, len(prof), True); wr_ = np.stack([np.array([(239) * len(prof) + k, k, (k + 1) % len(prof), 239 * len(prof) + (k + 1) % len(prof)]) for k in range(len(prof))]); add(V_, np.concatenate([F_, wr_]))
    ak = -1.78; rk = np.interp(ak, A, ra) + .008; kn = np.array([cb[0] + rk * np.cos(ak), cb[1] + rk * np.sin(ak), zb - .105 * rk * np.cos(ak) - .006]); ou = np.array([np.cos(ak), np.sin(ak), 0]); sd = np.array([-ou[1], ou[0], 0])
    def ribbon(P, wd, th_, wdir):                              # a flat strip along a path
        P = np.asarray(P); tg = np.gradient(P, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); W_ = wdir - (wdir * tg).sum(1, keepdims=True) * tg; W_ /= np.linalg.norm(W_, axis=1, keepdims=True); N_ = np.cross(tg, W_); wd = np.broadcast_to(wd, len(P)); add(np.stack([P + W_ * (wd * a_)[:, None] + N_ * th_ * (b_ + .9 * np.cos(a_ * 5)) for a_, b_ in [(-1, -1), (-.5, -1), (0, -1), (.5, -1), (1, -1), (1, 1), (.5, 1), (0, 1), (-.5, 1), (-1, 1)]], 1), gfc(len(P), 10, True))
    q_ = np.linspace(0, 2 * np.pi, 121)[:-1]; tk = np.stack([np.sin(q_) + 2 * np.sin(2 * q_), np.cos(q_) - 2 * np.cos(2 * q_), -np.sin(3 * q_)], -1) / 3; Kc = kn + sd * (tk[:, 0] * .0165)[:, None] + np.array([0, 0, 1.]) * (tk[:, 1] * .0175)[:, None] + ou * (tk[:, 2] * .018 + .010)[:, None]; tg = np.roll(Kc, -1, 0) - np.roll(Kc, 1, 0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); n_1 = np.cross(tg, ou); n_1 /= np.linalg.norm(n_1, axis=1, keepdims=True); n_2 = np.cross(tg, n_1); kk = np.arange(12) * 2 * np.pi / 12; tb = Kc[:, None] + (np.cos(kk) * .0088)[None, :, None] * n_1[:, None] + (np.sin(kk) * .0060)[None, :, None] * n_2[:, None]; ii, jj = np.meshgrid(np.arange(120), np.arange(12), indexing="ij"); add(tb, np.stack([ii * 12 + jj, (ii + 1) % 120 * 12 + jj, (ii + 1) % 120 * 12 + (jj + 1) % 12, ii * 12 + (jj + 1) % 12], -1).reshape(-1, 4)); ends = []
    for sg_, ln_ in ((-1, .27), (1, .215)):
        P = []; 
        for x in np.linspace(0, 1, 30): p_ = kn + sd * sg_ * (.004 + .030 * x) - np.array([0, 0, 1]) * ln_ * x; m_ = np.hypot(t["V"][:, 0] - p_[0], t["V"][:, 2] - p_[2]) < .016; m_ &= t["V"][:, 1] < cb[1]; p_[1] = min(t["V"][m_][:, 1].min() - .006 if m_.any() else p_[1], kn[1] + .02); P.append(p_)
        P = np.array(P); P[:, 1] = np.convolve(np.pad(P[:, 1], 4, "edge"), np.ones(9) / 9, "valid"); P[0] = kn + ou * .004; xl = np.linspace(0, 1, 30); wv = sd[None] * np.cos(.5 * np.sin(xl * 4 + sg_))[:, None] + ou[None] * np.sin(.5 * np.sin(xl * 4 + sg_))[:, None]; P = P + sd * (.004 * np.sin(xl * 5 + sg_ * 2))[:, None]; ribbon(P, .013 + .006 * xl, .0022, wv); ends += [P[-1] + sd * b_ * .017 + ou * .001 + np.array([sd[0] * b_ * .004, 0, -.032 * (1 + .1 * np.sin(b_ * 9))]) * np.linspace(0, 1, 10)[:, None] for b_ in np.linspace(-1, 1, 14)]
    o["belt_v"], o["belt_f"] = np.concatenate(BV), np.concatenate(BF)
    # the rod of Psalm 23: a short knobbed club pushed through the sash at his left hip
    LR = .375; b0 = pl - axr * .035; u = .5 - .5 * np.cos(np.linspace(0, np.pi, 90)); th = np.arange(28) * 2 * np.pi / 28; e1 = np.cross(axr, o3); e1 /= np.linalg.norm(e1); e2 = np.cross(axr, e1); hd = np.sqrt(np.clip(1 - ((u - .905) / .095) ** 2, 0, 1)); rr_ = RR0 * (1.0 - .12 * (1 - u)) + .0006 * np.sin(u * 27) + .0135 * hd ** 1.5; rr_ *= np.sqrt(np.clip(1 - np.clip((u - .93) / .07, 0, 1) ** 2, 1e-4, 1)) * np.sqrt(np.clip(1 - np.clip(1 - u / .03, 0, 1) ** 2, 1e-4, 1)); jit = 1 + (.07 * np.sin(2 * th + 1)[None] + .05 * np.sin(3 * th + u[:, None] * 9)) * (.35 + 1.0 * hd[:, None]); cr = b0 + axr * (u * LR)[:, None] + e1 * (.004 * np.sin(u * 5))[:, None] + e1 * (.006 * hd ** 2)[:, None]; RV = cr[:, None] + (np.cos(th) * jit * rr_[:, None])[..., None] * e1 + (np.sin(th) * jit * rr_[:, None])[..., None] * e2; o["rod_v"], o["rod_f"] = RV.reshape(-1, 3), gfc(90, 28, True)
    # woven letters, fringe, and tzitzit on the four corners
    o["band_v"], o["band_f"] = folds.letters(w); o["fringe"] = np.concatenate([folds.fringe(w)[:, np.linspace(0, 11, 10).round().astype(int)], np.array(ends)]).astype(np.float32); o["tassel"] = folds.tzitzit(w).astype(np.float32)
    # sandals: three-layer sole cut to the foot, one thong between the toes, straps over the instep and round the ankle
    from scipy.spatial import ConvexHull, cKDTree
    SV_, SF_ = [], []; n0 = 0; C = o['body_v']; up = np.unique(o["body_f"]); LIFT = .011
    def addmesh(P, F_): 
        global_n = sum(len(x) for x in SV_); SV_.append(P); SF_.append(F_ + global_n)
    for sg in (1, -1):
        ft = C[up]; ft = ft[(ft[:, 2] < .16) & (np.sign(ft[:, 0] - .03) == sg)]; low = ft[ft[:, 2] < .030]; h_ = low[ConvexHull(low[:, :2]).vertices][:, :2]; cc = h_.mean(0); cl = np.vstack([h_, h_[:1]]); d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cl, axis=0), axis=1))]; uu = np.linspace(0, d_[-1], 97)[:-1]; ol = np.stack([np.interp(uu, d_, cl[:, i]) for i in (0, 1)], -1)
        for _ in range(6): ol = (np.roll(ol, 1, 0) + 2 * ol + np.roll(ol, -1, 0)) / 4
        ol = cc + (ol - cc) * (1 + .007 / np.linalg.norm(ol - cc, axis=1, keepdims=True)); prof = [(0, -.011), (.97, -.011), (1., -.009), (1., -.0075), (.985, -.007), (1., -.0065), (1., -.0035), (.985, -.003), (1., -.0025), (1., .0003), (.97, .0015), (0, .0010)]; rings = np.stack([np.c_[cc + (ol - cc) * max(a_, .002), np.full(96, z_)] for a_, z_ in prof]); addmesh(rings.reshape(-1, 3), grid_faces(len(prof), 96, True))
        tr = cKDTree(ft); toe = ft[ft[:, 1].argmin()]; heel = ft[ft[:, 1].argmax()]; ax_ = n1((toe - heel) * [1, 1, 0]); sd_ = np.array([-ax_[1], ax_[0], 0]); Lf = (toe - heel) @ ax_; rel = lambda P: ((P - heel) @ ax_ / Lf, (P - heel) @ sd_)
        fu, fs = rel(ft); med = -sg if sd_[0] > 0 else sg                                  # which side is the inner side
        def band(cent, nrm_up=1, half=.0056, close=False):
            q = tr.query(cent)[1]; m_ = len(cent); c1 = ft[q] * .55 + cent * .45; pc1 = c1.copy(); c1 = np.stack([np.convolve(np.pad(c1[:, k__], 3, 'wrap' if np.allclose(cent[0], cent[-1]) else 'edge'), np.ones(7) / 7, 'valid') for k__ in range(3)], -1); tg = np.gradient(c1, axis=0) if not close else np.roll(c1, -1, 0) - np.roll(c1, 1, 0); tg = tg / (np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9); ct = np.array([ft[np.abs(fu - ((x - heel) @ ax_ / Lf)) < .05].mean(0) if (np.abs(fu - ((x - heel) @ ax_ / Lf)) < .05).any() else ft.mean(0) for x in c1]); ou = c1 - ct; ou = ou - (ou * tg).sum(1, keepdims=True) * tg; ou = ou / (np.linalg.norm(ou, axis=1, keepdims=True) + 1e-9); wd_ = np.cross(tg, ou); sec = [(-1, 0), (-1, 1), (-.4, 1.5), (.4, 1.5), (1, 1), (1, 0)]; P = np.stack([c1 + wd_ * half * a_ + ou * (.0016 * b_ + (.0014 if close or np.allclose(cent[0], cent[-1]) else .0002)) for a_, b_ in sec], 1); F_ = grid_faces(m_, 6, True); addmesh(P.reshape(-1, 3), F_)
        def over(u0, u1, n=40):                                      # an arch across the top of the foot
            out = []
            for f_ in np.linspace(-1, 1, n):
                uu_ = u0 + (u1 - u0) * (f_ + 1) / 2; P = ft[(np.abs(fu - uu_) < .028) & (ft[:, 2] < .098)]; ps = (P - heel) @ sd_; mid_ = (ps.min() + ps.max()) / 2; z0_ = .006; aa_ = np.arctan2(P[:, 2] - z0_, -(ps - mid_)); rr_ = np.hypot(P[:, 2] - z0_, ps - mid_); an = .05 + (f_ + 1) / 2 * (np.pi - .10); near_ = np.abs(aa_ - an) < .13; R_ = np.percentile(rr_[near_], 97) + .0012 if near_.any() else out[-1][3] if out else .04; out.append(np.r_[heel * [1, 1, 0] + ax_ * uu_ * Lf + sd_ * (mid_ - R_ * np.cos(an)) + np.array([0, 0, z0_ + R_ * np.sin(an)]), R_])
            out = [x[:3] for x in out]
            out = np.array(out)
            for _ in range(5): out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
            return out + np.array([0, 0, .0010])
        band(over(.64, .70), half=.0060); va = over(.56, .56, 41); vb = over(.27, .27, 41); vt = np.abs(np.linspace(-1, 1, 41))[:, None] ** 1.2; vv = np.array([over(.56 - .29 * abs(x_) ** 1.2, .56 - .29 * abs(x_) ** 1.2, 41)[i_] for i_, x_ in enumerate(np.linspace(-1, 1, 41))]); vv[1:-1] = (vv[:-2] + 2 * vv[1:-1] + vv[2:]) / 4; band(vv, half=.0050)
        S_ = "L" if sg > 0 else "R"; pj = lambda k_: (T[k_] @ np.r_[rig.head[k_], 1])[:3]; p1 = (pj(f"toe1-2.{S_}") + pj(f"toe2-2.{S_}")) / 2; p2 = heel + ax_ * .672 * Lf + sd_ * np.median(fs[np.abs(fu - .60) < .03]); th_l = []
        for x in np.linspace(0, 1, 18): p_ = p1 * (1 - x) + p2 * x; m_ = np.hypot(ft[:, 0] - p_[0], ft[:, 1] - p_[1]) < .007; p_[2] = (ft[m_][:, 2].max() if m_.any() else .012) + .0025; th_l.append(p_)
        th_l = np.array(th_l); th_l[0, 2] = .003; band(th_l, half=.0036)
        zk = .088; an = ft[np.abs(ft[:, 2] - zk) < .010]; ca_ = an.mean(0); th_ = np.linspace(0, 2 * np.pi, 49); ring = np.array([ca_ + np.array([np.cos(x), np.sin(x), 0]) * (((an - ca_)[:, :2] @ np.array([np.cos(x), np.sin(x)])).max() * .93 + .002) for x in th_]); band(ring)
    o["sandal_v"], o["sandal_f"] = np.concatenate(SV_), np.concatenate(SF_)
    for k_ in list(o):
        if k_.endswith("_v") or k_ in ("hair", "beard", "brow", "lash", "tassel", "fringe"): o[k_] = o[k_] + (0 if k_ == "staff_v" else np.array([0, 0, LIFT], o[k_].dtype))
    o["focus"] = np.r_[seat(np.array([0, -.10, .27])), pc]; np.savez(cache, **o); return o
