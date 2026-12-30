"""Paths of Righteousness, Behind the Scenes. Stages and approvals: BLENDER_FILM_WORKFLOW.md in the blender-portfolio repo.

  python film.py storyboard | storyboard --only 3 9 | stills --only 9 | motion | final | events      (or blender -b -P film.py -- STAGE)
  python film.py track          where the canvas hangs in every frame, for words.py
  python words.py storyboard    lays the colour, the painting and the words over the pictures

world.py is the finished film's own scene, unchanged. This file gives it a new camera, cuts the hill down to about what
the painting sees, lifts the fog off the mountain, and makes the place grow. The painting is laid over afterwards, so its colours stay true.
"""
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILM = HERE.parents[0]
sys.path[:0] = [str(FILM / "tools"), str(HERE)]

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

import blend as K  # noqa: E402
import flora as P  # noqa: E402
import grow as G  # noqa: E402
import world as W  # noqa: E402
from flightkit import scene  # noqa: E402
from flightkit.curves import Keys, lerp, ramp  # noqa: E402
from flightkit.take import Beat, Event, Take  # noqa: E402

WIDE = 36 * W.ASPECT                                   # the painting's width on the film's 36 mm tall sensor
FAR = 1.5                                              # the canvas hangs this far in front of the painter's eye
SIZE = {"storyboard": int(os.environ.get("BOARD", 540)), "still": 1080, "motion": 288, "final": 1080, "grey": 270}

take = Take(FILM, fps=24, beats=[
    Beat("the low place", 7, "Fog. The butterfly sits shut in the cold. Light reaches it, and it opens", "The film's own opening, close and nearly still", at=(.25, .88)),
    Beat("the painting", 7, "The real canvas, whole", "Moves slowly in, until the canvas fills the width", at=(.55,)),
    Beat("what the fog hides", 9, "The canvas turns into the world. The fog lifts, and the true summit stands there, along the line Bjorn drew. Then the fog comes back, and gives it the painted shape",
         "Rests at the painter's eye", at=(.15, .58, .87)),
    Beat("out of the frame", 9, "We leave the picture. The hill is an island in the fog, cut to about the painter's view, with the mountain behind it",
         "Draws back from the canvas and climbs", at=(.34, .66, .97)),
    Beat("the world grows", 28, "It sinks to bare earth. The tall fir rises, low firs spread, the trail is worn in and roots surface, the bank unfolds and turns gold, stones are cut, and the butterfly gets its wings",
         "One flight, backwards down the trail from the crest, close to each thing as it forms. Then up and out with the butterfly", at=tuple(x / 28 for x in (1.2, 4.9, 6.8, 9.3, 12.4, 14.2, 16.4, 18.3, 19.7, 22.2, 24.3, 27.9))),
    Beat("he leads me", 9, "Steps of light go up the trail, one at a time. We come down behind them and follow", "From outside, down to standing height, then up to the crest", at=(.21, .47, .80)),
    Beat("for his name's sake", 10, "Over the crest: the way goes on through the fog, and the buck looks up. The verse", "The film's own last shot, at rest", at=(.80,)),
], events=[Event("light on the butterfly", "the low place", 3.4), Event("canvas dissolves", "what the fog hides", .2), Event("fog lifts", "what the fog hides", 2.0),
           Event("summit", "what the fog hides", 4.6), Event("fog returns", "what the fog hides", 5.9), Event("leaves the frame", "out of the frame", .6), Event("bare earth", "the world grows", 1.8),
           Event("tall fir", "the world grows", 3.4), Event("low firs", "the world grows", 7.4), Event("trail and roots", "the world grows", 10), Event("the bank", "the world grows", 13),
           Event("stones", "the world grows", 17.2), Event("butterfly", "the world grows", 21), Event("takes off", "the world grows", 24.6), Event("first step", "he leads me", .5),
           Event("crest", "he leads me", 8), Event("verse", "for his name's sake", 1.5)])
S = {k: a for k, (a, _) in take.spans.items()}
m_, a_, b_, c_, d_ = (S[k] for k in ("what the fog hides", "out of the frame", "the world grows", "he leads me", "for his name's sake"))
EYE = tuple(W.EYE)
AXIS = tuple(W.EYE + W.ray(.5, .5) * 9)
FILMT = Keys([(0, 1.2), (3.4, 4.7), (7, 7.0)])
END = 28.3                                             # the film's own second at which "home" begins: he has just stopped walking


