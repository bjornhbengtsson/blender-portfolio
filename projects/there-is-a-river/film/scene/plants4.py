"""Plants at life size. Nothing here is ever stretched afterwards: each tree and shrub is grown at the height it needs."""
import numpy as np, sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from plants3 import join, tube, leaves, nrm, Zu, rock, sphere
def curve(b, d, L, r, up=.25, n=7, wob=.10):
    p = [np.array(b, float)]; d = nrm(np.array(d, float))
    for _ in range(n-1): d = nrm(d+r.normal(0, wob, 3)+Zu*up/n); p.append(p[-1]+d*L/(n-1))
    return np.array(p)
def willow(seed, H=1.7, stems=16, leaf=.062, ratio=.27, lush=1., open_=.45):
    """upright streamside shrub: arching stems, side shoots, narrow leaves held loosely upward"""
    r = np.random.default_rng(seed); T, P, D, N = [], [], [], []
    def clothe(path, n, s0):
        t = np.linspace(0, 1, len(path)); s = np.sort(r.uniform(s0, 1, n)); q = np.stack([np.interp(s, t, path[:, j]) for j in range(3)], 1); ax = nrm(np.gradient(path, axis=0)); a = np.stack([np.interp(s, t, ax[:, j]) for j in range(3)], 1); ph = np.arange(n)*2.4+r.uniform(0, 6)
        u = nrm(np.cross(a, [.3, .9, .1])); w = np.cross(a, u); side = u*np.cos(ph)[:, None]+w*np.sin(ph)[:, None]; P.append(q); D.append(side*.75+a*.75+r.normal(0, .16, (n, 3))-Zu*.05); N.append(a*.8+Zu*.6-side*.3+r.normal(0, .25, (n, 3)))
    for i in range(stems):
        a = r.uniform(0, 6.283); lean = open_*np.sqrt(r.random()); L = H*r.uniform(.62, 1.06); b = np.array([np.cos(a), np.sin(a), 0])*r.uniform(0, .12); main = curve(b, [np.cos(a)*lean, np.sin(a)*lean, 1], L, r, -.12, 10, .055); T.append(tube(main, np.linspace(.0075, .0018, 10)*(H/1.6)**.5, 5, r.random()*.5)); clothe(main, int(24*lush*L/1.4), .42)
        for _ in range(int(9*L/1.4)):
            k = r.integers(3, 9); d = nrm(main[k]-main[k-1]); s = nrm(np.cross(d, r.normal(size=3))); tw = curve(main[k], d*.7+s*.75, L*r.uniform(.14, .34), r, .3, 5, .08); T.append(tube(tw, np.linspace(.003, .001, 5), 3, .3)); clothe(tw, int(15*lush), .12)
    P, D, N = map(np.concatenate, (P, D, N)); m = len(P); return join(T+[leaves(P, D, N, leaf*r.uniform(.55, 1.25, m), leaf*ratio*r.uniform(.8, 1.2, m), r, .28)])
def broad(seed, H=.75, stems=20, leaf=.12):
    """thimbleberry-like: broad lobed leaves on long stalks"""
    r = np.random.default_rng(seed); T, P, D, N, L = [], [], [], [], []
    for i in range(stems):
        a = r.uniform(0, 6.283); q = curve([r.normal(0, .10), r.normal(0, .10), 0], [np.cos(a)*.35, np.sin(a)*.35, 1], H*r.uniform(.5, 1.05), r, -.1, 7, .07); T.append(tube(q, np.linspace(.004, .002, 7), 4, .4))
        for k in (3, 4, 5, 6, 6):
            b = r.uniform(0, 6.283); st = curve(q[k], [np.cos(b), np.sin(b), .55], r.uniform(.05, .13), r, -.3, 4); T.append(tube(st, np.full(4, .0014), 3, .5)); s = leaf*r.uniform(.5, 1.1)*(1.1-.06*k); f = r.uniform(-.25, .15)
            for w, q_ in ((0, 1.), (.75, .82), (-.75, .82), (1.55, .58), (-1.55, .58)): P.append(st[-1]); D.append([np.cos(b+w), np.sin(b+w), f]); N.append(Zu+r.normal(0, .12, 3)); L.append(s*q_)
    L = np.array(L); return join(T+[leaves(np.array(P), np.array(D), np.array(N), L, L*.55, r, .16)])
