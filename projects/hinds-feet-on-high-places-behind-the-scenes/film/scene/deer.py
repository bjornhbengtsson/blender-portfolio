"""The buck: a mule deer in summer velvet, sculpted as a distance field, with a neck that bends like a rod and a real coat.

Forward is +y, up is +z, metres, life size. pose() gives vertices; Coat grows hair on them.
part: 0 coat, 2 hoof, 3 eye, 4 antler, 5 nose, 6 ear inside. `python deer.py` sculpts deer.npz again (needs scikit-image)."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from flightkit.fauna import _ball, _cap, _ell, _shell, _smin  # noqa: E402

STORE = Path(__file__).with_name("deer.npz")
A, B = np.array([0, .42, .88]), np.array([0, .68, 1.30])            # root of the neck, poll
AX = (B - A) / np.linalg.norm(B - A)
LEN = np.linalg.norm(B - A)
LEGS = [  # side, front, stride offset
    (-1, 1, .05), (1, 1, -.05), (-1, 0, -.09), (1, 0, .05)]


def body(p):
    d = _ell(p, (0, .28, .77), (.150, .27, .205))
    d = _smin(d, _ell(p, (0, -.02, .785), (.150, .38, .170)), .08)
    d = _smin(d, _ell(p, (0, -.36, .825), (.138, .23, .178)), .09)
    d = _smin(d, _ell(p, (0, .24, .93), (.055, .16, .055)), .07)
    d = _smin(d, _cap(p, (0, .34, .82), A + AX * .1, .15, .115), .10)
    d = _smin(d, _cap(p, A, B - AX * .02, .112, .064), .06)
    d = _smin(d, _cap(p, (0, .50, .84), (0, .72, 1.22), .055, .045), .05)
    d = _smin(d, _cap(p, (0, -.555, .90), (0, -.60, .73), .024, .012), .02)                  # tail
    hoof = np.full(d.shape, 1., np.float32)
    for s, front, dy in LEGS:
        d = _smin(d, _ell(p, (.085 * s, .29 if front else -.36, .73), (.066, .13 if front else .165, .20)), .05)
        if front:
            top, mid, fet, toe = (.095, .29, .66), (.085, .31 + dy * .6, .405), (.082, .30 + dy, .115), (.082, .335 + dy, .045)
            r = (.062, .029, .0185, .023)
        else:
            top, mid, fet, toe = (.095, -.33, .66), (.085, -.525 + dy * .6, .44), (.082, -.475 + dy, .115), (.082, -.435 + dy, .045)
            r = (.088, .031, .0195, .023)
        S = lambda q: (q[0] * s, q[1], q[2])  # noqa: E731
        if not front:
            knee = (.092, -.255, .645)
            leg = _smin(_cap(p, S(top), S(knee), .10, .066), _cap(p, S(knee), S(mid), .066, r[1]), .07)
        else:
            leg = _cap(p, S(top), S(mid), r[0], r[1])
        leg = _smin(leg, _cap(p, S(mid), S(fet), r[1] * .92, r[2]), .015)
        leg = _smin(leg, _ball(p, S(fet), .0245), .012)
        leg = _smin(leg, _cap(p, S(fet), S(toe), .020, .023), .01)
        d = _smin(d, leg, .035)
        h = np.full(d.shape, 1., np.float32)
        for t in (-1, 1):                                                                          # two toes, close at the tip
            c = _cap(p, S((toe[0] + .0135 * t, toe[1] - .012, .036)), S((toe[0] + .0085 * t, toe[1] + .040, .010)), .0185, .0095)
            c = _smin(c, _cap(p, S((toe[0] + .0125 * t, toe[1] - .022, .012)), S((toe[0] + .0085 * t, toe[1] + .034, .010)), .0145, .0095), .008)
            h = np.minimum(h, np.maximum(c, .0022 - (p[..., 0] - toe[0] * s) * s * t))
            h = np.minimum(h, _ell(p, S((toe[0] + .013 * t, fet[1] - .026, .088)), (.0075, .009, .014)))   # dew claws
        h = np.maximum(h, -p[..., 2])
        hoof = np.minimum(hoof, h)
    return {0: d, 2: hoof}


def tine(p, pts, rad):
    """A smooth tube through pts."""
    from scipy.interpolate import CubicSpline
    k = np.arange(len(pts))
    u = np.linspace(0, k[-1], 6 * k[-1] + 1)
    q, r = CubicSpline(k, pts)(u), np.interp(u, k, rad) * (1 + .05 * np.sin(5 * u))
    d = np.full(p.shape[:-1], 1., np.float32)
    for a, b, ra, rb in zip(q, q[1:], r, r[1:]):
        d = np.minimum(d, _cap(p, a, b, ra, rb))
    return d


def head(p):
    d = _ell(p, (0, .735, 1.335), (.060, .095, .068))
    d = _smin(d, _cap(p, (0, .79, 1.325), (0, .945, 1.243), .047, .031), .035)
    d = _smin(d, _cap(p, (0, .74, 1.275), (0, .915, 1.205), .036, .021), .03)
    d = _smin(d, _cap(p, B - AX * .06, B + (0, .03, .0), .064, .058), .04)
    d = np.maximum(d, -_ell(p, (0, .955, 1.212), (.05, .05, .003)))                              # mouth
    nose = _smin(_ell(p, (0, .966, 1.253), (.025, .019, .017)), _ell(p, (0, .969, 1.236), (.012, .015, .016)), .008)
    d = _smin(d, _ell(p, (0, .925, 1.222), (.034, .046, .017)), .012)                              # upper lip
    d = _smin(d, _ell(p, (0, .915, 1.200), (.021, .036, .011)), .008)                              # chin
    d = _smin(d, _cap(p, (0, .80, 1.352), (0, .93, 1.274), .024, .016), .018)                      # bridge of the nose
    eye, ant = np.full(d.shape, 1., np.float32), np.full(d.shape, 1., np.float32)
    for s in (-1, 1):
        nose = np.maximum(nose, -_smin(_ell(p, (.0135 * s, .984, 1.250), (.0055, .012, .0050)), _ell(p, (.0215 * s, .974, 1.254), (.0050, .012, .0035)), .003))
        d = _smin(d, _cap(p, (.030 * s, .72, 1.288), (.026 * s, .85, 1.242), .024, .013), .02)      # line of the jaw
        d = _smin(d, _ell(p, (.045 * s, .796, 1.373), (.015, .030, .008)), .012)                 # brow
        c = np.array([.0455 * s, .812, 1.350], np.float32)                                         # lids, open as an almond, out and a little forward
        q = p - c
        o, e = np.array([.80 * s, .60, .02]), np.array([-.60 * s, .80, 0.])
        ahead, along = q @ o, q @ e
        high = q[..., 2] - .16 * along
        gap = np.maximum(np.abs(high) - .0128 * np.clip(1 - (along / .0225) ** 2, -1, 1), .003 - ahead)
        d = _smin(d, np.maximum(_ball(p, c, .0238), -gap * 0 - _ball(p, c, .0200)), .005)
        d = np.maximum(d, -np.maximum(gap, _ball(p, c, .034)))
        d = np.maximum(d, -_ell(p, (.047 * s, .840, 1.332), (.005, .011, .0028)))                  # tear line
        d = _smin(d, _ell(p, (.042 * s, .77, 1.30), (.022, .05, .03)), .02)                      # cheek
        eye = np.minimum(eye, _ball(p, (.0455 * s, .812, 1.350), .0212))
        beam = np.array([(.030, .715, 1.385), (.048, .700, 1.43), (.100, .672, 1.478), (.170, .660, 1.530), (.225, .682, 1.600),
                         (.235, .715, 1.680), (.212, .748, 1.745)]) * (s, 1, 1)
        rad = (.024, .021, .020, .021, .0195, .018, .0165)
        ant = np.minimum(ant, tine(p, beam, rad))
        fork = np.array([(.165, .662, 1.525), (.150, .705, 1.60), (.118, .735, 1.665)]) * (s, 1, 1)
        ant = _smin(ant, tine(p, fork, (.0175, .0165, .0155)), .012)
    return {0: d, 3: eye, 4: ant, 5: nose}


def ears():
    """Two cupped leaves, long as a mule's."""
    nu, nw = 22, 13
    u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nw), indexing="ij")
    wide = .056 * np.sin(np.pi * np.clip(u * .93 + .07, 0, 1) ** .72) ** .8 + .006
    V, F, P, n = [], [], [], 0
    for s in (-1, 1):
        root, tip = np.array([.050, .690, 1.375]), np.array([.262, .640, 1.462])
        ax = tip - root
        L = np.linalg.norm(ax)
        ax /= L
        face = np.array([.10, 1, .05])                                                            # the way the cup opens
        face -= face @ ax * ax
        face /= np.linalg.norm(face)
        side = np.cross(ax, face)
        for inside in (0, 1):
            cup = -.034 * np.sin(np.pi * np.clip(u + .1, 0, 1)) * (1 - w ** 2) + (.002 if inside else -.002)
            v = root + ax * (u * L)[..., None] + side * (w * wide)[..., None] + face * cup[..., None]
            i = np.arange(nu * nw).reshape(nu, nw) + n
            q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
            f = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
            if (s > 0) == bool(inside):
                f = f[:, ::-1]
            V.append(v.reshape(-1, 3) * (s, 1, 1)), F.append(f), P.append(np.full(nu * nw, 6 if inside else 0))
            n += nu * nw
    return np.concatenate(V), np.concatenate(F), np.concatenate(P)


