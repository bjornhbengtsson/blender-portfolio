"""Subalpine plants as plain meshes: firs, huckleberry, paintbrush, lupine, buds, grass, and granite.
Each returns (vertices, triangles or quads, linear colour per vertex). Metres, base at z = 0."""
import numpy as np


def _n(a):
    return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)


def _tube(path, radii, sides=6):
    path = np.asarray(path, float)
    t = _n(np.gradient(path, axis=0))
    u = _n(np.cross(t, [.31, .95, .05]))
    w = np.cross(t, u)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    v = path[:, None] + np.asarray(radii)[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])
    i = np.arange(len(path) * sides).reshape(len(path), sides)
    f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    return v.reshape(-1, 3), f


class Heap:
    def __init__(self):
        self.v, self.f, self.c, self.n = [], [], [], 0

    def add(self, v, f, c):
        self.v.append(v), self.f.append(np.asarray(f) + self.n)
        self.c.append(np.broadcast_to(np.asarray(c, float), (len(v), 3)))
        self.n += len(v)

    def blades(self, base, axis, side, length, width, color, belly=.45):
        """Leaves as folded diamonds: base, two edges, tip. All arrays have one row per leaf."""
        length, width = np.broadcast_to(length, len(base))[:, None], np.broadcast_to(width, len(base))[:, None]
        mid = base + axis * length * belly
        v = np.stack([base, mid + side * width, base + axis * length, mid - side * width], 1).reshape(-1, 3)
        c = np.broadcast_to(np.asarray(color, float), (len(base), 3))
        self.add(v, np.arange(len(v)).reshape(-1, 4), np.repeat(c, 4, 0) * np.tile([.75, 1, 1.12, 1], len(base))[:, None])

    def leaves(self, base, axis, side, length, width, color):
        """Broad leaves: an oval with a point, folded along the midrib and bowed. Eleven points, twelve triangles."""
        length, width = np.broadcast_to(length, len(base))[:, None], np.broadcast_to(width, len(base))[:, None]
        up = np.cross(axis, side)
        at = lambda u, w, z: base + axis * length * u + side * width * w + up * length * z  # noqa: E731
        v = np.stack([at(0, 0, 0), at(.18, 0, .025), at(.45, 0, .045), at(.74, 0, .025), at(1, 0, -.06),
                      at(.17, .62, .055), at(.42, .96, .10), at(.72, .66, .075), at(.17, -.62, .055), at(.42, -.96, .10), at(.72, -.66, .075)], 1).reshape(-1, 3)
        half = [(0, 1, 5), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 4, 7)]
        tris = np.array(half + [(i, k + 3 * (k > 4), j + 3 * (j > 4)) for i, j, k in half])
        f = (np.arange(len(base))[:, None, None] * 11 + tris).reshape(-1, 3)
        c = np.broadcast_to(np.asarray(color, float), (len(base), 3))
        self.add(v, f, np.repeat(c, 11, 0) * np.tile([.80, .82, .86, .92, 1.1, 1.0, 1.08, 1.1, 1.0, 1.08, 1.1], len(base))[:, None])

    def done(self):
        f = [f if f.shape[1] == 3 else np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]] for f in self.f]
        return np.concatenate(self.v), np.concatenate(f), np.clip(np.concatenate(self.c), 0, 1)


