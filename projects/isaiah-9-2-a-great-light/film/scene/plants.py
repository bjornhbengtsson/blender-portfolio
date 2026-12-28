"""Trees and shrubs from a seed, as plain meshes. leaf attribute: 0 bark, 1 leaf."""
import numpy as np


def _leaves(centres, spread, size, count, rng, shaped=False):
    c = np.repeat(centres, count, 0)
    p = rng.normal(size=c.shape)
    p *= (rng.random((len(p), 1)) ** 0.4) / (np.linalg.norm(p, axis=1, keepdims=True) + 1e-9)
    p = c + p * spread * np.array([1.15, 1.15, 0.62])
    a, b = rng.normal(size=p.shape), rng.normal(size=p.shape)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b -= (a * b).sum(1, keepdims=True) * a
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    s = size * rng.uniform(0.6, 1.3, (len(p), 1))
    if not shaped:
        v = np.stack([p - a * s, p + b * s * 0.5, p + a * s, p - b * s * 0.5], 1).reshape(-1, 3)
        return v, np.arange(len(v)).reshape(-1, 4)
    # an oval leaf folded a little along its midrib: base, two points on the rib, tip, two points on each edge
    up = np.cross(a, b) * s * 0.13
    w = b * s
    v = np.stack([p - a * s, p - a * s * 0.35, p + a * s * 0.35, p + a * s,
                  p - a * s * 0.40 + w * 0.40 + up, p + a * s * 0.35 + w * 0.36 + up,
                  p - a * s * 0.40 - w * 0.40 + up, p + a * s * 0.35 - w * 0.36 + up], 1).reshape(-1, 3)
    quads = np.array([(0, 6, 1, 4), (1, 2, 5, 4), (1, 6, 7, 2), (2, 7, 3, 5)])
    return v, (np.arange(len(p))[:, None, None] * 8 + quads).reshape(-1, 4)


def _tube(path, radii, sides=7):
    path = np.array(path)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    u = np.cross(t, [0.31, 0.95, 0.05])
    u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9
    w = np.cross(t, u)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    v = path[:, None] + np.array(radii)[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])
    i = np.arange(len(path) * sides).reshape(len(path), sides)
    f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
    return v.reshape(-1, 3), f


def tree(seed=0, height=9.0, levels=5, leaves=34, leaf=0.13, spread=0.85, flat=0.0, lean=(0.0, 0.0), shaped=False):
    """flat pushes the crown up into an umbrella, like a stone pine."""
    rng = np.random.default_rng(seed)
    V, F, tips, n = [], [], [], 0

    def grow(p, d, length, r, level):
        nonlocal n
        path, k = [p], 5
        for _ in range(k):
            d = d + rng.normal(0, 0.16, 3) + np.array([lean[0], lean[1], 0.03]) * 0.35
            d /= np.linalg.norm(d)
            path.append(path[-1] + d * length / k)
        v, f = _tube(path, np.linspace(r, r * 0.68, k + 1), 9 if level > 3 else 5)
        V.append(v), F.append(f + n)
        n += len(v)
        if level <= 2:
            tips.append(path[-1])
        if level == 0:
            return
        for _ in range(3 if level > 1 else 2):
            side = rng.normal(size=3)
            side -= side @ d * d
            side /= np.linalg.norm(side)
            e = d * rng.uniform(0.45, 0.85) + side * rng.uniform(0.6, 1.0)
            e[2] = e[2] * (1 - flat) + 0.12
            grow(path[-1] if rng.random() < 0.7 else path[-2], e / np.linalg.norm(e), length * rng.uniform(0.62, 0.85), r * 0.6, level - 1)
    grow(np.zeros(3), np.array([lean[0], lean[1], 1.0]), height * (0.52 if flat else 0.28), height * 0.032, levels)
    lv, lf = _leaves(np.array(tips), spread * height / 9, leaf, leaves, rng, shaped)
    V.append(lv), F.append(lf + n)
    kind = np.concatenate([np.zeros(n, np.int32), np.ones(len(lv), np.int32)])
    return np.concatenate(V), np.concatenate(F), kind


