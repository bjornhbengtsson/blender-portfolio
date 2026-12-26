"""The hillside, the valley, the lake and the sky, as numbers. Metres; +Y into the picture; the painter stands at the origin."""
import numpy as np
from nz import *
SUN_AZ, SUN_EL = np.radians(14.8), np.radians(8.0)
SUN = np.array([np.sin(SUN_AZ) * np.cos(SUN_EL), np.cos(SUN_AZ) * np.cos(SUN_EL), np.sin(SUN_EL)])
LAKE = -62.
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); p = np.stack([x, y], -1)
    left = 3.6 * sm(-x + .25 * (y - 6), 2.2, 13) * (1 - .55 * sm(y, 20, 45)); back = .55 * sm(y, 4, 20)
    d = y - 25 + .35 * x + 4 * noise(p / 14., 3); fall = -6 * .34 * np.logaddexp(0, d / 6.); right = -.10 * np.logaddexp(0, (x - 9) / 2.) * 2
    r = np.hypot(x, y); far = sm(r, 60, 260)
    roll = far * (26 * fbm(p / 210., 5, 5) + 30 * ridge(p / 520., 4, 9))
    fall = np.maximum(fall, -52 - 10 * sm(r, 300, 1100)); path = np.exp(-((x + 1.1 - .12 * (y - 3.6)) / 1.1) ** 2) * sm(y, -2, 2) * (1 - sm(y, 12, 18))
    bump = (.13 * noise(p / 1.7, 21) + .055 * noise(p / .62, 22) + .02 * noise(p / .23, 23)) * (1 - .75 * path)
    dome = 50 * np.exp(-((x - 400) / 210) ** 2 - ((y - 600) / 150) ** 2) + 46 * np.exp(-((x + 60) / 230) ** 2 - ((y - 980) / 170) ** 2) + 40 * np.exp(-((x - 760) / 260) ** 2 - ((y - 1050) / 200) ** 2) + 44 * np.exp(-((x + 420) / 260) ** 2 - ((y - 620) / 200) ** 2)
    shore = -40 * sm(r, 900, 1500)
    return left + back + fall + right + roll + bump + dome * far + shore
def far_hills(az, r):
    p = np.stack([np.sin(az) * r, np.cos(az) * r], -1) / 1000.; e = sm(r, 5200, 7400)
    return LAKE - 5 + e * (215 + 260 * fbm(p / 1.7, 6, 41) + 210 * ridge(p / 2.2, 6, 43) * .8) * (1 + .15 * np.sin(az * 5))
def sky(h=1600, seed=5):
    """Equirectangular light map in the painting's colours: gold low down, smoky rose and slate cloud above."""
    w = 2 * h; el = (np.pi / 2 - (np.arange(h) + .5) / h * np.pi)[:, None]; az = ((np.arange(w) + .5) / w * 2 * np.pi - np.pi)[None]
    d = np.stack(np.broadcast_arrays(np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)), -1); g = np.arccos(np.clip(d @ SUN, -1, 1)); z = d[..., 2]
    c = lambda *a: np.array(a, float)
    t = sm(z, 0, .16)[..., None]; u = sm(z, .10, .55)[..., None]
    low = c(1.25, .84, .20); mid = c(1.12, .72, .27); top = c(.44, .36, .36); back = c(.52, .40, .42)
    b = low * (1 - t) + mid * t; b = b * (1 - u) + top * u; s = np.exp(-(g / .95) ** 2)[..., None]; b = b * (.38 + .75 * s) + back * (1 - s) * .32
    b = b + c(2.4, 1.55, .55) * np.exp(-(g / .16) ** 1.3)[..., None] * .55 + c(16, 12.5, 7.5) * np.exp(-(g / .030) ** 4)[..., None]
    q = d[..., :2] / (np.maximum(z, 0) + .10)[..., None]; q = q * c(.62, 1.0); wz = np.stack([noise(q * .7, seed), noise(q * .7 + 9, seed + 1)], -1); q = q + .55 * wz
    den = lambda q: fbm(q * 1.05, 6, seed + 2, .52) + .28 * noise(q * .33, seed + 9)
    n = den(q); sd = SUN[:2] / np.hypot(*SUN[:2]); lit = n - den(q + sd * c(.62, 1) * .16); cov = -.13 - .30 * sm(z, .16, .40) + .34 * np.exp(-(g / .20) ** 2)
    a = sm(n, cov, cov + .26) * sm(z, .012, .10); a = a[..., None]; e = np.clip(.42 + 2.4 * lit, 0, 1)[..., None]; k = np.exp(-(g / .7) ** 2)[..., None]
    dark = c(.15, .105, .115) * (1 - k) + c(.30, .135, .085) * k; bright = c(.92, .52, .33) * (1 - k) + c(1.9, 1.18, .40) * k
    thick = sm(n, cov + .1, cov + .5)[..., None]; cl = dark * (1 - e) + bright * e; cl = cl * (1 - .38 * thick)
    rim = (np.exp(-((n - cov - .05) / .05) ** 2) * np.exp(-(g / .55) ** 2))[..., None] * c(1.5, 1.0, .42) * .5
    o = b * (1 - a) + cl * a + rim; o = np.where((z < 0)[..., None], c(.20, .12, .06) * (.6 + .6 * s), o); return o.astype(np.float32)
