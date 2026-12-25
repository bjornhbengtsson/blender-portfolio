"""Animals that hold up in a close-up and can move: an Awassi sheep, a Nubian ibex, a rock dove, a griffon vulture and
a white-spectacled bulbul. Forward is +y, up is +z, metres, life size. Feet (or the perch) at z = 0 for the walkers;
birds are centred on the body.

The bodies are sculpted as distance fields and stored in fauna.npz beside this file, so Blender needs nothing extra.
`python fauna.py` sculpts them again (needs numpy and scikit-image). Two levels of detail: "close" and "far".

    sheep = Quadruped("sheep", "close")
    v = sheep.pose(neck=-1.4, head=0.3, walk=0.25)      # grazing, mid-stride
    sheep.faces, sheep.color, sheep.part                 # fixed; color is linear RGB per vertex

    dove = Bird("dove")
    v = dove.pose(inner=0.5, outer=0.8)                  # wings raised; fold=1 tucks them, legs=1 puts the feet down

part, walkers: 0 coat, 1 short hair, 2 hoof, 3 eye, 4 horn.   part, birds: 0 body, 1 head, 2 beak, 3 eye, 4 accent,
5 legs, 6 wing coverts, 7 flight feathers, 8 tail.
"""
from pathlib import Path

import numpy as np

STORE = Path(__file__).with_name("fauna.npz")
CELL = {"close": 1.0, "far": 2.6}                                    # how much coarser the far models are