def fir(seed, height=12., width=.17, bare=.0, ragged=.3, dense=1.0, needle=1.0, light=1.0, slim=1.0):
    """Subalpine fir: a narrow spire of short drooping boughs. ragged thins and roughens the top, as in the painting."""
    rng = np.random.default_rng(seed)
    H = Heap()
    lean = rng.normal(0, .012, 2)
    zs = np.linspace(0, height, 24)
    wob = np.cumsum(rng.normal(0, .012 * height / 12, (24, 2)), 0)
    trunk = np.c_[lean * zs[:, None] + wob, zs]
    v, f = _tube(trunk, np.linspace(.013 * height + .02, .006, 24), 7)
    H.add(v, f, (.055, .040, .030))
    n = int(height * 21 * dense)
    u = np.sort(rng.random(n)) ** .92 * .985 + .012
    u = u[u > bare]
    B, A_, S, L, W, C = [], [], [], [], [], []
    for k, h in enumerate(u):
        a = k * 2.39996 + rng.normal(0, .3)
        top = np.clip((h - (1 - ragged)) / ragged, 0, 1) if ragged else 0
        reach = height * width * (1 - h) ** .95 * rng.uniform(.45, 1.15) + .05
        thin = np.clip((1 - h) / .30, .30, 1)                                # fine tips, so the spire ends in a point
        if top > 0 and rng.random() < .35 * top:
            reach *= rng.uniform(1.2, 2.0)
        at = np.array([np.interp(h * height, zs, trunk[:, 0]), np.interp(h * height, zs, trunk[:, 1]), h * height])
        out = np.array([np.cos(a), np.sin(a), 0])
        droop = -.42 + .75 * h + rng.normal(0, .10)                          # low boughs hang, high ones lift
        t = np.linspace(0, 1, 7)
        path = at + out * (reach * t)[:, None] + np.array([0, 0, 1]) * (reach * (droop * t + .30 * t ** 2.4))[:, None]
        path += np.cross(out, [0, 0, 1]) * (reach * .10 * rng.normal() * t ** 2)[:, None]
        vv, ff = _tube(path, np.linspace(.006 + .008 * reach, .002, 7), 3)
        H.add(vv, ff, (.06, .045, .032))
        if ragged > .3 and h > .45 and rng.random() < .30:
            continue
        m = max(int(reach * 20), 4)                                          # side twigs, in a flat spray
        s = np.linspace(.10, 1, m)
        p = np.stack([np.interp(s, t, path[:, i]) for i in range(3)], 1)
        d = _n(np.gradient(p, axis=0))
        for sgn in (-1, 1):
            q = _n(d * .9 + sgn * np.cross(d, [0, 0, 1]) * rng.uniform(.6, 1.0, (m, 1)) + rng.normal(0, .16, (m, 3)) - [0, 0, .10])
            tw = (reach * .36 * (1 - s) ** .7 + .075 * thin) * rng.uniform(.7, 1.2, m)
            nn = 9
            g = np.linspace(0, 1, nn)
            base = (p[:, None] + q[:, None] * (tw[:, None] * g)[..., None]).reshape(-1, 3)
            ax = np.repeat(q, nn, 0)
            ss = np.where(np.arange(len(base)) % 2, 1., -1.)[:, None]
            up = np.array([0, 0, 1.])
            nd = _n(ax * .75 + ss * np.cross(ax, up) * .8 + up * rng.uniform(-.1, .55, (len(base), 1)))
            B.append(base), A_.append(nd), S.append(_n(np.cross(nd, up + rng.normal(0, .5, (len(base), 3)))))
            L.append(needle * thin * rng.uniform(.045, .075, len(base))), W.append(np.full(len(base), .0095 * needle ** 1.3 * thin * slim))
            young = np.clip(np.repeat(s, nn) * .7 + np.tile(g, m) * .5 - .55, 0, 1)[:, None]
            C.append((1 - young) * np.array([.040, .072, .026]) + young * np.array([.12, .175, .045]))
    H.blades(np.concatenate(B), np.concatenate(A_), np.concatenate(S), np.concatenate(L), np.concatenate(W), np.concatenate(C) * rng.uniform(.85, 1.15) * light, .5)
    return H.done()