def fern(seed, L=.6, n=11):
    r = np.random.default_rng(seed); T, P, D, N, S = [], [], [], [], []
    for i in range(n):
        a = i*6.283/n+r.normal(0, .25); q = curve([0, 0, 0], [np.cos(a)*.55, np.sin(a)*.55, .95], L*r.uniform(.7, 1.1), r, -1.35, 24, .015); T.append(tube(q, np.linspace(.0026, .0006, 24), 3, .5)); ax = nrm(np.gradient(q, axis=0)); u = nrm(np.cross(ax, Zu))
        for k in range(3, 24):
            w = .17*L/.6*np.sin(min(1, (k-2)/6)*1.57)*(1-(k/24)**1.6)+.008
            for sg in (-1, 1): P.append(q[k]); D.append(u[k]*sg+ax[k]*.35-Zu*.15); N.append(np.cross(ax[k], u[k])*-1+0*Zu); S.append(w)
    S = np.array(S); return join(T+[leaves(np.array(P), np.array(D), np.array(N), S, S*.20+.004, r, .15)])
def sedge(seed, H=.5, n=110, R=.07, w=.0032, arch=.65):
    r = np.random.default_rng(seed); a = r.uniform(0, 6.283, n); o = R*np.sqrt(r.random(n)); h = H*r.uniform(.4, 1.1, n); b = r.uniform(.12, arch, n)*h; out = np.stack([np.cos(a), np.sin(a), 0*a], 1); side = np.stack([-np.sin(a), np.cos(a), 0*a], 1)*w*r.uniform(.6, 1.4, (n, 1)); base = out*o[:, None]; rows = []
    for t in np.linspace(0, 1, 8): c = base+out*(b*t**2.1)[:, None]+Zu*(h*(t-.42*t**3*(b/h)))[:, None]; k = (1-t)**.55+.02; rows += [c-side*k, c+side*k]
    v = np.stack(rows, 1).reshape(-1, 3); q = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(7)]; return join([(v, (np.arange(n)[:, None, None]*16+np.array(q)).reshape(-1, 4), np.repeat(r.random(n), 16), 1)])
def bloom(seed, H=.55, spikes=5):
    """fireweed: a slim leafy stem with a loose spire of small flowers. kind 2 = petals"""
    r = np.random.default_rng(seed); T, LP, LD, PP, PD = [], [], [], [], []
    for i in range(spikes):
        a = r.uniform(0, 6.283); L = H*r.uniform(.65, 1.1); q = curve([r.normal(0, .08), r.normal(0, .08), 0], [np.cos(a)*.16, np.sin(a)*.16, 1], L, r, 0, 12, .03); T.append(tube(q, np.linspace(.0028, .0008, 12), 4, .5))
        for s in np.linspace(.15, .66, 20): p = np.array([np.interp(s, np.linspace(0, 1, 12), q[:, j]) for j in range(3)]); b = r.uniform(0, 6.28); LP.append(p); LD.append([np.cos(b), np.sin(b), .35])
        for s in np.linspace(.66, .99, 26):
            p = np.array([np.interp(s, np.linspace(0, 1, 12), q[:, j]) for j in range(3)]); b = r.uniform(0, 6.28); o = np.array([np.cos(b), np.sin(b), .1])*.030*(1.25-s)*2
            for c in range(4): e = c*1.57; u = np.cross(nrm(o), Zu); PP.append(p+o); PD.append(u*np.cos(e)+Zu*np.sin(e)+nrm(o)*.4)
    n = len(LP); m = len(PP); return join(T+[leaves(np.array(LP), np.array(LD), np.tile(Zu, (n, 1))+r.normal(0, .2, (n, 3)), .07, .011, r, .2), leaves(np.array(PP), np.array(PD), r.normal(0, 1, (m, 3)), .013, .010, r, .1, 2)])
def sprays(r, n=20):
    """one bough of unit length: a flat, layered spray whose twigs carry short needles all round"""
    P, D, S = [], [], []
    for i in range(n):
        s = .10+.90*(i+r.random()*.8)/n
        for sg in (-1, 1):
            L = (.40*(1-s)**.7+.05)*r.uniform(.55, 1.1); d = nrm(np.array([.80, sg*.72, r.normal(-.06, .10)])); m = max(3, int(L/.030)); t = np.linspace(.04, 1, m); p = np.array([s, 0, 0])+d*(L*t)[:, None]-Zu*(.22*L*t*t)[:, None]; q = np.array([-d[1], d[0], 0])
            for k, up in ((1, .25), (-1, .25), (.45, .8)): P.append(p); D.append(d*.75+q*k*.75+Zu*up*.6+r.normal(0, .15, (m, 3)))
    P, D = np.concatenate(P), nrm(np.concatenate(D)); return P, D
