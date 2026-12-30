"""Sheep: anatomy from blended volumes, a fleece of thousands of locks, and simple joints for grazing and walking. +X is forward, metres."""
import numpy as np
from skimage.measure import marching_cubes
from nz import *
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cap(p, a, b, ra, rb): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def ell(p, c, r): q = (p - np.array(c)) / np.array(r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def fields(p):
    body = cap(p, (-.30, 0, .56), (.26, 0, .57), .205, .195); body = smin(body, ell(p, (-.02, 0, .50), (.36, .215, .20)), .08); body = smin(body, ell(p, (-.36, 0, .56), (.17, .185, .20)), .07); body = smin(body, ell(p, (.29, 0, .52), (.15, .15, .19)), .07); body = smin(body, cap(p, (-.50, 0, .60), (-.55, 0, .40), .045, .028), .04)
    body = smin(body, cap(p, (.30, 0, .62), (.50, 0, .84), .135, .098), .08)
    s = np.stack([p[..., 0], np.abs(p[..., 1]), p[..., 2]], -1)
    head = cap(p, (.53, 0, .885), (.70, 0, .800), .080, .053); head = smin(head, cap(p, (.68, 0, .812), (.765, 0, .765), .050, .036), .03); head = smin(head, ell(s, (.60, .052, .872), (.045, .022, .028)), .025); head = smin(head, ell(s, (.755, .018, .752), (.030, .022, .024)), .02)
    e = np.array([.525, .070, .905]); d = np.array([-.035, .135, -.035]); t = np.clip(((s - e) @ d) / (d @ d), 0, 1); q = s - e - t[..., None] * d; ear = np.sqrt((q[..., 0] / .032) ** 2 + (q[..., 1] / .02) ** 2 + (q[..., 2] / .016) ** 2); ear = (ear - (.40 + 1.35 * np.sin(np.pi * (.12 + .80 * t)))) * .018; head = smin(head, ear, .012)
    leg = np.minimum(np.minimum(cap(s, (.235, .10, .46), (.245, .105, .27), .060, .034), cap(s, (.245, .105, .27), (.235, .105, .06), .031, .023)), np.minimum(np.minimum(cap(s, (-.33, .10, .48), (-.27, .115, .32), .088, .045), cap(s, (-.27, .115, .32), (-.375, .115, .24), .043, .029)), cap(s, (-.375, .115, .24), (-.355, .115, .06), .028, .023)))
    hoof = np.minimum(cap(s, (.240, .105, .045), (.255, .105, .018), .029, .032), cap(s, (-.350, .115, .045), (-.335, .115, .018), .029, .032)); return body, head, leg, hoof
def make(seed=0, locks=9000, res=.0095):
    rs = np.random.RandomState(seed); ax = [np.arange(-.68, .86, res), np.arange(-.30, .301, res), np.arange(-.03, 1.04, res)]; g = np.stack(np.meshgrid(*ax, indexing="ij"), -1); b, h, l, k = fields(g); leg = smin(smin(b, l, .05), h, .045); d = np.minimum(leg, k)
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,) * 3); v = v + [ax[0][0], ax[1][0], ax[2][0]]; f = f[:, ::-1]; b, h, l, k = fields(v)
    kind = np.where(k < np.minimum(np.minimum(b, h), l) + .002, 2., np.where((h < b + .012) & (v[:, 0] > .49), 1., np.where((l < b - .004) & (v[:, 2] < .33), 1., 0.)))
    n = np.zeros_like(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], fn) for i in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    if (n * (v - [0, 0, .5]))[kind == 0].sum() < 0: n, f = -n, f[:, ::-1]
    # eyes
    u, w_ = np.meshgrid(np.linspace(0, np.pi, 7), np.arange(10) * 2 * np.pi / 10, indexing="ij"); sp = np.stack([np.sin(u) * np.cos(w_), np.sin(u) * np.sin(w_), np.cos(u)], -1).reshape(-1, 3); q = grid_faces(7, 10, True); st = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    for sd in (-1, 1): f = np.concatenate([f, st + len(v)]); v = np.concatenate([v, sp * .0135 + [.618, sd * .066, .868]]); n = np.concatenate([n, sp]); kind = np.r_[kind, np.full(len(sp), 3.)]
    # fleece
    wool = np.flatnonzero((kind == 0) & (v[:, 2] > .30) & ~((v[:, 0] > .47) & (v[:, 2] > .80))); c = wool[rs.randint(len(wool), size=locks)]; p = v[c]; nn = n[c]; seg = 6; t = np.linspace(0, 1, seg)
    flow = np.array([-.35, 0, -.9]) + .5 * np.stack([noise(p * 7, 3), noise(p * 7, 4), .5 * noise(p * 7, 5)], -1); tan = flow - (flow * nn).sum(1, keepdims=True) * nn; tan /= np.linalg.norm(tan, axis=1, keepdims=True); top = sm(nn[:, 2], .2, .9)[:, None]; tan = tan * (1 - .55 * top) + .55 * top * rs.normal(size=tan.shape) * .5; side = np.cross(nn, tan); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    L = rs.uniform(.045, .090, locks) * (1 - .45 * sm(p[:, 0], .30, .50)); W = rs.uniform(.0050, .0115, locks); V, F, U = [], [], []; ph = rs.uniform(0, 6.3, locks)
    for i, s in enumerate(t): cen = p + nn * (L * (.10 + .42 * np.sin(s * 1.9)))[:, None] + tan * (L * .95 * s ** 1.15)[:, None] + side * (.016 * np.sin(s * 8 + ph) * s)[:, None]; w = (W * (np.sin(np.pi * (.22 + .74 * s)) + .06))[:, None]; V.append(np.stack([cen - side * w, cen + nn * w * .75, cen + side * w, cen - nn * w * .5], 1))
    V = np.stack(V, 1); lv = V.reshape(-1, 3); o = len(v); base = o + np.arange(locks)[:, None, None] * seg * 4 + np.arange(seg - 1)[None, :, None] * 4 + np.arange(4)[None, None, :]; nx = o + np.arange(locks)[:, None, None] * seg * 4 + np.arange(seg - 1)[None, :, None] * 4 + (np.arange(4) + 1)[None, None, :] % 4
    lf = np.stack([base, nx, nx + 4, base + 4], -1).reshape(-1, 4); f4 = np.concatenate([np.c_[f, f[:, 2]], lf]); tip = np.r_[np.zeros(len(v)), np.tile(np.repeat(t, 4), locks)]; A = np.concatenate([v, lv]); K = np.r_[kind, np.zeros(len(lv))]
    # tie each lock to its root so it moves as one
    root = np.r_[np.arange(len(v)), np.repeat(c, seg * 4)]; R = v[root]
    neck = sm(R[:, 0] + .55 * (R[:, 2] - .62), .24, .52); head = sm(R[:, 0] - .35 * (.88 - R[:, 2]), .44, .55); w = {"neck": neck, "head": head}
    for nm, cx, s in (("fl", .24, -1), ("fr", .24, 1), ("bl", -.33, -1), ("br", -.33, 1)): w[nm] = sm(-R[:, 2], -.50, -.32) * (np.abs(R[:, 0] - cx) < .19) * (np.sign(R[:, 1]) == s)
    tri = np.concatenate([np.c_[f], np.zeros((0, 3), int)]); return dict(V=A, tri=tri, quad=lf, kind=K, tip=tip, w=w, shade=np.r_[np.zeros(len(v)), np.repeat(rs.uniform(0, 1, locks), seg * 4)])
