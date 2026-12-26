"""Hair and beard carved as tapering locks, the way a sculptor blocks them."""
import numpy as np
from hair import nrm, sm, Skin, scalp_weight, beard_weight
from scipy.spatial import cKDTree
def lock(G, W, flat, N, seed, root=.55, K2=18):
    """G (n,k,3) spines, W (n,) widths, N (n,k,3) outward direction. Lens section with carved grooves, pointed tip."""
    rs = np.random.RandomState(seed); n, k, _ = G.shape; t = np.linspace(0, 1, k); T = nrm(np.gradient(G, axis=1)); S = nrm(np.cross(T, N)); U = np.cross(S, T); a = np.arange(K2) * 2 * np.pi / K2; prof = (root + (1 - root) * sm(t, 0, .28)) * (1 - sm(t, .45, 1.)) ** .8 + .015; w = W[:, None] * prof
    ph = rs.uniform(0, 6.283, (n, 3)); gr = 1 + .15 * np.cos(4 * a[None, None] + ph[:, :1, None] + 1.6 * t[None, :, None]) * 1. + .10 * np.cos(7 * a[None, None] + ph[:, 1:2, None] - 2.2 * t[None, :, None]); ca, sa = np.cos(a), np.sin(a); x = np.sign(ca) * np.abs(ca) ** .85; y = np.sign(sa) * np.abs(sa) ** .9
    P = G[:, :, None] + (w[..., None] * x * gr)[..., None] * S[:, :, None] + (w[..., None] * flat * y * gr)[..., None] * U[:, :, None]; idx = np.arange(n * k * K2).reshape(n, k, K2); q = np.stack([idx[:, :-1], np.roll(idx, -1, 2)[:, :-1], np.roll(idx, -1, 2)[:, 1:], idx[:, 1:]], -1).reshape(-1, 4); return P.reshape(-1, 3), q
def spaced(p, d, n):
    keep = []
    for i in range(len(p)):
        if not keep or np.min(np.linalg.norm(p[keep] - p[i], axis=1)) > d: keep.append(i)
        if len(keep) == n: break
    return keep
