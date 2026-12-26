"""Skeleton posing for the body (MakeHuman rig, CC0). World: facing -Y, his left is +X."""
import numpy as np, json, man
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
class Rig:
    def __init__(s, V):
        sk = json.load(open(man.MH + "rigs/default.mhskel")); W = json.load(open(man.MH + "rigs/default_weights.mhw"))["weights"]; J = {k: V[i].mean(0) for k, i in sk["joints"].items()}; B = sk["bones"]
        s.head = {k: J[b["head"]] for k, b in B.items()}; s.tail = {k: J[b["tail"]] for k, b in B.items()}; s.par = {k: b["parent"] for k, b in B.items()}; s.order = []
        def add(k):
            if k in s.order: return
            if s.par[k]: add(s.par[k])
            s.order.append(k)
        [add(k) for k in B]; ix = {k: i for i, k in enumerate(s.order)}; s.V = V; s.W = np.zeros((len(V), len(s.order)))
        for k, l in W.items():
            for i, w in l: s.W[i, ix[k]] += w
        t = s.W.sum(1, keepdims=True); s.W = np.where(t > 0, s.W / np.maximum(t, 1e-9), 0); s.W[t[:, 0] == 0, 0] = 1
    def __call__(s, ang, root=(0, 0, 0)):
        T = {}
        for k in s.order:
            A = np.eye(4) if s.par[k] is None else T[s.par[k]].copy()
            if s.par[k] is None: A[:3, 3] = root
            if k in ang: L = np.eye(4); L[:3, :3] = ang[k]; h = s.head[k]; L[:3, 3] = h - ang[k] @ h; A = A @ L
            T[k] = A
        M = np.stack([T[k] for k in s.order])[:, :3]; X = np.c_[s.V, np.ones(len(s.V))]; return np.einsum("vb,bij,vj->vi", s.W, M, X, optimize=True), T
def blend(a, b, t):
    """Slerp between two angle dicts."""
    from scipy.spatial.transform import Rotation as R, Slerp
    o = {}
    for k in set(a) | set(b): o[k] = Slerp([0, 1], R.from_matrix(np.stack([a.get(k, np.eye(3)), b.get(k, np.eye(3))])))(t).as_matrix()
    return o
TPOSE = {"upperarm01.L": ry(-.80), "upperarm01.R": ry(.80), "lowerarm01.L": rz(.42) @ ry(-.10), "lowerarm01.R": rz(-.42) @ ry(.10), "upperleg01.L": ry(.11), "upperleg01.R": ry(-.11)}
def stand():
    """Planted. Weight on the right leg, left leg relaxed and a little ahead, chest lifted, shoulders down."""
    a = {"root": ry(.190), "upperleg01.R": ry(-.345) @ rx(.03), "lowerleg01.R": rx(-.045), "foot.R": ry(.14) @ rz(-.10), "upperleg01.L": ry(-.165) @ rx(-.37) @ rz(.16), "lowerleg01.L": rx(.70), "foot.L": rx(-.30) @ rz(.10),
         "spine05": ry(-.125) @ rx(.02), "spine04": ry(-.120), "spine03": rx(-.03) @ ry(-.055) @ rz(.07), "spine02": rx(-.05), "spine01": rx(-.04), "neck01": rx(.02), "neck02": rz(.05) @ ry(.03), "head": rz(.10) @ rx(.165) @ ry(.03)}
    a["clavicle.L"] = ry(.13) @ rz(.05); a["clavicle.R"] = ry(-.10) @ rz(-.04)
    a["upperarm01.L"] = rx(.02) @ ry(.52); a["lowerarm01.L"] = rx(-.34) @ rz(-.10); a["upperarm01.R"] = rx(-.34) @ ry(-.34); a["lowerarm01.R"] = rx(-.92) @ rz(.10)
    return a

def turn(a_, b_):
    """Smallest rotation that takes a to b."""
    from scipy.spatial.transform import Rotation as Ro
    n1 = lambda v: v / np.linalg.norm(v); a_, b_ = n1(a_), n1(b_); x = np.cross(a_, b_); s = np.linalg.norm(x); return Ro.from_rotvec(x / max(s, 1e-9) * np.arctan2(s, a_ @ b_))
