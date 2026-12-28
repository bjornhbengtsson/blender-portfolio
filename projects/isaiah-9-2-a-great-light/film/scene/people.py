"""Robed, hooded walkers, sculpted as signed distance fields and turned into meshes.

person(seed, phase, kind) returns verts, faces, part, limb, joints. phase 0..1 is the place in the walk cycle.
part: 0 robe, 1 mantle and headcloth, 2 skin, 3 beard and hair, 4 wood, 5 sash and headband
limb: 0 body, 1 left upper arm, 2 left forearm and hand, 3 right upper arm, 4 right forearm and hand. Each limb is its
own closed shell, so film.py can turn it at the shoulder and elbow without tearing the robe.
joints: shoulder, elbow, hand for the left arm, then the right.

python people.py sculpts the family again and writes family.npz (needs scikit-image).
"""
from pathlib import Path

import numpy as np


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def _cap(p, a, b, ra, rb, flat=1.0):
    """Tapered capsule. flat squeezes it front to back (y)."""
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    q = p - a
    ab = b - a
    t = np.clip((q @ ab) / (ab @ ab), 0, 1)
    d = q - t[..., None] * ab
    return np.sqrt(d[..., 0] ** 2 + (d[..., 1] / flat) ** 2 + d[..., 2] ** 2) - (ra + (rb - ra) * t)


def _ell(p, c, r):
    q = (p - np.array(c, np.float32)) / np.array(r, np.float32)
    n = np.sqrt((q ** 2).sum(-1))
    return (n - 1) * min(r)