def shrub(seed, size=.5, leaf=.034, kind="green", leaves=950, stems=26):
    """Huckleberry and mountain ash low growth: thin stems, small oval leaves held flat to the light."""
    rng = np.random.default_rng(seed)
    H = Heap()
    B, A_, S, C = [], [], [], []
    tones = {"green": ((.075, .15, .030), (.17, .26, .050)), "bright": ((.10, .19, .035), (.29, .36, .070)), "deep": ((.030, .080, .028), (.075, .15, .045)),
             "russet": ((.19, .060, .022), (.40, .165, .055)), "gold": ((.22, .15, .04), (.42, .30, .085))}[kind]
    for k in range(stems):
        a, r = rng.uniform(0, 6.283), rng.uniform(.15, 1) ** .7
        tip = np.array([np.cos(a) * r * size * .75, np.sin(a) * r * size * .75, size * rng.uniform(.55, 1.05) * (1 - .35 * r)])
        t = np.linspace(0, 1, 6)[:, None]
        path = tip * t * np.array([1, 1, 0]) + np.array([0, 0, tip[2]]) * t ** .75 + rng.normal(0, .012 * size, (6, 3)) * t
        v, f = _tube(path, np.linspace(.0045, .0015, 6), 3)
        H.add(v, f, (.10, .055, .035))
        m = leaves // stems
        s = rng.uniform(.25, 1.02, m)
        base = np.stack([np.interp(s, t[:, 0], path[:, i]) for i in range(3)], 1) + rng.normal(0, .045 * size, (m, 3))
        ang = rng.uniform(0, 6.283, m)
        ax = _n(np.c_[np.cos(ang), np.sin(ang), rng.normal(.15, .35, m)])
        B.append(base), A_.append(ax)
        S.append(_n(np.cross(ax, np.array([0, 0, 1.]) + rng.normal(0, .35, (m, 3)))))
        w = np.clip(base[:, 2:] / size * .8 + rng.normal(0, .25, (m, 1)), 0, 1)
        C.append(np.array(tones[0]) * (1 - w) + np.array(tones[1]) * w)
    n = sum(map(len, B))
    ln = leaf * rng.uniform(.6, 1.3, n)
    H.leaves(np.concatenate(B), np.concatenate(A_), np.concatenate(S), ln, ln * .31, np.concatenate(C))
    return H.done()


def paintbrush(seed, height=.34):
    """Indian paintbrush: narrow leaves up the stem and a ragged scarlet head of bracts."""
    rng = np.random.default_rng(seed)
    H = Heap()
    for k in range(rng.integers(2, 5)):
        a, h = rng.uniform(0, 6.283), height * rng.uniform(.7, 1.1)
        off = np.array([np.cos(a), np.sin(a), 0]) * rng.uniform(.01, .07)
        t = np.linspace(0, 1, 8)[:, None]
        path = off * (.4 + t) + np.array([0, 0, h]) * t + rng.normal(0, .003, (8, 3)) * t
        v, f = _tube(path, np.linspace(.0028, .0018, 8), 5)
        H.add(v, f, (.10, .10, .035))
        P = lambda s: np.stack([np.interp(s, t[:, 0], path[:, i]) for i in range(3)], 1)  # noqa: E731
        m = 16
        s = np.linspace(.12, .74, m)
        g = np.arange(m) * 2.4
        ax = _n(np.c_[np.cos(g), np.sin(g), np.full(m, .9)])
        H.blades(P(s), ax, _n(np.cross(ax, [0, 0, 1.])), .045, .0032, (.075, .13, .035))
        m = 58
        s = np.linspace(.74, 1.0, m)
        g = np.arange(m) * 2.4
        open_ = np.linspace(.95, .22, m)
        ax = _n(np.c_[np.cos(g) * open_, np.sin(g) * open_, np.ones(m)] + rng.normal(0, .08, (m, 3)))
        w = np.clip((s - .74) / .10, 0, 1)[:, None]
        c = (1 - w) * np.array([.30, .10, .03]) + w * np.array([.78, .050, .018]) * rng.uniform(.75, 1.15, (m, 1))
        H.blades(P(s), ax, _n(np.cross(ax, [0, 0, 1.])), np.linspace(.040, .024, m), np.linspace(.0062, .0045, m), c, .62)
    return H.done()