def hold(rig, a, r=.0160, lean=(.02, .03, 1.)):
    """Right hand round a staff. The wrist rolls until the palm lies along the staff, then each finger is solved so it closes on the wood, and the thumb over the fingers.
    Returns angles, a point on the staff axis and its direction, in posed space."""
    from scipy.optimize import minimize; from scipy.spatial.transform import Rotation as Ro
    n1 = lambda v: v / np.linalg.norm(v); h, t = rig.head, rig.tail; ac = n1(h["finger2-1.R"] - h["finger5-1.R"]); d0 = n1(t["finger3-1.R"] - h["finger3-1.R"]); pn = n1(np.cross(d0, ac)); pn = pn if pn[2] < 0 else -pn; ax = n1(np.array(lean))
    T = rig(a)[1]; A = T["lowerarm02.R"][:3, :3]; q = turn(A @ ac, ax); q = Ro.from_rotvec(q.as_rotvec() * min(1, .62 / max(q.magnitude(), 1e-6))); a["wrist.R"] = A.T @ q.as_matrix() @ A; T = rig(a)[1]; M = T["metacarpal2.R"]; R3 = M[:3, :3]
    P = lambda k, e="h": (T[k] @ np.r_[(h if e == "h" else t)[k], 1])[:3]; kn = np.mean([P(f"finger{i}-1.R") for i in (2, 3, 4, 5)], 0); wr = P("wrist.R"); c0 = kn * .80 + wr * .20 + (R3 @ pn) * (r + .0125); ax = n1(ax * .65 + (R3 @ ac) * .35)
    dist = lambda p: np.linalg.norm((p - c0) - ax * ((p - c0) @ ax))
    def fk(k0, rots, parent):
        """joint positions of a finger given local rotations"""
        M = T[parent].copy(); out = []
        for k, L in zip(k0, rots): h_ = h[k]; X = np.eye(4); X[:3, :3] = L; X[:3, 3] = h_ - L @ h_; M = M @ X; out += [(M @ np.r_[h_, 1])[:3], (M @ np.r_[t[k], 1])[:3]]
        return out
    for i in (2, 3, 4, 5):
        ks = [f"finger{i}-{j}.R" for j in (1, 2, 3)]; axs = [n1(np.cross(n1(t[k] - h[k]), pn)) for k in ks]; th = .0078 if i < 5 else .0068; rot = lambda x: [Ro.from_rotvec(axs[j] * x[j]).as_matrix() for j in range(3)]
        def cost(x): p = fk(ks, rot(x), rig.par[ks[0]]); mids = [(p[0] + p[1]) / 2, p[1], (p[2] + p[3]) / 2, p[3], (p[4] + p[5]) / 2, p[5]]; return sum((dist(m) - (r + th * w_)) ** 2 for m, w_ in zip(mids, (1.25, 1.3, 1.0, 1.1, .95, .95))) * 1e4 + .02 * ((x - [.8, 1.1, .7]) ** 2).sum() + 10 * (np.maximum(-x, 0) ** 2).sum() + 10 * (np.maximum(x - [1.5, 1.75, 1.2], 0) ** 2).sum()
        x = min((minimize(cost, x0, method="Nelder-Mead", options=dict(maxiter=600)) for x0 in ([.8, 1.1, .7], [.4, 1.4, .8], [1.1, .9, .5])), key=lambda q_: q_.fun).x
        for k, L in zip(ks, rot(x)): a[k] = L
    # draw the fingers together so no wood shows between them
    fkp = lambda i, g: fk([f"finger{i}-{j}.R" for j in (1, 2, 3)], [Ro.from_rotvec(n1(d0 + .3 * pn) * g).as_matrix() @ a[f"finger{i}-1.R"], a[f"finger{i}-2.R"], a[f"finger{i}-3.R"]], rig.par[f"finger{i}-1.R"])
    for i, nb in ((2, 3), (4, 3), (5, 4)):
        ref = fkp(nb, 0); d_ = lambda g: np.mean([np.linalg.norm(x_ - y_) for x_, y_ in zip(fkp(i, g)[1:], ref[1:])]); gs = np.linspace(-.22, .22, 45); ds_ = np.array([d_(g) for g in gs]); g = gs[np.argmin(np.abs(ds_ - .0172) + .012 * np.abs(gs))]; a[f"finger{i}-1.R"] = Ro.from_rotvec(n1(d0 + .3 * pn) * g).as_matrix() @ a[f"finger{i}-1.R"]; print("finger", i, "drawn in", round(float(g), 2), "gap", round(float(d_(0) * 1000), 1), "->", round(float(d_(g) * 1000), 1))
    T2 = rig(a)[1]; mp = (T2["finger2-2.R"] @ np.r_[t["finger2-2.R"], 1])[:3] * .55 + (T2["finger3-2.R"] @ np.r_[h["finger3-2.R"], 1])[:3] * .45; o_ = mp - c0; o_ = n1(o_ - ax * (o_ @ ax)); goal = mp + o_ * .015; ks = [f"finger1-{j}.R" for j in (1, 2, 3)]; fl = [n1(np.cross(n1(t[k] - h[k]), n1(pn - .9 * ac))) for k in ks]
    rot = lambda x: [Ro.from_rotvec(x[:3]).as_matrix(), Ro.from_rotvec(fl[1] * x[3]).as_matrix(), Ro.from_rotvec(fl[2] * x[4]).as_matrix()]
    def cost(x): p = fk(ks, rot(x), rig.par[ks[0]]); return ((p[5] - goal) ** 2).sum() * 1e4 + sum(np.maximum(r + .0095 - dist(m), 0) ** 2 for m in (p[1], (p[2] + p[3]) / 2, p[3], (p[4] + p[5]) / 2)) * 4e4 + .10 * (x[:3] ** 2).sum() + .03 * ((x[3:] - .4) ** 2).sum() + 10 * (np.maximum(-x[3:], 0) ** 2).sum() + 10 * (np.maximum(x[3:] - 1.2, 0) ** 2).sum()
    x = minimize(cost, [.2, .1, .1, .4, .4], method="Powell", options=dict(maxiter=4000)).x; p = fk(ks, rot(x), rig.par[ks[0]]); print("thumb tip off by mm", (np.linalg.norm(p[5] - goal) * 1000).round(1), x.round(2))
    for k, L in zip(ks, rot(x)): a[k] = L
    return a, c0, ax
