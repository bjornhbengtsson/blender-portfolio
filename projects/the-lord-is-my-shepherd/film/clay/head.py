"""The Shepherd's head. Scan-based form, then secondary and tertiary sculpting as separate layers. Units metres."""
import numpy as np, bpy, gnmh as g, studio as S
from scipy.spatial import cKDTree
X = np.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'picks.npy')); IDN = 1.10 * (.72 * X[7] + .28 * X[5])
LMF = np.loadtxt(g.D + "repo/gnm/shape/data/landmarks/head_sparse_68.txt")
def lm(V): return (V[LMF[:, ::2].astype(int)] * LMF[:, 1::2][..., None]).sum(1)
def subdivide(V, F, n):
    me = bpy.data.meshes.new("t"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = n; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v = np.zeros(len(ev.vertices) * 3); ev.vertices.foreach_get("co", v); q = np.zeros(len(ev.loops), np.int32); ev.loops.foreach_get("vertex_index", q); v, q = v.reshape(-1, 3).copy(), q.reshape(-1, 4).copy(); bpy.data.objects.remove(o); return v, q
def normals(V, F):
    n = np.zeros_like(V); k = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); [np.add.at(n, F[:, i], k) for i in range(4)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def compact(V, F): u = np.unique(F); r = -np.ones(len(V), int); r[u] = np.arange(len(u)); return V[u], r[F], u
class Clay:
    """Brushes in millimetres. dep > 0 raises along the normal. Strokes are smooth curves; displacement is relaxed across the mesh before it is applied, so no ridges."""
    def __init__(s, V, F):
        import scipy.sparse as sp
        s.V, s.F, s.N = V.copy(), F, normals(V, F); s.T = cKDTree(V); n = len(V); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); A = sp.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); A.data[:] = 1; s.A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A; s.edge = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1).mean() * 1000
    def relax(s, a, n):
        for _ in range(n): a = .4 * a + .6 * (s.A @ a)
        return a
    def w(s, path, wid, end=None):
        from scipy.interpolate import make_interp_spline
        p = np.atleast_2d(path)
        if len(p) == 1: return np.exp(-(np.linalg.norm(s.V - p[0], axis=1) / wid) ** 2)
        p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 5e-4]]
        if len(p) == 1: return np.exp(-(np.linalg.norm(s.V - p[0], axis=1) / wid) ** 2)
        t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = 160; q = make_interp_spline(t, p, k=min(2, len(p) - 1))(np.linspace(0, t[-1], n)); r = s.V[s.T.query(q)[1]]; off = r - q
        k = np.exp(-(np.arange(-40, 41) / 16.) ** 2); k /= k.sum(); off = np.stack([np.convolve(np.pad(off[:, i], 40, "edge"), k, "valid") for i in range(3)], -1); q = q + off      # follow the surface smoothly
        d, h = cKDTree(q).query(s.V, distance_upper_bound=wid * 3.4); ok = np.isfinite(d); u = np.arange(n) / (n - 1); e = end or .25; fd = np.clip(np.minimum(u, 1 - u) / e, 0, 1); fd = fd * fd * (3 - 2 * fd); out = np.zeros(len(s.V)); out[ok] = np.exp(-(d[ok] / wid) ** 2) * fd[h[ok]]; return out
    def push(s, path, wid, dep, end=None, both=False, mask=None):
        for sg in ((1, -1) if both else (1,)):
            p = np.atleast_2d(path) * [sg, 1, 1]; k = s.w(p, wid / 1000, end); k = k * (s.N @ s.N[s.T.query(p.mean(0))[1]] > -.1)      # never sculpt through to the inside
            k = s.relax(k * (1 if mask is None else mask), int(np.clip((wid / s.edge) ** 2 * .35, 1, 14))); s.V += s.N * (k * dep / 1000)[:, None]
    def refresh(s): s.N = normals(s.V, s.F); s.N = np.stack([s.relax(s.N[:, i], 4) for i in range(3)], -1); s.N /= np.linalg.norm(s.N, axis=1, keepdims=True) + 1e-12; s.T = cKDTree(s.V)
def base():
    V = g.verts(IDN); return V