def head_locks(sk, body=None, n=250, seed=5, accents=230, length=(.26, .355), style=0):
    rs = np.random.RandomState(seed); w = scalp_weight(sk.V); R0, N0 = sk.sample(w, 5000, rs); part = .003; near = np.abs(R0[:, 0] - part) < .006; ok = np.flatnonzero(~near | (R0[:, 1] > .03)); R0, N0 = R0[ok], N0[ok]; i = spaced(R0, .0115, n); j = rs.choice(len(R0), accents, replace=False); sel = np.r_[i, j]; acc = np.r_[np.zeros(len(i), bool), np.ones(accents, bool)]; p, nn = R0[sel], N0[sel]; g = len(p); K = 44
    sg = np.where(p[:, 0] > part, 1., -1.); p0y, sg0 = p[:, 1].copy(), sg.copy(); lift = np.where(acc, rs.uniform(.008, .021, g), rs.uniform(.004, .013, g)); lift = lift * (1 - .45 * sm(p[:, 2], .335, .360)); L = rs.uniform(*length, g) * np.where(rs.uniform(size=g) < .16, rs.uniform(.55, .8, g), 1) * (.76 + .30 * sm(p[:, 2], .25, .40)) * (1 - .26 * sm(p[:, 1], -.01, .05)) * np.where(acc, .92, 1); ds = (L / (K - 1))[:, None]; back = sm(p[:, 1], -.02, .04); comb = np.stack([sg * (1 - back) + p[:, 0] / .07 * .5 * back, .26 + .78 * back, -.55 - .35 * back], -1) + rs.normal(0, 1, (g, 3)) * (np.where(acc, .42, .17) * (1 - .8 * sm(-p[:, 1], .055, .085)))[:, None]; d = nrm(nn * .22 + comb); P = [p - nn * .002]; p = p.copy()
    loose = np.zeros(g, bool)
    if style == 2:                                        # the calm version: a little more lift and swing
        lift = lift * 1.35; comb = comb + rs.normal(0, 1, (g, 3)) * np.array([.20, .16, .10]) * (1 - .6 * sm(-p[:, 1], .055, .085))[:, None]; loose = acc & (p[:, 1] < -.035) & (rs.uniform(size=g) < .10)
    if style == 1:                                        # big tousled locks: lift at the root, a mind of their own, flicked ends
        lift = np.where(acc, rs.uniform(.020, .040, g), rs.uniform(.010, .026, g)) * (1 - .25 * sm(p[:, 2], .335, .360)); comb = comb + rs.normal(0, 1, (g, 3)) * np.array([.55, .40, .25]) * (1 - .45 * sm(-p[:, 1], .055, .085))[:, None]; comb[:, 2] += .22; d = nrm(nn * .75 + comb); loose = (p[:, 1] < -.030) & (p[:, 2] > .325) & (rs.uniform(size=g) < .40)
        comb = np.where(loose[:, None], np.stack([sg * rs.uniform(.25, .95, g), rs.uniform(-.75, -.25, g), rs.uniform(-.25, .15, g)], -1), comb); lift = np.where(loose, rs.uniform(.020, .034, g), lift); L = np.where(loose, L * rs.uniform(.50, .85, g), L); ds = (L / (K - 1))[:, None]; d = nrm(nn * np.where(loose, 1.1, .75)[:, None] + comb); sk.tousle = True
    rph, rpt = rs.normal(0, 1, g), rs.normal(0, 1, g)
    for k in range(1, K):
        sd, N, _ = sk.dist(p); on = np.exp(-np.maximum(sd - .014, 0) / .012)[:, None]; over = sm(p[:, 2], .285, .36)[:, None] * on; pull = np.clip((sd - .020) / .02, 0, 1)[:, None]; tgt = over * comb + np.array([0, .05, -1.]) * (1.35 - over) - N * pull * np.array([.7, .7, 0]); tgt = nrm(tgt - on * (tgt * N).sum(1, keepdims=True) * N); s = k * ds[:, 0]
        # big shared S-waves: neighbours swing together
        ph = 9 * p[:, 1] * 6 + sg * 1.2 + np.where(acc, 2.6, .9) * rph; wave = (1, 1.35, 1.45)[style] * np.sin(2 * np.pi * s / ((.080, .125, .098)[style] + .016 * rpt) + ph) * np.where(acc, 1.05, .86) * sm(s, .04, .15); side = nrm(np.cross(tgt, N)); d = nrm(d * .50 + (tgt + side * wave[:, None]) * .50); p = p + d * ds
        for _ in range(3):
            sd, N, _ = sk.dist(p); p = p + N * np.maximum(lift * min(1, k / 3) - sd, 0)[:, None]
            p = p - N * (np.maximum(sd - lift - .004, 0) * (p[:, 2] > .335) * .8)[:, None]
            if body is not None: sb, Nb, far = body.dist(p); p = p + Nb * (np.maximum(.010 + lift * .8 - sb, 0) * (far < .05))[:, None]
        face = (p[:, 2] < .345) * np.maximum(-.068 - p[:, 1], 0) * np.where(loose, .3, 1); p[:, 1] += face * .8; p[:, 0] += sg * face * .3; hl = np.interp(np.abs(p[:, 0]), [0, .02, .045, .060, .072], [.372, .366, .345, .315, .295]); br_ = np.maximum(hl - .004 - p[:, 2], 0) * (p[:, 1] < -.045) * (p[:, 2] > .285); br_ = br_ * np.where(loose, .15, 1); p[:, 0] += sg * br_ * .75; p[:, 1] += br_ * .75; P.append(p.copy())
    G = np.stack(P, 1); G[:, 1:-1] = (G[:, :-2] + 2 * G[:, 1:-1] + G[:, 2:]) / 4; 
    if style:                                             # the last third turns outward and up, each lock by its own amount
        tu = sm(np.linspace(0, 1, K), .62, 1.)[None, :, None]; outw = G - np.array([0, -.01, 0]); outw[..., 2] = 0; outw = nrm(outw); amt = np.clip(rs.normal(.5, .55, g), -.5, 1.6)[:, None, None] * (1, 1, .55)[style]; sd3 = nrm(np.cross(outw, np.array([0, 0, 1.]))); G = G + tu * amt * .030 * outw + tu ** 1.5 * amt * .022 * np.array([0, 0, 1.]) + tu * rs.normal(0, .016, (g, 1, 1)) * sd3
    _, N, _ = sk.dist(G.reshape(-1, 3)); N = N.reshape(G.shape)
    for _ in range(6): N[:, 1:-1] = nrm(N[:, :-2] + N[:, 1:-1] + N[:, 2:])
    V, F = lock(G, np.where(acc, rs.uniform(.0028, .0050, g), rs.uniform(.0085, .0125, g)), .42, N, seed); sk.lk = dict(G=G, N=N, W=np.where(acc, .0048, .0105) * rs.uniform(.8, 1.2, g) * (1, 1.75, 1.22)[style], sg=np.where(p0y > .025, 0, sg0)); return V, F, G
