"""Plants and rocks that form in front of the lens. flora.py builds each one from stems with leaves set on them;
here the same recipe is recorded, so a stem can rise and every leaf and petal can open from the place it grows."""
import numpy as np

import flora as P

GREEN = np.array([.11, .19, .04])


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Record(P.Heap):
    """A Heap that remembers where on the stem every point is attached. fine: rounder petals, for the closest shots."""
    fine = needles = False

    def __init__(self):
        super().__init__()
        self.a, self.leafy = [], []

    def add(self, v, f, c, at=None):
        f = np.asarray(f)
        if at is None:                                                     # a stem: rings around its middle
            k = int(f[0, 3])
            at = np.repeat(np.asarray(v).reshape(-1, k, 3).mean(1), k, 0)
            self.leafy.append(np.zeros(len(v), bool))
        else:
            self.leafy.append(np.ones(len(v), bool))
        self.a.append(at)
        super().add(v, f, c)

    def blades(self, base, axis, side, length, width, color, belly=.45):
        if self.needles:                                                   # each broad needle becomes four thin ones, fanned
            n, turn = len(base), np.array([-.75, -.25, .25, .75])
            ax = P._n(axis[:, None] + side[:, None] * turn[None, :, None] + np.cross(axis, side)[:, None] * (turn[None, ::-1, None] * .5)).reshape(-1, 3)
            base = (base[:, None] + axis[:, None] * np.broadcast_to(length, n)[:, None, None] * (np.array([0, .3, .15, .45])[None, :, None])).reshape(-1, 3)
            side, color = np.repeat(side, 4, 0), np.repeat(np.broadcast_to(np.asarray(color, float), (n, 3)), 4, 0)
            length, width, axis = np.repeat(np.broadcast_to(length, n), 4) * .62, np.repeat(np.broadcast_to(width, n), 4) * .27, ax
        if not self.fine:
            L, W = np.broadcast_to(length, len(base))[:, None], np.broadcast_to(width, len(base))[:, None]
            mid = base + axis * L * belly
            v = np.stack([base, mid + side * W, base + axis * L, mid - side * W], 1).reshape(-1, 3)
            c = np.broadcast_to(np.asarray(color, float), (len(base), 3))
            return self.add(v, np.arange(len(v)).reshape(-1, 4), np.repeat(c, 4, 0) * np.tile([.75, 1, 1.12, 1], len(base))[:, None], np.repeat(base, 4, 0))
        L, W = np.broadcast_to(length, len(base))[:, None, None], np.broadcast_to(width, len(base))[:, None, None]
        t, up = np.linspace(0, 1, 7), np.cross(axis, side)
        wide = np.sin(np.pi * t ** (np.log(.5) / np.log(belly))) ** .8 + .10 * (1 - t)
        rows = []
        for s in (-1, -.5, 0, .5, 1):
            rows.append(base[:, None] + axis[:, None] * L * t[None, :, None] + side[:, None] * W * (s * wide)[None, :, None] + up[:, None] * (W * (.55 * s * s * wide)[None, :, None] - L * (.10 * t ** 2)[None, :, None]))
        v = np.stack(rows, 2)                                              # leaf, along, across
        n = len(base)
        i = np.arange(n * 35).reshape(n, 7, 5)
        f = np.stack([i[:, :-1, :-1], i[:, 1:, :-1], i[:, 1:, 1:], i[:, :-1, 1:]], -1).reshape(-1, 4)
        c = np.broadcast_to(np.asarray(color, float), (n, 3))
        tone = (.72 + .45 * t)[:, None] * np.array([1.08, 1.0, .82, 1.0, 1.08])[None]
        self.add(v.reshape(-1, 3), f, (c[:, None, None] * tone[None, ..., None]).reshape(-1, 3), np.repeat(base, 35, 0))

    def leaves(self, base, axis, side, length, width, color):
        self.blades(base, axis, side, length, np.broadcast_to(width, len(base)) * .9, color, .42)

    def done(self):
        out = super().done()
        self.v, self.at, self.c, self.leaf = out[0], np.concatenate(self.a), out[2], np.concatenate(self.leafy)
        Record.last = self
        return out


