"""Hair, beard, brows and lashes as real strands. Guides flow over the skull, fall, and wave; children clump round them. Input and output in metres (bust space)."""
import numpy as np
from scipy.spatial import cKDTree
from head import normals
nrm = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Skin:
    def __init__(s, V, F, extra=None): s.V, s.F, s.N = V, F, normals(V, F); s.T = cKDTree(V)
    def dist(s, p): d, i = s.T.query(p); return ((p - s.V[i]) * s.N[i]).sum(-1), s.N[i], d
    def sample(s, w, n, rs):
        """n random surface points with vertex density w."""
        a = np.linalg.norm(np.cross(s.V[s.F[:, 2]] - s.V[s.F[:, 0]], s.V[s.F[:, 3]] - s.V[s.F[:, 1]]), axis=1) * w[s.F].mean(1); f = rs.choice(len(s.F), n, p=a / a.sum()); u = rs.dirichlet((1, 1, 1, 1), n); return (s.V[s.F[f]] * u[..., None]).sum(1), nrm((s.N[s.F[f]] * u[..., None]).sum(1))
def children(G, rad, per, rs, tip=.35, frizz=.0012, hold=.45, fly=.03):
    """G (g,k,3) guides, rad (g,) lock radius. Returns (g*per,k,3)."""
    g, k, _ = G.shape; t = np.linspace(0, 1, k); T = nrm(np.gradient(G, axis=1)); A = nrm(np.cross(T, np.array([.13, .97, .2]))); B = np.cross(T, A); a = rs.uniform(0, 6.283, (g, per)); r = np.sqrt(rs.uniform(0, 1, (g, per))) * rad[:, None]; prof = (1 - (1 - tip) * sm(t, hold, 1.)) * (.55 + .45 * sm(t, 0, .2)); tw = rs.normal(0, .5, (g, per))[..., None] * t
    ang = a[..., None] + tw + .9 * t * rs.normal(0, 1, (g, 1, 1)); O = r[..., None] * prof; P = G[:, None] + O[..., None] * (np.cos(ang)[..., None] * A[:, None] + np.sin(ang)[..., None] * B[:, None])
    f1, f2 = rs.uniform(2.5, 7, (2, g, per, 1)); p1, p2 = rs.uniform(0, 6.283, (2, g, per, 1)); z = frizz * sm(t, .05, .6) * rs.uniform(.3, 1.6, (g, per, 1)); fl = (rs.uniform(size=(g, per, 1)) < fly) * .007 * t ** 1.5
    P += ((z + fl) * np.sin(f1 * 6.283 * t + p1))[..., None] * A[:, None] + ((z + fl) * np.cos(f2 * 6.283 * t + p2))[..., None] * B[:, None]; return P.reshape(-1, k, 3)
def cut(P, rs, lo=.86):
    """Uneven ends: resample each strand to a random shorter length."""
    n, k, _ = P.shape; f = rs.uniform(lo, 1, n)[:, None] * np.linspace(0, 1, k)[None] * (k - 1); i = np.minimum(f.astype(int), k - 2); w = (f - i)[..., None]; j = np.arange(n)[:, None]; return P[j, i] * (1 - w) + P[j, i + 1] * w
def scalp_weight(V):
    x, y, z = np.abs(V[:, 0]) * 1000, V[:, 1] * 1000, V[:, 2] * 1000
    line = np.interp(x, [0, 12, 30, 45, 56, 64, 72], [370, 371, 373, 364, 344, 318, 300]); front = sm(z - line, -3, 7)          # soft M hairline with a little recession at the temples
    side = sm(y, -58, -44) * sm(z, 262, 292); back = sm(y, 0, 22) * sm(z, 196, 222); w = np.maximum(np.maximum(front * (y < 20), side), back); ear = (x > 72) & (y > -48) & (y < 8) & (z < 312); return w * ~ear