def on(x, y, h=0.):
    return np.array([x, y, float(W.surface(np.array([x]), np.array([y]))[0][0]) + h])


SEAT = np.array([-.315, 3.505, .26])
OUT = Keys([(a_ + .5, EYE), (a_ + 3.0, (-.5, -2.2, 2.5)), (a_ + 5.8, (-3.0, -7.0, 6.0)), (b_, (-6.6, -11.8, 9.6))])
OLOOK = Keys([(a_ + .5, AXIS), (a_ + 3.0, (0., 8., 2.2)), (a_ + 5.8, (0., 9., 2.2)), (b_, (-.1, 9., 2.8))])
FLY = Keys([(0, (-6.6, -11.8, 9.6)), (1.8, (-4.8, -8.5, 7.8)), (3.8, on(.35, 5.4, 1.5)), (6.8, on(.30, 5.0, 1.0)), (8.4, on(1.05, 6.25, .52)), (9.8, on(1.0, 6.2, .42)),
            (11.6, on(.12, 6.45, .34)), (13.0, on(.10, 6.05, .30)), (14.4, on(-.62, 4.68, .34)), (16.4, on(-.72, 4.50, .28)), (17.8, on(.52, 3.52, .32)), (19.6, on(.66, 3.42, .26)), (21.0, on(-.05, 3.05, .22)),
            (22.2, tuple(SEAT + (-.055, -.185, .085))), (24.3, tuple(SEAT + (-.035, -.20, .080))), (25.6, (-.6, .6, 1.5)), (28., (-5.4, -10.8, 8.6))])
SEE = Keys([(0, (-.1, 9., 2.8)), (1.8, (0., 9., 2.4)), (3.8, (1.7, 9.6, 1.2)), (6.8, (1.9, 9.8, 3.3)), (8.4, on(1.85, 7.5, .5)), (9.8, on(1.70, 7.3, .34)),
            (11.6, on(.22, 7.35, .06)), (13.0, on(.24, 7.0, .05)), (14.4, on(-1.25, 5.3, .30)), (16.4, on(-1.45, 4.95, .34)), (17.8, on(.85, 4.3, .14)), (19.6, on(1.06, 4.15, .13)), (21.0, tuple(SEAT + (.12, .2, .02))),
            (22.2, tuple(SEAT + (.0, .0, .022))), (24.3, tuple(SEAT + (.0, .0, .030))), (25.6, (.1, 6., 1.2)), (28., (-.1, 9., 2.6))])
DOWN = Keys([(0, (-5.4, -10.8, 8.6)), (1.9, (-2.2, -5.5, 4.4)), (3.6, EYE)])
DLOOK = Keys([(0, (-.1, 9., 2.6)), (1.9, (.1, 7., 1.0)), (3.6, on(.3, 6.8, .1))])
BACK = c_ + 3.4                                        # here the rest of the film's world is behind the crest again


def fly(x):
    return np.array(FLY(x)), np.array(SEE(x))


def view(t):
    """Camera place, target and lens for the beats with the canvas in them, and the flight."""
    if t < m_:                                         # the canvas alone: seen from behind the painter's eye
        back = .72 * (1 - ramp(t, S["the painting"] + 2.4, m_))
        d = np.array(AXIS) - W.EYE
        return tuple(W.EYE - d / np.linalg.norm(d) * back), AXIS, W.LENS
    if t < b_:
        return OUT(max(t, a_ + .5)), OLOOK(max(t, a_ + .5)), W.LENS
    if t < c_:
        p, q = fly(t - b_)
        return tuple(p), tuple(q), W.LENS
    return DOWN(t - c_), DLOOK(t - c_), W.LENS