def beard_locks(sk, seed=8):
    rs = np.random.RandomState(seed); w = beard_weight(sk.V); R0, N0 = sk.sample(w, 9000, rs); i = np.array(spaced(R0, .0052, 420)); p, N = R0[i], N0[i]; x, y, z = p.T * 1000; sg = np.where(x >= 0, 1., -1.); g = len(p); K = 20; mus = (z > 234) & (y < -110) & (np.abs(x) < 34); chin = np.exp(-(x / 25) ** 2) * sm(-y, 86, 112) * (z < 218); edge = beard_weight(p)
    L = (.013 + .012 * sm(-y, 50, 95) + .024 * chin) * rs.uniform(.60, 1.38, g); L = np.where(mus, .0070 + .013 * sm(np.abs(x), 8, 24), L); W = np.where(mus, .0023, .0030 + .0014 * chin + .0006 * sm(-y, 50, 95)) * rs.uniform(.8, 1.25, g)
    f = np.stack([.10 * sg, -.28 - .2 * chin, -1. + 0 * x], -1); f[:, 0] += np.where(chin > .25, sg * .50 * sm(np.abs(x), 1, 8), 0); f = f + rs.normal(0, .20, f.shape); rb = rs.normal(0, 1.4, g); f = np.where(mus[:, None], np.stack([sg * (1.05 + .5 * sm(np.abs(x), 3, 18)), -.24 + 0 * x, -.42 - .75 * sm(np.abs(x), 12, 28)], -1), f); d = nrm(f - .85 * (f * N).sum(1, keepdims=True) * N + .30 * N); ds = (L / (K - 1))[:, None]; c = p - N * .0015; q = [c.copy()]
    for k in range(1, K):
        u = k / (K - 1); s = u * L; wv = np.sin(2 * np.pi * s / .030 + x * .10 + z * .07 + rb) * .85 * sm(s, .004, .016) * np.where(mus, .3, 1); side = nrm(np.cross(d, N)); d = nrm(d + side * wv[:, None] * .35 + np.array([0, .01, -.10])); c = c + d * ds; sd, M, _ = sk.dist(c); c = c + M * np.maximum(.0012 + .0030 * np.sin(np.pi * u) - sd, 0)[:, None]; q.append(c.copy())
    G = np.stack(q, 1); NN = np.repeat(N[:, None], K, 1); sk.bl = dict(G=G, N=NN, W=W * 1.5, mus=mus, L=L); return (*lock(G, W, .55, NN, seed, root=.5, K2=12), G)
def brow_locks(sk, seed=3):
    rs = np.random.RandomState(seed); G, W, NN = [], [], []; V = sk.V * 1000; fr = np.flatnonzero(V[:, 1] < -85); tr = cKDTree(V[fr][:, [0, 2]])
    for sg in (1, -1):
        for u in np.linspace(0, 1, 26):
            for r in range(2): 
                x = 9.5 + 44 * u + rs.normal(0, .6); z = np.interp(x, [9, 18, 30, 40, 48, 55], [318, 322, 324, 323.5, 320, 314]) + (r - .5) * np.interp(u, [0, .2, 1], [4.5, 4.2, 1.2]); k = fr[tr.query([sg * x, z])[1]]; p, N = sk.V[k], sk.N[k]; a = np.interp(u, [0, .12, .4, 1], [1.15, .7, .22, -.45]) - (r - .5) * .5 + rs.normal(0, .1); d = np.array([sg * np.cos(a), 0, np.sin(a)]); d = nrm(d - (d @ N) * N + .12 * N); L = .0095 * rs.uniform(.8, 1.2) * np.interp(u, [0, .2, 1], [.8, 1, .8]); t = np.linspace(0, 1, 10)[:, None]; G.append(p - N * .0008 + d * L * t + N * .0007 * np.sin(np.pi * t)); W.append(.00125 * rs.uniform(.8, 1.2) * np.interp(u, [0, .3, 1], [1, 1.1, .7])); NN.append(np.repeat(N[None], 10, 0))
    return lock(np.array(G), np.array(W), .6, np.array(NN), seed, root=.4, K2=8)