def secondary(c, k=1.):
    """Anatomy the scan average smooths away. All depths in mm."""
    V0 = c.V.copy(); mm = lambda *p: np.array(p, float) / 1000
    def f(x, z):                                               # front surface point under (x, z)
        m = np.flatnonzero((np.abs(V0[:, 0] - x / 1000) < .004) & (np.abs(V0[:, 2] - z / 1000) < .004)); return V0[m[V0[m][:, 1].argmin()]]
    F = lambda *q: np.array([f(*a) for a in q]); P = lambda path, w, d, e=None, both=True: c.push(path, w, d * k, e, both)
    # planes of the skull
    P(mm(64, -64, 326), 17, -3.0); P(np.array([mm(50, -100, 330), mm(55, -88, 352), mm(52, -74, 372)]), 5, 1.0); P(F((24, 345)), 15, .8)
    P(np.array([mm(46, -104, 284), mm(60, -78, 286), mm(70, -50, 288)]), 8, 2.2); P(np.array([mm(44, -96, 254), mm(55, -74, 258), mm(60, -58, 262)]), 13, -3.0)
    P(np.array([mm(60, -46, 224), mm(46, -74, 200), mm(26, -104, 187)]), 7, 1.4); P(np.array([mm(52, -44, 206), mm(38, -68, 188), mm(16, -90, 178)]), 10, -1.8)
    # eyes
    P(F((16, 309), (22, 314), (30, 315.5), (39, 313), (47, 306)), 2.6, -.25, .3); P(F((30, 321), (40, 320), (49, 313)), 5.5, .8); P(F((14, 297), (20, 291), (29, 287), (38, 287)), 4.2, -.75, .35); P(F((20, 297), (31, 295), (42, 298)), 4.0, .30, .4)
    P(F((10, 319)), 6, .9); P(F((4.5, 314), (5.5, 325)), 2.2, -.16)
    # nose
    P(F((0, 291)), 7, 1.3, both=False); P(F((5, 303), (6.5, 288), (7, 277)), 2.4, .5); P(F((0, 269)), 5, .7, both=False); P(np.array([mm(13, -134, 273), mm(18, -127, 265), mm(17.5, -124, 256)]), 1.6, -1.5, .15); P(mm(14, -133, 262), 4, .6)
    # muzzle: philtrum, lips, folds, chin
    P(F((0, 249), (0, 240)), 2.1, -1.1, .15, False); P(F((4.6, 249), (5., 239)), 1.5, .6, .15); P(F((0, 238), (5, 238.5), (12, 236), (19, 232), (25, 228)), 1.0, .7, .1); P(F((0, 219), (9, 219.5), (17, 222.5), (23, 226)), 1.1, .45, .1)
    P(F((0, 222.5), (6, 223), (13, 224)), 3.6, .45, .3); P(F((0, 232)), 3.2, .4, both=False); P(F((27.5, 227.5)), 3.2, -1.2); P(F((0, 211)), 7, -1.3, both=False); P(F((0, 197)), 9, 1.5, both=False); P(F((9, 194)), 5, .6)
    P(F((19, 257), (27, 246), (33, 233), (35, 219)), 2.0, -1.0, .3); P(F((26, 262), (34, 249), (40, 235)), 7, 1.8, .3)
    c.refresh()
    # neck: sternomastoid, larynx, notch, collar bones
    V0 = c.V.copy(); s = lambda x, z: f(x, z)
    P(np.array([mm(62, 2, 243), mm(56, -14, 205), s(36, 160), s(20, 125), s(9, 104)]), 7, 4.2, .12); P(np.array([mm(56, -2, 200), mm(47, -8, 150), s(34, 112)]), 9, -3.2)
    P(F((0, 168)), 6.5, 3.6, both=False); P(F((0, 158), (0, 135)), 7, 1.2, both=False); P(F((0, 100)), 8, -7, both=False); P(F((11, 170), (12, 140)), 6, -1.6); P(np.array([s(13, 97), s(35, 96), s(62, 102), s(90, 112)]), 5.5, 5.2, .08); P(np.array([s(34, 116), s(62, 120)]), 11, -5.5); P(np.array([s(30, 82), s(70, 88)]), 10, -2.2)
    c.refresh()
def asymmetry(c):
    x, y, z = c.V.T; a = lambda *p: np.exp(-(((x * 1000 - p[0]) / p[3]) ** 2 + ((y * 1000 - p[1]) / p[3]) ** 2 + ((z * 1000 - p[2]) / p[3]) ** 2)); c.V[:, 2] += (.9 * a(32, -112, 320, 16) - .5 * a(-26, -121, 228, 11) + .4 * a(26, -121, 228, 9)) / 1000; c.V[:, 0] += (.9 * a(0, -150, 268, 14) + .8 * a(0, -124, 198, 20)) / 1000; c.V[:, 1] += -.8 * a(48, -96, 276, 18) / 1000; c.refresh()