# ---- distance fields
def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def _cap(p, a, b, ra, rb):
    """A capsule from a to b whose radius goes from ra to rb."""
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    q, ab = p - a, b - a
    t = np.clip((q @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(q - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def _ell(p, c, r):
    q = (p - np.array(c, np.float32)) / np.array(r, np.float32)
    return (np.linalg.norm(q, axis=-1) - 1) * min(r)


def _ball(p, c, r):
    return np.linalg.norm(p - np.array(c, np.float32), axis=-1) - r


def _shell(lo, hi, cell, fields):
    """Mesh one closed piece. fields(p) gives {part: distance}. Returns vertices, triangles, part per vertex."""
    from skimage.measure import marching_cubes
    lo = np.array(lo, np.float32) - 2 * cell
    ax = [np.arange(a, b + 2 * cell, cell, dtype=np.float32) for a, b in zip(lo, hi)]
    made = fields(np.stack(np.meshgrid(*ax, indexing="ij"), -1))
    ids, d = np.array(list(made)), np.stack(list(made.values()))
    v, f, _, _ = marching_cubes(np.pad(d.min(0), 1, constant_values=1.0), 0.0)
    i = np.clip(np.round(v - 1).astype(int), 0, np.array(d.shape[1:]) - 1)
    return (v - 1) * cell + lo, f[:, ::-1], ids[d[:, i[:, 0], i[:, 1], i[:, 2]].argmin(0)]


def _join(shells):
    """shells: [(group, (v, f, part))] -> v, f, part, group."""
    V, F, P, G, n = [], [], [], [], 0
    for group, (v, f, part) in shells:
        V.append(v), F.append(f + n), P.append(part), G.append(np.full(len(v), group))
        n += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(P), np.concatenate(G)


def _rx(v, pivot, a):
    """Turn about the sideways axis through pivot. Positive lifts what is in front."""
    c, s = np.cos(a), np.sin(a)
    y, z = v[:, 1] - pivot[1], v[:, 2] - pivot[2]
    return np.stack([v[:, 0], pivot[1] + y * c - z * s, pivot[2] + y * s + z * c], 1)


def _rz(v, pivot, a):
    """Turn about the upright axis through pivot. Positive turns to the animal's left."""
    c, s = np.cos(a), np.sin(a)
    x, y = v[:, 0] - pivot[0], v[:, 1] - pivot[1]
    return np.stack([pivot[0] + x * c - y * s, pivot[1] + x * s + y * c, v[:, 2]], 1)


# ---- walkers. Groups: 0 body, 1 neck, 2 head, 3 tail, then for each leg (front left, front right, hind left,
# hind right) an upper and a lower piece: 4 5, 6 7, 8 9, 10 11.
BODY, NECK, HEAD, TAIL, LEG = 0, 1, 2, 3, 4

RIG = {
    "sheep": dict(neck=(0, 0.28, 0.60), poll=(0, 0.47, 0.80), tail=(0, -0.42, 0.56), x=(0.10, 0.11),
                  top=((0.24, 0.47), (-0.25, 0.49)), mid=((0.25, 0.25), (-0.33, 0.27)), stride=0.42, graze=-1.42),
    "ibex": dict(neck=(0, 0.30, 0.72), poll=(0, 0.45, 0.96), tail=(0, -0.44, 0.74), x=(0.078, 0.088),
                 top=((0.26, 0.62), (-0.26, 0.64)), mid=((0.27, 0.35), (-0.36, 0.37)), stride=0.55, graze=-1.50),
}


def _leg(p, x, front, top, mid, r, wool_to=None):
    """Upper and lower pieces of one leg. r scales the thickness. Returns (upper fields, lower fields)."""
    s = 1 if front else -1
    foot = (mid[0] - 0.005 * s if front else mid[0] + 0.03, 0.085)
    toe = (foot[0] + (0.023 if front else 0.025), 0.04)
    tip = (toe[0] + 0.022, 0.014)
    P = lambda yz: (x, yz[0], yz[1])  # noqa: E731
    thick = 0.055 if front else 0.072
    up = _cap(p, P((top[0], top[1] + 0.05)), P(mid), thick * r, 0.030 * r)
    up = _smin(up, _ball(p, P((mid[0] + (0.004 if front else -0.008), mid[1])), 0.029 * r), 0.02)       # knee or hock
    upper = {1: up}
    if wool_to:
        upper = {0: _cap(p, P((top[0], top[1] + 0.05)), P((0.5 * (top[0] + mid[0]), wool_to)), (thick + 0.012) * r, 0.05 * r), 1: up}
    low = _cap(p, P(mid), P(foot), 0.0275 * r, 0.020 * r)
    low = _smin(low, _ball(p, P(foot), 0.025 * r), 0.01)                                                  # fetlock
    low = _smin(low, _cap(p, P(foot), P(toe), 0.021 * r, 0.023 * r), 0.008)
    hoof = _cap(p, P(toe), P(tip), 0.026 * r, 0.029 * r)
    hoof = np.maximum(hoof, -p[..., 2])                                                                   # flat on the ground
    hoof = np.maximum(hoof, 0.0035 - np.abs(p[..., 0] - x) - 0.6 * np.clip(tip[0] - p[..., 1], 0, 1))    # cloven at the toe
    return upper, {1: low, 2: hoof}


def _legs(shells, kind, cell, r, wool_to=None):
    k = RIG[kind]
    for i, (front, side) in enumerate(((1, -1), (1, 1), (0, -1), (0, 1))):
        x, top, mid = side * k["x"][1 - front], k["top"][1 - front], k["mid"][1 - front]
        lo, hi = (x - 0.1, min(top[0], mid[0]) - 0.1, -0.01), (x + 0.1, max(top[0], mid[0]) + 0.12, top[1] + 0.13)
        both = [None, None]

        def piece(p, n):
            if both[0] is None or both[0][0] is not p:
                both[0] = (p, _leg(p, x, front, top, mid, r, wool_to))
            return both[0][1][n]
        shells.append((LEG + 2 * i, _shell(lo, hi, cell, lambda p: piece(p, 0))))
        shells.append((LEG + 2 * i + 1, _shell((lo[0], lo[1], -0.01), (hi[0], hi[1], mid[1] + 0.05), cell, lambda p: piece(p, 1))))


def _sculpt_sheep(cell):
    """Awassi: deep woolly body, brown Roman-nosed head, long hanging ears, a broad fat tail."""
    def wool(p, d):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        return d + 0.011 * np.sin(31 * x + 2 * np.sin(17 * z)) * np.sin(29 * y + 1) * np.sin(33 * z + 2) \
                 + 0.004 * np.sin(83 * x) * np.sin(79 * y + 2) * np.sin(87 * z)

    def body(p):
        d = _smin(_ell(p, (0, 0.02, 0.53), (0.205, 0.36, 0.215)), _ell(p, (0, 0.26, 0.52), (0.17, 0.17, 0.215)), 0.08)
        d = _smin(d, _ell(p, (0, -0.27, 0.54), (0.195, 0.19, 0.205)), 0.08)
        return {0: wool(p, d)}

    def neck(p):
        return {0: wool(p, _cap(p, (0, 0.24, 0.55), (0, 0.46, 0.79), 0.115, 0.078))}

    def head(p):
        d = _smin(_ell(p, (0, 0.52, 0.83), (0.062, 0.085, 0.068)), _cap(p, (0, 0.55, 0.825), (0, 0.70, 0.745), 0.050, 0.033), 0.025)
        d = _smin(d, _ell(p, (0, 0.62, 0.815), (0.033, 0.075, 0.030)), 0.02)                    # the Roman nose
        d = np.maximum(d, -_ell(p, (0, 0.69, 0.727), (0.05, 0.05, 0.0035)))                     # mouth
        eye = np.full(d.shape, 1.0, np.float32)
        for s in (-1, 1):
            d = np.maximum(d, -_ball(p, (0.013 * s, 0.730, 0.752), 0.006))                      # nostrils
            d = _smin(d, _ell(p, (0.045 * s, 0.552, 0.872), (0.02, 0.03, 0.012)), 0.012)         # brow
            d = _smin(d, _ell(p, (0.086 * s, 0.497, 0.79), (0.011, 0.034, 0.072)), 0.018)        # long ears, hanging
            eye = np.minimum(eye, _ball(p, (0.050 * s, 0.556, 0.852), 0.0135))
        return {1: d, 3: eye}

    def tail(p):
        return {0: wool(p, _smin(_ell(p, (0, -0.47, 0.50), (0.10, 0.055, 0.13)), _cap(p, (0, -0.48, 0.42), (0, -0.485, 0.31), 0.04, 0.022), 0.04))}
    shells = [(BODY, _shell((-0.26, -0.52, 0.26), (0.26, 0.47, 0.80), cell, body)),
              (NECK, _shell((-0.15, 0.10, 0.40), (0.15, 0.58, 0.90), cell, neck)),
              (HEAD, _shell((-0.12, 0.42, 0.69), (0.12, 0.75, 0.93), cell, head)),
              (TAIL, _shell((-0.13, -0.56, 0.27), (0.13, -0.38, 0.66), cell, tail))]
    _legs(shells, "sheep", cell, 1.0, wool_to=0.36)
    return _join(shells)


def _sculpt_ibex(cell):
    """Nubian ibex, a male: lean and deep-chested, a beard, and long ridged horns swept up, back and down."""
    def body(p):
        d = _smin(_ell(p, (0, 0.0, 0.645), (0.135, 0.33, 0.165)), _ell(p, (0, 0.25, 0.63), (0.125, 0.16, 0.195)), 0.07)
        d = _smin(d, _ell(p, (0, -0.28, 0.665), (0.13, 0.17, 0.16)), 0.07)
        d = _smin(d, _ell(p, (0, 0.22, 0.79), (0.055, 0.13, 0.05)), 0.05)                         # withers
        d = _smin(d, _cap(p, (0, 0.20, 0.66), (0, 0.33, 0.80), 0.12, 0.10), 0.08)                # the root of the neck
        for s in (-1, 1):
            d = _smin(d, _ell(p, (0.085 * s, 0.24, 0.66), (0.06, 0.10, 0.13)), 0.05)             # shoulder
            d = _smin(d, _ell(p, (0.09 * s, -0.27, 0.68), (0.065, 0.13, 0.14)), 0.05)            # haunch
        return {0: d}

    def neck(p):
        return {0: _cap(p, (0, 0.27, 0.71), (0, 0.44, 0.95), 0.082, 0.058)}

    def head(p):
        d = _smin(_ell(p, (0, 0.49, 0.975), (0.050, 0.075, 0.058)), _cap(p, (0, 0.52, 0.972), (0, 0.66, 0.905), 0.042, 0.026), 0.02)
        d = np.maximum(d, -_ell(p, (0, 0.655, 0.890), (0.04, 0.04, 0.003)))
        dark = _cap(p, (0, 0.615, 0.880), (0, 0.585, 0.765), 0.020, 0.005)                      # beard
        eye, horn = np.full(d.shape, 1.0, np.float32), np.full(d.shape, 1.0, np.float32)
        for s in (-1, 1):
            d = np.maximum(d, -_ball(p, (0.011 * s, 0.684, 0.905), 0.005))
            d = _smin(d, _ell(p, (0.036 * s, 0.522, 1.012), (0.018, 0.028, 0.011)), 0.01)
            d = _smin(d, _ell(p, (0.088 * s, 0.452, 0.988), (0.046, 0.015, 0.023)), 0.012)       # ears, out to the side
            eye = np.minimum(eye, _ball(p, (0.042 * s, 0.527, 0.992), 0.012))
            u = np.linspace(0, 2.45, 22)                                                         # horns: up, back and down
            R = 0.30
            pts = np.c_[s * (0.03 + 0.10 * u / 2.45), 0.475 - R * (1 - np.cos(u)), 1.03 + R * np.sin(u)]
            rad = 0.034 - 0.024 * u / 2.45
            for i in range(len(u) - 1):
                horn = np.minimum(horn, _cap(p, pts[i], pts[i + 1], rad[i], rad[i + 1]))
                if i % 2 == 0 and u[i] < 2.1:                                                    # the knobs along the front
                    out = np.array([0, np.cos(u[i]), np.sin(u[i])])
                    horn = _smin(horn, _ball(p, pts[i] + out * rad[i] * 0.62, rad[i] * 0.72), 0.006)
        return {0: d, 1: dark, 3: eye, 4: horn}

    def tail(p):
        return {1: _cap(p, (0, -0.44, 0.74), (0, -0.50, 0.67), 0.022, 0.013)}
    shells = [(BODY, _shell((-0.20, -0.48, 0.42), (0.20, 0.44, 0.86), cell, body)),
              (NECK, _shell((-0.12, 0.14, 0.56), (0.12, 0.54, 1.03), cell, neck)),
              (HEAD, _shell((-0.17, -0.10, 0.74), (0.17, 0.70, 1.37), cell, head)),
              (TAIL, _shell((-0.05, -0.54, 0.63), (0.05, -0.40, 0.78), cell, tail))]
    _legs(shells, "ibex", cell, 0.86)
    return _join(shells)


def _paint_walker(kind, v, part, group):
    x, y, z = v.T
    c = np.empty((len(v), 3), np.float32)
    if kind == "sheep":
        c[:] = (.70, .66, .56)
        c[part == 0] *= (0.80 + 0.20 * np.clip((z[part == 0] - 0.30) / 0.25, 0, 1))[:, None]    # grubbier underneath
        c[part == 1] = (.23, .145, .09)
        c[(part == 1) & (group == HEAD) & (y > 0.70)] = (.11, .075, .055)                        # the nose
    else:
        c[:] = (.47, .345, .215)
        body = (part == 0) & (group <= NECK)
        belly = np.clip((0.60 - z) / 0.08, 0, 1) * body
        c[:] = c * (1 - belly[:, None]) + np.array((.70, .64, .53)) * belly[:, None]
        c[body & (np.abs(x) < 0.022) & (z > 0.76)] = (.16, .11, .07)                             # the stripe down the back
        lower = (group >= LEG) & (group % 2 == 1) & (part == 1)
        mid = np.array([RIG["ibex"]["mid"][(g - LEG) // 2 // 2][0] if g >= LEG else 0 for g in range(12)])[group]
        c[lower] = (.72, .67, .57)                                                               # pale legs, black down the front
        c[lower & (y > mid + 0.006) & (z > 0.10) & (z < 0.31)] = (.06, .045, .035)
        c[(part == 1) & (group < LEG)] = (.07, .05, .04)                                         # beard, tail
        c[(group >= LEG) & (group % 2 == 0)] = (.44, .32, .20)
        c[part == 4] = (.19, .145, .10)
    c[part == 2] = (.05, .045, .04)
    c[part == 3] = (.012, .010, .008)
    return c


class Quadruped:
    """A sheep or an ibex that can be posed. All angles in radians."""

    def __init__(self, kind="sheep", detail="close"):
        self.kind, self.rig = kind, RIG[kind]
        self.v, self.faces, self.part, self.group, self.color = _load(f"{kind}_{detail}")
        self.sets = [np.flatnonzero(self.group == g) for g in range(12)]
        self.stride = self.rig["stride"]                         # metres travelled in one full walk cycle

    def pose(self, neck=0.0, head=0.0, look=0.0, walk=None, tail=0.0, ears=0.0):
        """neck: 0 head up, rig["graze"] muzzle at the grass. head: nod, positive lifts the nose. look: turn the head,
        positive to its left. walk: place in the stride from 0 to 1, or None to stand. tail: swing sideways."""
        k, v = self.rig, self.v.copy()
        i = self.sets[HEAD]
        h = _rz(_rx(v[i], k["poll"], head), k["poll"], 0.6 * look)
        both = np.r_[self.sets[NECK], i]
        v[both] = _rz(_rx(np.r_[v[self.sets[NECK]], h], k["neck"], neck), k["neck"], 0.4 * look)
        v[self.sets[TAIL]] = _rz(v[self.sets[TAIL]], k["tail"], tail)
        if walk is not None:
            for leg, offset in enumerate((0.0, 0.5, 0.75, 0.25)):          # a walk: each foot in turn
                front = leg < 2
                top, mid = k["top"][1 - front], k["mid"][1 - front]
                ph = 2 * np.pi * (walk + offset)
                swing = 0.30 * np.sin(ph)                                   # forward when positive
                lift = max(np.cos(ph), 0.0) ** 1.5                          # the foot is off the ground while it comes forward
                bend = (0.75 if front else -0.65) * lift
                up, low = self.sets[LEG + 2 * leg], self.sets[LEG + 2 * leg + 1]
                lower = _rx(v[low], (0, mid[0], mid[1]), -bend)
                v[np.r_[up, low]] = _rx(np.r_[v[up], lower], (0, top[0], top[1] + 0.02), -swing + (0.25 if front else -0.2) * lift)
            v[:, 2] += 0.008 * np.cos(4 * np.pi * walk) - 0.012
        return v


# ---- birds
SPEC = {
    # length and span in metres; everything else in body lengths or as a share of the wing
    "dove": dict(length=0.33, span=0.67, root=0.064, sy=0.10, sz=0.045, bones=(0.17, 0.25, 0.12), chord=0.40, point=0.9,
                 prim=10, sec=10, ter=3, wide=(0.085, 0.075), finger=False, tail=(12, 0.30, 0.42, 0.05, -0.30, 0.0)),
    "vulture": dict(length=1.05, span=2.6, root=0.054, sy=0.12, sz=0.04, bones=(0.22, 0.32, 0.13), chord=0.50, point=0.5,
                    prim=8, sec=14, ter=4, wide=(0.085, 0.075), finger=True, tail=(12, 0.25, 0.60, 0.055, -0.27, 0.0)),
    "bulbul": dict(length=0.20, span=0.28, root=0.085, sy=0.10, sz=0.05, bones=(0.17, 0.24, 0.12), chord=0.60, point=1.6,
                   prim=9, sec=8, ter=3, wide=(0.12, 0.11), finger=False, tail=(10, 0.44, 0.22, 0.05, -0.24, 0.01)),
}
STATIONS = np.array([0.0, 0.2, 0.45, 0.7, 0.88, 1.0])
VANE = np.array([0.45, 0.9, 1.0, 0.9, 0.6, 0.0])
FINGER = np.array([0.7, 1.0, 0.8, 0.5, 0.42, 0.0])
CHORD = np.array([0.0, 0.15, 0.4, 0.7, 1.0])
THICK = np.array([0.0, 0.8, 1.0, 0.5, 0.0])


def _sculpt_bird(kind, cell):
    L = SPEC[kind]["length"]
    eye = lambda p, x, y, z, r: np.minimum(_ball(p, (x, y, z), r), _ball(p, (-x, y, z), r))  # noqa: E731

    def body(q):
        p = q / L
        if kind == "dove":
            d = _smin(_ell(p, (0, 0, 0), (0.13, 0.27, 0.125)), _ell(p, (0, 0.10, -0.02), (0.125, 0.17, 0.13)), 0.05)
            d = _smin(d, _cap(p, (0, -0.2, 0.0), (0, -0.37, 0.012), 0.08, 0.035), 0.05)
            d = _smin(d, _cap(p, (0, 0.2, 0.04), (0, 0.31, 0.10), 0.078, 0.062), 0.05)
            head = _ell(p, (0, 0.345, 0.115), (0.066, 0.075, 0.066))
            beak = _cap(p, (0, 0.405, 0.105), (0, 0.478, 0.088), 0.020, 0.007)
            beak = np.maximum(beak, -_ell(p, (0, 0.46, 0.094), (0.03, 0.05, 0.0025)))
            made = {0: d, 1: head, 2: beak, 3: eye(p, 0.052, 0.365, 0.125, 0.0135), 4: _ell(p, (0, 0.412, 0.119), (0.02, 0.022, 0.012))}
        elif kind == "vulture":
            d = _smin(_ell(p, (0, 0, 0), (0.14, 0.30, 0.125)), _cap(p, (0, -0.2, 0.0), (0, -0.33, 0.0), 0.085, 0.05), 0.05)
            head = _smin(_cap(p, (0, 0.24, 0.03), (0, 0.38, 0.0), 0.058, 0.038), _ell(p, (0, 0.42, -0.005), (0.040, 0.055, 0.040)), 0.02)
            beak = np.minimum(_cap(p, (0, 0.46, -0.005), (0, 0.505, -0.015), 0.022, 0.016), _cap(p, (0, 0.505, -0.015), (0, 0.514, -0.046), 0.014, 0.004))
            made = {0: d, 1: head, 2: beak, 3: eye(p, 0.031, 0.437, 0.006, 0.0085), 4: _ell(p, (0, 0.25, 0.03), (0.088, 0.05, 0.082))}
        else:
            d = _smin(_ell(p, (0, 0, 0), (0.115, 0.26, 0.12)), _cap(p, (0, -0.18, 0.0), (0, -0.30, 0.01), 0.075, 0.04), 0.05)
            head = _smin(_ell(p, (0, 0.29, 0.07), (0.080, 0.088, 0.080)), _cap(p, (0, 0.28, 0.13), (0, 0.245, 0.158), 0.03, 0.012), 0.03)
            beak = _cap(p, (0, 0.365, 0.068), (0, 0.437, 0.054), 0.020, 0.005)
            beak = np.maximum(beak, -_ell(p, (0, 0.42, 0.06), (0.03, 0.05, 0.002)))
            ring = np.minimum(_ell(p, (0.060, 0.315, 0.085), (0.011, 0.027, 0.027)), _ell(p, (-0.060, 0.315, 0.085), (0.011, 0.027, 0.027)))
            made = {0: d, 1: head, 2: beak, 3: eye(p, 0.063, 0.317, 0.086, 0.0155), 4: ring}
        return {k: a * L for k, a in made.items()}

    def legs(q):
        p = q / L
        w, r = (0.045, 0.011) if kind != "vulture" else (0.06, 0.016)
        d = np.full(p.shape[:-1], 1.0, np.float32)
        for s in (-1, 1):
            d = np.minimum(d, _cap(p, (w * s, -0.03, -0.09), (w * s, -0.01, -0.20), r * 1.3, r))
            for dx, dy in ((-0.03, 0.065), (0.0, 0.075), (0.03, 0.065), (0.0, -0.045)):
                d = np.minimum(d, _cap(p, (w * s, -0.01, -0.20), (w * s + dx, -0.01 + dy, -0.207), r * 0.75, r * 0.4))
        return {5: d * L}
    a = _shell(np.array((-0.2, -0.42, -0.2)) * L, np.array((0.2, 0.56, 0.22)) * L, cell * L, body)
    b = _shell(np.array((-0.13, -0.09, -0.23)) * L, np.array((0.13, 0.09, -0.06)) * L, cell * L, legs)
    return _join([(0, a), (1, b)])


BIRD_COLORS = {
    "dove": {0: (.40, .43, .48), 1: (.30, .33, .39), 2: (.06, .06, .06), 3: (.70, .26, .04), 4: (.80, .80, .78), 5: (.50, .13, .10),
             6: (.50, .52, .56), 7: (.36, .38, .42), 8: (.36, .38, .43)},
    "vulture": {0: (.42, .32, .20), 1: (.74, .71, .65), 2: (.52, .47, .36), 3: (.02, .015, .01), 4: (.85, .83, .78), 5: (.40, .40, .38),
                6: (.46, .355, .225), 7: (.07, .06, .05), 8: (.07, .06, .05)},
    "bulbul": {0: (.36, .33, .29), 1: (.035, .033, .03), 2: (.03, .03, .03), 3: (.01, .01, .01), 4: (.90, .90, .88), 5: (.07, .065, .06),
               6: (.30, .27, .23), 7: (.23, .205, .175), 8: (.19, .17, .15)},
}


def _tris(rows, cols, at=0, flip=False):
    i = at + np.arange(rows * cols).reshape(rows, cols)
    a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = np.r_[np.c_[a, b, c], np.c_[a, c, d]]
    return f[:, ::-1] if flip else f


class Bird:
    def __init__(self, kind="dove", detail="close"):
        self.kind, k = kind, SPEC[kind]
        self.k, self.length, self.span = k, k["length"], k["span"]
        v, f, part, group, _ = _load(f"{kind}_{detail}")
        self.body, self.legs = v[group == 0], v[group == 1]
        self.nf = k["prim"] + k["sec"] + k["ter"]
        nw = self.nf * 18 + 13 * 5 * 2
        nt = k["tail"][0] * 18
        feather = np.concatenate([_tris(6, 3, 18 * i) for i in range(self.nf)])
        wing = np.r_[feather, _tris(13, 5, self.nf * 18), _tris(13, 5, self.nf * 18 + 65, flip=True)]
        n = len(v)
        self.faces = np.r_[f, wing + n, wing[:, ::-1] + n + nw, np.concatenate([_tris(6, 3, 18 * i) for i in range(k["tail"][0])]) + n + 2 * nw].astype(np.int32)
        wp = np.r_[np.full(self.nf * 18, 7), np.full(130, 6)]
        self.part = np.r_[part, wp, wp, np.full(nt, 8)].astype(np.int32)
        self.n = len(self.part)
        self.color = self._paint(v, part)

    def _paint(self, v, part):
        k, C = self.k, BIRD_COLORS[self.kind]
        c = np.array([C[p] for p in self.part], np.float32)
        y, z = v[:, 1] / self.length, v[:, 2] / self.length
        b = np.flatnonzero(part == 0)
        u = np.tile(np.repeat(STATIONS, 3), self.nf)                       # how far along its feather each vertex is
        kindof = np.repeat(np.r_[np.zeros(k["prim"]), np.ones(k["sec"]), np.full(k["ter"], 2)], 18)
        fl = c[len(v):len(v) + self.nf * 18].copy()
        tl = c[self.n - k["tail"][0] * 18:].copy()
        ut = np.tile(np.repeat(STATIONS, 3), k["tail"][0])
        if self.kind == "dove":
            c[b[(y[b] < -0.12) & (z[b] > 0.02)]] = (.80, .80, .80)                                # white rump
            c[b[(y[b] > 0.16) & (y[b] < 0.30)]] = (.20, .34, .30)                                 # green gloss on the neck
            fl[(kindof >= 1) & (((u > 0.3) & (u < 0.5)) | ((u > 0.69) & (u < 0.89)))] = (.045, .045, .05)   # two black bars
            fl[(kindof == 0) & (u > 0.69)] = (.10, .10, .12)
            tl[ut > 0.69] = (.05, .05, .06)
        elif self.kind == "bulbul":
            under = np.clip(-z[b] / 0.06, 0, 1)[:, None]
            c[b] = c[b] * (1 - under) + np.array((.50, .47, .42)) * under
            c[b[(y[b] < -0.16) & (z[b] < 0.0)]] = (.74, .60, .10)                                 # yellow under the tail
        else:
            fl[kindof == 2] = (.30, .23, .15)
        s = len(v)
        for w in range(2):
            c[s + w * (self.nf * 18 + 130):s + w * (self.nf * 18 + 130) + self.nf * 18] = fl
        c[self.n - len(tl):] = tl
        return c

    def _feathers(self, base, ang, length, width, profile, tilt, shingle):
        """Flat feathers in the wing's own plane: 6 stations by 3 across. Returns (n, 18, 3) with z a small offset."""
        d = np.stack([np.cos(ang), np.sin(ang)], -1)
        n = np.stack([-d[:, 1], d[:, 0]], -1)
        across = np.array([-0.5, 0.0, 0.5])
        along = base[:, None, None, :] + d[:, None, None, :] * (length[:, None, None, None] * STATIONS[None, :, None, None])
        side = n[:, None, None, :] * (width[:, None, None, None] * profile[None, :, None, None] * across[None, None, :, None])
        z = width[:, None, None] * profile[None, :, None] * (0.10 * (1 - 2 * np.abs(across)) + tilt * across)[None, None, :] + shingle[:, None, None]
        return np.concatenate([along + side, z[..., None]], -1).reshape(len(base), 18, 3)

    def _wing(self, side, inner, outer, fold):
        k = self.k
        R = (0.5 - k["root"]) * self.span
        deg = np.radians
        a1, a2, a3 = (deg(a) + fold * (deg(b) - deg(a)) for a, b in ((-20, -78), (18, 68), (-12, -104)))
        S = np.array([k["root"] * self.span, k["sy"] * self.length])
        E = S + k["bones"][0] * R * np.array([np.cos(a1), np.sin(a1)])
        W = E + k["bones"][1] * R * np.array([np.cos(a2), np.sin(a2)])
        H = W + k["bones"][2] * R * np.array([np.cos(a3), np.sin(a3)])
        reach = sum(b * np.cos(deg(a)) for b, a in zip(k["bones"], (-20, 18, -12)))
        long, c = (1 - reach) / np.cos(deg(18)), k["chord"]
        tp, ts, tt = np.linspace(0, 1, k["prim"]), np.linspace(0, 1, k["sec"]), np.linspace(0, 1, k["ter"])
        fan = 1.25 if k["finger"] else 1.0
        base = np.r_[W + (H - W) * tp[:, None], E + (W - E) * ts[:, None], S + (E - S) * tt[::-1, None] * 0.9]
        ang = np.r_[deg(-84) + (deg(-12 - 6) * fan - deg(-84) + deg(18) * (fan - 1)) * tp ** 1.5, deg(-96) + deg(8) * ts, deg(-112) + deg(12) * tt[::-1]]
        back = deg(-93) - deg(1.2) * np.arange(len(ang)) * 0.4
        ang = ang + fold * (back - ang)
        length = np.r_[c + (long - c) * tp ** k["point"], np.full(k["sec"], c), c * (0.62 + 0.3 * tt[::-1])] * R
        width = np.r_[np.full(k["prim"], k["wide"][0]), np.full(k["sec"] + k["ter"], k["wide"][1])] * R
        idx = np.arange(len(ang))
        f = self._feathers(base, ang, length, width, VANE, 0.22, 0.0006 * R * (idx % 3 - 1))
        if k["finger"]:                                                    # the outer primaries stand apart, like fingers
            n = k["prim"]
            f[:n] = self._feathers(base[:n], ang[:n], length[:n], width[:n], FINGER, 0.22, np.zeros(n))
        # the arm and its small feathers: a thin lens along the bones, over the roots of the flight feathers
        s = np.linspace(0, 3, 13)
        at = np.array([np.interp(s, [0, 1, 2, 3], [q[i] for q in (S, E, W, H)]) for i in (0, 1)]).T
        np_, ns = k["prim"], k["sec"]
        knots = [0, 1, 2, 3]
        turn = np.interp(s, knots, [ang[-1], ang[np_], ang[0], ang[np_ - 1]])
        far = np.interp(s, knots, [length[-1], length[np_], length[0], 0.55 * length[np_ - 1]])
        d = np.stack([np.cos(turn), np.sin(turn)], -1)
        lead = at - d * 0.035 * R
        pts = lead[:, None, :] + d[:, None, :] * ((0.035 * R + 0.5 * far)[:, None, None] * CHORD[None, :, None])
        th = (np.linspace(0.024, 0.008, 13) * R * np.sin(np.linspace(0.12, np.pi, 13)) ** 0.5)[:, None] * THICK[None, :]
        top = np.concatenate([pts, (th + 0.003 * R * THICK[None, :] ** 0.2)[..., None]], -1).reshape(-1, 3)
        low = np.concatenate([pts, (-0.4 * th - 0.001 * R * THICK[None, :] ** 0.2)[..., None]], -1).reshape(-1, 3)
        p = np.r_[f.reshape(-1, 3), top, low]
        # raise the two halves, or lay the folded wing down the flank
        tuck = -1.15
        A1, A2 = inner + fold * (tuck - inner), outer + fold * (tuck - outer)
        d0 = p[:, 0] - S[0]
        reachw = max(W[0] - S[0], 0.0)
        d1, d2 = np.minimum(d0, reachw), np.maximum(d0 - reachw, 0.0)
        x = S[0] + d1 * np.cos(A1) + d2 * np.cos(A2) - p[:, 2] * np.sin(A1) * (d0 > 0)
        z = k["sz"] * self.length + d1 * np.sin(A1) + d2 * np.sin(A2) + p[:, 2] * np.cos(A1)
        return np.stack([side * x, p[:, 1], z], 1)

    def pose(self, inner=0.0, outer=0.0, fold=0.0, spread=0.5, legs=0.0, tail=0.0):
        """inner, outer: how far the arm and the hand of each wing are raised. fold: 0 open, 1 tucked. spread: the tail
        fan from 0 to 1. legs: 0 tucked away, 1 down. tail: tipped up (positive) or down."""
        k = self.k
        n, tl, tw, tw0, ty, tz = k["tail"]
        fan = np.linspace(-1, 1, n) * tw * (0.3 + 0.7 * spread)
        base = np.stack([0.04 * self.length * np.linspace(-1, 1, n), np.full(n, ty * self.length)], -1)
        t = self._feathers(base, -np.pi / 2 + fan, tl * self.length * (1 - 0.12 * np.abs(np.linspace(-1, 1, n))), np.full(n, tw0 * self.length * 1.5),
                           VANE, 0.15, -0.004 * self.length * np.abs(np.linspace(-1, 1, n))).reshape(-1, 3)
        t[:, 2] += tz * self.length
        if tail:
            t = _rx(t, (0, ty * self.length, tz * self.length), -tail)
        anchor = np.array([0, -0.02, -0.07]) * self.length
        return np.r_[self.body, anchor + (self.legs - anchor) * legs, self._wing(1, inner, outer, fold), self._wing(-1, inner, outer, fold), t]


# ---- the store
def _load(name):
    if not STORE.exists():
        build()
    with np.load(STORE) as z:
        return tuple(z[f"{name}_{k}"] for k in "vfpgc")


def build(store=STORE):
    made = {}
    for detail, coarse in CELL.items():
        for kind, sculpt in (("sheep", _sculpt_sheep), ("ibex", _sculpt_ibex)):
            v, f, part, group = sculpt(0.0065 * coarse)
            made[f"{kind}_{detail}"] = (v, f, part, group, _paint_walker(kind, v, part, group))
        for kind in SPEC:
            v, f, part, group = _sculpt_bird(kind, 0.0065 * coarse)
            made[f"{kind}_{detail}"] = (v, f, part, group, np.zeros((1, 3)))
    np.savez_compressed(store, **{f"{n}_{k}": a.astype(t) for n, m in made.items()
                                  for k, a, t in zip("vfpgc", m, (np.float32, np.int32, np.int8, np.int8, np.float32))})


if __name__ == "__main__":
    build()
    for name in ("sheep", "ibex"):
        for detail in CELL:
            print(name, detail, len(Quadruped(name, detail).v), "vertices")
    for name in SPEC:
        for detail in CELL:
            print(name, detail, Bird(name, detail).n, "vertices")
