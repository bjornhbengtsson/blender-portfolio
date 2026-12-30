"""The man under the robe. MakeHuman base mesh (CC0) shaped by weighted targets, plus hand-written sculpting. Metres, Z up, facing -Y (toward a front camera at -Y)."""
import numpy as np, json, os, functools
MH = "/home/claude/figure/mh/makehuman/data/"
@functools.lru_cache(None)
def base():
    v, G, cur = [], {}, None
    for l in open(MH + "3dobjs/base.obj"):
        p = l.split()
        if not p: continue
        if p[0] == "v": v.append([float(x) for x in p[1:4]])
        elif p[0] == "g": cur = p[1]
        elif p[0] == "f": G.setdefault(cur, []).append([int(x.split("/")[0]) - 1 for x in p[1:]])
    return np.array(v), {k: np.array(f) for k, f in G.items()}
@functools.lru_cache(None)
def target(n):
    a = np.loadtxt(MH + "targets/" + n + ".target", comments="#", ndmin=2).reshape(-1, 4); return a[:, 0].astype(int), a[:, 1:4]
def shape(w, both=()):
    """w: {target name: weight}. Names with '*' apply to l- and r-."""
    v, G = base(); v = v.copy()
    for n, k in w.items():
        for m in ([n.replace("*", s) for s in "lr"] if "*" in n else [n]):
            i, d = target(m); v[i] += d * k
    return v
def world(v, height):
    """MakeHuman units to metres, standing on z = 0, facing -Y."""
    f = np.unique(base()[1]["body"]); s = height / np.ptp(v[f][:, 1]); o = np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1) * s; o[:, 2] -= o[f][:, 2].min(); return o
