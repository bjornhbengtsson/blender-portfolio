"""The Shepherd: MakeHuman base body (CC0) posed by its own skeleton, hair, and garments cut to fit for the cloth simulation. He faces +Y."""
import json, numpy as np
from scipy.spatial import cKDTree
from nz import *
D = "/home/claude/world/"
def load():
    v, f, cur, G = [], [], None, {}
    for l in open(D + "base.obj"):
        p = l.split()
        if not p: continue
        if p[0] == "v": v.append([float(x) for x in p[1:4]])
        elif p[0] == "g": cur = p[1]
        elif p[0] == "f": G.setdefault(cur, []).append([int(x.split("/")[0]) - 1 for x in p[1:]])
    v = np.array(v)
    for t in ("caucasian-male-young", "universal-male-young-averagemuscle-averageweight"):
        for l in open(D + t + ".target"):
            p = l.split()
            if p and p[0][0] != "#": v[int(p[0])] += [float(x) for x in p[1:4]]
    sk = json.load(open(D + "default.mhskel")); W = json.load(open(D + "default_weights.mhw"))["weights"]
    J = {k: v[i].mean(0) for k, i in sk["joints"].items()}; s = 1.80 / (v[np.unique(np.concatenate([np.ravel(q) for q in G["body"]]))][:, 1].ptp() if hasattr(np.ndarray, "ptp") else np.ptp(v[np.unique(np.concatenate([np.ravel(q) for q in G["body"]]))][:, 1]))
    conv = lambda a: np.stack([-a[..., 0], a[..., 2], a[..., 1]], -1) * s; bv = np.unique(np.concatenate([np.ravel(q) for q in G["body"]])); V = conv(v); z0 = V[bv][:, 2].min(); V[:, 2] -= z0
    J = {k: conv(q) - [0, 0, z0] for k, q in J.items()}; B = sk["bones"]; head = {k: J[b["head"]] for k, b in B.items()}; par = {k: b["parent"] for k, b in B.items()}; order = []
    def add(k):
        if k in order: return
        if par[k]: add(par[k])
        order.append(k)
    [add(k) for k in B]; ix = {k: i for i, k in enumerate(order)}; re = -np.ones(len(V), int); re[bv] = np.arange(len(bv)); M = np.zeros((len(bv), len(order)))
    for k, lst in W.items():
        for i, w in lst:
            if re[i] >= 0: M[re[i], ix[k]] += w
    M /= M.sum(1, keepdims=True) + 1e-9; return dict(V=V[bv], F=re[np.array(G["body"])], W=M, order=order, head=head, par=par, tail={k: J[b["tail"]] for k, b in B.items()})
def R(axis, a):
    c, s = np.cos(a), np.sin(a); return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]
def skin(H, ang, root=np.zeros(3)):
    """ang: bone -> rotation matrix in world axes, applied at the bone's head after its parent."""
    T = {}
    for k in H["order"]:
        p = H["par"][k]; A = np.eye(4) if p is None else T[p]
        if p is None: A = A.copy(); A[:3, 3] += root
        if k in ang: h = H["head"][k]; L = np.eye(4); L[:3, :3] = ang[k]; L[:3, 3] = h - ang[k] @ h; A = A @ L
        T[k] = A
    M = np.stack([T[k] for k in H["order"]]); X = np.c_[H["V"], np.ones(len(H["V"]))]; return np.einsum("vb,bij,vj->vi", H["W"], M[:, :3], X, optimize=True), T