def tertiary(c, k=1.):
    """Age and use: lines and skin grain. Kept light: he is about thirty."""
    from sys import path; path.insert(0, "."); from nz import noise, fbm, sm
    V0 = c.V.copy(); p = V0 * 1000; mm = lambda *q: np.array(q, float) / 1000
    def f(x, z): m = np.flatnonzero((np.abs(V0[:, 0] - x / 1000) < .003) & (np.abs(V0[:, 2] - z / 1000) < .003)); return V0[m[V0[m][:, 1].argmin()]]
    for z, a in ((343, .34), (353, .40), (364, .26)): c.push(np.array([f(x, z + 2.2 * np.cos(x / 14.) + 1.1 * np.sin(x / 5. + z)) for x in range(-34, 35, 4)]), 1.0, -a * k)
    for sg in (1, -1):
        for q in (((49, -101, 303), (56, -92, 306)), ((49, -101, 300), (57, -91, 299)), ((48, -102, 297), (55, -93, 292))): c.push(np.array([mm(*a) for a in q]) * [sg, 1, 1], 1.1, -.18 * k, .4)
    for z in (150, 128): c.push(np.array([f(x, z + .004 * x * x) for x in range(-36, 37, 6)]), 1.2, -.6 * k)
    u, l = g.group("upper_lip"), g.group("lower_lip")
    grain = .05 * fbm(p / 2.6, 3, 5) + .22 * fbm(p / 14., 2, 2); c.V += c.N * (grain * k / 1000)[:, None]; c.refresh()
def eye(V, side):
    from eyes import ball
    i = np.flatnonzero(g.group(side + "_eye") > .5); q = V[i]; c = q.mean(0); A = np.c_[2 * q, np.ones(len(q))]; s = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; c = s[:3]; r = np.sqrt(s[3] + c @ c); return c, r
def stylize(c, k=1.):
    """A step past realism: stronger planes, deeper eyes, leaner cheeks. Based on the Shroud face."""
    mm = lambda *p: np.array(p, float) / 1000; V0 = c.V.copy()
    def f(x, z): m = np.flatnonzero((np.abs(V0[:, 0] - x / 1000) < .004) & (np.abs(V0[:, 2] - z / 1000) < .004)); return V0[m[V0[m][:, 1].argmin()]]
    F = lambda *q: np.array([f(*a) for a in q]); P = lambda p, w, d, e=None, both=True: c.push(p, w, d * k, e, both)
    P(F((12, 320), (26, 325), (40, 324), (52, 315)), 7, 2.6, .2); P(F((18, 312), (30, 316), (42, 313)), 4.5, -1.5, .3); P(np.array([mm(46, -98, 252), mm(56, -76, 254)]), 12, -2.6); P(np.array([mm(47, -103, 286), mm(62, -76, 288)]), 7, 1.6); P(mm(65, -62, 330), 15, -1.8)
    P(F((0, 300), (0, 288), (0, 277)), 5, 1.6, .35, False); P(F((21, 254), (30, 243), (35, 230)), 2.6, -.8, .3); P(F((0, 325)), 9, .8, both=False); c.refresh()
    ed = np.min([np.linalg.norm(c.V - mm(s * 31, -108, 305), axis=1) for s in (1, -1)], 0); keep = np.clip((ed - .017) / .012, 0, 1) * np.clip((.015 - c.V[:, 1]) / .05, 0, 1); lip = np.exp(-(np.linalg.norm((c.V - mm(0, -132, 228)) * [.6, 1, 1.4], axis=1) / .018) ** 2)
    for it, a in ((26, .42), (190, .20)): low = np.stack([c.relax(c.V[:, i], it) for i in range(3)], -1); d = c.V - low; c.V += d * np.clip(.0022 / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9), 0, 1) * (a * k * keep * (1 - .6 * lip))[:, None]
    c.refresh()
def warp(P):
    """Lengthens and narrows the lower face. Used on skin, hair and beard alike so everything stays attached."""
    P = np.asarray(P, float).copy(); s = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); z = P[..., 2]; dz = np.where(z < .293, -(.293 - np.maximum(z, .185)) * .055, 0) + s(z, .33, .41) * .003; P[..., 0] *= 1 - .045 * s(z, .150, .20) * (1 - s(z, .262, .300)) * s(-P[..., 1], .02, .07); P[..., 2] = z + dz; return P