def strands(sk, n=66000, seed=12, body=None):
    """Fine strands rooted all over the scalp, gathered into the carved locks: each lock keeps its lens section and pointed tip."""
    from hair import cut
    rs = np.random.RandomState(seed); lk = sk.lk; G, NN, W, gs = lk["G"], lk["N"], lk["W"], lk["sg"]; k = G.shape[1]; t = np.linspace(0, 1, k); root, _ = sk.sample(scalp_weight(sk.V), n, rs); side = np.where(root[:, 0] > .003 + .0035 * np.sin(root[:, 1] * 95) + rs.normal(0, .0022, n), 1., -1.); side = np.where(np.abs(root[:, 0] - .003) < np.abs(rs.normal(0, .013, n)), -side, side) if getattr(sk, 'tousle', False) else side; side[root[:, 1] > .025] = 0; own = np.zeros(n, int)
    for v in (-1, 0, 1): m = side == v; c = np.flatnonzero((gs == v) | ((gs == 0) if v else False)) if v else np.flatnonzero(G[:, 0, 1] > .0); q = cKDTree(G[c, 0]).query(root[m], k=3)[1]; own[m] = c[q[np.arange(m.sum()), rs.choice(3, m.sum(), p=[.52, .28, .20])]]
    sk.own = own
    g = G[own]; T = nrm(np.gradient(G, axis=1)); S = nrm(np.cross(T, NN)); U = np.cross(S, T); prof = (.75 + .25 * sm(t, 0, .3)) * (1 - .93 * sm(t, .42, 1.) ** 1.1); a, rr = rs.uniform(0, 6.283, n), np.sqrt(rs.uniform(0, 1, n)); w = W[own][:, None] * prof; c = sm(t, .04, .40); tw = a[:, None] + .8 * t * rs.normal(0, 1, len(G))[own][:, None]
    P = g + (root - g[:, 0])[:, None] * (1 - c)[None, :, None] + (np.cos(tw) * rr[:, None] * w * c)[..., None] * S[own] + (np.sin(tw) * rr[:, None] * w * .5 * c)[..., None] * U[own]
    f1, f2, p1, p2 = rs.uniform(1.5, 5, n), rs.uniform(1.5, 5, n), rs.uniform(0, 6.283, n), rs.uniform(0, 6.283, n); fly = (rs.uniform(size=n) < .13)[:, None]; z = .0013 * sm(t, .05, .5) * rs.uniform(.2, 1.8, n)[:, None] + fly * rs.uniform(.004, .019, n)[:, None] * t ** 1.2; P += (z * np.sin(6.283 * f1[:, None] * t + p1[:, None]))[..., None] * S[own] + (z * np.cos(6.283 * f2[:, None] * t + p2[:, None]))[..., None] * U[own]
    P = cut(P, rs, .70); sh = P.shape; x = P.reshape(-1, 3); sd, N, far = sk.dist(x); u = np.tile(t, n); x = x + N * (np.maximum(.0004 + .002 * sm(u, 0, .08) - sd, 0) * (far < .04))[:, None]
    if body is not None: sd, N, far = body.dist(x); x = x + N * (np.maximum(.002 - sd, 0) * (far < .035))[:, None]
    return x.reshape(sh)