def build():
    out = {}
    bv, bf, bp = _shell((-.22, -.68, -.01), (.22, .86, 1.36), .0062, body)
    hv, hf, hp = _shell((-.25, .56, 1.12), (.25, 1.01, 1.78), .0029, head)
    ev, ef, ep = ears()
    v = np.concatenate([bv, hv, ev])
    f = np.concatenate([bf, hf + len(bv), ef + len(bv) + len(hv)])
    g = np.r_[np.zeros(len(bv)), np.ones(len(hv)), np.full(len(ev), 2)].astype(np.int32)
    out = dict(v=v.astype(np.float32), f=f.astype(np.int32), part=np.r_[bp, hp, ep].astype(np.int32), group=g)
    t = out["v"][out["f"]]
    for k in range(3):                                                                             # every shell faces out
        if k < 2 and (np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])) * (g[f[:, 0]] == k)).sum() < 0:
            out["f"][g[f[:, 0]] == k] = out["f"][g[f[:, 0]] == k][:, ::-1]
    np.savez_compressed(STORE, **out)
    print({k: a.shape for k, a in out.items()})


def _step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def paint(v, part, group):
    x, y, z = v.T
    c = np.empty((len(v), 3), np.float32)
    c[:] = (.30, .162, .084)                                                                       # summer cinnamon

    def mix(w, col):
        c[:] = c * (1 - w[:, None]) + np.array(col) * w[:, None]
    b = group == 0
    white = (.74, .62, .48)
    mix(b * _step(z, .86, 1.0) * _step(-y, -.45, .3) * .35, (.22, .10, .045))                      # darker along the back
    mix(b * _step(-z, -.70, -.62) * (np.abs(x) < .1) * (np.abs(y) < .32), white)                   # belly
    mix(b * _step(-y, .46, .52) * _step(z, .60, .68) * _step(-np.abs(x), -.115, -.085), white)     # rump patch
    mix(b * _step(-y, .575, .585) * _step(-z, -.80, -.77) * (np.abs(x) < .035), (.02, .014, .01))  # tail tip
    mix(b * (z < .5) * _step(.075 - np.abs(x), -.004, .006), (.60, .42, .26))                      # inside of the legs
    along = (v - A) @ AX / LEN
    front = (v - A - along[:, None] * LEN * AX) @ np.cross((1, 0, 0), AX)
    mix(b * _step(along, .70, .85) * _step(-front, .02, .045) * .9, white)                         # throat
    h = group == 1
    mix(h * _step(y, .90, .935) * .85, white)                                                      # muzzle
    mix(h * _step(-z, -1.225, -1.205) * .8, white)                                                 # chin
    mix(h * _step(z - 1.352 + .55 * (y - .80), -.004, .014) * _step(-np.abs(x), -.044, -.030) * _step(y, .70, .74) * _step(-y, -.89, -.85) * .85, (.065, .032, .018))  # brow
    r = np.sqrt((np.abs(x) - .0455) ** 2 + (y - .812) ** 2 + (z - 1.349) ** 2)
    mix(h * _step(-r, -.040, -.026) * .22, white)
    mix(h * _step(-r, -.0285, -.0235), (.022, .014, .010))                                          # the dark rim of the lids
    c[part == 2] = (.03, .024, .02)
    c[part == 3] = (.012, .007, .004)
    c[part == 4] = (.27, .165, .095)
    c[part == 5] = (.018, .014, .012)
    c[part == 6] = (.36, .25, .17)
    return c


