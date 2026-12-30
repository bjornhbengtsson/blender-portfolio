"""Hinds' Feet on High Places, Behind the Scenes. Stages and approvals: BLENDER_FILM_WORKFLOW.md in the blender-portfolio repo.

  blender -b -P film.py -- storyboard | storyboard --only 3 9 | stills --only 9 | motion | final | events
  blender -b -P film.py -- track          where the canvas hangs in every frame, for words.py
  blender -b -P film.py -- part motion 360 480     only these frames, so several runs can share the work
  python words.py storyboard              lays the painting and the words over the pictures

world.py is the finished film's own scene, unchanged. This file only gives it a new camera, cuts the hill down to what
the painting sees, and makes it grow. The painting and all words are laid over afterwards, so its colours stay true.
"""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILM = HERE.parents[0]
sys.path[:0] = [str(FILM / "tools"), str(HERE)]

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blend as K  # noqa: E402
import flora as P  # noqa: E402
import gait  # noqa: E402
import grow as G  # noqa: E402
import world as W  # noqa: E402
from flightkit import scene  # noqa: E402
from flightkit.curves import Keys, lerp, ramp  # noqa: E402
from flightkit.take import Beat, Event, Take  # noqa: E402

WIDE = 36 * W.ASPECT                                   # the painting's width on the film's 36 mm tall sensor
FAR = 2.2                                              # the canvas hangs this far in front of the painter's eye
SIZE = {"storyboard": 540, "still": 1080, "motion": 360, "final": 1080, "grey": 270}

take = Take(FILM, beats=[
    Beat("the rock", 10, "Dark. A hoof is set down on granite, and holds. Then he climbs", "The film's own opening, slowed down", at=(.36, .85)),
    Beat("the painting", 8, "The real canvas, whole", "Moves slowly in, until the canvas fills the width", at=(.45,)),
    Beat("out of the frame", 12, "The canvas turns into the world behind it. Then we leave the frame: the planted ground has the shape of the painter's view",
         "Starts at the painter's eye, draws back and climbs", at=(.17, .50, .74, .98)),
    Beat("the world grows", 34, "It sinks to bare earth. Close up, rocks are cut and weathered, firs climb, grass comes through, and each flower opens",
         "One flight: down to the rock, up with the trees, down through the shrubs, along the grass, past every flower, and out to the whole world", at=tuple(x / 34 for x in (1.0, 4.4, 6.2, 9.0, 11.0, 12.9, 14.4, 16.0, 19.0, 21.5, 22.9, 26.6, 30.2, 33.6))),
    Beat("the deer", 10, "Bare form, then his coat. Every hoof stays where it lands, and lights its place", "Beside him as he climbs", at=(.12, .62, .88)),
    Beat("home", 12, "Dawn comes over the world. It becomes the film's last picture", "Flies back to the painter's eye, and rests", at=(.12, .40, .95)),
], events=[Event("hoof on granite", "the rock", 2.5), Event("canvas dissolves", "out of the frame", 0), Event("leaves the frame", "out of the frame", 2.4),
           Event("shape seen", "out of the frame", 9), Event("bare earth", "the world grows", 1.8), Event("rocks", "the world grows", 3.2),
           Event("tall trees", "the world grows", 7.2), Event("shrubs", "the world grows", 12), Event("grass", "the world grows", 17.6), Event("paintbrush", "the world grows", 20),
           Event("lupine", "the world grows", 23.8), Event("seed heads", "the world grows", 27.6), Event("whole world", "the world grows", 32.2), Event("coat", "the deer", 2.8), Event("he stands", "the deer", 8), Event("painter's eye", "home", 6.5)])