def corners(t):
    """The canvas's corners on the picture, 0 to 1 across and down."""
    p, q, f = (np.array(x, float) for x in view(t))
    z = (q - p) / np.linalg.norm(q - p)
    x = np.cross(z, (0, 0, 1.)); x /= np.linalg.norm(x)
    y = np.cross(x, z)
    out = []
    for u, w in ((0, 0), (1, 0), (1, 1), (0, 1)):
        v = W.EYE + W.ray(u, w) * FAR - p
        k = f / WIDE / max(v @ z, .01)
        out.append([.5 + v @ x * k, .5 - v @ y * k * 9 / 16])
    return out


# ---- the hill cut down to about what the painting sees
RIM = ([1.05, 3, 6, 9, 12, 21], [2.5, 3.7, 5.5, 7.3, 8.2, 8.8])


def half(y):
    return np.interp(y, *RIM) + .16 * np.sin(1.7 * y) + .09 * np.sin(4.3 * y + 1)


def inside(p, pad=.0):
    return (p[:, 1] > RIM[0][0] + .2) & (p[:, 1] < RIM[0][-1] - .2) & (np.abs(p[:, 0]) < half(p[:, 1]) - pad)


class Slab:
    """The island. wear 0 to 1 at each point: from bare brown earth to the film's own ground, with the trail worn in."""

    def __init__(self, mat):
        ys, ss = np.linspace(RIM[0][0], RIM[0][-1], 460), np.linspace(-1, 1, 250)
        ss = np.sign(ss) * np.abs(ss) ** 1.25
        X, Y = (half(ys)[:, None] * ss).ravel(), np.repeat(ys, len(ss))
        n, m = len(ys), len(ss)
        i = np.arange(n * m).reshape(n, m)
        z, on_, k, n1, n2, n3 = W.surface(X, Y)
        warm = np.clip(.42 + 1.5 * n2 + 1.5 * n3, 0, 1)[:, None]                          # the same colours as the film's own ground
        dirt = np.array([.095, .034, .010]) * (1 - warm) + np.array([.56, .285, .062]) * warm
        dirt = dirt * (1 - .35 * np.clip(1 - k, 0, 1)[:, None] * (n1[:, None] < 0))
        duff = np.clip(1.25 - .55 * k + 1.1 * n2 + .5 * n1, 0, 1)[:, None]
        dark = (np.array([.045, .030, .015]) * (1 - duff) + np.array([.24, .115, .028]) * duff) * (1 + .7 * n2[:, None])
        self.done = np.clip(dirt * on_[:, None] + dark * (1 - on_[:, None]), 0, 1)
        self.bare = np.array([.115, .070, .040]) * (1 + .8 * n2 + .5 * n1)[:, None]
        self.z0, self.z1, self.y = W.ground(X, Y) + .012 * n2, z, Y
        v, c = [np.c_[X, Y, z]], [self.done]
        f = [np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)]
        rim = np.r_[i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]
        r = np.random.default_rng(4)
        edge, L, layers, base = v[0][rim], len(rim), 24, n * m
        rough = sum(np.sin(edge[:, 0] * a + edge[:, 1] * b + p) for a, b, p in ((1.3, .9, 0), (2.9, 2.1, 1), (6.1, 5.3, 2)))
        self.rim = rim
        for q in range(layers + 1):
            a = q / layers
            ring = edge.copy()
            ring[:, 2] -= a * (2.7 + .22 * rough)
            ring[:, :2] += ((0, 9.) - ring[:, :2]) * ((.30 + .03 * rough) * a ** 1.9 + .006 * r.random(L) * (q > 0))[:, None]
            v.append(ring)
            tone = np.array([.060, .034, .018]) * (1 - a) + np.array([.17, .125, .085]) * a
            c.append(tone * (.62 + .5 * (np.sin(q * 1.9 + .5 * rough) * .5 + .5))[:, None] * r.uniform(.75, 1.2, (L, 1)))
        j = np.arange(L)
        for q in range(layers):
            p, s = base + q * L, base + (q + 1) * L
            f.append(np.stack([p + j, s + j, s + (j + 1) % L, p + (j + 1) % L], -1))
        self.v, self.c, self.n = np.concatenate(v), np.concatenate(c), n * m
        self.o = K.mesh("slab", self.v, np.concatenate(f), self.c, mat, True)
        self.last = None

    def wear(self, front):
        """front(y) -> 0 to 1."""
        g = front(self.y)
        key = (round(float(g.min()), 4), round(float(g.mean()), 5))
        if key == self.last:
            return
        self.last = key
        v, c = self.v.copy(), self.c.copy()
        v[:self.n, 2] = self.z0 * (1 - g) + self.z1 * g
        v[self.n:self.n + len(self.rim), 2] = v[self.rim, 2]
        c[:self.n] = self.bare * (1 - g[:, None]) + self.done * g[:, None]
        G.put(self.o, (v, c))