def walk(ph, amp=1.0):
    """Joint angles at step phase ph (one full cycle is 2 pi); slow, upright stroll. Right hand holds the staff."""
    a = {}
    for sd, o in (("L", 0.), ("R", np.pi)):
        q = ph + o; hip = .215 * np.sin(q) * amp; kn = amp * (.12 + .46 * np.maximum(0, np.cos(q)) ** 1.5); an = amp * .22 * np.sin(q - .9)
        a["upperleg01." + sd] = R("x", hip + .05) @ R("y", (.05 if sd == "L" else -.05)); a["lowerleg01." + sd] = R("x", -kn); a["foot." + sd] = R("x", an + kn * .35)
    a["spine03"] = R("x", -.05) @ R("z", .05 * np.sin(ph)); a["spine01"] = R("y", .018 * np.sin(ph)); a["neck02"] = R("x", -.05); a["head"] = R("z", -.16 + .03 * np.sin(ph * .5)) @ R("x", -.04)
    # arms down from the rest pose; left stays inside the mantle, right is bent forward to the staff
    a["upperarm01.L"] = R("x", .05 + .07 * np.sin(ph)) @ R("y", -.72); a["lowerarm01.L"] = R("x", .30) @ R("y", -.05)
    a["upperarm01.R"] = R("x", .36 + .05 * np.sin(ph)) @ R("y", .80); a["lowerarm01.R"] = R("x", 1.02 + .05 * np.sin(ph)) @ R("y", .20)
    for f in range(1, 6):
        for k, c in ((1, .9), (2, 1.1), (3, .7)): a[f"finger{f}-{k}.R"] = R("z", (.9 if f > 1 else -.3) * c)
    return a
def radial(P, c, zs, nt, band=.035, smooth=5):
    """Outer radius of the body around axis c for each height and angle."""
    th = (np.arange(nt) + .5) / nt * 2 * np.pi - np.pi; q = P[:, :2] - c; a = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(*q.T); out = np.zeros((len(zs), nt))
    for i, z in enumerate(zs):
        m = np.abs(P[:, 2] - z) < band; dirs = np.stack([np.cos(th), np.sin(th)], -1)
        pts = q[m]; sup = (pts @ dirs.T).max(0) if len(pts) else np.full(nt, .06)      # support function: a taut wrap
        # radius of the wrap along each direction: min over tangent lines
        cosd = np.cos(th[:, None] - th[None]); rr = np.where(cosd > .15, sup[None] / np.maximum(cosd, .15), 9).min(1); out[i] = rr
    from scipy.ndimage import gaussian_filter; return th, gaussian_filter(out, (1.0, smooth), mode=("nearest", "wrap"))