def rock(seed, n=5, cuts=16):
    import bmesh, bpy
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); v = np.array([q.co for q in bm.verts]); f = np.array([[q.index for q in t.verts] for t in bm.faces]); bm.free(); rs = np.random.RandomState(seed)
    for _ in range(cuts): m = rs.normal(size=3); m /= np.linalg.norm(m); k = rs.uniform(.55, .85); s = v @ m - k; v = v - np.maximum(s, 0)[:, None] * m * .93
    u = v / np.linalg.norm(v, axis=1, keepdims=True); r = np.linalg.norm(v, axis=1); crack = np.abs(noise(v * 2.3, seed + 7)); r = r + .10 * fbm(v * 1.7, 4, seed) + .035 * ridge(v * 5, 4, seed + 3) - .07 * np.exp(-(crack / .05) ** 2)
    return u * r[:, None] * rs.uniform([.9, .7, .6], [1.3, 1.1, .95]), f
def tuft(seed, blades, hgt, spread, lean, width=.0045, segs=4):
    rs = np.random.RandomState(seed); V, F, T = [], [], []; t = np.linspace(0, 1, segs + 1)
    for b in range(blades):
        a = rs.uniform(0, 6.283); d = np.array([np.cos(a), np.sin(a), 0]); s = np.array([-d[1], d[0], 0]) * np.cos(rs.uniform(-1, 1)) ; h = hgt * rs.uniform(.5, 1.1); l = lean * rs.uniform(.2, 1.3); p0 = d * rs.uniform(0, spread) * rs.uniform(.3, 1)
        c = p0 + d * (h * l * t ** 2)[:, None] + np.array([0, 0, 1]) * (h * t * (1 - .30 * l * t))[:, None]; w = width * rs.uniform(.7, 1.4) * (1 - t ** 1.8 * .93)
        o = len(V) * 1; V += list(c - s * w[:, None]) + list(c + s * w[:, None]); n = segs + 1; F += [(o + i, o + n + i, o + n + i + 1, o + i + 1) for i in range(segs)]; T += list(t) * 2
    return np.array(V), np.array(F), np.array(T)
def oat(seed):
    """A wild oat stalk: thin stem, nodding seed head."""
    rs = np.random.RandomState(seed); V, F, T = [], [], []
    def rib(c, w, tv):
        o, n = len(V), len(c); s = np.array([np.cos(rs.uniform(0, 6.3)), np.sin(rs.uniform(0, 6.3)), 0]); V.extend(c - s * w[:, None]); V.extend(c + s * w[:, None]); F.extend((o + i, o + n + i, o + n + i + 1, o + i + 1) for i in range(n - 1)); T.extend([tv] * 2 * n)
    a = rs.uniform(0, 6.3); d = np.array([np.cos(a), np.sin(a), 0]); h = rs.uniform(.5, .8); t = np.linspace(0, 1, 9); c = d * (.22 * h * t ** 3)[:, None] + np.array([0, 0, h]) * (t - .10 * t ** 4)[:, None]; rib(c, .0016 * (1.2 - .7 * t), .6)
    for k in range(rs.randint(9, 15)):
        q = c[-1] * (1 - .28 * k / 12) ; q = np.array([np.interp(1 - .3 * k / 12, t, c[:, j]) for j in range(3)]); e = rs.normal(size=3) * [.5, .5, .2] + d * .5; e /= np.linalg.norm(e); L = rs.uniform(.02, .035); u = np.linspace(0, 1, 5)
        cc = q + e * (L * u)[:, None] - np.array([0, 0, 1]) * (L * .9 * u ** 2)[:, None]; rib(cc, .0042 * np.sin(np.pi * (u * .9 + .08)) + .0004, 1.)
    return np.array(V), np.array(F), np.array(T)