S = {k: a for k, (a, _) in take.spans.items()}
TALL = (lambda s: "[" + s.split("    tall = [")[1].split("]")[0] + "]")((HERE / "world.py").read_text(encoding="utf-8"))
EYE = tuple(W.EYE)
AXIS = tuple(W.EYE + W.ray(.5, .5) * 22)
a_, b_, c_, d_ = S["out of the frame"], S["the world grows"], S["the deer"], S["home"]
PLACE = Keys([(a_ + 2.2, EYE), (a_ + 4.6, (-1.6, -6.5, 4.4)), (a_ + 8.2, (-9., -17., 17.)), (b_, (-3., -17., 32.))])
LOOK = Keys([(a_ + 2.2, AXIS), (a_ + 4.6, (0., 16., 3.4)), (a_ + 8.2, (0., 17., 1.)), (b_, (0., 17.5, 0.))])
BACK = Keys([(d_, (-15., -13., 11.)), (d_ + 3.4, (-6., -9.5, 5.2)), (d_ + 6.5, EYE)])
BLOOK = Keys([(d_, (1.2, 14., 1.2)), (d_ + 3.4, (-.3, 17., 2.2)), (d_ + 6.5, AXIS)])
FILMT = Keys([(0, 0.), (2.5, .92), (5.5, 2.1), (8, 3.5), (10, 4.7)])
WALK = Keys([(c_, 4.2), (c_ + 8, 9.2), (c_ + 10, 9.95)])


def on(x, y, h=0.):
    return np.array([x, y, float(W.ground(x, y)) + h])


# ---- the flight through the growing world, in seconds into the beat
_r = W.where(.785, .668)
ROCK = on(_r[0] + .30, _r[1] + .15, .16)                      # the big granite and the one beside it
WOOD = on(-6.0, 32.5)                                   # the three tall firs on the left
LAWN, BRUSH, LUPINE, SEEDS = on(-3.3, 9.0), on(-2.3, 9.7), on(-1.15, 10.2), on(-.05, 9.8)


def ring(c, r, deg, h):
    a = math.radians(deg)
    return np.array(c) + (r * math.cos(a), r * math.sin(a), h)


FLY = Keys([(0, (-3., -17., 32.)), (1.6, (-2., -13., 27.)), (3.2, ring(ROCK, 4.2, -122, 1.5)), (4.9, ring(ROCK, 2.6, -84, .65)), (6.5, ring(ROCK, 2.4, -44, .75)),
                (8.0, ring(WOOD, 8.2, -62, 1.0)), (9.6, ring(WOOD, 7.4, -88, 3.2)), (10.9, ring(WOOD, 9.0, -96, 5.6)), (12.7, on(-2.4, 20.4, 2.3)), (14.4, on(-1.3, 16.0, 1.25)), (16.1, on(-1.9, 11.6, .85)),
                (17.7, ring(LAWN, 1.7, -112, .42)), (19.2, ring(LAWN, .85, -75, .17)), (20.4, ring(BRUSH, .80, -106, .17)), (23.1, ring(BRUSH, .52, -84, .34)),
                (24.2, ring(LUPINE, .82, -104, .20)), (26.9, ring(LUPINE, .56, -82, .38)), (28.0, ring(SEEDS, .78, -102, .20)), (30.5, ring(SEEDS, .46, -80, .40)), (32.6, (13., -17., 15.)), (34., (18., -24., 19.))])
SEE = Keys([(0, (0., 17.5, 0.)), (1.6, (.6, 17.5, 0.)), (3.0, ROCK), (4.9, ROCK), (6.3, ROCK + (0, 0, .1)),
                (8.0, WOOD + (0, 0, 1.6)), (9.6, WOOD + (0, 0, 5.2)), (10.9, WOOD + (.6, 0, 4.6)), (12.7, on(-5.6, 24.4, .9)), (14.4, on(-4.5, 19.4, .55)), (16.1, on(-4.0, 15.0, .35)),
                (17.7, LAWN + (0, .1, .10)), (19.2, LAWN + (.1, .1, .12)), (20.4, BRUSH + (0, 0, .12)), (23.1, BRUSH + (0, 0, .25)),
                (24.2, LUPINE + (0, 0, .13)), (26.9, LUPINE + (0, 0, .30)), (28.0, SEEDS + (0, 0, .15)), (30.5, SEEDS + (0, 0, .33)), (32.6, (1.6, 17., 2.6)), (34., (2.3, 17.5, 3.2))])


def fly(x):
    p, q = np.array(FLY(x)), np.array(SEE(x))
    p[2] = max(p[2], float(W.ground(p[0], p[1])) + .10)
    return p, q


def lens_at(t):
    """Outside, a little wider than the film's own lens."""
    return lerp(W.LENS, 36., ramp(t, a_ + 2.2, a_ + 6)) if t < d_ else lerp(36., W.LENS, ramp(t, d_ + 2, d_ + 6.5))