def garments(P, bones, H):
    """Tunic and mantle as meshes around the starting pose. Returns dict of (V, F, pin)."""
    ar = H["W"][:, [i for i, k in enumerate(H["order"]) if k.endswith(".R") and any(s in k for s in ("lowerarm", "wrist", "finger", "metacarpal"))]].sum(1); hd = P[:, 2] > 1.515; body = P[(ar < .3) & ~hd]; sp = H['W'][:, [i for i, k in enumerate(H['order']) if k in ('spine01', 'spine02', 'spine03', 'spine04')]].sum(1) > .6; c = np.array([(P[sp][:, k].min() + P[sp][:, k].max()) / 2 for k in (0, 1)])
    out = {}
    nt, nz_ = 140, 58; legs = body[np.abs(body[:, 0] - c[0]) < .21]; zs = np.linspace(1.16, .055, nz_); th, r = radial(legs, c, zs, nt); k = np.linspace(0, 1, nz_)[:, None]; r = np.maximum.accumulate(r * (1 - .0 * k), 0) ; r = np.minimum(r, .30); r = r + .018 + .085 * k ** 1.2 + (.004 + .024 * k) * (np.sin(13 * th + 1.4 * np.sin(3 * th))[None] + .5 * np.sin(21 * th + 2.)[None])
    V = np.stack([c[0] + r * np.cos(th), c[1] + r * np.sin(th), np.broadcast_to(zs[:, None] + .012 * np.sin(2 * th)[None] * k, r.shape)], -1); tz, tth, tr = zs, th, r; out["tunic"] = (V.reshape(-1, 3), grid_faces(nz_, nt, True), (np.broadcast_to(1 - sm(k, .02, .22), r.shape)).ravel())
    nt, nz_ = 180, 70; u = np.linspace(0, 1, nz_)[:, None]; th = np.linspace(np.pi / 2 - .28, np.pi / 2 - .28 - (2 * np.pi - .62), nt)      # opens at the front, a little to his right
    back = .5 - .5 * np.sin(th); right = np.cos(th); hem = .60 - .13 * right * back - .10 * (right > 0) * right + .16 * sm(-right, .3, 1); zg = np.linspace(1.53, .35, 200); tg, rg = radial(body, c, zg, 360, .03, 6)
    from scipy.interpolate import RegularGridInterpolator; tw = np.r_[tg - 2 * np.pi, tg, tg + 2 * np.pi]; it = RegularGridInterpolator((-zg, tw), np.c_[rg, rg, rg], bounds_error=False, fill_value=None); us = .16; TT = np.broadcast_to(th[None], (nz_, nt)); tt = (TT + np.pi) % (2 * np.pi) - np.pi; zs = 1.385
    k = np.clip(u / us, 0, 1); r1 = it(np.stack([np.full(nt, -zs), tt[0]], -1)); Z = np.where(u < us, 1.545 - (1.545 - zs) * k ** 2.0, zs - (zs - hem)[None] * np.clip((u - us) / (1 - us), 0, 1)); r = np.where(u < us, .070 + (r1[None] - .070) * k ** .9, it(np.stack([-Z, tt], -1))); low = sm(u, .45, 1.); hip = it(np.stack([np.full(nt, -1.02), tt[0]], -1)); r = np.where(Z < 1.02, np.maximum(r, hip[None] * .98), r)
    diag = th[None] * 13 + (1.45 - Z) * 9.; f = np.sin(diag + .9 * np.sin(2.3 * diag / 5)) + .45 * np.sin(2.13 * diag + 1.); r = r + .020 + .012 * sm(u, 0, .1) + (.004 + .030 * sm(u, .08, .75)) * f * .8 + .035 * low
    ti = RegularGridInterpolator((-tz, np.r_[tth - 2 * np.pi, tth, tth + 2 * np.pi]), np.c_[tr, tr, tr], bounds_error=False, fill_value=None); r = np.where(Z < 1.20, np.maximum(r, ti(np.stack([-np.clip(Z, .06, 1.159), tt], -1)) + .030 * sm(-Z, -1.24, -1.14)), r)
    V = np.stack([c[0] + r * np.cos(TT), c[1] + r * np.sin(TT), Z], -1); pin = (1 - sm(u, .05, .20)) * np.ones_like(Z); out["mantle"] = (V.reshape(-1, 3), grid_faces(nz_, nt)[:, ::-1], pin.ravel()); return out, c
def hair(P, H, seed=4, n=7000):
    """Shoulder-length waves, as tapered locks rooted on the scalp."""
    rs = np.random.RandomState(seed); hi = [i for i, k in enumerate(H["order"]) if k == "head"][0]; hw = H["W"][:, hi]; m = hw > .6; c = P[m].mean(0); top = P[m][:, 2].max(); fr = P[m][:, 1].max(); q = P - c; scalp = np.flatnonzero(m & (P[:, 2] > c[2] - .055 + .13 * sm(q[:, 1], -.04, .05)) & (q[:, 1] < .072)); sk = P[(P[:, 2] > 1.25)]; tr = cKDTree(sk); nm = {}
    V, F, S, Rt = [], [], [], []; seg = 18; t = np.linspace(0, 1, seg); ctr = c + [0, -.005, .0]
    for i in range(n):
        r = scalp[rs.randint(len(scalp))]; p = P[r] + rs.normal(size=3) * .004; d = p - ctr; d /= np.linalg.norm(d); side = np.sign(p[0] - c[0]) if abs(p[0] - c[0]) > .012 else rs.choice([-1, 1]); goal = 1.40 + rs.uniform(-.03, .07); L = max(p[2] - goal, .05) * 1.12 + .10 * (p[2] > top - .06); ln = L / (seg - 1); x = p.copy(); v = d * .55 + np.array([side * .5 * (p[2] > top - .07), -.35 if p[1] > c[1] else -.1, .05]); pts = [x.copy()]; f1, f2, a1 = rs.uniform(0, 6.3), rs.uniform(0, 6.3), rs.uniform(.6, 1.2)
        for j in range(1, seg):
            v = v * .72 + np.array([0, -.03, -.40]); v = v / np.linalg.norm(v); w = np.array([np.sin(j * .95 + f1), np.cos(j * .85 + f2), 0]) * .42 * a1 * min(1, j / 5); x = x + (v + w * .55) * ln; dd, k = tr.query(x); o = x - ctr; lim = .010 + rs.uniform(0, .026) * min(1, j / 5)
            if dd < lim: nn = x - sk[k]; nn = nn / (np.linalg.norm(nn) + 1e-6) if dd > .004 else o / np.linalg.norm(o); x = sk[k] + nn * lim + 0 * o
            pts.append(x.copy())
        q = np.array(pts); g = np.gradient(q, axis=0); g /= np.linalg.norm(g, axis=1, keepdims=True); a = np.cross(g, q - ctr); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; b = np.cross(a, g); wd = rs.uniform(.0011, .0030) * (np.sin(np.pi * (.28 + .68 * t))); o = len(V)
        V.extend(np.stack([q - a * wd[:, None], q + b * wd[:, None] * .6, q + a * wd[:, None], q - b * wd[:, None] * .6], 1).reshape(-1, 3)); F.extend((o + 4 * j + k, o + 4 * j + (k + 1) % 4, o + 4 * j + 4 + (k + 1) % 4, o + 4 * j + 4 + k) for j in range(seg - 1) for k in range(4)); S += [rs.uniform()] * (4 * seg); Rt += list(np.repeat(t, 4))
    return np.array(V), np.array(F), np.array(S), np.array(Rt)