def lupine(seed, height=.42):
    """Lupine: a spire of pea flowers over hands of narrow leaves."""
    rng = np.random.default_rng(seed)
    H = Heap()
    for k in range(rng.integers(1, 4)):
        a, h = rng.uniform(0, 6.283), height * rng.uniform(.7, 1.1)
        t = np.linspace(0, 1, 8)[:, None]
        path = np.array([np.cos(a), np.sin(a), 0]) * .06 * (.3 + t) + np.array([0, 0, h]) * t
        v, f = _tube(path, np.linspace(.0032, .0015, 8), 5)
        H.add(v, f, (.09, .12, .06))
        rings = 15
        for j, s in enumerate(np.linspace(.52, 1.0, rings)):
            at = np.array([np.interp(s, t[:, 0], path[:, i]) for i in range(3)])
            m, big = 7, 1 - .72 * j / rings
            g = np.arange(m) / m * 6.283 + j * .45
            out = np.c_[np.cos(g), np.sin(g), np.full(m, .10)]
            c0 = np.array([.17, .16, .46]) if j < rings * .75 else np.array([.24, .24, .34])
            for lift, wd, tone in ((.75, .0068, 1.35), (.05, .0060, .85), (.35, .0050, 1.0)):
                ax = _n(out + [0, 0, lift])
                H.blades(at + out * .003, ax, _n(np.cross(ax, [0, 0, 1.])), .019 * big, wd * big, c0 * tone * rng.uniform(.85, 1.15, (m, 1)), .6)
    for k in range(9):
        a, r = rng.uniform(0, 6.283), rng.uniform(.05, .13)
        hub = np.array([np.cos(a) * r, np.sin(a) * r, height * rng.uniform(.2, .5)])
        v, f = _tube(np.linspace([0, 0, .0], hub, 5), np.full(5, .0014), 3)
        H.add(v, f, (.09, .14, .06))
        g = np.arange(8) / 8 * 6.283 + rng.random()
        ax = _n(np.c_[np.cos(g), np.sin(g), np.full(8, .32)])
        H.blades(np.repeat(hub[None], 8, 0), ax, _n(np.cross(ax, [0, 0, 1.])), .046, .0058, (.085, .15, .065), .62)
    return H.done()


def bud(seed, height=.40):
    """Tall cream seed heads that catch the light."""
    rng = np.random.default_rng(seed)
    H = Heap()
    for k in range(3):
        a, h = rng.uniform(0, 6.283), height * rng.uniform(.6, 1.1)
        t = np.linspace(0, 1, 8)[:, None]
        path = np.array([np.cos(a), np.sin(a), 0]) * .08 * t ** 1.6 + np.array([0, 0, h]) * t
        v, f = _tube(path, np.linspace(.0020, .0013, 8), 4)
        H.add(v, f, (.16, .17, .06))
        m = 60
        g, z = np.arange(m) * 2.4, np.linspace(-1, 1, m)
        r = np.sqrt(1 - z ** 2)
        ax = np.c_[r * np.cos(g), r * np.sin(g), z * 1.4]
        H.blades(path[-1] + ax * .004, _n(ax), _n(np.cross(ax, [.1, .2, 1.])), .012, .0034, np.array([.62, .50, .20]) * rng.uniform(.7, 1.1, (m, 1)))
    return H.done()


def grass(seed, height=.34, blades=64, dry=.35):
    rng = np.random.default_rng(seed)
    a, r = rng.uniform(0, 6.283, blades), .11 * rng.random(blades) ** .5
    h, bend = height * rng.uniform(.45, 1.1, blades), rng.uniform(.1, .75, blades)
    out = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    side = np.stack([-np.sin(a), np.cos(a), 0 * a], -1)
    t = np.linspace(0, 1, 6)
    mid = out[:, None] * (r[:, None] + (bend * h)[:, None] * t ** 2)[..., None] + np.array([0, 0, 1]) * (h[:, None] * (t - .22 * bend[:, None] * t ** 3))[..., None]
    w = .0030 * (1 - t) ** .6
    v = np.stack([mid - side[:, None] * w[:, None], mid + side[:, None] * w[:, None]], 2).reshape(-1, 3)
    i = np.arange(blades)[:, None, None] * 12 + np.arange(5)[None, :, None] * 2 + np.array([0, 1, 3, 2])
    d = (rng.random(blades) < dry)[:, None]
    c = np.where(d, np.array([.34, .25, .095]), np.array([.095, .165, .035])) * rng.uniform(.7, 1.2, (blades, 1))
    c = np.repeat(c, 12, 0) * np.repeat(np.tile(.5 + .65 * t, blades), 2)[:, None]
    return v, i.reshape(-1, 4), np.clip(c, 0, 1)


