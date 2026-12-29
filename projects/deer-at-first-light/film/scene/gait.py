"""The buck's walk. Each hoof is planted at a place in the world and stays there until it lifts; the legs bend to reach.

The body moves by q, metres walked, so a pause in q is a pause in the walk. Everything is a function of q alone.
"""
from pathlib import Path

import numpy as np

import deer as D

STORE = Path(__file__).with_name("walk.npz")            # how the skin follows the legs; made once, so Blender needs no scipy
STRIDE, SWING = .74, .33
PHASE = (.02, .52, .77, .27)                             # front left, front right, hind left, hind right: a walk
# joints at rest, in the deer's own side view (y forward, z up): root, joints..., hoof
CHAIN = []
for side, front, dy in D.LEGS:
    CHAIN.append(np.array([(.29, .80), (.31 + dy * .6, .405), (.30 + dy, .115), (.355 + dy, .012)] if front else
                          [(-.30, .82), (-.255, .645), (-.525 + dy * .6, .44), (-.475 + dy, .115), (-.415 + dy, .012)]))


def _s(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _turn(a):
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


def _two(a, c, l1, l2, bend):
    """The joint between a and c. bend is +1 to push it forward, -1 back."""
    d = c - a
    r = np.linalg.norm(d)
    r1 = np.clip(r, abs(l1 - l2) + 1e-3, (l1 + l2) * .9995)
    c = a + d / r * r1
    k = (l1 ** 2 - l2 ** 2 + r1 ** 2) / (2 * r1)
    h = np.sqrt(max(l1 ** 2 - k ** 2, 0))
    u = d / r
    n = np.array([-u[1], u[0]])                          # a is above c: this points forward (+y)
    return a + u * k + n * h * bend, c


class Walk:
    """path(q) gives (x, y, heading) of the body; floor(x, y) the height a hoof lands on. q = 0 is where he stands at last."""

    def __init__(self, deer, path, floor):
        self.d, self.path, self.floor, self.cache = deer, path, floor, {}
        self.legs = []
        d = np.load(STORE) if STORE.exists() else {"n": -1}
        if d["n"] != len(deer.v):
            self._bind(deer)
            d = np.load(STORE)
        for k, (side, front, dy) in enumerate(D.LEGS):
            i = d[f"i{k}"]
            self.legs.append((i, deer.v[i][:, 1:], d[f"own{k}"].astype(float), d[f"w{k}"].astype(float), CHAIN[k],
                              np.linalg.norm(np.diff(CHAIN[k], axis=0), axis=1), side, front))

    @staticmethod
    def _bind(deer):
        """Weights of every skin point to the bones of each leg. Needs scipy."""
        from scipy.sparse import coo_matrix, diags
        from scipy.spatial import cKDTree
        v, out = deer.v, {"n": len(deer.v)}
        e = np.r_[deer.f[:, [0, 1]], deer.f[:, [1, 2]], deer.f[:, [2, 0]]]
        near_by = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(v), len(v))).tocsr()
        close = cKDTree(v).query(v, 20)[1]
        near_by = diags(1 / np.maximum(near_by.sum(1).A1, 1)) @ near_by
        for k, (side, front, dy) in enumerate(D.LEGS):
            C = CHAIN[k]
            near = (deer.group == 0) & (v[:, 0] * side > -.005) & ((v[:, 1] > .02) if front else (v[:, 1] < -.05)) & (v[:, 2] < .92)
            i = np.flatnonzero(near)
            p = v[i][:, 1:]
            seg, arc, best = np.diff(C, axis=0), np.zeros(len(i)), np.full(len(i), 9.)
            ln = np.linalg.norm(seg, axis=1)
            run = np.r_[0, np.cumsum(ln)]
            for j in range(len(seg)):
                t = np.clip(((p - C[j]) @ seg[j]) / ln[j] ** 2, 0, 1)
                e = np.linalg.norm(p - C[j] - t[:, None] * seg[j], axis=1)
                m = e < best
                best[m], arc[m] = e[m], (run[j] + t * ln[j])[m]
            if front:
                own = _s(-p[:, 1], -.80, -.60) * np.maximum(_s(-best, -.17, -.08), _s(-p[:, 1], -.66, -.57))
            else:
                own = _s(-p[:, 1], -.90, -.66) * np.maximum(_s(-best, -.22, -.11), _s(-p[:, 1], -.68, -.58))
            own *= np.maximum(_s(np.abs(v[i, 0]), .0, .045), _s(-p[:, 1], -.62, -.54))
            keep = own > 0
            i, p, arc, own = i[keep], p[keep], arc[keep], own[keep]
            W = np.zeros((len(i), len(seg)))
            left = np.ones(len(i))
            for j in range(len(seg) - 1):                # soft at the joints
                r = .022 if run[j + 1] > run[-1] - .14 else .045
                go = _s(arc, run[j + 1] - r, run[j + 1] + r)
                W[:, j], left = left * (1 - go), left * go
            W[:, -1] = left
            full = np.zeros((len(v), W.shape[1]))         # weights spread over the skin, so nothing tears
            full[i] = own[:, None] * W
            for _ in range(28):
                full = .5 * full + .5 * (near_by @ full)
            full = full[close].mean(1)
            own = full.sum(1)
            i = np.flatnonzero(own > 1e-3)
            out |= {f"i{k}": i.astype(np.int32), f"own{k}": own[i].astype(np.float32), f"w{k}": (full[i] / own[i, None]).astype(np.float32)}
        np.savez_compressed(STORE, **out)

    def _spot(self, k, n):
        """Where hoof k stands during its nth stance: x, y, height, heading."""
        if (k, n) not in self.cache:
            q = min((n + (1 - SWING) / 2 - PHASE[k]) * STRIDE, 0.)
            x, y, h = self.path(q)
            side, front, _ = D.LEGS[k]
            a, b = .082 * side, CHAIN[k][-1][0]
            wx, wy = x + a * np.cos(h) - b * np.sin(h), y + a * np.sin(h) + b * np.cos(h)
            self.cache[k, n] = np.array([wx, wy, self.floor(wx, wy)])
        return self.cache[k, n]

    def hoof(self, k, q):
        """World place of the hoof tip, its lift off the ground, and its pitch (positive: heel up)."""
        c = q / STRIDE + PHASE[k]
        n = int(np.floor(c))
        f = c - n
        a = self._spot(k, n)
        b = self._spot(k, n + 1)
        far = min(np.linalg.norm(b[:2] - a[:2]) / STRIDE, 1.)
        roll = .55 * far * _s(f, .42, 1 - SWING)
        if f < 1 - SWING:
            return a, 0., roll
        g = (f - 1 + SWING) / SWING
        e = g * g * (3 - 2 * g)
        climb = max(b[2] - a[2], 0)
        up = far * (.115 + .5 * climb) * np.sin(np.pi * g ** .85) + climb * (_s(g, .0, .5) - e)
        return a + (b - a) * e, up, roll * (1 - _s(g, .45, .95)) + .55 * far * np.sin(np.pi * g) * (1 - g)

    def frame(self, q):
        """Body place, heading and pitch, riding on the hooves."""
        s = -np.logaddexp(0, -q / .10) * .10 if q < 1.5 else 0.        # he slows into the last place
        x, y, h = self.path(s)
        z = [self.hoof(k, q)[0][2] for k in range(4)]
        front, hind = (z[0] + z[1]) / 2, (z[2] + z[3]) / 2
        pitch = .75 * np.arctan2(front - hind, .80)
        moving = _s(-s, .05, .5)
        z = (front + hind) / 2 - .012 * moving + .010 * moving * np.cos(4 * np.pi * (q / STRIDE + .1))
        return np.array([x, y, z]), h, pitch

    def apply(self, v, q):
        """v: posed vertices in the deer's own space. Returns world vertices."""
        at, h, pitch = self.frame(q)
        P, ch, sh = _turn(pitch), np.cos(h), np.sin(h)
        mid = np.array([0., .60])                                       # he tilts about the middle of his body
        v = v.copy()
        for k, (i, p, own, W, C, ln, side, front) in enumerate(self.legs):
            w, up, roll = self.hoof(k, q)
            dx, dy = w[0] - at[0], w[1] - at[1]
            lx, ly = dx * ch + dy * sh, -dx * sh + dy * ch
            tip = (np.array([ly, w[2] + up - at[2] + .012]) - mid) @ P + mid        # into the tilted body
            J = [C[0].copy()]
            slide = tip[0] - C[-1][0]
            J[0] += (slide * (.50 if front else .28), 0)
            foot = -roll - pitch
            fet = tip + _turn(foot) @ (C[-2] - C[-1])
            if not front:
                a = slide * .55
                J.append(J[0] + _turn(a) @ (C[1] - C[0]))
            l1, l2 = ln[-3], ln[-2]
            m, fet = _two(J[-1], fet, l1, l2, 1 if front else -1)
            J += [m, fet, fet + _turn(foot) @ (C[-1] - C[-2])]
            out = np.zeros_like(p)
            for j in range(len(ln)):
                d0, d1 = C[j + 1] - C[j], J[j + 1] - J[j]
                a = np.arctan2(d1[1], d1[0]) - np.arctan2(d0[1], d0[0])
                out += W[:, j:j + 1] * ((p - C[j]) @ _turn(a).T + J[j])
            v[i, 1:] += own[:, None] * (out - p)
            v[i, 0] += own * (lx - .082 * side) * np.clip((.80 - p[:, 1]) / .75, 0, 1)
        yz = (v[:, 1:] - mid) @ P.T + mid
        x = v[:, 0]
        return np.c_[at[0] + x * ch - yz[:, 0] * sh, at[1] + x * sh + yz[:, 0] * ch, at[2] + yz[:, 1]]