def person(seed=0, phase=0.0, kind="walk", staff=False, beard=True, cell=0.016, height=1.72,
           veil="long", shoulders=1.0, hemline=0.10, band=False):
    """veil: long (a woman's, down the back), short (a man's headcloth, to the shoulders) or none (bare head, hair).
    shoulders widens the frame. hemline is where the robe ends; above the ankle the shins show."""
    rng = np.random.default_rng(seed)
    s = height / 1.72
    w = 2 * np.pi * phase
    lo, hi = np.array([-0.55, -0.62, -0.02]), np.array([0.55, 0.62, 2.15 if (staff or kind != "walk") else 1.85])
    ax = [np.arange(a, b, cell, dtype=np.float32) for a, b in zip(lo, hi)]
    p = np.stack(np.meshgrid(*ax, indexing="ij"), -1)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    walk = 1.0 if kind == "walk" else 0.15
    bob = 0.018 * np.cos(2 * w) * walk
    lean = 0.06 * walk                                       # forward is +y
    feet, legs = [], []
    wide = 0.19 * (shoulders - 1)
    man = shoulders > 1.05
    shins = []
    for side, ph in ((-1, w), (1, w + np.pi)):
        fy, fz = 0.23 * np.sin(ph) * walk, 0.07 * max(0, np.cos(ph)) * walk
        hip, ank = (0.09 * side, 0, 0.92), (0.10 * side, fy - 0.02, 0.09 + fz)
        knee = (0.10 * side, fy * 0.5 + 0.05 * walk * max(0, np.cos(ph)) + 0.02, 0.5)
        legs += [_cap(p, hip, knee, 0.12, 0.10), _cap(p, knee, ank, 0.10, 0.085)]
        if hemline > 0.12:
            shins.append(_cap(p, (0.095 * side, fy * 0.5 + 0.02, hemline + 0.08), ank, 0.056, 0.040))
        feet.append(_cap(p, (ank[0], ank[1] - 0.03, 0.04 + fz), (ank[0] * 1.15, ank[1] + 0.15, 0.03 + fz), 0.042, 0.034))
    # robe: a cone, pulled out by the legs
    ang = np.arctan2(y, x)
    sway = 0.03 * np.sin(w) * walk
    hem = _cap(p, (sway, -0.02, 0.24), (0, 0, 0.98), 0.200 if man else 0.225, 0.155, 0.85)
    for g in legs:
        hem = _smin(hem, g - 0.015, 0.10)
    f = [rng.uniform(0, 6.28) for _ in range(6)]
    down = np.clip((1.05 - z) / 0.9, 0, 1)
    fold = (np.sin(9 * ang + f[0] + 1.6 * np.sin(3 * z + f[1])) + 0.7 * np.sin(17 * ang + f[2] + 2.2 * np.sin(4 * z + f[3]))) * 0.5
    hem = hem + 0.020 * down * fold
    hem = np.maximum(hem, hemline + 0.015 * np.sin(5 * ang + f[4]) - z)      # hem line
    chest = _cap(p, (0, 0, 0.98), (0, lean * 0.6, 1.30 + bob), 0.155, 0.165 + 0.5 * wide, 0.78)
    sh = _cap(p, (-0.15 - wide, lean * 0.7, 1.40 + bob), (0.15 + wide, lean * 0.7, 1.40 + bob), 0.075, 0.075)
    robe = _smin(_smin(hem, chest, 0.08), sh, 0.10)
    # arms: each upper arm and forearm is its own shell
    far = np.full(x.shape, 9.0, np.float32)
    limbs, joints = [], []
    for side, ph in ((-1, w + np.pi), (1, w)):
        S = (0.19 * side, lean * 0.7, 1.39 + bob)
        E, H = (0.25 * side, 0.12 * np.sin(ph) * walk - 0.03, 1.12), (0.22 * side, 0.20 * np.sin(ph) * walk + 0.10, 0.92)
        if staff and side == 1:
            E, H = (0.29, 0.06, 1.15), (0.31, 0.30, 1.22)
        elif kind == "shield" and side == 1:
            E, H = (0.36, 0.20, 1.44), (0.10, 0.30, 1.66)
        elif kind == "open":
            E, H = (0.34 * side, 0.12, 1.17), (0.44 * side, 0.34, 1.28)
        elif kind == "raise":
            E, H = (0.36 * side, 0.16, 1.50), (0.38 * side, 0.26, 1.86)
        S, E, H = (np.array(q, float) + [wide * side, 0, 0] for q in (S, E, H))
        wrist = E + (H - E) * 0.72
        ripple = 0.006 * np.sin(40 * z + 9 * x + f[5])
        slim = min(shoulders, 1.0) ** 2
        upper = _cap(p, S, E, 0.060 * slim, 0.050 * slim) + ripple
        fore = _smin(_cap(p, E, wrist, 0.048 * slim, 0.058 * slim), _cap(p, wrist, wrist + np.array([0, -0.02, -0.10]), 0.048 * slim, 0.032), 0.04) + ripple
        hand = _smin(_cap(p, wrist, H, 0.026, 0.034, 0.6), _cap(p, H, H + (H - wrist) * 0.7, 0.032, 0.020, 0.5), 0.02)
        limbs += [[upper, far, far, far, far, far], [fore, far, hand, far, far, far]]
        joints += [S, E, H]
    # head and headcloth
    c = np.array([0, lean + 0.02, 1.585 + bob], np.float32)
    soft = 0.0 if beard else 1.0                             # women and children: a lighter brow and nose

    def features(q):
        """Head, and the hair on it, at any points q: sculpted on a finer grid than the body."""
        h = _smin(_ell(q, c, (0.078, 0.098, 0.118)), _cap(q, c + [0, 0.02, -0.07], c + [0, 0.052, -0.098], 0.050, 0.034), 0.03)
        for e in (-1, 1):
            h = _smin(h, _ell(q, c + [0.040 * e, 0.060, -0.030], (0.026, 0.024, 0.027)), 0.02)                  # cheeks
        h = _smin(h, _cap(q, c + [-0.036, 0.086, 0.034], c + [0.036, 0.086, 0.034], 0.011 - 0.003 * soft, 0.011 - 0.003 * soft), 0.014)
        nose = _cap(q, c + [0, 0.092, 0.022], c + [0, 0.116 - 0.006 * soft, -0.020], 0.007, 0.011 - 0.002 * soft)
        nose = _smin(nose, _cap(q, c + [-0.010, 0.103, -0.024], c + [0.010, 0.103, -0.024], 0.006, 0.006), 0.006)
        h = _smin(h, nose, 0.010)
        for e in (-1, 1):
            h = np.maximum(h, -_ell(q, c + [0.031 * e, 0.105, 0.010], (0.015, 0.014, 0.008)))                   # sockets
        h = _smin(h, _cap(q, c + [-0.015, 0.093, -0.052], c + [0.015, 0.093, -0.052], 0.008, 0.008), 0.008)     # lips
        h = np.maximum(h, -_ell(q, c + [0, 0.104, -0.052], (0.019, 0.008, 0.0025)))
        dark = np.minimum(*(_ell(q, c + [0.031 * e, 0.090, 0.010], (0.010, 0.008, 0.0065)) for e in (-1, 1)))  # eyes
        if beard:
            b = _smin(_ell(q, c + [0, 0.062, -0.095], (0.062, 0.050, 0.055)),
                      _cap(q, c + [0, 0.07, -0.12], c + [0, 0.075, -0.19], 0.045, 0.018), 0.03)
            b = np.maximum(b + 0.003 * np.sin(150 * q[..., 0]), -_ell(q, c + [0, 0.115, -0.062], (0.026, 0.020, 0.008)))
            dark = np.minimum(dark, b)
        if veil == "none":                                   # bare head: ears, and a cap of hair down to the nape
            for e in (-1, 1):
                h = _smin(h, _ell(q, c + [0.079 * e, 0.0, -0.008], (0.008, 0.015, 0.024)), 0.008)
            crown = _smin(_ell(q, c + [0, -0.012, 0.014], (0.090, 0.108, 0.126)), _ell(q, c + [0, -0.05, -0.07], (0.065, 0.05, 0.07)), 0.03)
            crown = crown + 0.003 * np.sin(120 * q[..., 0] + 40 * q[..., 2])
            dark = np.minimum(dark, np.maximum(crown, -np.maximum(c[1] + 0.045 - q[..., 1], q[..., 2] - c[2] - 0.062)))
        return h, dark

    neck = _cap(p, (0, lean * 0.7, 1.38 + bob), c, 0.055, 0.05)
    skin = neck
    outer = _smin(_ell(p, c + [0, -0.012, 0.012], (0.112, 0.128, 0.140)),
                  _cap(p, c + [0, -0.05, -0.04], (0, -0.06, 1.30 + bob), 0.10, 0.17, 0.75), 0.09)
    if veil == "short":                                      # a man's: over the head and neck, loose on the shoulders
        outer = _smin(_ell(p, c + [0, -0.012, 0.012], (0.112, 0.128, 0.140)),
                      _cap(p, c + [0, -0.05, -0.04], (0, -0.065, 1.36 + bob), 0.10, 0.15, 0.7), 0.07)
    else:
        outer = _smin(outer, _cap(p, (-0.17, -0.01, 1.41 + bob), (0.17, -0.01, 1.41 + bob), 0.09, 0.09), 0.09)
        back = _cap(p, (0, -0.08, 1.35 + bob), (0.02 * np.sin(w), -0.13 - 0.04 * walk, 0.72), 0.17, 0.20, 0.45)
        outer = _smin(outer, back, 0.08)
    outer = outer + 0.014 * (np.sin(11 * ang + 5 * z + f[2]) + 0.7 * np.sin(19 * ang - 4 * z + f[1])) * np.clip((1.62 - z) / 0.25, 0, 1)
    face = _cap(p, c + [0, 0.10, 0.012], c + [0, 0.13, -0.30], 0.076, 0.085)       # the opening
    cloth = np.maximum(outer, -face)
    hollow = _ell(p, c + [0, 0.0, 0.0], (0.092, 0.110, 0.124))
    cloth = np.maximum(cloth, -hollow)
    hair = far
    cord = far
    if band:                                                 # the cord that holds a man's headcloth
        cord = np.maximum(cloth - 0.011, np.abs(z - c[2] - 0.055) - 0.014)
    if veil == "none":
        cloth = far
    wood = far
    if staff:
        wood = _cap(p, (0.34 + wide, 0.36, 0.0), (0.30 + wide, 0.27, 2.02), 0.016, 0.019)
    sash = np.maximum(_smin(chest, hem, 0.08) - 0.012, np.abs(z - 1.0 - 0.02 * np.sin(ang)) - 0.035)
    if veil == "long":
        sash = np.maximum(sash, 0.03 - outer)                # never through the veil
    sash = np.minimum(sash, cord)
    skin = np.minimum(skin, np.minimum(*feet))
    for g in shins:
        skin = np.minimum(skin, g)

    from skimage.measure import marching_cubes                # only needed to sculpt, not to load family.npz

    def shell(fields, lo=lo, cell=cell):
        parts = np.stack(fields)
        d = parts.min(0)
        v, faces, _, _ = marching_cubes(np.pad(d, 1, constant_values=1.0), 0.0)
        i = np.clip(np.round(v - 1).astype(int), 0, np.array(d.shape) - 1)
        return (v - 1) * cell + lo, faces[:, ::-1], parts[:, i[:, 0], i[:, 1], i[:, 2]].argmin(0)

    fine = cell / 3
    flo = c - [0.13, 0.15, 0.24]
    q = np.stack(np.meshgrid(*[np.arange(a, b, fine, dtype=np.float32) for a, b in zip(flo, c + [0.13, 0.16, 0.16])], indexing="ij"), -1)
    h, dark = features(q)
    off = np.full(h.shape, 9.0, np.float32)
    pieces = [(0, shell([robe, cloth, skin, hair, wood, sash])), (0, shell([off, off, h, dark, off, off], flo, fine))]
    pieces += [(i + 1, shell(fields)) for i, fields in enumerate(limbs)]
    V, F, P, L, n = [], [], [], [], 0
    for limb, (v, faces, part) in pieces:
        V.append(v), F.append(faces + n), P.append(part), L.append(np.full(len(v), limb))
        n += len(v)
    return (np.concatenate(V) * s, np.concatenate(F), np.concatenate(P).astype(np.int32), np.concatenate(L).astype(np.int32),
            np.array(joints) * s)


# head: how much larger the head is than a scaled-down adult's. film.py shortens the legs to keep the height.
FAMILY = {"father": dict(seed=99, staff=True, height=1.80, veil="short", band=True, shoulders=1.07, hemline=0.25),
          "mother": dict(seed=61, beard=False, height=1.64),
          "son": dict(seed=62, beard=False, height=1.30, veil="none", hemline=0.40, head=1.22, shoulders=0.90),
          "daughter": dict(seed=63, beard=False, height=1.02, head=1.42, shoulders=0.88)}


def build(store):
    out = {}
    for name, kw in FAMILY.items():
        kw = {k: v for k, v in kw.items() if k != "head"}
        made = person(kind="stand", cell=0.012, **kw)
        out.update({f"{name}_{k}": a.astype(t) for k, a, t in zip("vfplj", made, (np.float32, np.int32, np.int8, np.int8, np.float32))})
    np.savez_compressed(store, **out)


if __name__ == "__main__":
    build(Path(__file__).parent / "family.npz")