def fir(seed, H, slim=.105, dens=1., dead=0., bare=.05, gap=.30, detail=1., fat=1., wild=.3):
    """subalpine fir as weather leaves it: a trunk that sweeps and kinks, a crown thin on one side, gaps where snow took boughs,
    dead lower limbs, sometimes a snapped or forked top. wild 0 is a nursery tree. Needles stay the same size on any tree"""
    r = np.random.default_rng(seed); B = [sprays(r, int(17*detail)) for _ in range(6)]; k = np.linspace(0, 1, 60); T = []
    from scipy.ndimage import gaussian_filter1d as gs
    a0 = r.uniform(0, 6.283); lean = wild*r.uniform(.0, .060)*H; sweep = wild*r.uniform(.005, .045)*H; bend = np.stack([gs(np.cumsum(r.normal(size=60)), 5), gs(np.cumsum(r.normal(size=60)), 5)], 1); bend -= bend[:1]; bend = bend/(np.abs(bend).max()+1e-9)*wild*r.uniform(.016, .046)*H; dirn = np.array([np.cos(a0), np.sin(a0)])
    ax = dirn*(lean*k+sweep*(np.sin(np.minimum(k*4.5, 1.57))-k))[:, None]+bend*k[:, None]**.7; kz = np.linspace(0, H, 60); at = lambda q: np.array([np.interp(q, kz, ax[:, 0]), np.interp(q, kz, ax[:, 1]), q])
    broken = wild > .6 and r.random() < .30*wild; top = H*(r.uniform(.80, .94) if broken else 1.); kk = np.linspace(0, top, 40); T.append(tube([at(q) for q in kk], np.maximum(.0098*H*(1-kk/H)**.85*(1+.7*np.exp(-kk/(.035*H))), .007), 9, .4)); W = slim*H
    ph = r.uniform(0, 6.28, 8); thin = r.uniform(.08, .42)*wild; za = r.uniform(0, 6.28); PP, DD, TT, SZ = [], [], [], []
    bald = [(r.uniform(.12, .85), r.uniform(.02, .06), r.uniform(0, 6.28), r.uniform(.8, 2.2)) for _ in range(int(4*wild) if wild > .6 else 0)]     # places that lost their boughs
    def whorls(at, z, H0, W, R0):
        while z < H0*.99:
            u = z/H0; prof = (1-u)**1.05*(.86+.14*np.sin(min(1, u*6)*1.57))+.004; prof *= 1+.13*np.sin(z*1.7+ph[2])+.10*np.sin(z*3.9+ph[3])+.07*np.sin(z*7.7+ph[4]); m = max(2, int((6.2-2.2*u)*dens*r.uniform(.6, 1.3)))
            for a in r.uniform(0, 6.283)+np.arange(m)*6.283/m+r.normal(0, .35, m):
                gone = any(abs(u-b) < w_ and np.cos(a-c) > np.cos(q) for b, w_, c, q in bald); low = u < r.uniform(.10, .30); L = W*prof*np.clip(r.lognormal(-.05, .20), .5, 1.45)*(1-thin*(.5+.5*np.cos(a-za)))
                if L < .05 or r.random() < dead: continue
                c, sn = np.cos(a), np.sin(a); M = np.array([[c, sn, 0], [-sn, c, 0], [0, 0, 1]]); base = at(z+r.uniform(-.13, .13)); droop = (.66*(1-u)**.8+.05)*r.uniform(.65, 1.45); lift = .30*u*r.uniform(.5, 1.5)
                tip = np.array([[0, 0, 0], [L*.5, r.normal(0, .05)*L, L*(lift*.5-droop*.5+droop*.07)], [L*.96, r.normal(0, .08)*L, L*(lift-droop*.96+droop*.49)]])@M+base; T.append(tube(tip, [.0060*L+.004, .003*L+.003, .002], 3, .3))
                if gone or (low and wild > .6 and r.random() < .45): continue                                   # a bare grey limb is all that is left
                P, D = B[r.integers(6)]; j = r.random(len(P)) < np.clip(L/.95, .22, 1)*r.uniform(.65, 1.); P, D = P[j]*[L, L*r.uniform(.45, .85), L], D[j]; s = P[:, 0]/L; e = P.copy(); e[:, 2] += L*(lift*s-droop*s+droop*.55*s**3); e[:, 1] += L*r.normal(0, .10)*s*s
                PP.append(e@M+base); DD.append(D@M); SZ.append(np.full(len(P), np.clip(L/.55, .42, 1))); TT.append(np.clip(.15+.7*s+r.normal(0, .12), 0, 1))
            z += gap*(1-.62*u)*r.uniform(.6, 1.35)
    if broken:
        whorls(at, H*bare, H, W, 0) if False else None; full = at; lim = top
        def capped(q): return full(min(q, lim))
        z0 = H*bare; whorls(capped, z0, H*1.02, W, 0)
        n0 = [i for i, p in enumerate(PP) if p[:, 2].mean() > lim]; keep = [i for i in range(len(PP)) if i not in set(n0)]; PP[:], DD[:], SZ[:], TT[:] = [PP[i] for i in keep], [DD[i] for i in keep], [SZ[i] for i in keep], [TT[i] for i in keep]
        s0 = lim*r.uniform(.90, .97); b = r.uniform(0, 6.283); hh = H*r.uniform(.07, .16); root = full(s0); side = lambda q: root+np.array([np.cos(b), np.sin(b), 0])*.16*hh*np.sin(min(1, q/hh*2.5)*1.57)+Zu*q     # a side shoot takes over as leader
        T.append(tube([side(q) for q in np.linspace(0, hh, 8)], np.linspace(.002*H, .005, 8), 6, .4)); whorls(side, hh*.12, hh, slim*hh*1.7, 0)
    else: whorls(at, H*bare, H, W, 0)
    P, D, t = np.concatenate(PP), np.concatenate(DD), np.concatenate(TT); n = len(P); N = nrm(Zu*.5+r.normal(0, .8, (n, 3))); S = nrm(np.cross(D, N)); sz = np.concatenate(SZ)[:, None]; L = .048*fat**.6*r.uniform(.7, 1.3, (n, 1))*sz; w = .0062*fat*sz**.5
    v = np.stack([P-S*w, P+S*w, P+D*L+S*w*.6, P+D*L-S*w*.6], 1).reshape(-1, 3); T.append((v, np.arange(n*4).reshape(-1, 4), np.repeat(t, 4), 1)); return join(T)