def anemone(seed):
    rs = np.random.RandomState(seed); V, F, T = [], [], []; h = rs.uniform(.14, .26); tilt = rs.uniform(-.35, .35, 2)
    t = np.linspace(0, 1, 5); st = np.stack([tilt[0] * h * t ** 2, tilt[1] * h * t ** 2, h * t], -1)
    for s in (np.array([1, 0, 0]), np.array([0, 1, 0])): o = len(V); V += list(st - s * .0016) + list(st + s * .0016); F += [(o + i, o + 5 + i, o + 6 + i, o + 1 + i) for i in range(4)]; T += [0.] * 10
    for k in range(7):
        a = k * 6.283 / 7 + rs.uniform(-.1, .1); d = np.array([np.cos(a), np.sin(a), 0]); s = np.array([-d[1], d[0], 0]); r = np.linspace(0, 1, 5); L = .030; w = .0125 * np.sin(np.pi * (.12 + .75 * r)); cup = .012 + .016 * r ** 2 + (k % 2) * .002
        c = st[-1] + d * (L * r)[:, None] + np.array([0, 0, 1]) * cup[:, None]; o = len(V); V += list(c - s * w[:, None]) + list(c + s * w[:, None]); F += [(o + i, o + 5 + i, o + 6 + i, o + 1 + i) for i in range(4)]; T += list(np.where(r < .15, .5, 1.)) * 2
    return np.array(V), np.array(F), np.array(T)
def tree(seed, H=4.2, levels=5, leaves=26000, leaf=.045, squat=1.0):
    """Gnarled trunk, forking limbs, small narrow leaves: an olive. squat < 1 makes a shrub."""
    rs = np.random.RandomState(seed); V, F, tips = [], [], []
    def tube(c, r, k=8):
        o = len(V); n = len(c); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); a = np.cross(d, [.3, .9, .2]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); th = np.arange(k) * 6.283 / k
        for i in range(n): rr = r[i] * (1 + .22 * noise(np.stack([np.cos(th) * 1.5, np.sin(th) * 1.5, 0 * th + i * .5 + o], -1), seed)); V.extend(c[i] + (a[i] * np.cos(th)[:, None] + b[i] * np.sin(th)[:, None]) * rr[:, None])
        F.extend((o + i * k + j, o + i * k + (j + 1) % k, o + (i + 1) * k + (j + 1) % k, o + (i + 1) * k + j) for i in range(n - 1) for j in range(k))
    def grow(p, d, L, r, lv):
        n = 7; c = [p]; q = d.copy()
        for i in range(n - 1): q = q + rs.normal(size=3) * .22 + np.array([0, 0, .05]); q /= np.linalg.norm(q); c.append(c[-1] + q * L / (n - 1))
        c = np.array(c); tube(c, np.linspace(r, r * .62, n), 9 if lv > 2 else 5)
        if lv <= 2: tips.extend(c[2:])
        if lv == 0: return
        for k in range(rs.randint(2, 4) + (lv > 3)): e = q + rs.normal(size=3) * .62 * [1, 1, .55]; e /= np.linalg.norm(e); grow(c[-1 - (k > 1) * rs.randint(1, 3)], e, L * rs.uniform(.62, .86), r * rs.uniform(.5, .66), lv - 1)
    grow(np.zeros(3), np.array([.12, 0, 1.]), H * .30 * squat, H * .055, levels); nb = len(V); fb = len(F); tips = np.array(tips); lv = []
    c = tips[rs.randint(len(tips), size=leaves)] + rs.normal(size=(leaves, 3)) * H * .040; d = rs.normal(size=(leaves, 3)) + [0, 0, .3]; d /= np.linalg.norm(d, axis=1, keepdims=True); s = np.cross(d, rs.normal(size=(leaves, 3))); s /= np.linalg.norm(s, axis=1, keepdims=True); L = leaf * rs.uniform(.7, 1.4, (leaves, 1)); w = L * .20
    q = np.stack([c, c + d * L * .5 + s * w, c + d * L, c + d * L * .5 - s * w], 1).reshape(-1, 3); fl = np.arange(leaves * 4).reshape(-1, 4) + nb
    return np.concatenate([np.array(V), q]), np.concatenate([np.array(F), fl]), np.r_[np.zeros(fb, int), np.ones(leaves, int)]