def head_hair(sk, body=None, n=330, strands=52000, seed=5, length=(.27, .345)):
    rs = np.random.RandomState(seed); w = scalp_weight(sk.V); K = 46; R0, N0 = sk.sample(w, n * 6, rs)
    keep = []                                                          # even spacing of locks
    for i in range(len(R0)):
        if all(np.linalg.norm(R0[i] - R0[j]) > .0108 for j in keep): keep.append(i)
        if len(keep) == n: break
    p, nn = R0[keep], N0[keep]; g = len(p); part = .004 + .003 * np.sin(p[:, 1] * 60); sg = np.sign(p[:, 0] - part); sg[sg == 0] = 1; dpart = np.abs(p[:, 0] - part); lift = rs.uniform(.0025, .0115, g) + .003 * sm(p[:, 2], .33, .40); L = rs.uniform(*length, g) * (.80 + .28 * sm(p[:, 2], .25, .40)); ds = (L / (K - 1))[:, None]
    back = sm(p[:, 1], -.02, .035); comb = np.stack([sg * (1.0 - back) + p[:, 0] / .07 * .45 * back, .30 + .75 * back, -.55 - .35 * back], -1); d = nrm(nn * .55 + comb); P = [p.copy()]; ph = rs.uniform(0, 6.283, g)
    for k in range(1, K):
        sd, N, _ = sk.dist(p); on = np.exp(-np.maximum(sd - .012, 0) / .012)[:, None]; over = sm(p[:, 2], .285, .36)[:, None] * on; pull = np.clip((sd - .016) / .02, 0, 1)[:, None]; tgt = over * comb + np.array([0, .06, -1.]) * (1.35 - over) - N * pull * np.array([.75, .75, 0]); tgt = nrm(tgt - on * (tgt * N).sum(1, keepdims=True) * N); d = nrm(d * .52 + tgt * .48); p = p + d * ds
        for _ in range(3):
            sd, N, _ = sk.dist(p); m = lift * min(1, k / 4); low = np.maximum(m - sd, 0); p = p + N * low[:, None]
            if body is not None: sb, Nb, far = body.dist(p); hit = np.maximum(.006 + lift * .8 - sb, 0) * (far < .05); p = p + Nb * hit[:, None]
        face = (p[:, 2] < .345) * np.maximum(-.066 - .012 * (p[:, 2] < .30) - p[:, 1] + (.10 * np.maximum(p[:, 2] - .30, 0)) * -1, 0); p[:, 1] += face * .8; p[:, 0] += sg * face * .35             # keeps the face open
        P.append(p.copy())
    G = np.stack(P, 1); t = np.linspace(0, 1, K); G[:, 1:-1] = (G[:, :-2] + 2 * G[:, 1:-1] + G[:, 2:]) / 4
    # loose waves: a flattened helix whose size grows down the lock
    T = nrm(np.gradient(G, axis=1)); A = nrm(np.cross(T, np.array([0, .2, 1.]) + 1e-3)); sd, N, _ = sk.dist(G.reshape(-1, 3)); N = N.reshape(G.shape); A = nrm(np.cross(T, N)); s = (L[:, None] * t); pitch = rs.uniform(.050, .078, g)[:, None]; am = rs.uniform(.0045, .0085, g)[:, None] * sm(t, .16, .75); th = 2 * np.pi * s / pitch * (1 + .25 * t) + ph[:, None]
    G = G + (am * np.sin(th))[..., None] * A + (am * .55 * (1 + np.cos(th)))[..., None] * N
    # every strand grows from its own root, then gathers into its lock
    root, RN = sk.sample(w, strands, rs); side = np.sign(root[:, 0] - (.004 + .003 * np.sin(root[:, 1] * 60))); cr = root[:, 1] > .025; side[cr] = 0; Q = G[:, 0] * [1, 1, 1]; own = np.zeros(strands, int); gs = np.where(G[:, 0, 1] > .025, 0, sg)
    for v in (-1, 0, 1): m = side == v; c = np.flatnonzero((gs == v) | (gs == 0) if v == 0 else gs == v); own[m] = c[cKDTree(Q[c]).query(root[m])[1]]
    g2 = G[own]; ns = 5; sb = rs.randint(0, ns, strands); a0 = rs.uniform(0, 6.283, (g, ns)); rr = rs.uniform(.35, 1, (g, ns)); lockr = rs.uniform(.0060, .0105, g); sa, sr = a0[own, sb], rr[own, sb] * lockr[own]; T = nrm(np.gradient(g2, axis=1)); A = nrm(np.cross(T, np.array([.13, .97, .2]))); B = np.cross(T, A); a1 = rs.uniform(0, 6.283, strands); r1 = np.sqrt(rs.uniform(0, 1, strands)) * rs.uniform(.0022, .0046, strands); c = sm(t, .06, .62); tw = sa[:, None] + 1.6 * t * rs.normal(0, .6, g)[own][:, None]; taper = 1 - .62 * sm(t, .55, 1.)
    q = g2 + (root - g2[:, 0])[:, None] * (1 - c)[None, :, None] + ((np.cos(tw) * sr[:, None] + np.cos(a1)[:, None] * r1[:, None]) * c * taper)[..., None] * A + ((np.sin(tw) * sr[:, None] + np.sin(a1)[:, None] * r1[:, None]) * c * taper)[..., None] * B
    f1, f2, p1, p2 = rs.uniform(2.5, 6.5, strands), rs.uniform(2.5, 6.5, strands), rs.uniform(0, 6.283, strands), rs.uniform(0, 6.283, strands); fz = .0013 * sm(t, .05, .6) * rs.uniform(.2, 1.6, strands)[:, None] + (rs.uniform(size=strands) < .045)[:, None] * .008 * t ** 1.4; q += (fz * np.sin(6.283 * f1[:, None] * t + p1[:, None]))[..., None] * A + (fz * np.cos(6.283 * f2[:, None] * t + p2[:, None]))[..., None] * B
    q = cut(q, rs, .78); sh = q.shape; x = q.reshape(-1, 3); sd, N, far = sk.dist(x); u = np.tile(t, strands); need = .0004 + .0022 * sm(u, 0, .08); x = x + N * (np.maximum(need - sd, 0) * (far < .04))[:, None]
    if body is not None: sd, N, far = body.dist(x); x = x + N * (np.maximum(.003 - sd, 0) * (far < .04))[:, None]
    return x.reshape(sh), G