def beard_strands(sk, n=26000, seed=14):
    rs = np.random.RandomState(seed); b = sk.bl; G, NN, W, L = b["G"], b["N"], b["W"], b["L"]; k = G.shape[1]; t = np.linspace(0, 1, k); root, RN = sk.sample(beard_weight(sk.V), n, rs); q = cKDTree(G[:, 0]).query(root, k=3)[1]; own = q[np.arange(n), rs.choice(3, n, p=[.7, .2, .1])]; sk.bown = own; T = nrm(np.gradient(G, axis=1)); S = nrm(np.cross(T, NN)); U = np.cross(S, T); a, rr = rs.uniform(0, 6.283, n), np.sqrt(rs.uniform(0, 1, n)); w = W[own][:, None] * (1 - .85 * sm(t, .3, 1.)); c = sm(t, .10, .75)
    P = G[own] + (root - G[own, 0])[:, None] * (1 - c * .92)[None, :, None] + (np.cos(a)[:, None] * rr[:, None] * w * c)[..., None] * S[own] + (np.sin(a)[:, None] * rr[:, None] * w * .7 * c)[..., None] * U[own]; z = (.0010 * rs.uniform(.2, 2.2, n) + (rs.uniform(size=n) < .10) * rs.uniform(.002, .006, n))[:, None] * sm(t, .1, .8); f1, p1 = rs.uniform(1, 3, n), rs.uniform(0, 6.283, n); P += (z * np.sin(6.283 * f1[:, None] * t + p1[:, None]))[..., None] * S[own] + (z * np.cos(6.283 * f1[:, None] * t + p1[:, None]))[..., None] * U[own]
    P = root[:, None] + (P - P[:, :1]) ; f = rs.uniform(.55, 1, n)[:, None] * t[None] * (k - 1); i = np.minimum(f.astype(int), k - 2); v = (f - i)[..., None]; j = np.arange(n)[:, None]; P = P[j, i] * (1 - v) + P[j, i + 1] * v; sh = P.shape; x = P.reshape(-1, 3); sd, N, far = sk.dist(x); u = np.tile(t, n); return (x + N * (np.maximum(.0002 + .0016 * u - sd, 0) * (far < .02))[:, None]).reshape(sh)

def woolly(P, own, centre, G, seed=21, turn=(.027, .044), rad=(.0060, .0105), K=110, tight=.72, ramp=(.010, .060), stray_=.10, amp_=None, shrink=.10, crimp=0.):
    """Coils the strands: every lock is drawn together and winds as one ringlet, a few hairs stray, so it springs and gathers like fleece. P (n,k,3), G the lock guides."""
    rs = np.random.RandomState(seed); n, k, _ = P.shape; u = np.linspace(0, k - 1, K); i = np.minimum(u.astype(int), k - 2); f = (u - i)[None, :, None]; Q = P[:, i] * (1 - f) + P[:, i + 1] * f
    s = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)], 1); m = len(G); kg = G.shape[1]; ds = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(1); gi = np.minimum(s / ds[own][:, None], kg - 1.001); g0 = gi.astype(int); gf = (gi - g0)[..., None]; o_ = own[:, None]; C = G[o_, g0] * (1 - gf) + G[o_, g0 + 1] * gf
    stray = rs.uniform(size=n) < stray_; pull = tight * sm(s, ramp[0], ramp[1]) * np.where(stray, .25, 1)[:, None]; Q = C + (Q - C) * (1 - pull)[..., None]
    lam = rs.uniform(*turn, m)[own]; R = rs.uniform(*rad, m)[own] * rs.uniform(.86, 1.10, n); hand = np.where(rs.uniform(size=m) < .5, 1, -1)[own]; ph = rs.uniform(0, 6.28, m)[own] + rs.normal(0, .20, n) + stray * rs.normal(0, 1.2, n)
    T = nrm(np.gradient(C, axis=1)); S = nrm(np.cross(T, nrm(C - centre))); U = np.cross(S, T); amp = sm(s, *ramp) * R[:, None] * (1 if amp_ is None else amp_[own][:, None]); a = hand[:, None] * 2 * np.pi * s / lam[:, None] + ph[:, None]
    lift = rs.uniform(-.2, 1.3, m)[own][:, None]                 # ringlets sit at different depths, so shadows fall between them
    Q = Q + (np.cos(a) * amp)[..., None] * S + ((np.sin(a) + lift) * amp)[..., None] * U
    if crimp:                                             # fine woolly crimp inside each lock
        sub = own * 7 + rs.randint(0, 7, n); mp = rs.uniform(0, 6.28, m * 7)[sub] + rs.normal(0, .5, n); ml = rs.uniform(.015, .026, m * 7)[sub]; ca = crimp * sm(s, .03, .12) * rs.uniform(.5, 1.3, n)[:, None]; cb_ = 2 * np.pi * s / ml[:, None] + mp[:, None]; Q = Q + (np.cos(cb_) * ca)[..., None] * S + (np.sin(cb_) * ca)[..., None] * U
    root = Q[:, :1]; return (root + (Q - root) * (1 - shrink * sm(s, .05, .30))[..., None]).astype(np.float32)
