"""Seeded plants, rocks and logs as numpy meshes: (verts, quads, uv-ish tone per vertex). Metres, z up."""
import numpy as np
Zu = np.array([0, 0, 1.])
nrm = lambda a: a/(np.linalg.norm(a, axis=-1, keepdims=True)+1e-9)
def join(parts):
    V, F, T, K, n = [], [], [], [], 0
    for v, f, t, k in parts: V.append(v); F.append(f+n); T.append(t); K.append(np.full(len(f), k)); n += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(T), np.concatenate(K)
def tube(path, rad, sides=6, tone=.5, kind=0):
    p = np.asarray(path, float); t = nrm(np.gradient(p, axis=0)); u = nrm(np.cross(t, [.31, .95, .05])); w = np.cross(t, u); a = np.linspace(0, 2*np.pi, sides, endpoint=False)
    v = p[:, None]+np.asarray(rad)[:, None, None]*(np.cos(a)[None, :, None]*u[:, None]+np.sin(a)[None, :, None]*w[:, None])
    i = np.arange(len(p)*sides).reshape(len(p), sides); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    return v.reshape(-1, 3), f, np.full(len(p)*sides, tone), kind
def leaves(P, D, N, L, W, rng, curl=.25, kind=1):
    """lance-shaped leaves: base P, direction D, face normal N"""
    D = nrm(D); S = nrm(np.cross(D, N)); N = np.cross(S, D); m = len(P); L = np.broadcast_to(L, m)[:, None]; W = np.broadcast_to(W, m)[:, None]
    row = []
    for t, w in ((0, .10), (.28, .85), (.58, .92), (.84, .45), (1, .02)):
        c = P+D*L*t-N*L*curl*t*t; up = N*W*w*.30
        row += [c-S*W*w*.5+up, c, c+S*W*w*.5+up]
    v = np.stack(row, 1).reshape(-1, 3); q = [(3*r+a, 3*r+a+1, 3*r+a+4, 3*r+a+3) for r in range(4) for a in (0, 1)]
    f = (np.arange(m)[:, None, None]*15+np.array(q)).reshape(-1, 4); tone = np.repeat(rng.random(m), 15); return v, f, tone, kind
def bush(seed, H=1.1, R=.62, stems=46, per=15, leaf=.13, droop=.4):
    r = np.random.default_rng(seed); P = []; D = []; N = []; tubes = []
    for i in range(stems):
        a = r.uniform(0, 6.283); o = np.sqrt(r.random()); tip = np.array([np.cos(a)*o*R, np.sin(a)*o*R, H*(1-.45*o*o)*r.uniform(.72, 1.05)]); b = tip*[.22, .22, 0]
        k = np.linspace(0, 1, 7)[:, None]; path = b+(tip-b)*k+np.array([np.cos(a), np.sin(a), 0])*.10*np.sin(k*np.pi)*o+r.normal(0, .012, (7, 3)); tubes.append(tube(path, np.linspace(.007, .002, 7), 4, .3))
        s = np.sort(1-r.random(per)**1.35*.8); q = np.stack([np.interp(s, k[:, 0], path[:, j]) for j in range(3)], 1); ax = nrm(tip-b)
        ph = np.arange(per)*2.4+a; side = nrm(np.stack([np.cos(ph), np.sin(ph), 0*ph], 1)); d = side*.8+ax*.55+Zu*.15+r.normal(0, .18, (per, 3)); P.append(q); D.append(d); N.append(Zu*.9+ax*.4+r.normal(0, .3, (per, 3)))
        # a rosette at each tip, which is what catches the light
        m = 6; ph = np.arange(m)*1.05+a; d = np.stack([np.cos(ph), np.sin(ph), .75+0*ph], 1)+r.normal(0, .12, (m, 3)); P.append(np.repeat(tip[None], m, 0)); D.append(d); N.append(Zu-d*.3+r.normal(0, .15, (m, 3)))
    P, D, N = map(np.concatenate, (P, D, N)); return join(tubes+[leaves(P, D, N, leaf*r.uniform(.6, 1.2, len(P)), leaf*.36*r.uniform(.8, 1.2, len(P)), r, droop)])
def tuft(seed, H=.7, n=60, R=.13, w=.011):
    r = np.random.default_rng(seed); a = r.uniform(0, 6.283, n); o = R*np.sqrt(r.random(n)); h = H*r.uniform(.45, 1.1, n); b = r.uniform(.15, .75, n)*h; out = np.stack([np.cos(a), np.sin(a), 0*a], 1); side = np.stack([-np.sin(a), np.cos(a), 0*a], 1)*w; base = out*o[:, None]
    rows = []
    for t in np.linspace(0, 1, 6): c = base+out*(b*t**2)[:, None]+Zu*(h*(t-.32*t**3*(b/h)))[:, None]; k = (1-t)**.6+.03; rows += [c-side*k, c+side*k]
    v = np.stack(rows, 1).reshape(-1, 3); q = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(5)]
    return join([(v, (np.arange(n)[:, None, None]*12+np.array(q)).reshape(-1, 4), np.repeat(r.random(n), 12), 1)])