def _rot(yaw, pitch):
    """Rotation matrices: lift by pitch about x, then turn by yaw about z (positive to the animal's left)."""
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    o, i = np.zeros_like(cy), np.ones_like(cy)
    z = np.stack([np.stack([cy, -sy, o], -1), np.stack([sy, cy, o], -1), np.stack([o, o, i], -1)], -2)
    x = np.stack([np.stack([i, o, o], -1), np.stack([o, cp, -sp], -1), np.stack([o, sp, cp], -1)], -2)
    return z @ x


class Deer:
    def __init__(self):
        if not STORE.exists():
            build()
        d = np.load(STORE)
        self.v, self.f, self.part, self.group = d["v"].astype(np.float64), d["f"], d["part"], d["group"]
        self.color = paint(self.v, self.part, self.group)
        s = np.clip((self.v - A) @ AX / LEN, 0, 1)
        s[self.group > 0] = 1
        self.s = s

    def pose(self, neck=0., look=0., nod=0., roll=0., ears=(0., 0.), breath=0., tail=0.):
        """neck: lift of the neck in radians (0 alert, about -1.75 grazing). look: turn of the head, + to its left.
        nod: pitch of the head itself, + lifts the nose. ears: turn of the left and right ear. breath, tail: small."""
        n = 40
        u = np.linspace(0, 1, n + 1)
        blend = u * u * (3 - 2 * u)
        root = np.minimum(u / .22, 1.)                                          # the neck leaves the chest smoothly
        head = np.clip((u - .72) / .28, 0, 1)
        head = head * head * (3 - 2 * head)
        yaw = look * (.25 * u + .75 * blend)
        pitch = neck * root * (1 - head) + nod * head
        R = _rot(yaw, pitch)
        c = A + np.r_[np.zeros((1, 3)), np.cumsum((R[:-1] @ AX + R[1:] @ AX) / 2 * LEN / n, 0)]
        i = np.minimum((self.s * n).astype(int), n - 1)
        w = (self.s * n - i)[:, None]
        v = self.v.copy()
        if breath:
            m = (self.group == 0) & (v[:, 2] > .55) & (np.abs(v[:, 1]) < .4)
            v[m, 0] *= 1 + breath * .018 * np.cos(v[m, 1] * 3.6)
        for side, a in zip((-1, 1), ears):
            m = (self.group == 2) & (np.sign(v[:, 0]) == side)
            p = np.array([.050 * side, .690, 1.375])
            v[m] = p + (v[m] - p) @ _rot(np.array(a * 1.), np.array(0.)).T
        if tail:
            a, b = np.array([0, -.555, .90]), np.array([0, -.60, .73])         # the tail in body(), and nothing else: not the hocks
            t = np.clip((self.v - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
            away = np.linalg.norm(self.v - a - t[:, None] * (b - a), axis=1)
            v[:, 0] += (self.group == 0) * _step(-away, -.060, -.026) * tail * np.clip(.92 - v[:, 2], 0, 1) * .5
        rest = v - (A + self.s[:, None] * LEN * AX)
        a = c[i] + np.einsum("nij,nj->ni", R[i], rest)
        b = c[i + 1] + np.einsum("nij,nj->ni", R[i + 1], rest)
        return a * (1 - w) + b * w

    def eye(self, posed):
        return posed[self.part == 3].mean(0)


class Coat:
    """Short hair rooted on the triangles, so it follows any pose."""
    POINTS = 4

    def __init__(self, deer, count=90000, seed=3):
        self.d = deer
        v, f = deer.v, deer.f
        rng = np.random.default_rng(seed)
        part = deer.part[f].max(1)
        tri = v[f]
        area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
        dense = np.where(np.isin(part, (0, 4)), 1., 0.) * np.where(deer.group[f[:, 0]] == 0, 1., 3.0)
        dense[part == 6] = 1.6
        dense[part == 4] = 9.
        w = area * dense
        self.t = rng.choice(len(f), count, p=w / w.sum())
        r = np.sqrt(rng.random(count))
        q = rng.random(count)
        self.bary = np.stack([1 - r, r * (1 - q), r * q], 1)
        root = (tri[self.t] * self.bary[..., None]).sum(1)
        g, prt = deer.group[f[self.t, 0]], part[self.t]
        s = np.clip((root - A) @ AX / LEN, 0, 1)
        flow = np.tile((0, -1., -.35), (count, 1))
        neck = (g == 0) & (s > 0)
        flow[neck] = flow[neck] * (1 - s[neck, None]) + (-AX - (0, .25, 0)) * s[neck, None]
        leg = (g == 0) & (root[:, 2] < .60)
        flow[leg] = (0, -.15, -1)
        flow[(g == 1)] = (0, -1, .35)
        flow[prt == 4] = (0, 0, 1)
        flow[g == 2] = np.stack([np.sign(root[g == 2, 0]), 0 * root[g == 2, 0], .7 + 0 * root[g == 2, 0]], 1)
        nrm = self._frame(v)[self.t][..., 2]
        flow -= (flow * nrm).sum(1, keepdims=True) * nrm
        flow /= np.linalg.norm(flow, axis=1, keepdims=True) + 1e-9
        flow = flow + rng.normal(0, .16, flow.shape)
        L = np.full(count, .026)
        L[neck] = .030
        L[leg] = np.where(root[leg, 2] < .13, .007, .012)
        L[(g == 0) & (root[:, 1] < -.5) & (root[:, 2] > .6)] = .042
        L[g == 1] = .009 + .010 * _step(.80 - root[g == 1, 1], 0, .1)
        L[prt == 4] = .0030
        L[g == 2] = .008
        L[prt == 6] = .016
        h = g == 1
        eye = np.sqrt((np.abs(root[:, 0]) - .0455) ** 2 + (root[:, 1] - .812) ** 2 + (root[:, 2] - 1.349) ** 2)
        L[h & (eye < .036)] = .0035
        L[h & (root[:, 1] > .90)] = .0055
        L *= rng.uniform(.6, 1.2, count)
        L[h & (eye < .0275) & (root[:, 2] > 1.352) & (rng.random(count) < .35)] = .014             # lashes
        L[h & (root[:, 1] > .89) & (root[:, 2] < 1.245) & (rng.random(count) < .014)] = .050        # whiskers
        k = np.linspace(0, 1, self.POINTS)[None, :, None]
        lift = np.where(prt == 4, 1.4, .42)[:, None, None]
        off = L[:, None, None] * (flow[:, None] * k + nrm[:, None] * lift * (k - .45 * k ** 2))
        self.local = np.einsum("nji,nkj->nki", self._frame(v)[self.t], off)
        col = (deer.color[f[self.t]] * self.bary[..., None]).sum(1)
        self.color = np.clip(col * rng.uniform(.72, 1.25, (count, 1)), 0, 1)
        self.count = count

    def _frame(self, v):
        a, b, c = v[self.d.f[:, 0]], v[self.d.f[:, 1]], v[self.d.f[:, 2]]
        t = b - a
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
        n = np.cross(b - a, c - a)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        return np.stack([t, np.cross(n, t), n], -1)

    def at(self, posed):
        F = self._frame(posed)[self.t]
        root = (posed[self.d.f[self.t]] * self.bary[..., None]).sum(1)
        return root[:, None] + np.einsum("nij,nkj->nki", F, self.local)


if __name__ == "__main__":
    build()