def figure(rig):
    a = stand(); a, ac, pn = grip(rig, a, "L", (.10, .20, .13), (.05, .10, .08)); from scipy.spatial.transform import Rotation as Ro; n1 = lambda v: v / np.linalg.norm(v)
    # turn the open palm up: half in the forearm, half at the wrist, as the bones do
    ax = n1(rig.head["wrist.L"] - rig.head["lowerarm01.L"]); up = lambda g: (rig({**a, "lowerarm02.L": Ro.from_rotvec(ax * g).as_matrix()})[1]["wrist.L"][:3, :3] @ pn)[2]; g = .62 if up(.62) > up(-.62) else -.62; a["lowerarm02.L"] = Ro.from_rotvec(ax * g * .55).as_matrix(); a["wrist.L"] = Ro.from_rotvec(ax * g * .45).as_matrix() @ Ro.from_rotvec(n1(np.cross(ax, pn)) * -.10).as_matrix()
    for i in (2, 3, 4, 5):
        for j in (1, 2): k = f"finger{i}-{j}.L"; a[k] = Ro.from_rotvec(Ro.from_matrix(a[k]).as_rotvec() * (.55 + .27 * (i - 2))).as_matrix(); return hold(rig, a)

def grip(rig, a, side="R", c=(.95, 1.15, .75), thumb=(.25, .45, .35)):
    """Close the hand: every finger bends about the axis that takes it toward the palm."""
    h, t = rig.head, rig.tail; n1 = lambda v: v / np.linalg.norm(v); ac = n1(h[f"finger2-1.{side}"] - h[f"finger5-1.{side}"]); d0 = n1(t[f"finger3-1.{side}"] - h[f"finger3-1.{side}"]); pn = n1(np.cross(d0, ac)); pn = pn if pn[2] < 0 else -pn; from scipy.spatial.transform import Rotation as Ro
    for i in (2, 3, 4, 5):
        for j in (1, 2, 3): k = f"finger{i}-{j}.{side}"; d = n1(t[k] - h[k]); a[k] = Ro.from_rotvec(n1(np.cross(d, pn)) * c[j - 1] * (1 + .05 * (i - 3))).as_matrix()
    for j in (1, 2, 3): k = f"finger1-{j}.{side}"; d = n1(t[k] - h[k]); a[k] = Ro.from_rotvec(n1(np.cross(d, n1(pn - .9 * ac))) * thumb[j - 1]).as_matrix()
    return a, ac, pn