def frond(rng, n=26, thick=1.):
    """one fir bough of unit length along +x: side twigs clothed in needle clusters"""
    P, D = [], []
    for i in range(n):
        s = .06+.94*(i+rng.random())/n
        for sg in (-1, 1):
            L = (.42*(1-s)**.75+.05)*rng.uniform(.6, 1.15); d = nrm(np.array([.75, sg*.85, rng.normal(-.12, .12)])); m = max(3, int(L/.045)); t = np.linspace(.05, 1, m)
            p = np.array([s, 0, 0])+d*(L*t)[:, None]+Zu*(-.18*L*t*t)[:, None]
            for q in (-1, 1): P.append(p); D.append(d*.8+np.array([-d[1], d[0], 0])*q*.7+rng.normal(0, .22, (m, 3))+Zu*.12)
        P.append(np.array([[s, 0, 0]])); D.append(np.array([[.8, 0, .55]])+rng.normal(0, .2, (1, 3)))
    P = np.concatenate(P); D = nrm(np.concatenate(D)); N = nrm(Zu+rng.normal(0, .45, P.shape)); S = nrm(np.cross(D, N)); L = .085*rng.uniform(.7, 1.3, (len(P), 1)); w = .016*thick
    v = np.stack([P-S*w*.5, P+S*w*.5, P+D*L*.6+S*w, P+D*L, P+D*L*.6-S*w], 1)[:, [0, 1, 2, 4, 3]].reshape(-1, 3)
    f = (np.arange(len(P))[:, None, None]*5+np.array([(0, 1, 2, 3), (3, 2, 4, 4)])).reshape(-1, 4); return v, f
def fir(seed, H=14., W=1.9, dens=1., droop=.35, dead=0., bare=.06, gap=.33):
    r = np.random.default_rng(seed); T = [frond(r, 22, 1.25) for _ in range(5)]; parts = []; z = H*bare; lean = r.normal(0, .012, 2)*H
    at = lambda q: np.array([lean[0]*(q/H)**2, lean[1]*(q/H)**2, q]); k = np.linspace(0, H, 16); parts.append(tube([at(q) for q in k], np.maximum(.011*H*(1-k/H)**.9, .006), 8, .4))
    V, F, TN, n = [], [], [], 0; lump = r.uniform(0, 6.28, 4)
    while z < H*.985:
        u = z/H; m = max(3, int((7-2.5*u)*dens)); reach = W*((1-u)**.8*.94+.035)*(1+.22*np.sin(z*1.9+lump[0])+.12*np.sin(z*4.3+lump[1]))
        for a in np.arange(m)*6.283/m+r.uniform(0, 6.283):
            if r.random() < dead: continue
            L = reach*r.uniform(.6, 1.2)*(1+.18*np.sin(a*2+lump[2])); v, f = T[r.integers(5)]; v = v*[L, L*r.uniform(.75, 1.05), max(L, .5)]; s = v[:, 0]/L; dr = droop*(1-.75*u)
            v[:, 2] += L*((.35*u+.02)*s-dr*s+dr*.65*s**3); c, sn = np.cos(a), np.sin(a); V.append(np.stack([v[:, 0]*c-v[:, 1]*sn, v[:, 0]*sn+v[:, 1]*c, v[:, 2]], 1)+at(z+r.uniform(-.1, .1))); F.append(f+n); TN.append(.25+.6*s*r.uniform(.7, 1.1)); n += len(v)
        z += gap*(1-.55*u)*r.uniform(.75, 1.2)
    parts.append((np.concatenate(V), np.concatenate(F), np.concatenate(TN), 1)); return join(parts)
def snag(seed, H=13.):
    r = np.random.default_rng(seed); k = np.linspace(0, H, 24); p = np.stack([np.cumsum(r.normal(0, .02, 24)), np.cumsum(r.normal(0, .02, 24)), k], 1); P = [tube(p, .012*H*(1-k/H)**.8+.012, 8, .8)]
    for _ in range(46):
        z = H*r.uniform(.2, .97); a = r.uniform(0, 6.28); L = r.uniform(.4, 1.6)*(1.05-z/H); d = np.array([np.cos(a), np.sin(a), r.uniform(-.35, .1)]); t = np.linspace(0, 1, 5)[:, None]; P.append(tube(np.array([np.interp(z, k, p[:, 0]), np.interp(z, k, p[:, 1]), z])+d*L*t+Zu*-.2*L*t**2, np.linspace(.035, .010, 5), 4, .8))
    return join(P)
def sphere(n):
    a = np.linspace(0, np.pi, n)[:, None]; b = np.linspace(0, 2*np.pi, 2*n, endpoint=False)[None]; v = np.stack([np.sin(a)*np.cos(b), np.sin(a)*np.sin(b), np.cos(a)+0*b], -1); i = np.arange(2*n*n).reshape(n, 2*n); return v.reshape(-1, 3), np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
def rock(seed, n=28, cuts=9, rough=.05, flat=.7):
    r = np.random.default_rng(seed); v, f = sphere(n); d = v.copy(); R = np.ones(len(v))*1.
    for _ in range(cuts): c = nrm(r.normal(size=3)); h = r.uniform(.62, .95); q = d@c; R = np.where(q > .05, np.minimum(R, h/np.maximum(q, .05)), R)
    for o in range(5): k = r.normal(size=(5, 3))*2.2*1.9**o; R += rough*.62**o*np.sin(d@k.T+r.uniform(0, 6.28, 5)).sum(1)*.6
    return join([(d*R[:, None]*[1, r.uniform(.7, .95), flat], f, np.full(len(v), r.random()), 0)])