def _noise(p, rng, octaves=6, rough=.52):
    """Cheap smooth 3D noise: sums of turned sine waves, folded so it has ridges."""
    out, amp = np.zeros(len(p)), 1.
    for k in range(octaves):
        for _ in range(3):
            d = _n(rng.normal(size=3))
            q = p @ d * 1.9 ** k * 1.7 + rng.uniform(0, 6.283)
            e = p @ _n(rng.normal(size=3)) * 1.9 ** k * 1.3 + rng.uniform(0, 6.283)
            out += amp * np.sin(q + 1.3 * np.sin(e)) / 3
        amp *= rough
    return out


def boulder(seed, size=(1, .8, .6), detail=6):
    """Weathered granite: planes cut from a ball, rounded, then pitted."""
    import bpy
    rng = np.random.default_rng(seed)
    m = bpy.data.meshes.new("tmp")
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=detail, radius=1)
    b.to_mesh(m), b.free()
    v = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    f = np.empty(len(m.polygons) * 3, np.int32)
    m.polygons.foreach_get("vertices", f)
    bpy.data.meshes.remove(m)
    r = np.ones(len(v))
    for _ in range(11):                                                       # broken faces
        d, cut = _n(rng.normal(size=3)), rng.uniform(.62, .95)
        k = v @ d
        lim = cut / np.maximum(k, 1e-3)
        h = np.clip(.5 + (r - lim) / .16, 0, 1)
        r = np.where(k > .05, r * (1 - h) + np.minimum(lim, 1.2) * h - .04 * h * (1 - h), r)
    p = v * r[:, None]
    p = p + v * (.075 * _noise(p * 1.6, rng, 4) + .030 * _noise(p * 6, rng, 6, .70))[:, None]
    tone = .5 + .5 * np.tanh(1.6 * _noise(p * 3.1, rng, 5, .7))
    speck = rng.random(len(p))
    c = np.array([.105, .098, .095]) * (1 - tone[:, None]) + np.array([.33, .305, .28]) * tone[:, None]
    c = c * (.86 + .28 * speck[:, None])
    moss = np.clip(_noise(p * 2.3 + 9, rng, 4) * 1.6 - .55, 0, 1)[:, None] * .5
    c = c * (1 - moss) + np.array([.16, .15, .075]) * moss
    p = p * np.asarray(size)
    return p, f.reshape(-1, 3), np.clip(c, 0, 1)


def stalks(seed, height=.62, turned=.5, stems=9):
    """Upright leafy stems going over from the top: cool green low down, straw and ochre at the tips, a few leaves curled."""
    rng = np.random.default_rng(seed)
    H = Heap()
    for k in range(stems):
        a, r = rng.uniform(0, 6.283), rng.uniform(.02, .20)
        h = height * rng.uniform(.55, 1.1)
        t = np.linspace(0, 1, 9)[:, None]
        lean = np.array([np.cos(a), np.sin(a), 0]) * rng.uniform(.05, .22) * h
        path = np.array([np.cos(a) * r, np.sin(a) * r, 0]) + lean * t ** 1.7 + np.array([0, 0, h]) * t + rng.normal(0, .006, (9, 3)) * t
        v, f = _tube(path, np.linspace(.0036, .0014, 9), 5)
        H.add(v, f, (.20, .085, .045))
        m = rng.integers(20, 34)
        s = np.linspace(.12, 1.0, m)
        g = np.arange(m) * 2.4 + rng.uniform(0, 6.283)
        base = np.stack([np.interp(s, t[:, 0], path[:, i]) for i in range(3)], 1)
        ax = _n(np.c_[np.cos(g), np.sin(g), np.interp(s, [0, .5, 1], [-.25, .25, 1.1]) + rng.normal(0, .22, m)])
        ln = height * .155 * np.interp(s, [.1, .45, 1], [.75, 1, .42]) * rng.uniform(.75, 1.2, m)
        go = np.clip((s - (1 - turned * rng.uniform(.4, 1.5))) / .28 + rng.normal(0, .22, m), 0, 1)[:, None]
        warm = np.where(rng.random((m, 1)) < .82, [[.56, .34, .075]], [[.52, .15, .035]])
        cool = np.array([.085, .200, .175]) * rng.uniform(.75, 1.6, (m, 1))
        H.leaves(base, ax, _n(np.cross(ax, np.array([0, 0, 1.]) + rng.normal(0, .25, (m, 3)))), ln, ln * .15, cool * (1 - go) + warm * rng.uniform(.6, 1.25, (m, 1)) * go)
    return H.done()


