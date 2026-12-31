"""Grows the film's own shrubs, ferns and grass: stems lengthen from the ground, each leaf opens where its stem has just reached, petals last.

install(pl) before the world is built: it listens in on plants4.py and notes which stem every leaf hangs on. The plants themselves come out unchanged.
Grown(...).stage(mesh, a) gives the mesh at growth a (0 to 1), in 48 steps shared by every plant of that shape, so the scene still holds each shape once."""
import numpy as np
from scipy.spatial import cKDTree
STEPS, SOFT, Zu = 48, .30, np.array([0, 0, 1.]); PART, SHAPE = {}, {}
ease = lambda x: (lambda t: t*t*(3-2*t))(np.clip(x, 0, 1))
key = lambda v: (len(v), tuple(np.round(np.asarray(v[[0, len(v)//2, -1]], float).ravel(), 3)))


def install(pl):
    tube, leaves, join = pl.tube, pl.leaves, pl.join
    def tube_(path, rad, sides=6, *a, **k): out = tube(path, rad, sides, *a, **k); PART[id(out[0])] = ('stem', np.asarray(path, float), sides); return out
    def leaves_(P, D, N, L, W, rng, curl=.25, kind=1): out = leaves(P, D, N, L, W, rng, curl, kind); PART[id(out[0])] = ('leaf', np.asarray(P, float), kind); return out
    def join_(parts):
        parts = list(parts); out = join(parts); notes = [PART.get(id(p[0])) for p in parts]
        if len(out[0]) < 60000 and all(n is not None or len(parts) == 1 for n in notes): SHAPE[key(out[0])] = ([len(p[0]) for p in parts], notes)
        PART.clear(); return out
    pl.tube, pl.leaves, pl.join = tube_, leaves_, join_


class Plant:
    def __init__(s, v, sizes, notes):
        s.v = v; s.blades = notes[0] is None; n = len(v)
        if s.blades: s.rows = v.reshape(-1, 8, 2, 3); s.delay = np.random.default_rng(n).random(len(s.rows))*.35; return
        s.birth, s.anchor, s.own, s.leaf, s.dir, s.petal = np.zeros(n), np.zeros((n, 3)), np.full(n, -1), np.zeros(n, bool), np.zeros((n, 3)), np.zeros(n, bool); s.tubes = []; pts, when = np.zeros((0, 3)), np.zeros(0); i = 0
        for m, (what, P, extra) in zip(sizes, notes):
            j = slice(i, i+m); i += m
            if what == 'stem':
                d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; b0 = 0.
                if len(pts): q = np.linalg.norm(pts-P[0], axis=1); k = q.argmin(); b0 = when[k] if q[k] < .012 and P[0][2] > .03 else 0.
                b = b0+d; s.tubes.append((P, b)); pts, when = np.concatenate([pts, P]), np.concatenate([when, b]); s.birth[j] = np.repeat(b, extra); s.anchor[j] = np.repeat(P, extra, 0); s.own[j] = len(s.tubes)-1
        fine = [np.stack([np.interp(np.linspace(0, len(P)-1, len(P)*6), np.arange(len(P)), P[:, c]) for c in range(3)], 1) for P, _ in s.tubes]; fb = [np.interp(np.linspace(0, len(P)-1, len(P)*6), np.arange(len(P)), b) for P, b in s.tubes]; tree, fb = cKDTree(np.concatenate(fine)), np.concatenate(fb); i = 0
        for m, (what, P, extra) in zip(sizes, notes):
            j = slice(i, i+m); i += m
            if what == 'leaf': w = v[j].reshape(-1, 15, 3); d = w[:, 13]-w[:, 1]; d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; s.birth[j] = np.repeat(fb[tree.query(P)[1]], 15); s.anchor[j] = np.repeat(P, 15, 0); s.dir[j] = np.repeat(d, 15, 0); s.leaf[j] = True; s.petal[j] = extra == 2
        top = s.birth.max(); s.birth /= top; s.tubes = [(P, b/top) for P, b in s.tubes]

    def at(s, a):
        if s.blades:
            g = ease((a-s.delay)/(1-s.delay))[:, None]; c, half = s.rows.mean(2), (s.rows[:, :, 1]-s.rows[:, :, 0])/2; t = np.linspace(0, 1, 8)[None]*g*7; k = np.minimum(t.astype(int), 6); f = (t-k)[..., None]; r = np.arange(len(c))[:, None]; p = c[r, k]*(1-f)+c[r, k+1]*f; h = half*np.sqrt(g)[..., None]; return np.stack([p-h, p+h], 2).reshape(-1, 3)
        G = a*(1+SOFT*1.9); v = s.v.copy(); st = ~s.leaf; tip = np.empty((len(s.tubes), 3))
        for i, (P, b) in enumerate(s.tubes): tip[i] = [np.interp(min(G, b[-1]), b, P[:, c]) for c in range(3)]
        thick = np.clip(.30+.70*ease((G-s.birth[st])/SOFT/1.5), 0, 1)[:, None]; c = s.anchor[st]; w = c+(v[st]-c)*thick; late = s.birth[st] > G; w[late] = tip[s.own[st][late]]; v[st] = w
        lf = s.leaf; l = (G-s.birth[lf]-np.where(s.petal[lf], SOFT*.9, 0))/SOFT; q = ease(l)[:, None]; o = v[lf]-s.anchor[lf]; along = (o*s.dir[lf]).sum(1)[:, None]; shut = Zu*along+(o-s.dir[lf]*along)*.45; op = ease(l*1.15-.15)[:, None]; v[lf] = s.anchor[lf]+(shut*(1-op)+o*op)*q**.8
        return v


class Garden:
    """The shapes at every step, made when first needed and dropped when no plant wears them."""
    def __init__(s, bpy): s.bpy, s.plants, s.made = bpy, {}, {}
    def plant(s, me):
        if me.name not in s.plants:
            v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); n = SHAPE.get(key(v)); s.plants[me.name] = Plant(v, *n) if n else None
        return s.plants[me.name]
    def stage(s, me, a):
        p = s.plant(me); k = int(np.ceil(np.clip(a, 0, 1)*STEPS))
        if p is None or k >= STEPS: return me, 1.
        if (me.name, k) not in s.made: m2 = me.copy(); m2.vertices.foreach_set('co', p.at(k/STEPS).astype(np.float32).ravel()); m2.update(); s.made[me.name, k] = m2
        return s.made[me.name, k], (a*STEPS/k)**.5
    def tidy(s, most=260):
        if len(s.made) > most:
            for q in [q for q, m in s.made.items() if m.users == 0]: s.bpy.data.meshes.remove(s.made.pop(q))
