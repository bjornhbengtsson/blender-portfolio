"""Something small and alive for the opening: a butterfly, an ant or a snail. Metres, a little over life size, forward is +y.

    move = make("butterfly", ...)      builds it and returns move(t); nothing remembers the frame before
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import blend as K
import flora as P
from flightkit.curves import Keys, ramp


def _ball(c, r, n=24, m=16):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n), np.linspace(0, np.pi, m), indexing="ij")
    v = np.stack([np.sin(b) * np.cos(a), np.cos(b), np.sin(b) * np.sin(a)], -1).reshape(-1, 3) * r + c
    i = np.arange(n * m).reshape(n, m)
    return v, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)


def _smooth(points, n):
    """A closed or open curve through points: Catmull-Rom."""
    p = np.asarray(points, float)
    p = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]
    t = np.linspace(0, len(p) - 3 - 1e-9, n)
    i, f = t.astype(int), (t % 1)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def _frame(at, yaw, pitch=0., roll=0.):
    return Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(roll, 4, "Y")


# ---- a fritillary: orange above, straw and silver beneath
FORE = [(0, .55), (1.0, 1.45), (2.2, 2.25), (3.0, 2.45), (3.35, 2.15), (3.15, 1.35), (2.85, .65), (2.55, .10), (1.3, .02), (0, .12)]
HIND = [(0, .20), (1.1, .25), (2.2, .10), (2.75, -.55), (2.70, -1.25), (2.20, -1.95), (1.45, -2.25), (.80, -1.85), (.30, -.95), (0, -.30)]


def _wing(outline, below, rng):
    n, m = 190, 64
    edge = _smooth(outline, n) * .01
    q = np.linspace(0, 1, n)
    edge = edge * (1 + .012 * np.sin(q * 2 * np.pi * 9))[:, None]
    s = np.linspace(0, 1, m)
    root = np.array([0., .0030 if outline is FORE else -.0002])
    xy = root + (edge - root)[:, None] * s[None, :, None]
    Q, S = np.meshgrid(q, s, indexing="ij")
    cell = (Q * 8.6 + .15) % 1
    vein = np.abs(cell - .5) > .5 - .035 / np.maximum(S, .25)
    mid = np.exp(-((cell - .5) / .20) ** 2)
    if below:
        c = np.array([.60, .36, .13]) * (1 - .35 * (S < .35))[..., None]
        if outline is HIND:
            c = np.where((mid > .35)[..., None] & (((S > .84) & (S < .95)) | ((S > .52) & (S < .66)) | ((S > .24) & (S < .33)))[..., None], [.86, .84, .74], c * (.85, .72, .62))
        else:
            c = np.where(((mid > .5) & (np.abs(S - .76) < .028))[..., None], [.05, .03, .02], c)
        c = np.where(vein[..., None], c * .55, c)
        c = np.where((S > .965)[..., None], [.22, .12, .05], c)
    else:
        c = np.array([.68, .205, .022]) * (.45 + .55 * np.clip(S / .35, 0, 1))[..., None]
        zig = np.abs(S - .50 - .035 * np.sin(Q * 54)) < .022
        spots = (mid > .55) & (np.abs(S - .78) < .032)
        c = np.where((vein | zig | spots | ((np.abs(S - .30) < .018) & (mid > .2)))[..., None], [.022, .012, .007], c)
        c = np.where((S > .90)[..., None], [.030, .016, .008], c)
        c = np.where(((mid > .55) & (S > .915) & (S < .955))[..., None], [.70, .30, .06], c)
    c = c * (1 + .10 * rng.normal(size=c.shape[:2]))[..., None]
    z = .0009 * np.sin(cell * np.pi) * S + .0016 * np.sin(S * np.pi) + (-.00016 if below else .00016)
    v = np.concatenate([xy, z[..., None]], -1).reshape(-1, 3)
    i = np.arange(n * m).reshape(n, m)
    return v, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), np.clip(c, 0, 1).reshape(-1, 3)


def butterfly(air, perch, path, T, size=1.15):
    """perch: where it sits. path: where it goes, as (seconds, place) after it leaves. T: (light arrives, takes off)."""
    rng = np.random.default_rng(4)
    scales, fuzz = air.through(K.leafy("wing scales", .30, .55, 0)), air.through(K.leafy("butterfly fur", .1, .7, 0))
    wings = []
    for side in (1, -1):
        V, F, C, n = [], [], [], 0
        for lift, (outline, below) in enumerate(((HIND, True), (HIND, False), (FORE, True), (FORE, False))):
            v, f, c = _wing(outline, below, rng)
            v = v * (side, 1, 1) + (0, 0, .0005 * (lift > 1))
            V.append(v), F.append(f + n), C.append(c)
            n += len(v)
        wings.append(K.mesh(f"wing {side}", np.concatenate(V), np.concatenate(F), np.concatenate(C), scales, True))
    V, F, C, n = [], [], [], 0

    def add(v, f, c):
        nonlocal n
        V.append(v), F.append(f + n), C.append(np.broadcast_to(np.asarray(c, float), (len(v), 3)))
        n += len(v)
    for c, r, col in (((0, .0035, 0), (.0024, .0050, .0025), (.17, .085, .028)), ((0, -.0085, -.0006), (.0016, .0095, .0017), (.24, .12, .045)),
                      ((0, .0098, .0002), (.0016, .0017, .0016), (.13, .07, .03)), ((.0013, .0104, .0005), (.0009, .0010, .0010), (.02, .012, .008)), ((-.0013, .0104, .0005), (.0009, .0010, .0010), (.02, .012, .008))):
        add(*_ball(np.array(c), np.array(r)), col)
    for s in (-1, 1):
        t = np.linspace(0, 1, 16)
        a = np.array([.0005 * s, .0112, .0010]) + np.stack([s * .0085 * t, .0150 * t, .0060 * t - .003 * t ** 2], 1)
        add(*P._tube(a, .00014 + .00036 * np.clip((t - .86) / .1, 0, 1), 6), (.05, .03, .02))
        for y0, y1 in ((.0065, .0110), (.0040, .0020), (.0015, -.0060)):
            t = np.array([0, .5, 1.])[:, None]
            leg = np.array([.0012 * s, y0, -.0015]) * (1 - t) + np.array([.0048 * s, y1, -.0092]) * t + np.array([.0022 * s, 0, .0018]) * np.sin(t * np.pi)
            add(*P._tube(leg, np.array([.0003, .00022, .00014]), 5), (.22, .12, .05))
    v = np.concatenate(V)
    body = K.mesh("butterfly", v, np.concatenate(F), np.concatenate(C), fuzz, True)
    pick = rng.choice(len(_ball(0., 1.)[0]) * 3, 1500)
    out = v[pick] - np.where(pick[:, None] < 384, [[0, .0035, 0]], np.where(pick[:, None] < 768, [[0, -.0085, -.0006]], [[0, .0098, .0002]]))
    out = P._n(out + rng.normal(0, .0006, out.shape)) * .6 + (0, -.8, 0)
    hair = v[pick][:, None] + out[:, None] * np.linspace(0, .0021, 4)[None, :, None]
    fur = K.hair("butterfly fur", hair, np.tile((.34, .18, .065), (1500, 1)) * rng.uniform(.6, 1.4, (1500, 1)), .00010, fuzz)
    warm, leave = T
    fly = Keys([(leave, tuple(perch))] + list(path))
    ahead = lambda t: np.array(fly(t + .12)) - np.array(fly(t - .02))  # noqa: E731
    sit = -1.15

    def move(t):
        go = ramp(t, leave, leave + .35)
        p = np.array(fly(t)) + (0, 0, .0092 * size)
        d = ahead(max(t, leave + .02))
        yaw = math.atan2(-d[0], d[1])
        yaw = sit + go * (yaw - sit)
        beat = math.sin(2 * math.pi * 8.5 * (t - leave) + 1.2)
        # shut in the cold; at the first light a shiver, then they open, close a little, and open to the sun
        basking = ramp(t, warm, warm + 1.1) * (1 - .55 * ramp(t, warm + 1.15, warm + 1.7) * (1 - ramp(t, warm + 1.75, warm + 2.4)))
        shiver = .035 * math.sin(2 * math.pi * 14 * t) * math.exp(-((t - warm + .25) / .22) ** 2)
        up = math.radians(86) - math.radians(74) * basking + shiver + .02 * math.sin(1.1 * t)
        up = up * (1 - go) + go * (math.radians(28) + math.radians(52) * beat)
        if t > leave:
            p = p + go * np.array([.020 * math.sin(5.1 * t), .0, .030 * math.sin(6.3 * t) - .010 * beat])
        m = _frame(p, yaw, .10 + go * .30, go * .25 * math.sin(3.3 * t)) @ Matrix.Scale(size, 4)
        body.matrix_world = fur.matrix_world = m
        for w, s in zip(wings, (1, -1)):
            w.matrix_world = m @ Matrix.Translation((.0010 * s, .001, .0015)) @ Matrix.Rotation(-up * s, 4, "Y")
    return move


# ---- a wood ant with a bit of leaf
def ant(air, way, floor, start=-2.3, speed=.0215, size=1.35):
    """way(d): the place, d metres along. floor(x, y): height."""
    shell = air.through(K.leafy("ant", 0, .28, 0))
    leaf = air.through(K.leafy("ant leaf", .45, .5, 0))
    rng = np.random.default_rng(2)
    red, black = np.array([.20, .050, .018]), np.array([.020, .013, .010])
    parts = [(_ball(np.array((0, -.0044, .0034)), np.array((.00185, .0027, .0018))), black), (_ball(np.array((0, -.0015, .0033)), np.array((.0004, .0005, .0008))), red),
             (_ball(np.array((0, .0008, .0034)), np.array((.00095, .0021, .0010))), red), (_ball(np.array((0, .0040, .0036)), np.array((.00145, .0016, .0011))), red * .8),
             (_ball(np.array((.0011, .0043, .0041)), np.array((.0003, .0004, .0003)), 10, 8), black), (_ball(np.array((-.0011, .0043, .0041)), np.array((.0003, .0004, .0003)), 10, 8), black)]
    V, F, C, n = [], [], [], 0
    for (v, f), c in parts:
        V.append(v), F.append(f + n), C.append(np.tile(c, (len(v), 1)))
        n += len(v)
    fixed = np.concatenate(V)
    limbs = []                                                             # six legs, two feelers, two jaws: bent tubes, made again each frame
    for s in (-1, 1):
        for k, y in enumerate((.0020, .0006, -.0007)):
            limbs.append(("leg", s, k, y))
        limbs += [("feeler", s, 0, 0), ("jaw", s, 0, 0)]

    def tube(kind, s, k, y, walked):
        if kind == "leg":
            stride = .0052
            phase = (walked / size / stride + (.5 if (k + (s > 0)) % 2 else 0)) % 1
            sweep, high = (.25 - phase, 0.) if phase < .5 else (-.25 + (phase - .5), math.sin((phase - .5) * 2 * math.pi) * .0013)
            hip = np.array([.0008 * s, y, .0030])
            foot = np.array([(.0052, .0062, .0056)[k] * s, y + (.0042, -.0004, -.0052)[k] + sweep * stride, .0001 + high])
            knee = hip * .45 + foot * .55 + (0, 0, .0036 + high * .5)
            pts, r = _smooth([hip, hip * .7 + knee * .3 + (0, 0, .0008), knee, knee * .35 + foot * .65 + (.0003 * s, 0, -.0002), foot], 14), np.interp(np.linspace(0, 1, 14), [0, .4, .5, 1], [.00030, .00026, .00020, .00009])
        elif kind == "feeler":
            w = .0011 * math.sin(walked * 900 + s)
            pts, r = _smooth([(.0007 * s, .0053, .0042), (.0022 * s, .0066, .0056), (.0022 * s + w, .0092, .0042 + .4 * w)], 14), np.full(14, .00012)
        else:
            pts, r = _smooth([(.0007 * s, .0053, .0033), (.0011 * s, .0063, .0033), (.0002 * s, .0070, .0034)], 14), np.linspace(.00030, .00010, 14)
        return P._tube(pts, r, 6)
    for l in limbs:
        v, f = tube(*l, 0.)
        F.append(f + n), C.append(np.tile(black if l[0] == "jaw" else red * .55, (len(v), 1)))
        n += len(v)
    everything = lambda d: np.concatenate([fixed] + [tube(*l, d)[0] for l in limbs])  # noqa: E731
    body = K.mesh("ant", everything(0.), np.concatenate(F), np.concatenate(C), shell, True)
    # the leaf: torn along one side, veined, held up over the back
    u, w = np.meshgrid(np.linspace(0, 1, 60), np.linspace(-1, 1, 31), indexing="ij")
    half = .0068 * np.sin(np.pi * u ** .8) ** .75 * np.where(w > 0, np.where(np.abs(u - .55) < .12, .62, 1.), 1.)
    x, y = w * half, .0225 * u
    vein = (np.abs(w) < .05) | (np.abs((u * 9 - np.abs(w) * 1.3) % 1 - .5) < .07)
    z = .0030 * w ** 2 + .0018 * np.sin(u * 5) + .0004 * vein
    c = np.where(vein[..., None], [.62, .40, .12], [.60, .27, .035]) * (.75 + .5 * rng.random(u.shape) ** 2)[..., None]
    i = np.arange(u.size).reshape(u.shape)
    load = K.mesh("ant's leaf", np.stack([x, y, z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), c.reshape(-1, 3), leaf, True)

    def move(t):
        d = max((t - start) * speed, 0.) + .0016 * math.sin(2.1 * t)        # it hurries and checks
        p, q = np.array(way(d)), np.array(way(d + .008))
        z0, z1 = floor(*p), floor(*q)
        K.move(body, everything(d))
        m = _frame((*p, z0), math.atan2(-(q - p)[0], (q - p)[1]), math.atan2(z1 - z0, .008), .0) @ Matrix.Scale(size, 4)
        body.matrix_world = m
        load.matrix_world = m @ Matrix.Translation((0, .0066, .0036)) @ Matrix.Rotation(math.pi - 1.0 + .05 * math.sin(9 * t), 4, "X") @ Matrix.Rotation(.95 + .10 * math.sin(6.5 * t), 4, "Y")
    return move


# ---- a snail, shut in its shell until the light comes
def snail(air, perch, yaw, T, size=1.25):
    rng = np.random.default_rng(6)
    gloss, wet = air.through(K.leafy("snail shell", 0, .22, 0)), air.through(K.leafy("snail skin", .18, .30, 0))
    turns, n, m = 3.6, 420, 40
    a = np.linspace(0, turns * 2 * np.pi, n)
    grow = 2.05 ** (a / (2 * np.pi) - turns)
    R, r = .0082 * grow, .0074 * grow
    b = np.linspace(0, 2 * np.pi, m)
    A_, B_ = np.meshgrid(np.arange(n), b, indexing="ij")
    out = R[:, None] + r[:, None] * np.cos(B_)
    turn = a[:, None] - turns * 2 * np.pi + .55
    ridge = 1 + .004 * np.sin(a * 46)[:, None] + .003 * np.sin(a * 131)[:, None]
    v = np.stack([(.0100 * (1 - grow))[:, None] + r[:, None] * np.sin(B_) * 1.05, out * np.cos(turn) * ridge, out * np.sin(-turn) * ridge], -1).reshape(-1, 3)
    band = .5 + .5 * np.tanh(9 * (np.sin(B_ * 2 + .6) - .35))
    streak = .5 + .5 * np.sin(a * 9 + 2.5 * np.sin(a * 2.3))[:, None] * np.ones(m)
    c = np.array([.56, .33, .125]) * (1 - band[..., None]) + np.array([.115, .045, .016]) * band[..., None]
    c = c * (.68 + .5 * streak[..., None]) * (1 + .07 * np.sin(a * 46)[:, None, None] + .05 * np.sin(a * 131)[:, None, None])
    i = np.arange(n * m).reshape(n, m)
    f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    shell = K.mesh("snail shell", v + (0, -.002, .0165), f, np.clip(c, 0, 1).reshape(-1, 3), gloss, True)
    # dew: small lenses of clear water sitting on it
    glass = bpy.data.materials.new("dew")
    glass.use_nodes = True
    p = next(x for x in glass.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value, p.inputs["IOR"].default_value, p.inputs["Transmission Weight"].default_value = 0., 1.33, 1.
    nrm = np.stack([np.sin(B_), np.cos(B_) * np.cos(turn), np.cos(B_) * np.sin(-turn)], -1).reshape(-1, 3)
    good = np.flatnonzero((nrm[:, 2] > .15) & (np.repeat(np.arange(n), m) > n * .55))
    V, F, k = [], [], 0
    for j in rng.choice(good, 130, replace=False):
        rad = min(.00036 * (1 + rng.pareto(1.9)), .0017)
        bv, bf = _ball(0., rad, 14, 10)
        flat = bv - nrm[j] * (bv @ nrm[j])[:, None] * .40
        V.append(flat + v[j] + (0, -.002, .0165) + nrm[j] * rad * .35), F.append(bf + k)
        k += len(bv)
    dew = K.mesh("dew", np.concatenate(V), np.concatenate(F), None, glass, True)
    # the body: one skin from tail to lip, then the four horns
    nu, nw = 130, 44
    U, W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 2 * np.pi, nw), indexing="ij")
    pits = np.sin(U * 210 + 2 * np.sin(W * 7)) * np.sin(W * 19 + 3 * np.sin(U * 40))
    skin_c = np.clip(np.array([.33, .245, .165]) * (1 + .28 * pits)[..., None] * (.7 + .5 * np.clip(np.sin(W), 0, 1))[..., None], 0, 1).reshape(-1, 3)
    ii = np.arange(nu * nw).reshape(nu, nw)
    ff = np.stack([ii[:-1, :-1], ii[1:, :-1], ii[1:, 1:], ii[:-1, 1:]], -1).reshape(-1, 4)

    def flesh(e, t):
        """e: 0 tucked in, 1 right out."""
        y = (-.024 + U * .024) * (.50 + .50 * e) + np.clip(U - .5, 0, 1) * 2 * (.004 + .024 * e) + (U - .5) * .010
        reach = np.clip((U - .55) / .45, 0, 1)
        half = np.interp(U, [0, .12, .4, .7, .9, .97, 1], [.0004, .0036, .0064, .0056, .0043, .0030, .0006]) * (.75 + .25 * e)
        high = np.interp(U, [0, .15, .5, .75, .92, 1], [.0006, .0026, .0060, .0062, .0056, .0010]) * (.6 + .4 * e)
        lift = .0070 * e * reach ** 1.8
        ripple = .0004 * np.sin(U * 60 - 5 * t) * (np.sin(W) < 0)
        z = np.where(np.sin(W) > 0, high * np.sin(W), .0006 * np.sin(W)) + lift + ripple + .00022 * pits
        parts = [np.stack([half * np.cos(W) * (1 + .03 * pits), y, z + .0006], -1).reshape(-1, 3)]
        tip = y[-6, 0]
        for s, (dx, dy, dz, r0, long_) in ((s, k_) for k_ in ((.0062, .0075, .0150, .00072, 1.), (.0032, .0062, -.0012, .00050, .8)) for s in (-1, 1)):
            q = np.linspace(0, 1, 18)
            grow_ = np.clip(e * 1.35 - .30 - .10 * (s > 0), 0, 1) * long_
            sway = .0012 * math.sin(1.3 * t + s) * grow_
            base = np.array([.0018 * s, tip - .0008, high[-14, nw // 4] * .75 + lift[-6, 0] if dz > 0 else lift[-6, 0] + .0016])
            line = base + np.stack([(dx * s + sway) * q, dy * q + 0 * q, dz * q + .001 * np.sin(q * 3)], 1) * (grow_ + .02)
            knob = 1 + (1.0 if dz > 0 else .5) * np.exp(-((q - .95) / .06) ** 2)
            parts.append(P._tube(line, r0 * (1.25 - .6 * q) * knob * np.where(q > .99, .3, 1.) * (.25 + .75 * grow_), 10)[0])
        return parts
    made = flesh(1., 0.)
    Fs, Cs, k = [ff], [skin_c], nu * nw
    for j, part in enumerate(made[1:]):
        g = np.arange(180).reshape(18, 10)
        Fs.append(np.stack([g[:-1], np.roll(g, -1, 1)[:-1], np.roll(g, -1, 1)[1:], g[1:]], -1).reshape(-1, 4) + k)
        col = np.tile((.30, .21, .14), (180, 1))
        if j < 2:
            col[-20:] = (.02, .015, .012)
        Cs.append(col)
        k += 180
    skin = K.mesh("snail", np.concatenate(made), np.concatenate(Fs), np.concatenate(Cs), wet, True)
    warm = T[0]

    def move(t):
        e = .10 + .90 * ramp(t, warm - .3, warm + 2.6)
        K.move(skin, np.concatenate(flesh(e, t)))
        gone = .0011 * max(t - warm - 1.4, 0.)
        at = np.array(perch) + gone * np.array([-math.sin(yaw), math.cos(yaw), 0])
        m = _frame(at, yaw) @ Matrix.Scale(size, 4)
        skin.matrix_world = m
        rock = _frame(at, yaw, .05 * math.sin(.9 * t) * e, .10 + .04 * math.sin(.7 * t) * e) @ Matrix.Translation((0, 0, -.0062 + .0034 * e)) @ Matrix.Scale(size, 4)
        shell.matrix_world = dew.matrix_world = rock
    return move