def record(make, *args, fine=False, needles=False, **kw):
    """Run one of flora's recipes and keep its parts. Returns the record and the mesh."""
    old, P.Heap = P.Heap, Record
    Record.fine, Record.needles = fine, needles
    try:
        m = make(*args, **kw)
    finally:
        P.Heap, Record.fine, Record.needles = old, False, False
    return Record.last, m


class Flower:
    """g 0 to 1: the stem rises, leaves unfold from the bottom, then the petals open and take their colour."""

    def __init__(self, make, seed, **kw):
        self.r, self.mesh = record(make, seed, fine=True, **kw)
        r, self.h = self.r, self.r.v[:, 2].max()
        c = r.c
        self.petal = r.leaf & ((c[:, 0] > 1.7 * c[:, 1]) | (c[:, 2] > 1.25 * c[:, 1]) | (c[:, 0] > .40))
        z = r.at[:, 2] / self.h
        lo = z[self.petal].min() if self.petal.any() else 0
        self.start = np.where(self.petal, .46 + .32 * np.clip((z - lo) / (1 - lo + 1e-6), 0, 1), .08 + .45 * z)
        self.off = r.v - r.at
        flat = np.linalg.norm(self.off[:, :2], axis=1)
        self.shut = np.c_[self.off[:, :2] * .22, self.off[:, 2] * .4 + flat * .85]

    def at(self, g):
        r = self.r
        up = ease(g / .80) * .97 + .03 * ease((g - .7) / .3)
        o = ease((g - self.start) / .22)[:, None]                          # how far open
        big = np.where(r.leaf[:, None], ease((g - self.start + .16) / .30)[:, None], ease(g / .3))
        v = r.at * [up ** .7, up ** .7, up] + (self.shut * (1 - o) + self.off * o) * np.where(r.leaf[:, None], big, 1) * (1 if g > .02 else 0)
        stem = ~r.leaf
        v[stem] = (r.at * [up ** .7, up ** .7, up] + self.off * (.5 + .5 * up))[stem]
        hue = ease((g - self.start - .02) / .24)[:, None] if g < 1 else 1.
        young = GREEN * (.8 + .5 * r.leaf[:, None])
        return v, r.c * hue + young * (1 - hue)


class Fir:
    """g 0 to 1: grows from the top like a real fir. Boughs reach out below the tip, spring green first, then dark."""

    def __init__(self, *args, **kw):
        self.r, self.mesh = record(P.fir, *args, **kw)
        v, a = self.r.v, self.r.at
        rings = a[:24 * 7:7]
        self.H, self.rings = args[1], rings
        self.axis = np.stack([np.interp(a[:, 2], rings[:, 2], rings[:, 0]), np.interp(a[:, 2], rings[:, 2], rings[:, 1])], 1)

    def at(self, g):
        r, a = self.r, self.r.at
        if g >= 1:
            return r.v, r.c
        top = self.H * g
        k = np.clip((top - a[:, 2]) / np.maximum(self.H - a[:, 2], .15), 0, 1)
        tip = np.array([np.interp(top, self.rings[:, 2], self.rings[:, 0]), np.interp(top, self.rings[:, 2], self.rings[:, 1]), top])
        p = np.c_[self.axis + (a[:, :2] - self.axis) * k[:, None], a[:, 2]]
        size = np.where(r.leaf, np.clip(k * 2.6, 0, 1), k)[:, None]
        v = np.where((a[:, 2] < top)[:, None], p + (r.v - a) * size, tip)
        age = ease(np.clip((top - a[:, 2]) / (.42 * self.H), 0, 1) * (.35 + .65 * g))[:, None]
        return v, np.where(r.leaf[:, None], np.array([.17, .27, .055]) * (1 - age) + r.c * age, r.c)