def rot(P, c, a, axis):
    c = np.array(c); q = P - c; s, k = np.sin(a), np.cos(a); i, j = {"y": (0, 2), "z": (0, 1), "x": (1, 2)}[axis]; o = q.copy(); o[:, i] = k * q[:, i] - s * q[:, j]; o[:, j] = s * q[:, i] + k * q[:, j]; return o + c
def pose(S, neck=0., head=0., turn=0., gait=None, amp=.32, breath=0.):
    """neck/head in radians (negative is down), turn left/right, gait = leg phase or None."""
    P = S["V"].copy(); w = S["w"]; b = 1 + .018 * np.sin(breath); P[:, 1] *= b
    if gait is not None:
        for nm, ph, cx in (("fl", 0, .24), ("br", .25, -.33), ("fr", .5, .24), ("bl", .75, -.33)): a = amp * np.sin(gait + ph * 2 * np.pi); m = w[nm] > 0; Q = rot(P[m], (cx, 0, .50), -a, "y"); up = .035 * np.maximum(0, np.cos(gait + ph * 2 * np.pi)); Q[:, 2] += up * sm(.45 - S["V"][m][:, 2], 0, .3); P[m] += (Q - P[m]) * w[nm][m][:, None]
        P[:, 2] += .008 * np.cos(2 * gait) * sm(S["V"][:, 2], .2, .4)
    m = w["head"] > 0; hp = (.50, 0, .84); Q = rot(rot(P[m], hp, head, "y"), hp, turn * .6, "z"); P[m] += (Q - P[m]) * w["head"][m][:, None]
    m = w["neck"] > 0; np_ = (.27, 0, .60); ww = w["neck"][m][:, None]
    # spread the bend so the neck curves instead of folding
    Q = P[m]
    for k in range(4): Q = Q + (rot(rot(Q, (.27 + .05 * k * np.cos(neck * k / 4), 0, .60 + .05 * k * np.sin(neck * k / 4 + .9)), neck / 4, "y"), np_, turn * .4 / 4, "z") - Q) * np.clip(ww * 4 - k * .6, 0, 1)
    P[m] = Q; return P