class Stone(G.Rock):
    """The film's broken granite: a ball, cut plane by plane, then split and weathered."""

    def __init__(self, seed, size):
        super().__init__(seed, (1, 1, 1), 6)
        v, _, c = W.craggy(seed, size)
        self.end, self.size = v, np.asarray(size) * 1.25
        self.c = np.clip((c / .22) ** 1.5 * (.30, .32, .33), 0, 1)


class LowFir:
    """A low fir spreading outward from its foot, spring green at the tips first."""

    def __init__(self, seed):
        self.r, self.mesh = G.record(P.mat_fir, seed)
        self.d = np.linalg.norm(self.r.at, axis=1)

    def at(self, g):
        r, d = self.r, self.d
        if g >= 1:
            return r.v, r.c
        s = 1.35 * d.max() * G.ease(g) + 1e-4
        k = np.minimum(1, s / np.maximum(d, 1e-4))[:, None]
        open_ = np.clip((s - d) / .30, 0, 1)[:, None]
        young = np.array([.24, .42, .12])
        return r.at * k + (r.v - r.at) * np.where(r.leaf[:, None], open_, .3 + .7 * open_), young * (1 - open_) + r.c * open_


class Rising:
    """Something long that grows from one end: rings of points, those past the growing end wait at it."""

    def __init__(self, o, sides, r=None):
        v = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", v)
        self.o, self.v = o, v.reshape(-1, sides, 3).astype(float)
        self.last = 1.

    def put(self, g):
        if g == self.last:
            return
        self.last = g
        n = len(self.v)
        q = g * (n - 1)
        mid = self.v.mean(1, keepdims=True)
        thick = np.clip((q - np.arange(n)) / max(n * .18, 1), 0, 1)[:, None, None] ** .7 if g < 1 else 1.
        v = mid + (self.v - mid) * thick
        i = min(int(q), n - 1)
        v[i + 1:] = mid[i]
        self.o.data.vertices.foreach_set("co", v.astype(np.float32).ravel())
        self.o.data.update()


def glow(name, colour):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    N = K.Nodes(m.node_tree)
    co = N("ShaderNodeTexCoord")
    ball = N("ShaderNodeVectorMath", {0: (co, "Object")}, operation="LENGTH")
    soft = N("ShaderNodeMapRange", {"Value": (ball, "Value"), "From Min": 1., "From Max": .15}, interpolation_type="SMOOTHERSTEP")
    much = N("ShaderNodeMath", {0: (soft, 0), 1: 0.}, operation="MULTIPLY")
    e = N("ShaderNodeEmission", {0: (*colour, 1), 1: (much, 0)})
    add = N("ShaderNodeAddShader", {0: (e, 0), 1: (N("ShaderNodeBsdfTransparent"), 0)})
    N("ShaderNodeOutputMaterial", {0: (add, 0)})
    return much.inputs[1], m


# when each stretch of the hill comes to life, seconds into "the world grows": from the crest down to the painter's feet
def front(y):
    return np.interp(y, [2.0, 3.4, 4.4, 5.6, 7.0, 8.6, 10., 14., 21], [19.8, 18.4, 16.4, 12.2, 10.4, 8.4, 6.4, 4.4, 3.4])