class Rock:
    """g 0 to 1: a ball of clay, cut plane by plane, then weathered. The same steps flora.boulder takes, kept apart."""

    def __init__(self, seed, size, detail=6):
        end, self.f, self.c = P.boulder(seed, size, detail)
        import bmesh
        import bpy
        m, b = bpy.data.meshes.new("tmp"), bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=detail, radius=1)
        b.to_mesh(m), b.free()
        v = np.empty(len(m.vertices) * 3)
        m.vertices.foreach_get("co", v)
        bpy.data.meshes.remove(m)
        v, rng = v.reshape(-1, 3), np.random.default_rng(seed)
        r, self.cuts = np.ones(len(v)), [np.ones(len(v))]
        for _ in range(11):
            d, cut = P._n(rng.normal(size=3)), rng.uniform(.62, .95)
            k = v @ d
            lim = cut / np.maximum(k, 1e-3)
            h = np.clip(.5 + (r - lim) / .16, 0, 1)
            r = np.where(k > .05, r * (1 - h) + np.minimum(lim, 1.2) * h - .04 * h * (1 - h), r)
            self.cuts.append(r)
        self.ball, self.size, self.end = v, np.asarray(size), end

    def at(self, g):
        if g >= 1:
            return self.end, self.c
        swell = ease(g / .22)
        k = np.clip((g - .20) / .48, 0, 1) * 11
        i = min(int(k), 10)
        f = ease((k - i) * 1.6)                                            # each cut is quick, then a breath
        r = self.cuts[i] * (1 - f) + self.cuts[i + 1] * f
        w = ease((g - .66) / .34)
        v = (self.ball * r[:, None] * self.size) * (1 - w) + self.end * w
        return v * swell + np.array([0, 0, -.9 * self.size[2] * (1 - swell)]), np.array([.30, .20, .135]) * (1 - w) + self.c * w


class Grass:
    """A patch of blades. Each comes out of the ground as a point and lengthens, bending as it goes."""

    def __init__(self, seed, spots, ground, height=.30, blades=46):
        r = np.random.default_rng(seed)
        n = len(spots) * blades
        a, q = r.uniform(0, 6.283, n), .12 * r.random(n) ** .5
        self.out, self.side = np.c_[np.cos(a), np.sin(a), 0 * a], np.c_[-np.sin(a), np.cos(a), 0 * a]
        root = np.repeat(np.asarray(spots, float), blades, 0) + self.out[:, :2] * q[:, None]
        self.root = np.c_[root, ground(root[:, 0], root[:, 1]) - .004]
        self.h, self.bend, self.w = height * r.uniform(.35, 1.1, n), r.uniform(.1, .75, n), r.uniform(.0016, .0030, n)
        self.late = r.random(n) * .45
        dry = (r.random(n) < .16)[:, None]
        self.c = np.where(dry, [.34, .25, .095], [.095, .175, .035]) * r.uniform(.7, 1.25, (n, 1))
        i = np.arange(n)[:, None, None] * 18 + np.arange(8)[None, :, None] * 2 + np.array([0, 1, 3, 2])
        self.f = i.reshape(-1, 4)

    def at(self, g):
        u = ease((g - self.late) / .55)[:, None]
        t = np.linspace(0, 1, 9) * u
        h, b = self.h[:, None], self.bend[:, None]
        mid = self.root[:, None] + self.out[:, None] * (b * h * t ** 2)[..., None] + np.array([0, 0, 1.]) * (h * (t - .22 * b * t ** 3))[..., None]
        w = (self.w[:, None] * (1 - np.linspace(0, 1, 9)) ** .6 * np.minimum(u * 3, 1))[..., None]
        v = np.stack([mid - self.side[:, None] * w, mid + self.side[:, None] * w], 2).reshape(-1, 3)
        c = self.c[:, None] * (.45 + .75 * np.linspace(0, 1, 9))[None, :, None]
        fresh = 1 - .5 * u[..., None]
        c = c * (1 - fresh) + np.array([.17, .27, .05]) * (.6 + .5 * np.linspace(0, 1, 9))[None, :, None] * fresh
        return v, np.repeat(c, 2, 1).reshape(-1, 3)


def put(o, vc):
    """Move a mesh's points and repaint them."""
    v, c = vc
    o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    o.data.attributes["col"].data.foreach_set("color", np.c_[np.clip(c, 0, 1), np.ones(len(v))].astype(np.float32).ravel())
    o.data.update()