def view(t):
    """Camera place, target and lens for every beat with the canvas in it."""
    if t < a_:                                         # the canvas alone: seen from behind the painter's eye
        back = 1.05 * (1 - ramp(t, S["the painting"] + 2.6, a_))
        d = np.array(AXIS) - W.EYE
        return tuple(W.EYE - d / np.linalg.norm(d) * back), AXIS, W.LENS
    if b_ <= t < c_:
        p, q = fly(t - b_)
        return tuple(p), tuple(q), lens_at(t)
    if t < d_:
        return PLACE(t), LOOK(t), lens_at(t)
    return BACK(t), BLOOK(t), lens_at(t)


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


def block(mat):
    """The hill cut down to what the painting sees: a slab of earth in the shape of the painter's view."""
    ys, ss = np.linspace(-1.6, 41.5, 330), np.linspace(-1, 1, 190)
    half = np.interp(ys, [-1.6, 2, 12.4, 14.2, 41.5], [1.7, 4.3, 9.3, 13.9, 14.6]) + .12 * np.sin(2.1 * ys) + .07 * np.sin(5.3 * ys)
    X, Y = half[:, None] * ss, np.repeat(ys[:, None], len(ss), 1)
    top = np.stack([X, Y, W.ground(X, Y)], -1)
    n, m = X.shape
    i = np.arange(n * m).reshape(n, m)
    v, f = [top.reshape(-1, 3)], [np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)]
    r = np.random.default_rng(4)
    col = [np.array([.075, .046, .026]) * r.uniform(.6, 1.3, (n * m, 1))]
    rim = np.r_[i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]
    edge, layers, base = v[0][rim], 26, n * m
    for k in range(layers + 1):
        a = k / layers
        ring = edge.copy()
        ring[:, 2] = edge[:, 2] * (1 - a) + (-2.6 + .22 * np.sin(edge[:, 0] * 1.3) + .2 * np.sin(edge[:, 1] * .9)) * a
        mid = np.array([0, 20.])
        ring[:, :2] += (mid - ring[:, :2]) * (.045 * a ** 1.6 + .006 * r.random((len(rim), 1)) * (k > 0))
        v.append(ring)
        tone = np.array([.080, .046, .026]) * (1 - a) + np.array([.11, .092, .078]) * a
        col.append(tone * (.62 + .5 * (math.sin(k * 1.9) * .5 + .5)) * r.uniform(.75, 1.2, (len(rim), 1)))
    L = len(rim)
    j = np.arange(L)
    for k in range(layers):
        p, q = base + k * L, base + (k + 1) * L
        f.append(np.stack([p + j, q + j, q + (j + 1) % L, p + (j + 1) % L], -1))
    return K.mesh("block", np.concatenate(v), np.concatenate(f), np.concatenate(col), mat, True)


def glow(name, colour):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    N = K.Nodes(m.node_tree)
    e = N("ShaderNodeEmission", {0: (*colour, 1), 1: 0.})
    clear = N("ShaderNodeBsdfTransparent")
    add = N("ShaderNodeAddShader", {0: (e, 0), 1: (clear, 0)})
    N("ShaderNodeOutputMaterial", {0: (add, 0)})
    return e.inputs[1], m


def tube(name, a, b, r, mat):
    a, b = np.array(a, float), np.array(b, float)
    z = (b - a) / np.linalg.norm(b - a)
    x = np.cross(z, (0, 0, 1.)); x /= np.linalg.norm(x)
    y, w = np.cross(z, x), np.linspace(0, 2 * np.pi, 9)[:-1]
    ring = np.cos(w)[:, None] * x + np.sin(w)[:, None] * y
    s = np.arange(8)
    o = K.mesh(name, np.r_[ring * r[0], b - a + ring * r[1]], np.stack([s, (s + 1) % 8, (s + 1) % 8 + 8, s + 8], -1), None, mat, True)
    o.location = a
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