def shrub(seed=0, size=1.0, leaves=3200, leaf=0.035):
    rng = np.random.default_rng(seed)
    c = rng.normal(0, 0.36, (26, 3)) * [1, 1, 0.55] + [0, 0, 0.42]
    v, f = _leaves(c, 0.24, leaf, leaves // 26, rng)
    v[:, 2] = np.maximum(v[:, 2], -0.05)
    return v * size, f, np.ones(len(v), np.int32)


def grass(seed=0, blades=90, height=0.5):
    rng = np.random.default_rng(seed)
    a, r = rng.uniform(0, 6.28, blades), 0.16 * rng.random(blades) ** 0.5
    h, bend = height * rng.uniform(0.5, 1.1, blades), rng.uniform(0.05, 0.4, blades)
    base = np.stack([r * np.cos(a), r * np.sin(a), 0 * a], -1)
    out = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    side = np.stack([-np.sin(a), np.cos(a), 0 * a], -1) * 0.006
    mid, tip = base + out * (bend * h * 0.35)[:, None] + [0, 0, 1] * (h * 0.6)[:, None], base + out * (bend * h)[:, None] + [0, 0, 1] * h[:, None]
    v = np.stack([base - side, base + side, mid + side, mid - side, tip + side * .2, tip - side * .2], 1).reshape(-1, 3)
    i = np.arange(blades)[:, None] * 6
    return v, np.concatenate([i + [0, 1, 2, 3], i + [3, 2, 4, 5]]), np.ones(len(v), np.int32)


def push(p, reach, t, gust):
    """How far the wind has moved points p at time t. reach is how far each can go, in metres, in a full gust."""
    wave = np.sin(1.6 * t - 0.30 * p[:, 0] - 0.22 * p[:, 1]) + 0.4 * np.sin(3.7 * t - 0.9 * p[:, 0] + 0.5 * p[:, 2])
    d = gust * reach * (wave + 0.25 * np.sin(5.3 * t + 2.1 * p[:, 0] + 1.3 * p[:, 1] + 1.7 * p[:, 2]))
    return np.stack([0.8 * d, 0.6 * d, -0.15 * np.abs(d)], 1)


class Wind:
    """A tree that sways and whose leaves flutter. v, kind as tree() gives them; per is the points in one leaf."""

    def __init__(self, v, kind, per=4, reach=None, seed=0):
        rng = np.random.default_rng(seed)
        self.v, self.per = np.asarray(v, np.float64), per
        self.n = int((np.asarray(kind) == 0).sum())                  # bark first, then the leaves
        m = (len(self.v) - self.n) // per
        height = max(self.v[:, 2].max(), 1e-6)
        self.reach = 0.035 * height * np.clip(self.v[:, 2] / height, 0, 1) ** 1.5 if reach is None else np.asarray(reach)
        leaves = self.v[self.n:].reshape(m, per, 3)
        self.base = leaves[:, :1]
        axis = leaves[:, 3 if per == 8 else 2] - leaves[:, 0]
        self.axis = (axis / (np.linalg.norm(axis, axis=1, keepdims=True) + 1e-9))[:, None, :]
        self.arm = leaves - self.base
        self.across = np.cross(np.broadcast_to(self.axis, self.arm.shape), self.arm)
        self.along = self.axis * (self.arm * self.axis).sum(-1, keepdims=True)
        self.rate, self.phase = rng.uniform(6, 11, (m, 1, 1)), rng.uniform(0, 6.28, (m, 1, 1))

    def at(self, t, gust):
        v = self.v.copy()
        a = gust * (1.1 * np.sin(self.rate * t + self.phase) + 0.5 * np.sin(2.3 * self.rate * t + 1.7 * self.phase))   # each leaf twists on its stalk
        c = np.cos(a)
        v[self.n:] = (self.base + self.arm * c + self.across * np.sin(a) + self.along * (1 - c)).reshape(-1, 3)
        return v + push(self.v, self.reach, t, gust)


def perch(root, tip, seed=0, twigs=(0.45, 0.6, 0.74, 0.87, 1.0)):
    """A bare limb reaching from root to tip with a few upright twigs and sparse leaves, for birds to sit on in clear
    view. Returns vertices, faces, kind, the reach of each vertex for Wind, and the places to sit with their reach."""
    rng = np.random.default_rng(seed)
    root, tip = np.array(root, float), np.array(tip, float)
    span = np.linalg.norm(tip - root)
    u = np.linspace(0, 1, 14)
    limb = root + (tip - root) * u[:, None] + np.array([0, 0, 0.09 * span]) * np.sin(np.pi * u)[:, None] + rng.normal(0, 0.012 * span, (14, 3)) * np.sin(np.pi * u)[:, None]
    V, F, R, seats, n, clusters = [], [], [], [], 0, []
    twig_clusters = []

    def add(path, radii, us):
        nonlocal n
        v, f = _tube(path, radii, 7)
        V.append(v), F.append(f + n), R.append(np.repeat(0.05 * span * np.asarray(us) ** 1.5, 7))
        n += len(v)
    add(limb, np.linspace(0.024, 0.006, 14), u)
    clusters += [limb[i] + rng.normal(0, 0.10, 3) - [0, 0, 0.10] for i in range(3, 13)]         # leaves hang along it
    for i, at in enumerate(twigs):
        start = limb[int(round(at * 13))]
        if at >= 1.0:
            seats.append((start + [0, 0, 0.014], at))
            clusters.append(start + (limb[-1] - limb[-3]) * 0.6 - [0, 0, 0.12])
            continue
        out = np.cross(tip - root, [0, 0, 1])
        out = out / np.linalg.norm(out) * (1 if i % 2 else -1)
        length = rng.uniform(0.45, 0.7)
        d = np.array([0, 0, 1.0]) + 0.45 * out + rng.normal(0, 0.08, 3)
        path = start + (d / np.linalg.norm(d))[None, :] * np.linspace(0, length, 6)[:, None] + out[None, :] * 0.05 * np.sin(np.linspace(0, np.pi, 6))[:, None]
        add(path, np.linspace(0.008, 0.003, 6), np.full(6, at))
        seats.append((path[-1] + [0, 0, 0.006], at))
        clusters.append(path[2] + out * 0.22 - [0, 0, 0.05])
    lv, lf = _leaves(np.array(clusters), 0.22, 0.045, 22, rng, True)
    cu = np.repeat(np.r_[np.linspace(0.25, 0.95, 10), [s[1] for s in seats]], 22 * 8)
    V.append(lv), F.append(lf + n), R.append(0.05 * span * cu ** 1.5)
    kind = np.concatenate([np.zeros(n, np.int32), np.ones(len(lv), np.int32)])
    return (np.concatenate(V), np.concatenate(F), kind, np.concatenate(R),
            np.array([s[0] for s in seats]), np.array([0.05 * span * s[1] ** 1.5 for s in seats]))