@take.scene
def build(look):
    s = bpy.context.scene
    inner = W.build(look)
    c = dict(zip(inner.__code__.co_freevars, (x.cell_contents for x in inner.__closure__)))      # the film's own parts
    air, live, lamp, beam, sun, lit, body, fur, walker, middle = (c[k] for k in "air live lamp beam sun lit body fur walker on".split())
    tier = next((k for k, n in {"storyboard": 25, "still": 64, "motion": 8, "final": 128, "grey": 8}.items() if s.cycles.samples == n), "storyboard")
    if "SPP" in os.environ:
        s.cycles.samples = int(os.environ["SPP"])
    s.render.resolution_x, s.render.resolution_y = SIZE[tier], SIZE[tier] * 16 // 9
    cam = s.camera
    cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", WIDE
    N = {o.name: o for o in s.collection.objects}
    pick = lambda *names: [o for n, o in N.items() if n.startswith(names)]  # noqa: E731
    for o in bpy.data.objects:                                               # the film's preview may thin nothing here: names are what we rely on
        o.hide_render = False
    outer = [N["hill"], N["meadow"], N["right edge 2"], body, fur]
    slab = Slab(bpy.data.materials["soil"])
    leaf, needle, stone = (bpy.data.materials[k] for k in ("leaf", "needle", "stone"))

    # ---- everything planted as points: how big, and when it starts
    beds, tall = [], {}
    for o in N.values():
        if o.type != "MESH" or o.data.attributes.get("size") is None or o.name == "forest":
            continue
        n = len(o.data.vertices)
        p, z = np.empty(n * 3, np.float32), np.empty(n, np.float32)
        o.data.vertices.foreach_get("co", p)
        o.data.attributes["size"].data.foreach_get("value", z)
        p = p.reshape(-1, 3)
        jit = np.random.default_rng(n).random(n)
        begin, long = front(p[:, 1]) + jit * 1.7, 1.3
        if o.name.endswith("boughs"):                                        # hung on a trunk: each comes as the top goes by
            z0 = float(W.ground(*p[0, :2]))
            h = (p[:, 2].max() - z0) / .985
            t0, t1 = {"leaning tree boughs": (3.2, 7.6), "small tree boughs": (7.6, 10.4)}.get(o.name, (4.2, 9.5))
            begin, long = t0 + (t1 - t0) * (p[:, 2] - z0) / h, 1.5
            tall[o.name] = (p[:, 2] - z0) / h
        elif o.name.startswith(("pebbles", "gravel", "litter", "edge litter", "edge stones", "twigs")):
            begin = front(p[:, 1]) + .9 + jit * 1.2
            long = .7
        elif o.name.startswith(("left bank", "stalks", "turning stems", "grass", "edge")):
            begin = np.where((p[:, 0] < -.5) & (p[:, 1] < 7.6), 13.0 + jit * 2.6 + np.clip(5 - p[:, 1], 0, 3) * 1.2, begin)
            long = 1.6
        elif o.name.startswith("firs in the fog"):
            begin = 3. + jit
        if not o.name.endswith("boughs") and not o.name.startswith(("pebbles", "gravel", "litter", "low firs")):
            for q in np.arange(7., 24.6, .1):
                e, f = fly(q)
                f = e + (f - e) * .85
                w = np.clip(((p - e) @ (f - e)) / ((f - e) @ (f - e)), 0, 1)
                hit = np.linalg.norm(p[:, :2] - (e + (f - e) * w[:, None])[:, :2], axis=1) < .16 + .34 * w
                begin[hit] = np.maximum(begin[hit], q + .5)
        keep = inside(p, .05) | o.name.startswith(("dark tree", "right edge"))
        beds.append((o, z, begin, long, keep))
    trunks = []
    for name, t0, t1 in (("leaning tree", 3.2, 7.6), ("small tree", 7.6, 10.4), ("dark tree", 4.2, 9.5), ("dark tree behind", 4.2, 9.5), ("dark tree low", 4.2, 9.5)):
        trunks.append((Rising(N[name], 10), t0, t1))
    for o in N.values():
        if o.name.startswith("root "):
            k = int(o.name.split()[1])
            y = np.mean([v.co.y for v in o.data.vertices])
            t0 = float(front(y)) + .5 + .25 * (k % 4)
            trunks.append((Rising(o, 14), t0, t0 + 2.6))
        elif o.name.startswith("rootlet"):
            y = np.mean([v.co.y for v in o.data.vertices])
            t0 = float(front(y)) + 2.2 + .17 * (int(o.name.split()[2]) % 7)
            trunks.append((Rising(o, 6), t0, t0 + 1.2))
    whole = [(N["dark tree left"], 4.2, 4.), (N["right edge"], 4., 4.)]       # single meshes, far to the sides

    # ---- what forms in front of the lens
    forms = []                                                              # object, how it looks at g, start, how long, only in this beat
    for seed, size, start in ((11, (.27, .22, .17), 17.3), (5, (.30, .22, .15), 17.9), (21, (.25, .20, .15), 17.0), (31, (.42, .30, .24), 16.4), (51, (.12, .09, .07), 18.2), (82, (.20, .055, .05), 18.8),
                              (8, (.34, .26, .20), 18.6), (41, (.30, .20, .13), 10.2), (61, (.10, .07, .05), 18.0), (71, (.15, .10, .06), 18.), (81, (.16, .06, .035), 17.6), (83, (.09, .07, .045), 16.), (84, (.13, .06, .035), 16.8), (85, (.4, .3, .25), 17.)):
        o = N[f"granite {seed}"]
        st = Stone(seed, size)
        assert len(st.end) == len(o.data.vertices)
        forms.append([o, st.at, start, 3.0, False])
    r = np.random.default_rng(12)
    for k, (x, y, z, start) in enumerate(((1.72, 7.35, .50, 7.5), (2.35, 7.7, .68, 7.2), (1.62, 8.15, .46, 7.9), (2.75, 7.0, .60, 8.0), (2.1, 6.75, .42, 8.4))):
        f_ = LowFir(200 + k)
        v, f, col = f_.mesh
        o = K.mesh(f"close low fir {k}", v, f, col, needle)
        o.location, o.scale, o.rotation_euler.z = on(x, y, -.04), (z,) * 3, r.uniform(0, 6)
        forms.append([o, f_.at, start, 3.0, True])
    teal = (1.15, 1.0, 2.9)
    kinds = {"deep": (teal, 2.6), "green": ((.75, .80, 2.4), 1.9), "bright": ((.75, .80, 2.3), 1.7), "gold": ((1.15, .92, .5), .82), "russet": ((1.3, .85, .4), 1.3)}
    for i, (x, y, z, kind) in enumerate(((-1.16, 5.10, .62, "gold"), (-1.52, 5.45, .85, "deep"), (-1.05, 5.75, .55, "green"), (-1.62, 4.72, .70, "bright"), (-1.98, 5.05, .95, "green"), (-1.28, 4.55, .42, "gold"),
                                         (-1.30, 6.15, .80, "deep"), (-.92, 6.35, .45, "gold"), (-1.75, 5.9, 1.0, "green"), (-2.2, 4.5, .9, "deep"), (-1.75, 4.25, .55, "gold"))):
        fl = G.Flower(P.shrub, 1200 + i, size=.55, leaf=.029, kind=kind if kind != "russet" else "gold", leaves=1100, stems=30)
        tint, gain = kinds[kind]
        fl.r.c = np.clip(fl.r.c * np.array(tint) * gain, 0, 1)
        o = K.mesh(f"close shrub {i}", *fl.mesh, leaf, True)
        o.location, o.scale = on(x, y, -.02), (z,) * 3
        forms.append([o, fl.at, 13.2 + .20 * i, 3.6, True])
    shown = {}

    # ---- steps of light up the trail, one for each step of the film's own walk
    marks = []
    way = np.array([walker(q)[0][:2] for q in np.linspace(15.4, 27.7, 400)])
    dist = np.r_[0, np.cumsum(np.hypot(*np.diff(way, axis=0).T))]
    for n in range(int(dist[-1] / .56) + 9):
        q = .30 + n * .56
        if q < dist[-1]:
            x, y = np.interp(q, dist, way[:, 0]), np.interp(q, dist, way[:, 1])
        else:
            y = way[-1, 1] + q - dist[-1]
            x = middle(y)
        if y < 1.45:                                                         # the island starts here
            continue
        ahead = np.array([middle(min(y + .6, 20)) - middle(max(y, 2.7)), .6])
        ahead /= np.linalg.norm(ahead)
        x, y = np.array([x, y]) + np.array([ahead[1], -ahead[0]]) * .085 * (1 if n % 2 else -1)
        e, m = glow(f"step {n}", (1., .40, .085))
        gx, gy = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 15), indexing="ij")
        i = np.arange(165).reshape(11, 15)
        turn = math.atan2(-ahead[0], ahead[1])
        wx, wy = x + (gx * math.cos(turn) * .17 - gy * math.sin(turn) * .26), y + (gx * math.sin(turn) * .17 + gy * math.cos(turn) * .26)
        z = W.surface(wx.ravel(), wy.ravel())[0].reshape(gx.shape) + .030
        # points kept in the sheet's own -1..1 space, with the ground's height already in them, so the glow is a soft foot-long oval
        o = K.mesh(f"step {n}", np.c_[gx.ravel(), gy.ravel(), 0 * gx.ravel()], np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), None, m, True)
        o.matrix_world = Matrix.Translation((x, y, float(z.max()))) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(math.atan2(float(z[5, -1] - z[5, 0]), .52), 4, "X") @ Matrix.Diagonal((.17, .26, 1, 1))
        o.visible_shadow = False
        marks.append((o, e, .5 + .36 * (n - 2)))
    bug = [N["butterfly"], N["wing 1"], N["wing -1"]] + [o for o in s.collection.objects if o.name.startswith("butterfly fur")]
    full = {}

    def pose(t):
        beat = next(k for k, (a, b) in take.spans.items() if t < b or k == "for his name's sake")
        x = t - S[beat]
        cut = a_ + .4 <= t < BACK                                             # only the island
        if beat == "the low place":
            film = FILMT(t)
        elif t < c_:
            film = 12.5 + max(t - m_, 0)
        elif beat == "he leads me":
            film = lerp(16., END, ramp(x, 2.6, 9.))
        else:
            film = END + x * .5
        inner(film)
        cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", WIDE
        for o in outer:
            o.hide_render = cut
        slab.o.hide_render = not cut

        # ---- growth
        grows = beat == "the world grows"
        gone = ramp(x, .2, 1.9) if grows else 0
        for o, z, start, long, keep in beds:
            if grows and x <= 1.9:
                g = np.full(len(z), 1 - gone) if o.name not in tall else np.clip((1 - gone - tall[o.name]) / .12, 0, 1) * (1 - gone) ** .5
            elif grows:
                u = np.clip((x - start) / long, 0, 1)
                g = 1 - (1 - u) ** 3 * (1 + 2.2 * u)
            else:
                g = np.ones(len(z))
            g = g * (keep if cut else 1)
            key = (float(g.sum()), cut)
            if full.get(o.name) != key:
                full[o.name] = key
                o.data.attributes["size"].data.foreach_set("value", (z * g).astype(np.float32))
                o.data.update()
        for tr, t0, t1 in trunks:
            tr.put(1. if not grows else 1 - gone if x <= 1.9 else float(min(max((x - t0) / (t1 - t0), 0), 1)))
        for o, start, long in whole:
            g = 1. if not grows else 1 - gone if x <= 1.9 else ramp(x, start, start + long)
            o.scale = (max(g, 1e-4),) * 3
        for o, at, start, long, only in forms:
            g = 1. if not grows else 1 - gone if x <= 1.9 and not only else min(max((x - start) / long, 0), 1)
            o.hide_render = g < .004 or (only and (not grows or x > 27.2))
            if not o.hide_render and shown.get(o.name, 1.) != g:
                G.put(o, at(g))
                shown[o.name] = g
        slab.wear((lambda y: np.full(len(y), 1 - gone)) if grows and x <= 1.9 else
                  (lambda y: G.ease((x - front(y) - .1) / 2.4)) if grows else (lambda y: np.ones(len(y))))

        # ---- the butterfly: a bare body, then wings that fill out, then the film's own waking and flight
        if grows:
            live(Keys([(19., 3.4), (22.9, 4.68), (24.6, 6.75), (28., 9.7)])(x) if x > 19 else 3.4)
            g, w = ramp(x, 20.0, 21.3), ramp(x, 21.0, 22.9)
            for o in bug:
                k = w if o.name.startswith("wing") else g
                o.hide_render = k < .01
                o.matrix_world = o.matrix_world @ Matrix.Scale(max(k, .001), 4)
        else:
            for o in bug:
                o.hide_render = beat != "the low place"
        for o, e, t0 in marks:
            age = x - t0
            hot = ramp(age, 0, .35) * (.55 + .45 * math.exp(-max(age, 0) / 1.6)) * (1 - ramp(x, 7.2, 9)) if beat == "he leads me" else 0
            o.hide_render, e.default_value = hot < .01, 3.0 * hot
        if beat == "the low place" or beat == "for his name's sake":
            return

        # ---- fog. As painted, lifted off the mountain, and thin round the island
        if t < BACK:
            up = ramp(t, m_ + 1.9, m_ + 4.6) * (1 - ramp(t, m_ + 5.7, m_ + 7.7))
            wide = ramp(t, a_ + .5, a_ + 5)
            thick = .0065 if t < a_ else lerp(.0065, .0035, wide)
            if beat == "he leads me":
                thick += .16 * math.exp(-((t - BACK) / .55) ** 2)
            for k in air.near:
                k.default_value = -thick
            for shift, churn, much in air.hill:
                shift.default_value, churn.default_value = (-5.5 * t, 0, -1.6 * t), .022 * t
                much.default_value = -.085 - .22 * up
            for lift, most in air.veil:
                lift.default_value, most.default_value = -.62 * up, 1.
            air.sun.default_value = .25 * up
            lead = 5.6 if t < c_ else 5.6 + 1.2 * x
            aim = np.array([middle(lead), lead, float(W.ground(middle(lead), lead))])
            spot = aim + (5.5, 5.0, 13.)
            lamp.spot_size, lamp.energy = 2 * math.atan(1.3 / np.linalg.norm(spot - aim)), 40000
            scene.aim(beam, tuple(spot), tuple(aim))
            sun.energy, lit.inputs[1].default_value = 6.2, .62
        # ---- the camera
        if beat == "he leads me" and x > 3.6:
            g = ramp(x, 3.6, 9.) * .55 + .45 * min((x - 3.6) / 5.4, 1)
            g = min(max(g, 0), 1)
            q = g * dist[-1]
            e_p, e_q, _ = walker(END)
            p = np.array([np.interp(q, dist, way[:, 0]), np.interp(q, dist, way[:, 1]), 0.])
            p[2] = lerp(EYE[2], e_p[2], g) if g > 0 else EYE[2]
            mid = float(W.ground(p[0], p[1])) + 1.62
            p[2] = p[2] * (1 - math.sin(math.pi * g)) + mid * math.sin(math.pi * g)
            p = p * (1 - ramp(g, .9, 1)) + np.array(e_p) * ramp(g, .9, 1)
            a = p + (np.array(e_q) - e_p)
            y = min(p[1] + 5.5, 15)
            b = np.array([middle(max(y, 2.7)), y, float(W.ground(middle(max(y, 2.7)), y)) + .25])
            k = ramp(x, 5.6, 9.)
            start = np.array(DLOOK(3.6))
            b = start * (1 - ramp(x, 3.6, 5.)) + b * ramp(x, 3.6, 5.)
            scene.camera(tuple(p), tuple(b * (1 - k) + a * k), W.LENS, fstop=11)
            return
        p, q, f = view(t)
        near = math.dist(p, q)
        scene.camera(p, q, f, fstop=lerp(16., 5.6 if near > .6 else 8., ramp(9 - near, 0, 8)) if grows and 3 < x < 26 else None)

    return pose


def track():
    n = take.frame_count("film")
    (FILM / "track.json").write_text(json.dumps({"fps": take.fps, "seconds": take.seconds, "beats": take.spans, "board": {i: t for i, t, _ in take.board()},
                                                 "canvas": [[[round(v, 5) for v in p] for p in corners(i / take.fps)] if S["the painting"] <= i / take.fps < c_ else None for i in range(n + 1)]}), encoding="utf-8")
    print("track: written")


if __name__ == "__main__":
    if sys.argv[-1] == "track":
        track()
    elif "part" in sys.argv:                            # part motion 360 480: only these frames, so runs can be resumed or shared
        stage, one, two = sys.argv[-3:]
        fps = {"motion": 12, "final": take.fps}[stage]
        take.frames("film", str(FILM / "renders" / stage), int(one), int(two) - 1, stage, "cycles", fps, False)
    else:
        take.main()