def beard(P, H, seed=9, n=2600):
    """A full, short beard: fine locks from cheek, lip and chin."""
    rs = np.random.RandomState(seed); hw = H["W"][:, H["order"].index("head")]; jw = sum(H["W"][:, H["order"].index(k)] for k in ("jaw", "oris01", "oris02", "oris05", "special04") if k in H["order"]); c = P[hw > .6].mean(0); near = (np.linalg.norm(P - c, axis=1) < .17); nose = P[near][P[near][:, 1].argmax()]; d = P - nose
    m = near & (d[:, 2] < -.022) & (d[:, 2] > -.125) & (d[:, 1] > -.105) & ~((np.abs(d[:, 0]) < .025) & (np.abs(d[:, 2] + .047) < .010)) & ~((d[:, 2] > -.050) & (np.abs(d[:, 0]) > .030) & (d[:, 1] > -.055)); idx = np.flatnonzero(m); V, F, S_, T_ = [], [], [], []; seg = 7; t = np.linspace(0, 1, seg)
    for i in range(n):
        p = P[idx[rs.randint(len(idx))]] + rs.normal(size=3) * .003; o = p - (c + [0, -.02, -.02]); o /= np.linalg.norm(o); L = rs.uniform(.030, .062) * (1.25 if p[2] < nose[2] - .07 else .8); g = o * .55 + np.array([0, .10, -.85]) + rs.normal(size=3) * .22; g /= np.linalg.norm(g); s = np.cross(g, o); s /= np.linalg.norm(s) + 1e-9; w = rs.uniform(.0008, .0020) * np.sin(np.pi * (.3 + .66 * t)); ph = rs.uniform(0, 6.3)
        q = p + o * (.010 * np.sin(t * 2))[:, None] + g * (L * t)[:, None] + s * (.004 * np.sin(t * 7 + ph) * t)[:, None]; b = np.cross(s, g); k0 = len(V); V.extend(np.stack([q - s * w[:, None], q + b * w[:, None], q + s * w[:, None], q - b * w[:, None]], 1).reshape(-1, 3)); F.extend((k0 + 4 * j + k, k0 + 4 * j + (k + 1) % 4, k0 + 4 * j + 4 + (k + 1) % 4, k0 + 4 * j + 4 + k) for j in range(seg - 1) for k in range(4)); S_ += [rs.uniform(0, .6)] * (4 * seg); T_ += list(np.repeat(t, 4))
    return np.array(V), np.array(F), np.array(S_), np.array(T_)