def beard_weight(V):
    x, y, z = np.abs(V[:, 0]) * 1000, V[:, 1] * 1000, V[:, 2] * 1000; up = np.interp(-y, [36, 48, 62, 80, 96, 108, 118, 130], [292, 276, 262, 251, 243, 238, 240, 246]); w = sm(up - z, -3, 7)
    lo = np.interp(-y, [30, 50, 80, 100, 118], [212, 196, 178, 170, 168]); w *= sm(z - lo, -4, 9) * (y < -28)
    lipT = np.interp(x, [0, 9, 17, 26, 30], [238, 238.5, 234, 228, 226]); lipB = np.interp(x, [0, 11, 18, 25, 30], [217.5, 218.5, 221.5, 226, 228]); lips = (z < lipT + .8) & (z > lipB - .8) & (x < 28.5) & (y < -105); w *= ~lips
    mus = (z > 236) & (y < -112); w = np.where(mus, sm(252 - z, -1, 4) * sm(x, -.5, 3.5) * sm(33 - x, -2, 6), w); gap = (z > 204) & (z < 219) & (x > 7) & (x < 18) & (y < -112); return w * (1 - .72 * gap) * np.where(z < 169, .3, 1)
def beard(sk, n=15000, seed=8, clumps=520):
    rs = np.random.RandomState(seed); w = beard_weight(sk.V); p, N = sk.sample(w, n, rs); K = 14; x, y, z = p[:, 0] * 1000, p[:, 1] * 1000, p[:, 2] * 1000; sg = np.where(x >= 0, 1., -1.); mus = (z > 234) & (y < -110) & (np.abs(x) < 34); chin = np.exp(-(x / 24) ** 2) * sm(-y, 88, 112) * (z < 218); soul = (np.abs(x) < 7) & (z > 200) & (z < 219) & (y < -112)
    L = .0085 + .010 * sm(-y, 50, 90) + .021 * chin + .004 * sm(205 - z, 0, 20); L = np.where(mus, .013 + .007 * sm(np.abs(x), 6, 26), L); L = np.where(soul, .012, L) * rs.uniform(.65, 1.15, n)
    f = np.stack([0 * x + .10 * sg, -.30 - .25 * chin, -1. + 0 * x], -1); f[:, 0] += np.where(chin > .3, sg * .42 * sm(np.abs(x), 1, 8), 0); f = np.where(mus[:, None], np.stack([sg * (.55 + .5 * sm(np.abs(x), 3, 20)), -.18 + 0 * x, -.62 - .5 * sm(np.abs(x), 14, 28)], -1), f); f = nrm(f - .8 * (f * N).sum(1, keepdims=True) * N + .42 * N)
    ds = (L / (K - 1))[:, None]; d = f; q = [p - N * .0004]; c = p.copy()
    for k in range(1, K): u = k / (K - 1); d = nrm(d + np.array([0, .02, -.16 - .10 * u]) * np.where(mus, .5, 1.)[:, None]); c = c + d * ds; sd, M, _ = sk.dist(c); c = c + M * np.maximum(.0010 + .0022 * u - sd, 0)[:, None]; q.append(c.copy())
    P = np.stack(q, 1); ci = rs.choice(n, clumps, replace=False); dd, own = cKDTree(p[ci]).query(p, k=2); own = own[:, 0]; t = np.linspace(0, 1, K); tip = P[ci[own]]; rel = (L / L[ci[own]])[:, None, None]; tgt = P[:, :1] * 0 + tip + (p - p[ci[own]])[:, None] * (1 - .70 * sm(t, .2, 1.))[None, :, None]; k = (.62 * sm(t, .15, .9) * (dd[:, 0] < .006)[:, None])[..., None]; P = P * (1 - k) + tgt * k
    a, b = rs.uniform(0, 6.283, (2, clumps))[:, own]; T = nrm(np.gradient(P, axis=1)); A = nrm(np.cross(T, [0.1, .3, .9])); B = np.cross(T, A); wv = (np.where(mus, .0004, .0016)[:, None] * sm(t, .1, 1.) * np.minimum(1, L / .02)[:, None]); th = (np.linspace(0, 1, K)[None] * L[:, None]) / .017 * 6.283
    P = P + (wv * np.sin(th + a[:, None]) + .0005 * t * rs.normal(size=(n, 1)))[..., None] * A + (wv * np.cos(th * 1.1 + b[:, None]) + .0005 * t * rs.normal(size=(n, 1)))[..., None] * B; return P