def boughs(seed, items):
    """long lacy limbs of a near conifer, reaching in from a trunk we never see. items: (root, tip, fullness)"""
    r = np.random.default_rng(seed); T, PP, DD, TT = [], [], [], []
    for a, b, full in items:
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); k = np.linspace(0, 1, 22)[:, None]; d = (b-a)/L; s = nrm(np.cross(d, Zu)); wob = np.cumsum(r.normal(0, .010, (22, 1)), 0)
        q = a+(b-a)*k-Zu*L*.13*np.sin(k*np.pi)+Zu*L*.07*k**4+(s*.6+Zu*.5)*wob*L; T.append(tube(q, np.linspace(.013*L+.004, .0028, 22), 6, .4)); ax = nrm(np.gradient(q, axis=0))
        for j in range(4, 22):
            for sg in (-1, 1):
                if r.random() > .55+.45*full: continue
                l = L*(.34*(1-j/23)**.7+.07)*r.uniform(.5, 1.25); tw = curve(q[j], ax[j]*.85+s*sg*r.uniform(.35, .9)+Zu*r.normal(.03, .20), l, r, .12, 7, .09); T.append(tube(tw, np.linspace(.0034, .0012, 7), 3, .4)); subs = [tw]
                for _ in range(2): e = r.integers(2, 6); w = curve(tw[e], nrm(tw[e]-tw[e-1])+r.normal(0, .5, 3)*[1, 1, .5], l*r.uniform(.25, .5), r, .15, 5, .1); T.append(tube(w, np.linspace(.002, .0009, 5), 3, .4)); subs.append(w)
                for w in subs:      # needles thickest toward each tip, as in the canvas
                    m = max(8, int(np.linalg.norm(w[-1]-w[0])/.0025*full)); t = r.random(m)**.6; f = np.linspace(0, 1, len(w)); p = np.stack([np.interp(t, f, w[:, c]) for c in range(3)], 1); g = nrm(w[-1]-w[0]); PP.append(p); DD.append(g*.8+r.normal(0, .55, (m, 3))+Zu*.25); TT.append(np.clip(r.normal(.55, .2, m), 0, 1))
    P, D, t = np.concatenate(PP), nrm(np.concatenate(DD)), np.concatenate(TT); n = len(P); N = nrm(Zu*.4+r.normal(0, .8, (n, 3))); S = nrm(np.cross(D, N)); L = .030*r.uniform(.7, 1.35, (n, 1)); w = .0022
    T.append((np.stack([P-S*w, P+S*w, P+D*L+S*w*.6, P+D*L-S*w*.6], 1).reshape(-1, 3), np.arange(n*4).reshape(-1, 4), np.repeat(t, 4), 1)); return join(T)