def mat_fir(seed, reach=1.0, boughs=15, rise=(.25, 1.35)):
    """Fir kept low by snow: fans of flat sprays lifting at the ends, short needles in two ranks, paler at the new tips.
    boughs=1 gives a single branch along +x, to build a whole tree from."""
    rng = np.random.default_rng(seed)
    H = Heap()
    B, A_, S, L, C = [], [], [], [], []

    def spray(p0, d, length, depth, age):
        n = 7
        t = np.linspace(0, 1, n)[:, None]
        bend = np.array([0, 0, 1.]) * length * rng.uniform(.05, .22)
        path = p0 + d * length * t + bend * t ** 2.2 + rng.normal(0, .012 * length, (n, 3)) * t
        v, f = _tube(path, np.linspace(.0022 + .010 * length, .0012, n), 4)
        H.add(v, f, (.085, .055, .038))
        flat = _n(np.cross(d, [0, 0, 1.]) + rng.normal(0, .12, 3))
        if depth:
            for q in np.linspace(.22, .96, int(5 + 9 * length) if depth == 2 else int(3 + 14 * length)):
                for sgn in (-1, 1):
                    at = np.array([np.interp(q, t[:, 0], path[:, i]) for i in range(3)])
                    way = _n(d * rng.uniform(.65, .95) + sgn * flat * rng.uniform(.65, .95) + rng.normal(0, .10, 3))
                    spray(at, way, length * (.50 * (1 - q) + .15) * rng.uniform(.75, 1.2), depth - 1, q)
        m = max(int(length * 330), 14)
        s = rng.uniform(.04 if depth == 0 else .35, 1.0, m)
        base = np.stack([np.interp(s, t[:, 0], path[:, i]) for i in range(3)], 1)
        side = np.where(np.arange(m) % 2, 1., -1.)[:, None]
        up = np.cross(flat, d)
        ax = _n(d * .62 + side * flat * .85 + up * rng.uniform(-.05, .55, (m, 1)) + rng.normal(0, .07, (m, 3)))
        B.append(base), A_.append(ax), S.append(_n(np.cross(ax, up + rng.normal(0, .3, (m, 3)))))
        L.append(rng.uniform(.017, .026, m))
        new = np.clip((s - .55) / .45, 0, 1)[:, None] * (.35 + .65 * (depth == 0)) * rng.uniform(.5, 1)
        C.append((1 - new) * np.array([.115, .265, .230]) + new * np.array([.40, .70, .60]))
    for k in range(boughs):
        a = k * 2.39996 + rng.normal(0, .25)
        lift = rng.uniform(*rise)
        spray(np.array([np.cos(a), np.sin(a), 0]) * .05, _n(np.array([np.cos(a), np.sin(a), lift])), reach * rng.uniform(.55, 1.05), 2, 0)
    b = np.concatenate(B)
    shade = np.clip(.45 + .75 * np.linalg.norm(b, axis=1) / reach, .4, 1.1)[:, None]
    H.blades(b, np.concatenate(A_), np.concatenate(S), np.concatenate(L), .0017, np.concatenate(C) * shade, .5)
    return H.done()