def brows(sk, n=540, seed=3):
    rs = np.random.RandomState(seed); out = []
    for sg in (1, -1):
        u = rs.beta(1.05, 1.15, n); x = 9.5 + 45 * u; mid = np.interp(x, [9, 18, 30, 40, 48, 55], [318.5, 322, 324, 323.5, 320, 314.5]); h = np.interp(u, [0, .15, .6, 1], [6.5, 8.2, 6.6, 2.8]); z = mid + h * rs.uniform(-.5, .5, n) + rs.normal(0, 1.0, n); V = sk.V * 1000; tr = cKDTree(V[V[:, 1] < -85][:, [0, 2]]); idx = np.flatnonzero(V[:, 1] < -85)[tr.query(np.c_[sg * x, z])[1]]; p = sk.V[idx] + np.c_[rs.normal(0, .0004, n), 0 * x, rs.normal(0, .0004, n)]; N = sk.N[idx]
        an = np.interp(u, [0, .12, .4, 1], [1.25, .75, .25, -.45]) + (mid - z) * .10 + rs.normal(0, .30, n); d = np.stack([sg * np.cos(an), 0 * an, np.sin(an)], -1); d = nrm(d - (d * N).sum(1, keepdims=True) * N + .30 * N); L = rs.uniform(.0055, .0095, n) * np.interp(u, [0, .2, 1], [.75, 1, .8]); K = 8; t = np.linspace(0, 1, K); P = p[:, None] + d[:, None] * (L[:, None] * t)[..., None] - N[:, None] * (.0011 * t ** 2)[None, :, None] + np.array([0, 0, -.0010]) * (t ** 2)[None, :, None]; out.append(P)
    return np.concatenate(out)
def lashes(V, lm, seed=2):
    rs = np.random.RandomState(seed); out = []
    for up, ids in ((1, (36, 37, 38, 39)), (1, (45, 44, 43, 42)), (0, (36, 41, 40, 39)), (0, (45, 46, 47, 42))):
        c = lm[list(ids)]; n = 95 if up else 60; u = rs.uniform(.03, .95, n); t0 = np.linspace(0, 1, 4); q = np.stack([np.polyval(np.polyfit(t0, c[:, i], 3), u) for i in range(3)], -1); sg = np.sign(c[0, 0]); L = (.0085 if up else .0055) * rs.uniform(.7, 1.1, n) * (.65 + .45 * (1 - u)); K = 7; t = np.linspace(0, 1, K); dx = sg * (.75 - 1.0 * u) + rs.normal(0, .12, n); d = nrm(np.stack([dx, -1. + 0 * u, (-.25 if up else -.35) + 0 * u], -1)); P = q[:, None] + np.array([0, -.0010, 0]) + d[:, None] * (L[:, None] * t)[..., None]; P[..., 2] += (1 if up else -.35) * (L[:, None] * .55 * t ** 2); out.append(P)
    return out
def curves(name, P, r0, r1, mat, tint=None):
    """Blender hair curves. Radii in metres, root to tip."""
    import bpy
    n, k, _ = P.shape; c = bpy.data.hair_curves.new(name); c.add_curves([k] * n); c.position_data.foreach_set("vector", P.astype(np.float32).ravel()); t = np.linspace(0, 1, k); a = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", np.tile(r0 + (r1 - r0) * t ** 1.5, n).astype(np.float32))
    if tint is not None: c.attributes.new("tint", "FLOAT", "CURVE").data.foreach_set("value", tint.astype(np.float32))
    c.materials.append(mat); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); return o