def rhodo(seed, H=1.1, stems=17):
    """rhododendron: a dark open shrub, whorls of leathery leaves, round red trusses on the outer tips. kind 2 = petals"""
    r = np.random.default_rng(seed); T, P, D, N, L, PP, PD, PN = [], [], [], [], [], [], [], []
    for i in range(stems):
        a = r.uniform(0, 6.283); o = np.sqrt(r.random()); q = curve([0, 0, 0], [np.cos(a)*o*.9, np.sin(a)*o*.9, 1], H*r.uniform(.65, 1.05), r, .1, 9, .08); T.append(tube(q, np.linspace(.010, .004, 9), 5, .3)); ends = [q[-1]]
        for _ in range(4): e = r.integers(4, 9); w = curve(q[e], [r.normal(), r.normal(), .9], H*r.uniform(.12, .3), r, .3, 5); T.append(tube(w, np.linspace(.005, .003, 5), 4, .3)); ends.append(w[-1])
        for p in ends:
            m = 11; b = np.arange(m)*2.4+r.uniform(0, 6); up = r.uniform(-.1, .7, m); P.append(np.repeat(p[None], m, 0)-Zu*r.uniform(0, .05, (m, 1))); D.append(np.stack([np.cos(b), np.sin(b), up], 1)); N.append(Zu+r.normal(0, .2, (m, 3))); L.append(.105*r.uniform(.6, 1.15, m))
            if p[2] > H*.55 and r.random() < .42:
                m = 13; v = r.normal(size=(m, 3)); v[:, 2] = np.abs(v[:, 2])*.9-.15; v = nrm(v); c = p+Zu*.035
                for u_ in v:
                    e1 = nrm(np.cross(u_, Zu+.01)); e2 = np.cross(u_, e1)
                    for g in range(5): h = g*1.2566; o_ = e1*np.cos(h)+e2*np.sin(h); PP.append(c+u_*.032); PD.append(o_*.8+u_*.7); PN.append(u_-o_*.4)
    n = sum(map(len, P)); P, D, N, L = map(np.concatenate, (P, D, N, L)); PP = np.array(PP); return join(T+[leaves(P, D, N, L, L*.34, r, .22)]+([leaves(PP, np.array(PD), np.array(PN), .030, .021, r, .25, 2)] if len(PP) else []))
def snag(seed, H):
    r = np.random.default_rng(seed); k = np.linspace(0, H, 30); p = np.stack([np.cumsum(np.cumsum(r.normal(0, .010, 30))*.35), np.cumsum(np.cumsum(r.normal(0, .010, 30))*.35), k], 1); T = [tube(p, .0085*H*(1-k/H)**.75+.010, 9, .7)]
    for _ in range(int(H*8)):
        z = H*r.uniform(.12, .98); a = r.uniform(0, 6.283); L = r.uniform(.15, 1.)*(1.02-z/H)*.085*H+.08; q = curve([np.interp(z, k, p[:, 0]), np.interp(z, k, p[:, 1]), z], [np.cos(a), np.sin(a), -.25], L, r, -.5, 6, .16); T.append(tube(q, np.linspace(.012, .003, 6), 4, .7))
        if L > .35:
            for _ in range(4): j = r.integers(2, 6); T.append(tube(curve(q[j], nrm(q[j]-q[j-1])+r.normal(0, .5, 3), L*.3, r, -.3, 4), np.linspace(.004, .001, 4), 3, .7))
    return join(T)
if __name__ == '__main__':
    for n, a in dict(willow=willow(1), broad=broad(1), fern=fern(1), sedge=sedge(1), bloom=bloom(1), fir14=fir(1, 14), fir3=fir(2, 3, .17), snag=snag(1, 14)).items(): print(n, len(a[1]), a[0].min(0).round(2), a[0].max(0).round(2))