@take.scene
def build(look):
    s = bpy.context.scene
    inner = W.build(look)
    c = dict(zip(inner.__code__.co_freevars, (x.cell_contents for x in inner.__closure__)))      # the film's own parts
    walk, way, body, fur, lamp, wash, glade, haze, seen, lit = (c[k] for k in "walk way body fur lamp wash glade haze seen lit".split())
    tier = next((k for k, v in W.SHRINK.items() if s.render.resolution_x == v and (v != 1080 or k == ("final" if s.cycles.samples == 128 else "still"))), "storyboard")
    s.render.resolution_x, s.render.resolution_y = SIZE[tier], SIZE[tier] * 16 // 9
    cam = s.camera
    cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", WIDE
    N = {o.name: o for o in s.collection.objects}
    pick = lambda *names: [o for n, o in N.items() if n.startswith(names)]  # noqa: E731
    outer = pick("hill", "ridge", "below")
    spec = {}                                           # height and width of each tall fir, as world.py planted it
    for n, (u, top, far, wd) in enumerate(eval(TALL)):
        q = W.EYE + W.ray(u, top) * far / W.ray(u, top)[1]
        spec[n] = (q[2] - float(W.ground(q[0], q[1])), wd)
    slab = block(K.leafy("earth", 0, .95, 0, .8))

    # ---- what grows, when it starts (seconds into the beat), and how long its wave takes
    beds = []
    for names, start, spread in ((("turf", "litter", "grass"), 12.4, 5.2), (("thicket",), 10.9, 4.4), (("young firs",), 10.2, 1.8), (("low bushes", "stone cover"), 23.5, 3.),
                                 (("russet", "gold", "green", "deep"), 20., 9.), (("paintbrush", "lupine", "buds", "way", "first"), 22., 8.)):
        for o in pick(*names):
            n = len(o.data.vertices)
            p, z = np.empty(n * 3, np.float32), np.empty(n, np.float32)
            o.data.vertices.foreach_get("co", p)
            o.data.attributes["size"].data.foreach_get("value", z)
            p = p.reshape(-1, 3)
            late = np.clip((p[:, 1] - 2) / 34, 0, 1)
            if start < 15:                                  # the wood and the turf fill in from the back, following the camera down
                late = 1 - late if names[0] == "turf" else np.clip((31 - p[:, 1]) / 17, 0, 1)
            jit = np.random.default_rng(n).random(n) * .35
            begin = start + spread * late + jit
            # nothing grows where the camera flies, or between it and what it looks at, until it has gone by
            wood = names[0] in ("thicket", "young firs")
            room = 1.7 if names[0] in ("thicket", "young firs") else .80
            for x in np.arange(2.4, 31.4, .1):
                a, b = fly(x)
                if np.linalg.norm(b - a) > 12:
                    a, b = a, a + (b - a) * .05
                w = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, .5 if wood else 1)
                off = np.linalg.norm(p - (a + (b - a) * w[:, None]), axis=1)
                hit = off < (room * (1 - .55 * w) if names[0] not in ("turf", "litter", "grass") else .30 * (1 - .6 * w))
                begin[hit] = np.maximum(begin[hit], x + .8)
            if names[0] not in ("turf", "litter", "grass"):          # and each flower has clear ground around it while we look
                for c, until in ((BRUSH, 23.8), (LUPINE, 27.6), (SEEDS, 31.0)):
                    hit = np.linalg.norm(p[:, :2] - c[:2] - (0, .15), axis=1) < .85
                    begin[hit] = np.maximum(begin[hit], until + jit[hit])
            beds.append((o, z, begin, late))
    solid = [(o, 3.0 + .12 * k, .9) for k, o in enumerate(pick("granite", "step")) if o.name not in ("granite 5", "granite 8")]
    spires = sorted(pick("spire"), key=lambda o: o.location.x)

    # ---- what forms in front of the lens: the same rocks and trees as in the film, and a few flowers of the same recipes
    forms = []                                          # object, how it looks at g, start, how long, only in this beat
    for seed, size, start in ((5, (.60, .45, .40), 2.9), (8, (.42, .40, .34), 3.5)):
        forms.append([N[f"granite {seed}"], G.Rock(seed, size).at, start, 3.1, False])
    for k, o in enumerate(spires):
        n = int(o.name.split()[1])
        far = np.array(o.location)[:2] - WOOD[:2]
        close = np.hypot(*far) < 3.2
        fir = G.Fir(100 + n, spec[n][0], spec[n][1], ragged=.45, dense=1.5, needle=1.75)
        assert len(fir.r.v) == len(o.data.vertices), o.name
        forms.append([o, fir.at, 99. if close else 9.0 + .10 * k, 3.4, False])
        if close:                                       # the ones we fly beside, with real thin needles
            fir = G.Fir(100 + n, spec[n][0], spec[n][1], ragged=.45, dense=1.5, needle=1.75, needles=True)
            print("close fir", n, len(fir.r.v), "points")
            o2 = K.mesh(f"close fir {n}", *fir.mesh, o.data.materials[0])
            o2.location = o.location
            forms.append([o2, fir.at, 6.7 + .35 * (k % 3), 4.7, True])
    leaf = N["paintbrush"].modifiers[0].node_group and bpy.data.materials["leaf"]
    r = np.random.default_rng(12)

    def bloom(name, make, c, spots, start, **kw):
        for i, (dx, dy, z) in enumerate(spots):
            fl = G.Flower(make, 900 + i, **kw)
            o = K.mesh(f"close {name} {i}", *fl.mesh, leaf, True)
            o.location, o.scale, o.rotation_euler.z = on(c[0] + dx, c[1] + dy, -.004), (z,) * 3, r.uniform(0, 6)
            forms.append([o, fl.at, start + .20 * i, 3.6, True])
    bloom("paintbrush", P.paintbrush, BRUSH, ((0, 0, 1.), (.17, .12, .85), (-.19, .16, .95), (.05, .34, 1.1), (-.36, .40, 1.), (.40, .42, .9)), 19.3)
    bloom("lupine", P.lupine, LUPINE, ((0, 0, 1.), (.20, .15, .85), (-.22, .20, .9), (.08, .42, 1.05), (-.42, .44, 1.)), 23.0)
    bloom("seeds", P.bud, SEEDS, ((0, 0, 1.), (.15, .10, .85), (-.17, .16, .95), (.10, .36, 1.1), (-.34, .40, 1.)), 25.8)
    # shrubs beside the flight, in the thicket's own kinds, unfolding leaf by leaf
    for i, (x, y, start, kind) in enumerate(((-5.4, 23.0, 11.6, "green"), (-4.0, 21.6, 11.9, "bright"), (-5.0, 19.8, 12.3, "green"), (-3.7, 18.8, 12.6, "bright"), (-5.6, 17.8, 12.9, "gold"),
                                             (-4.2, 16.9, 13.3, "green"), (-5.2, 15.7, 13.8, "bright"), (-6.6, 16.4, 13.5, "deep"), (-4.1, 14.9, 14.1, "green"),
                                             (-2.9, 17.3, 12.9, "russet"), (-3.1, 15.9, 13.5, "russet"), (-3.0, 14.3, 14.0, "gold"), (-3.7, 13.5, 14.3, "russet"), (-4.7, 13.7, 14.4, "deep"),
                                             (-2.8, 13.0, 14.6, "green"), (-4.1, 12.6, 14.8, "russet"), (-5.3, 12.8, 14.7, "russet"), (-3.3, 12.2, 15.0, "bright"),
                                             (-2.6, 18.6, 12.4, "green"), (-2.2, 15.0, 13.8, "deep"), (-3.4, 20.2, 12.0, "russet"), (-2.4, 14.0, 14.2, "russet"), (-4.6, 16.4, 13.2, "russet"), (-3.5, 16.7, 13.0, "green"))):
        big = i < 9
        fl = G.Flower(P.shrub, 1200 + i, **(dict(size=1.5, leaf=.105, kind=kind, leaves=1900, stems=34) if big else dict(size=.62, leaf=.044, kind=kind, leaves=900, stems=26)))
        o = K.mesh(f"close shrub {i}", *fl.mesh, leaf, True)
        o.location, o.scale = on(x, y, -.01), ((.62, .78, .7)[i % 3] if big else 1.,) * 3
        forms.append([o, fl.at, start - .7, 3.4, True])
    for i, (c, start) in enumerate(((LAWN, 17.3), (BRUSH, 18.3), (LUPINE, 20.5), (SEEDS, 22.5))):
        q = np.c_[r.normal(c[0], .62, 190), r.normal(c[1] + .30, .55, 190)]
        if i:
            q = q[np.hypot(q[:, 0] - c[0], q[:, 1] - c[1]) > .10]
            q = q[~((q[:, 1] < c[1]) & (r.random(len(q)) < .55))]
        lane_ = np.array([fly(x)[0][:2] for x in np.arange(17.2, 30.8, .1)])
        q = q[np.linalg.norm(q[:, None] - lane_[None], axis=2).min(1) > .30]                # none in front of the lens
        lawn = G.Grass(40 + i, q, W.ground, .30 if not i else .11)
        v0, c0 = lawn.at(1.)
        forms.append([K.mesh(f"close grass {i}", v0, lawn.f, c0, leaf, True), lawn.at, start, 2.6, True])
    shown = {}

    # ---- a light where each hoof lands
    landed = []
    ring_mats = []
    for k in range(4):
        for n in range(-14, 1):
            q = (n - gait.PHASE[k]) * gait.STRIDE
            t0 = next((x for x in np.arange(2.6, 9.7, 1 / 60) if way(x) >= q), None)
            if t0 is None or way(2.6) >= q:
                continue
            p = walk._spot(k, n)
            a = np.linspace(0, 2 * np.pi, 41)[:-1]
            rr = np.c_[np.cos(a), np.sin(a), 0 * a]
            e, m = glow(f"mark {k} {n}", (1., .58, .22))
            i = np.arange(40)
            o = K.mesh(f"mark {k} {n}", np.r_[rr * .055, rr * .075], np.stack([i, (i + 1) % 40, (i + 1) % 40 + 40, i + 40], -1), None, m)
            o.location = p + (0, 0, .035)
            landed.append((t0, o, e))
    # his skin, blended from plain clay to its own colours as the coat grows
    skin = body.data.materials[0].node_tree
    tint = next(n for n in skin.nodes if n.type == "HUE_SAT")
    blend = K.Nodes(skin)("ShaderNodeMix", data_type="RGBA")
    blend.inputs[6].default_value = (.42, .33, .26, 1)
    skin.links.new(tint.inputs["Color"].links[0].from_socket, blend.inputs[7])
    skin.links.new(blend.outputs[2], tint.inputs["Color"])
    hairs = np.empty(len(fur.data.points) * 3, np.float32)
    per = len(fur.data.points) // len(fur.data.curves)

    # ---- the last shot's sky is behind everything. Only what the camera sees of it turns; its light stays put
    wt = s.world.node_tree
    co = next(n for n in wt.nodes if n.type == "TEX_COORD")
    WN = K.Nodes(wt)
    turned = WN("ShaderNodeMapping", {"Vector": (co, "Generated")}, vector_type="POINT")
    yaw = turned.inputs["Rotation"]
    look_ = WN("ShaderNodeMix", {0: (WN("ShaderNodeLightPath"), 0), 4: (co, "Generated"), 5: (turned, 0)}, data_type="VECTOR")
    for link in list(co.outputs["Generated"].links):
        if link.to_node not in (turned, look_):
            wt.links.new(look_.outputs[1], link.to_socket)

    # ---- outside, the world is a model under that sky: one big soft light from the left, a cool one behind
    key = scene.area("room key", (-26, -8, 26), (0, 20, 0), 16, 1.0, color=(1., .84, .66))
    rim = scene.area("room rim", (20, 50, 24), (0, 20, 1), 14, 1.0, color=(.92, .88, .95))
    for o in (key, rim):
        o.visible_camera = False

    def pose(t):
        beat = next(k for k, (a, b) in take.spans.items() if t < b or k == "home")
        x = t - S[beat]
        film = FILMT(t) if beat == "the rock" else WALK(t) if beat == "the deer" else 20 + (t - a_) * .6 if t < d_ else 20 + (t - d_)
        inner(film)
        inside = beat == "the rock"
        for o in outer:
            o.hide_render = not inside
        slab.hide_render = inside
        cam.data.sensor_fit, cam.data.sensor_width = "HORIZONTAL", WIDE
        for d in (key.data, rim.data):
            d.energy = 0

        # ---- growth
        grows = beat == "the world grows"
        gone = ramp(x, 0, 1.7) if grows else 0
        for o, z, start, late in beds:
            if grows:
                u = np.clip((x - start) / .9, 0, 1)
                g = np.maximum(1 - ramp(x, 0, 1.7), 1 - (1 - u) ** 3 * (1 + 2.2 * u)) if x > 1.7 else np.full(len(z), 1 - gone)
                if x > 1.7:
                    g = 1 - (1 - u) ** 3 * (1 + 2.2 * u)
            else:
                g = 1.
            o.data.attributes["size"].data.foreach_set("value", (z * g).astype(np.float32))
            o.data.update()
        for o, start, long in solid:
            g = 1. if not grows else max(1 - gone, 0) if x <= 1.7 else ramp(x, start, start + long)
            o.scale = (max(g, 1e-4) ** .8,) * 2 + (max(g, 1e-4),)
            o.hide_render = g < .002
        for o, at, start, long, only in forms:
            g = 1. if not grows else max(1 - gone, 0) if x <= 1.7 and not only else min(max((x - start) / long, 0), 1)
            o.hide_render = g < .004 or (only and not grows)
            if not o.hide_render and shown.get(o.name, 1.) != g:
                G.put(o, at(g))
                shown[o.name] = g
        body.hide_render = fur.hide_render = grows

        # ---- the deer
        bare = beat == "the deer"
        blend.inputs[0].default_value = ramp(x, 2.4, 4.4) if bare else 1.
        for t0, o, e in landed:
            age = film - t0
            e.default_value = 2.6 * math.exp(-max(age, 0) / 1.1) if bare and age >= 0 else 0
            o.hide_render = e.default_value < .02
            o.scale = (1 + .9 * ramp(age, 0, .5),) * 3
        if bare:
            g = ramp(x, 2.6, 4.6)
            fur.hide_render = g < .02
            if .02 <= g < 1:
                a = fur.data.attributes["position"].data
                a.foreach_get("vector", hairs)
                h = hairs.reshape(-1, per, 3)
                K.comb(fur, h[:, :1] + (h - h[:, :1]) * g)
        yaw.default_value[2] = 0.
        if inside:
            return

        # ---- the camera outside, and the room
        if bare:
            f = np.array(walk.frame(way(film))[0])
            p = np.array(Keys([(c_, (2.6, -3.0, .75)), (c_ + 4.5, (2.9, -2.4, 1.0)), (c_ + 10, (2.3, -3.6, 1.15))])(t)) + (f[0], f[1], f[2])
            q = f + (0, 0, Keys([(c_, .55), (c_ + 10, .95)])(t))
            scene.camera(tuple(p), tuple(q), 40, fstop=4)
        else:
            p, q, f = view(t)
            scene.camera(p, q, f, fstop=lerp(16., 4., ramp(12 - math.dist(p, q), 0, 10)) if grows and 2.5 < x < 31.6 else None)
        out = 0. if bare else ramp(t, a_ + 2.2, a_ + 5.5) if t < d_ else 1 - ramp(t, d_ + 3.2, d_ + 6.0)
        dawn = 1. if t < d_ else ramp(t, d_ + .3, d_ + 5.5)
        dim = lerp(1., .10, out)
        seen.default_value *= lerp(.38, 1., dawn)
        f = np.array(cam.matrix_world.to_3x3().col[2]) * -1
        yaw.default_value[2] = 0. if bare else .8 * math.atan2(f[0], f[1])          # the sky follows the view, so amber and lavender both stay in it
        lit.default_value *= lerp(1., .55, out) * lerp(.35, 1, dawn)
        for d in (lamp, wash, glade, haze):
            d.energy *= lerp(.10, 1., dawn)
        key.data.energy = 52000 * (out if t < d_ else 1 - ramp(t, d_ + 3.2, d_ + 6.2)) * lerp(.16, 1, dawn)
        rim.data.energy = 42000 * (out if t < d_ else 1 - ramp(t, d_ + 3.2, d_ + 6.2)) * lerp(.5, 1, dawn)

    return pose


def track():
    n = take.frame_count("film")
    path = FILM / "track.json"
    path.write_text(json.dumps({"fps": take.fps, "seconds": take.seconds, "beats": take.spans, "board": {i: t for i, t, _ in take.board()},
                                "canvas": [[[round(v, 5) for v in p] for p in corners(i / take.fps)] if S["the painting"] <= i / take.fps else None for i in range(n + 1)]}), encoding="utf-8")
    print("track:", path)


if __name__ == "__main__":
    if sys.argv[-1] == "track":
        track()
    elif "part" in sys.argv:                            # part motion 360 480: only these frames, so runs can share the work
        stage, one, two = sys.argv[-3:]
        fps = {"motion": 12, "final": take.fps}[stage]
        take.frames("film", str(FILM / "renders" / stage), int(one), int(two) - 1, stage, "cycles", fps, False)
    else:
        take.main()
