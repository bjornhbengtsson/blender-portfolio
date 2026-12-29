"""Hinds' Feet on High Places. Stages and approvals: BLENDER_FILM_WORKFLOW.md in the blender-portfolio repo.

  blender -b -P film.py -- storyboard            (or: python film.py storyboard, with the bpy wheel)
  storyboard --only 3 9 | looks --only 2 5 | stills --only 9 | motion | final --test | final | events | check

Everything is laid out from the painting: EYE and AXIS are the painter's viewpoint, and where() turns a place on the
canvas into a place in the meadow. The frame has the painting's own shape.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILM = HERE.parents[0]
sys.path[:0] = [str(FILM / "tools"), str(HERE)]

import bpy  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import numpy as np  # noqa: E402

import blend as K  # noqa: E402
import deer as D  # noqa: E402
import flora as P  # noqa: E402
import gait  # noqa: E402
from flightkit import scene  # noqa: E402
from flightkit.curves import Keys, lerp, ramp  # noqa: E402
from flightkit.take import Beat, Event, Take  # noqa: E402

ASPECT = 1652 / 2245                                   # the painting, width over height
EYE = np.array([0., 0., 1.60])
UP = math.radians(4.0)                                 # the painter looks slightly up the slope
HALF = math.tan(math.radians(20.45))                   # half the frame height at 1 m
LENS = 18 / HALF                                       # 36 mm tall sensor
BUCK = (.4830, .5830)                                  # his feet on the canvas, across and down
SHRINK = {"storyboard": 540, "still": 1080, "motion": 288, "final": 1080, "grey": 270}

take = Take(FILM, beats=[
    Beat("a sure foot", 3.0, action="Dark. A hoof comes down on granite, and holds. It does not slip",
         camera="At the height of the rock, almost still", at=(.10, .80)),
    Beat("climbing", 4.0, action="He climbs. The first light runs up the hill behind him and reaches his feet",
         camera="Low beside his feet, letting him come past; the valley falls away behind", at=(.30, .62, .95)),
    Beat("set on high", 3.0, action="The last step. He stands",
         camera="Rises from his feet up his body as it turns to follow him", at=(.35, .95)),
    Beat("he looks", 3.0, action="An ear turns. He looks back at us",
         camera="Slows to a stop, close", at=(.95,)),
    Beat("the painting", 7.0, action="The forest opens around him, as painted. The verse appears",
         camera="Draws back to the painter's own viewpoint and holds; only the wind moves", at=(.22, 1.0)),
], events=[Event("hoof on granite", "a sure foot", 1.0), Event("light reaches his feet", "climbing", .6),
           Event("last hoof set", "set on high", 2.0), Event("ear turns", "he looks", .2),
           Event("eyes meet", "he looks", 1.9), Event("painting frame", "the painting", 3.4), Event("verse", "the painting", 3.0)])


def ground(x, y):
    """Height of the hill. It lifts gently to the buck, then climbs behind him."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    up = np.maximum(y, 0) / 22
    z = 1.78 * up ** 1.6
    z = np.minimum(z, 1.78 * (30 / 22) ** 1.6 + .25 * np.tanh(np.maximum(y - 30, 0) / 6))      # level behind the trees
    bump = .10 * np.sin(.9 * x + .5 * np.sin(.6 * y)) * np.sin(.7 * y + 1) + .045 * np.sin(2.3 * x + 1.1) * np.sin(2.0 * y)
    z = z + bump * np.clip(y / 6, 0, 1) * .8
    brow = np.maximum(-.6 * x - .8 * y - 1.0, 0)                          # behind the painter and to the left, the hill falls away
    return z - np.minimum(.035 * brow ** 2, 90) * (brow > 0)


def ray(u, w):
    """Direction from the painter through a place on the canvas (0 to 1 across and down)."""
    a, b = (2 * u - 1) * HALF * ASPECT, (1 - 2 * w) * HALF
    c, s = math.cos(UP), math.sin(UP)
    return np.array([a, c - b * s, s + b * c])


def where(u, w):
    """The place on the hill seen at (u, w) on the canvas."""
    d = ray(u, w)
    t = np.linspace(2, 60, 6000)
    p = EYE + d * t[:, None]
    hit = np.argmax(p[:, 2] < ground(p[:, 0], p[:, 1]))
    return p[hit]


def canvas(p):
    """Where points land on the canvas, and how far off they are."""
    q = np.asarray(p, float) - EYE
    c, s = math.cos(UP), math.sin(UP)
    f, z = q[:, 1] * c + q[:, 2] * s, -q[:, 1] * s + q[:, 2] * c
    f = np.maximum(f, 1e-3)
    return (q[:, 0] / f / HALF / ASPECT + 1) / 2, (1 - z / f / HALF) / 2, f


def paint_of(x, y):
    """Colour of the painting where this spot on the hill appears, softly blurred, sRGB 0 to 1."""
    img = bpy.data.images.load(str(HERE / "painting.jpg"), check_existing=True)
    img.scale(135, 184) if img.size[0] != 135 else None
    a = np.array(img.pixels[:], np.float32).reshape(184, 135, 4)[::-1, :, :3]
    u, w, _ = canvas(np.c_[x, y, ground(x, y) + .15])
    i, j = np.clip((w * 184).astype(int), 0, 183), np.clip((np.abs((u % 2 + 2) % 2 - 0) * 135).astype(int), 0, 269)
    j = np.where(j > 134, 269 - j, j)                                   # beyond the edges, carry on as a mirror
    return a[i, j]


def sky():
    """Amber low on the left, lavender on the right, as painted. Weaker as a light than as a backdrop."""
    w = bpy.context.scene.world
    t = w.node_tree
    t.nodes.clear()
    N = K.Nodes(t)
    co = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ", {0: (co, "Generated")})
    side = N("ShaderNodeMapRange", {"Value": (sep, 0), "From Min": -.24, "From Max": .26}, interpolation_type="SMOOTHSTEP")
    across = N("ShaderNodeValToRGB", {0: (side, 0)})
    e = across.color_ramp.elements
    e[0].position, e[0].color = 0, (1.0, .70, .31, 1)
    e[1].position, e[1].color = 1, (.27, .265, .345, 1)
    mid = e.new(.5)
    mid.color = (.62, .47, .33, 1)
    high = N("ShaderNodeMapRange", {"Value": (sep, 2), "From Min": .10, "From Max": .55})
    top = N("ShaderNodeMix", {"Factor": (high, 0), "A": (across, 0), "B": (.40, .36, .36, 1)}, data_type="RGBA") if False else None  # noqa: F841
    dim = N("ShaderNodeHueSaturation", {"Color": (across, 0), "Value": 1.0})
    fall = N("ShaderNodeMapRange", {"Value": (high, 0), "To Min": 1.0, "To Max": .62})
    t.links.new(fall.outputs[0], dim.inputs["Value"])
    sun = N("ShaderNodeVectorMath", {0: (co, "Generated"), 1: (-.42, -.905, .07)}, operation="DOT_PRODUCT")
    halo = N("ShaderNodeMapRange", {"Value": (sun, "Value"), "From Min": .80, "From Max": 1.0, "To Min": 0., "To Max": 1.0}, interpolation_type="SMOOTHERSTEP")
    glow = N("ShaderNodeMix", {"Factor": (halo, 0)}, data_type="RGBA", blend_type="MIX")
    t.links.new(dim.outputs[0], glow.inputs[6])
    glow.inputs[7].default_value = (1.7, .80, .30, 1)
    dim = glow
    lp = N("ShaderNodeLightPath")
    seen = N("ShaderNodeBackground", {0: (dim, 2), 1: 1.0})
    lit = N("ShaderNodeBackground", {0: (dim, 2), 1: .28})
    mix = N("ShaderNodeMixShader", {0: (lp, 0), 1: (lit, 0), 2: (seen, 0)})
    N("ShaderNodeOutputWorld", {0: (mix, 0)})
    return seen.inputs[1], lit.inputs[1]


def scatter(rng, n, x0, x1, y0, y1):
    """Random places on the hill, thinner with distance."""
    y = y0 + (y1 - y0) * rng.random(n) ** 1.15
    half = np.maximum(np.abs([x0, x1]).max() * (.35 + .65 * (y - y0) / (y1 - y0)), 2.2)
    x = rng.uniform(-1, 1, n) * half
    return x, y


@take.scene
def build(look):
    s = bpy.context.scene
    tier = next((k for k, t in {"storyboard": 25, "still": 64, "motion": 12, "final": 192, "grey": 8}.items() if s.cycles.samples == t), "storyboard")
    w = SHRINK[tier]
    s.render.resolution_x, s.render.resolution_y = w, round(w / ASPECT / 2) * 2
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.transmission_bounces, s.cycles.glossy_bounces = 3, 2, 2, 1
    s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, .03
    if tier == "final":
        s.cycles.samples, s.cycles.adaptive_threshold = 128, .025
    if tier == "motion":
        s.cycles.samples, s.cycles.max_bounces, s.cycles.adaptive_threshold = 7, 2, .08
    s.cycles.sample_clamp_indirect = 2.0
    s.view_settings.look = "AgX - Medium High Contrast"
    rng = np.random.default_rng(7)
    leaf, needle = K.leafy("leaf", .38, .50, .36), K.leafy("needle", .22, .6, .22)
    stone, soil = K.leafy("stone", 0, .80, 0, 1.0), K.leafy("soil", 0, .95, 0, .8)

    # ---- the hill
    gx, gy = np.meshgrid(np.r_[-140:-13:50j, -12.8:11.8:200j, 12:60:25j], np.r_[-140:-5:50j, -4:40:300j, 41:80:24j], indexing="ij")
    v = np.stack([gx, gy, ground(gx, gy)], -1).reshape(-1, 3)
    i = np.arange(len(v)).reshape(gx.shape)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    soilc = np.array([.055, .034, .020]) * rng.uniform(.6, 1.3, (len(v), 1))
    K.mesh("hill", v, q, soilc, soil, True)

    # ---- granite, where it is painted
    stones = [((.578, .862), (.40, .34, .27), 11), ((.785, .668), (.60, .45, .40), 5), ((.850, .662), (.42, .40, .34), 8),
              ((.150, .955), (.40, .24, .08), 21), ((.655, .755), (.30, .24, .13), 31), ((.645, .905), (.17, .14, .08), 41),
              ((.745, .975), (.22, .18, .10), 51)]
    clear = []
    for (u, w_), size, seed in stones:
        p = where(u, w_)
        rv, rf, rc = P.boulder(seed, size)
        o = K.mesh(f"granite {seed}", rv, rf, rc, stone, True)
        o.location = (p[0], p[1] + size[1] * .5, ground(p[0], p[1]) + size[2] * .42)
        o.rotation_euler.z = seed * .7
        clear.append((p[0], p[1] + size[1] * .5, max(size[:2]) * .80))

    # ---- where he comes from: straight up the meadow, turning to the right as he arrives
    at = where(*BUCK)
    end = math.radians(-46)
    qs = np.linspace(-9, 0, 901)
    yaw = end * np.clip((qs + 3.6) / 3.6, 0, 1) ** 2 * (3 - 2 * np.clip((qs + 3.6) / 3.6, 0, 1)) + math.radians(-6) * np.clip(-qs / 3.6, 0, 1)
    px = at[0] - np.cumsum((-np.sin(yaw) * .01)[::-1])[::-1]
    py = at[1] - np.cumsum((np.cos(yaw) * .01)[::-1])[::-1]
    px, py = px - px[-1] + at[0], py - py[-1] + at[1]

    def trail(q):
        return np.interp(q, qs, px), np.interp(q, qs, py), np.interp(q, qs, yaw)
    slabs = []
    for q, side, size, seed in ((-3.10, -.13, (.44, .40, .25), 71), (-4.15, .30, (.36, .30, .20), 72), (-4.75, -.40, (.34, .28, .20), 74)):
        x, y, h = trail(q)
        x, y = x + side * math.cos(h), y + side * math.sin(h)
        rv, rf, rc = P.boulder(seed, (1, 1, 1), 7 if seed == 71 else 6)
        rv[:, 2] = np.where(rv[:, 2] > .45, .45 + .22 * (rv[:, 2] - .45), rv[:, 2])       # worn flat on top
        rv = rv * size
        a = seed * 1.3
        rv = np.c_[rv[:, 0] * math.cos(a) - rv[:, 1] * math.sin(a) + x, rv[:, 0] * math.sin(a) + rv[:, 1] * math.cos(a) + y, rv[:, 2] + float(ground(x, y)) + .02]
        K.mesh(f"step {seed}", rv, rf, rc, stone, True)
        slabs.append(BVHTree.FromPolygons(rv.tolist(), rf.tolist()))
        clear.append((x, y, max(size[:2]) * .92))

    def floor(x, y):
        z = float(ground(x, y))
        for tree in slabs:
            hit = tree.ray_cast((x, y, 20.), (0, 0, -1.))[0]
            if hit:
                z = max(z, hit.z)
        return z

    # ---- the buck
    at = where(*BUCK)
    base = np.array([at[0], at[1], ground(at[0], at[1]) - .02])
    heading = math.radians(-46)                                        # rump toward us, body away to the right
    ch, sh = math.cos(heading), math.sin(heading)
    turn = np.array([[ch, -sh, 0], [sh, ch, 0], [0, 0, 1]])
    offset = base - turn @ np.array([0, .0, 0])
    buck, hide, hairm = D.Deer(), K.leafy("hide", 0, .7, 0), K.leafy("coat", .22, .5, 0)
    coat = D.Coat(buck, 35000 if tier in ("motion", "grey") else 210000)
    body = K.mesh("buck", buck.v, buck.f, buck.color * .8, hide, True)
    body.data.materials.append(scene.material("eye", (.012, .006, .003), .03))
    body.data.polygons.foreach_set("material_index", (buck.part[buck.f] == 3).all(1).astype(np.int32))
    fur = K.hair("fur", coat.at(buck.v), coat.color, .0011 if tier == "motion" else .00062, hairm)

    walk = gait.Walk(buck, trail, floor)
    lane = np.array([trail(q)[:2] for q in np.linspace(-6.0, .5, 60)])

    def beside(x, y):
        """Distance to his way up the hill."""
        return np.sqrt(((np.asarray(x)[:, None] - lane[None, :, 0]) ** 2 + (np.asarray(y)[:, None] - lane[None, :, 1]) ** 2).min(1))

    def stands(x, y, r=.55):
        """True where nothing should grow: on the granite, under his feet, or in the camera's way."""
        bad = ((x - base[0]) ** 2 + ((y - base[1]) * 1.0) ** 2) < r ** 2
        for cx, cy, cr in lens_way:
            bad |= (x - cx) ** 2 + (y - cy) ** 2 < max(cr, .8 * r) ** 2
        for cx, cy, cr in clear:
            bad |= (x - cx) ** 2 + (y - cy) ** 2 < cr ** 2
        return bad

    wild = []
    lens_way = []
    q0 = (-5 - gait.PHASE[0]) * gait.STRIDE                    # the moment the front left hoof lands on the first slab
    p1 = walk._spot(0, -5)
    lens_way += [(p1[0] + .60, p1[1] + 1.20, .42), (p1[0] + 1.0, p1[1] + 1.42, .42), (p1[0] + 1.35, p1[1] + .85, .45), (p1[0] + 1.5, p1[1] + .35, .45), (p1[0] + .35, p1[1] + .60, .30),
                 (p1[0] + .10, p1[1] + .20, .20), (p1[0] + .22, p1[1] + .40, .24), (p1[0] + .48, p1[1] + .95, .34),
                 (.42, 19.0, .50), (.45, 18.4, .5), (.38, 17.6, .5), (0., 18.6, .4)]

    def plant(name, makers, x, y, size, mat, lean=.12, stir=.10, sink=.02):
        protos = [K.mesh("p", *m, mat, link=False) for m in makers]
        n = len(x)
        rot = np.c_[rng.normal(0, lean, (n, 2)), rng.uniform(0, 6.283, n)]
        o = K.instances(name, protos, np.c_[x, y, ground(x, y) - sink], rot, size, rng.integers(0, len(protos), n))
        if stir:
            wild.append((o, rot, x, y, stir, rng.uniform(0, 6.283, n)))
        return o

    # ---- the forest: the spires of the painting first, then the wall of young firs under them
    tall = [(.078, .000, 31, .19), (.170, .045, 33, .15), (.192, .030, 34, .15), (.386, .074, 38, .135), (.427, .080, 39, .13),
            (.477, .147, 39, .13), (.535, .103, 40, .125), (.584, .165, 40, .12), (.618, .128, 39, .13), (.667, .213, 41, .11),
            (.823, .000, 30, .185), (.940, .130, 32, .16), (.995, .180, 33, .16), (.712, .292, 42, .10), (-.05, .03, 32, .18),
            (1.09, .05, 32, .18), (-.17, .10, 34, .17), (1.2, .12, 34, .17), (.02, .14, 35, .16), (.30, .235, 40, .12)]
    for k, (u, top, far, wd) in enumerate(tall):
        d = ray(u, top)
        p = EYE + d * far / d[1]
        z0 = float(ground(p[0], p[1]))
        h = p[2] - z0
        o = K.mesh(f"spire {k}", *P.fir(100 + k, h, wd, ragged=.45, dense=1.5, needle=1.75), needle)
        o.location = (p[0], p[1], z0 - .1)
    kinds = [P.fir(200 + k, 3.0, .30, ragged=.15, dense=2.6, needle=1.25, light=2.0) for k in range(5)]
    n = 300
    x, y = rng.uniform(-13, 13, n), 24.6 + 13 * rng.random(n) ** .8
    edge = 24.9 + .55 * np.sin(1.1 * x) - .10 * np.clip(-x, 0, 6) - .22 * np.clip(x - 1.5, 0, 6)     # the wall comes nearer at the sides
    y = np.maximum(y, edge + 1.2 * rng.random(n))
    u, _, _ = canvas(np.c_[x, y, ground(x, y)])
    line = np.interp(u, [-.3, .05, .22, .31, .40, .52, .63, .72, .76, .84, 1.3], [.20, .24, .27, .34, .30, .31, .30, .345, .36, .27, .22])
    top = EYE[2] + (y - 0) * np.tan(UP + np.arctan((1 - 2 * line) * HALF))
    size = np.clip((top - ground(x, y)) * rng.uniform(.45, 1.0, n) / 3.0, .4, 2.5)
    size *= np.clip((y - 22.5) / 7, .38, 1)
    ok = ~((np.abs(x - base[0] + .1) < 1.5) & (y < base[1] + 3.6))
    plant("young firs", kinds, x[ok], y[ok], size[ok], needle, .04, .012, .08)

    # ---- the green that closes in on him from both sides, down to the edge of the open wedge he stands in
    n = 1150
    x, y = rng.uniform(-13, 13, n), 13.5 + 17 * rng.random(n)
    u, v_, _ = canvas(np.c_[x, y, ground(x, y)])
    left = np.interp(v_, [.545, .575, .60, .635, .67, .70], [.43, .37, .33, .24, .16, -.3])
    right = np.interp(v_, [.545, .575, .60, .625, .65, .67], [.55, .62, .69, .84, 1.02, 1.6])
    ok = ((u < left) | (u > right) | (y > 25.2)) & ~stands(x, y, .9)
    x, y, u = x[ok], y[ok], u[ok]
    deep = np.where(u < .5, left[ok] - u, u - right[ok])                # how far inside the green
    size = np.clip(.5 + 2.0 * deep, .5, 1.2) * rng.uniform(.6, 1.35, len(x)) * np.where(y > 25, 1.25, 1)
    size *= np.interp(y, [15., 18.5], [.38, 1.])                         # low at the front, so the valley shows past his feet
    makers = [P.shrub(700 + k, 1.5, .115, t, 2100, 34) for k, t in enumerate(("green", "bright", "green", "deep", "bright", "gold"))]
    order = plant("thicket", makers, x, y, size, leaf, .10, .035)
    kind = rng.choice(6, len(x), p=(.27, .20, .22, .19, .10, .02))
    kind[(u > .72) & (kind != 0)] = 3                                   # deeper green on the shaded side
    order.data.attributes["kind"].data.foreach_set("value", kind.astype(np.int32))

    # ---- the meadow, planted from the colours of the painting
    def zone(n, y0, y1, x1=10.5, near=.45):
        x, y = scatter(rng, n, -x1, x1, y0, y1)
        c = paint_of(x, y)
        ok = ~stands(x, y, near) & (y < 25.5)
        return x[ok], y[ok], c[ok]
    x, y, c = zone(9500, 2.2, 26, near=.30)
    red = c[:, 0] - np.maximum(c[:, 1], c[:, 2])
    warm = c[:, 0] - c[:, 1] * 1.08
    pick = rng.random(len(x))
    russet = (warm > .03) & (pick < .68) | (pick < .07)
    gold = ~russet & (pick > .93)
    green = ~russet & ~gold
    near = np.clip(y / 13, .62, 1.1)
    size = rng.uniform(.55, 1.15, len(x)) * near
    hedge = green & (y > 18)                                            # taller, thicker growth toward him
    size[hedge] *= 1.1
    size *= np.interp(beside(x, y), [.25, .50, .9], [.34, .55, 1.])     # low where he walks, so his feet show
    front = (np.abs(x - base[0]) < 1.0) & (y > base[1] - 3.2) & (y < base[1] + .3)
    size[front] *= .50                                                  # keep his legs in view
    path = (np.abs(x + .15) < .55) & (y < 7)
    size[path] *= .55                                                   # and the lens clear at the start
    for name, m, tone in (("russet", russet, "russet"), ("gold", gold, "gold"), ("green", green & (pick < .55), "green"), ("deep", green & (pick >= .55), "deep")):
        plant(name, [P.shrub(300 + 10 * k + len(name), .46, .036, tone) for k in range(4)], x[m], y[m], size[m], leaf, .15, .10)
    x, y, c = zone(8000, 1.2, 25, near=.25)
    keep = (y < 4.6) | (rng.random(len(x)) < .22)
    x, y, c = x[keep], y[keep], c[keep]
    plant("grass", [P.grass(400 + k, .32) for k in range(5)], x, y, rng.uniform(.6, 1.25, len(x)), leaf, .10, .16)
    x, y, c = zone(5200, 1.6, 23)
    red = c[:, 0] - np.maximum(c[:, 1], c[:, 2])
    blue = c[:, 2] - .5 * (c[:, 0] + c[:, 1])
    pick = rng.random(len(x))
    m = pick < np.clip(.05 + 2.6 * red, 0, .75) * .60
    plant("paintbrush", [P.paintbrush(500 + k) for k in range(6)], x[m], y[m], rng.uniform(.85, 1.45, m.sum()), leaf, .10, .13)
    m2 = ~m & (pick > .86 - 2.5 * np.clip(blue + .02, 0, .1))
    plant("lupine", [P.lupine(520 + k) for k in range(6)], x[m2], y[m2], rng.uniform(.8, 1.3, m2.sum()), leaf, .08, .10)
    m3 = ~m & ~m2 & (pick > .76)
    plant("buds", [P.bud(540 + k) for k in range(4)], x[m3], y[m3], rng.uniform(.8, 1.3, m3.sum()), leaf, .08, .14)
    # flowers along his way, thick enough to climb through
    n = 420
    k = rng.integers(0, len(lane), n)
    side = rng.choice([-1, 1], n) * rng.uniform(.30, 1.15, n)
    x, y = lane[k, 0] + side, lane[k, 1] + rng.normal(0, .25, n)
    ok = (beside(x, y) > .24) & ~stands(x, y, .35)
    x, y = x[ok], y[ok]
    j = rng.random(len(x))
    for name, make, m, z in (("way paintbrush", P.paintbrush, j < .5, 1.0), ("way lupine", P.lupine, (j >= .5) & (j < .74), .85), ("way buds", P.bud, j >= .74, .9)):
        plant(name, [make(660 + i) for i in range(4)], x[m], y[m], z * rng.uniform(.65, 1.1, m.sum()), leaf, .10, .11)
    # low bushes over the open ground beside him, in the painting's reds and greens
    n = 900
    k = rng.integers(0, len(lane), n)
    x, y = lane[k, 0] + rng.normal(.45, .85, n), lane[k, 1] + rng.normal(-.35, .7, n)
    ok = (beside(x, y) > .30) & ~stands(x, y, .40) & (y > p1[1] - .3)
    x, y = x[ok], y[ok]
    low = [P.shrub(680 + j, .30, .030, t, 420, 18) for j, t in enumerate(("russet", "green", "russet", "deep", "gold", "deep"))]
    plant("low bushes", low, x, y, rng.uniform(.55, 1.1, len(x)), leaf, .12, .09)
    # and a few on the painter's side of the first stone, which the painting does not show
    sx, sy, _ = trail(-3.10)
    x = sx + np.array([-.62, -.44, -.24, -.02, .20, .42, .60, -.34, .08, .34])
    y = sy + np.array([-.40, -.56, -.62, -.66, -.62, -.52, -.36, -.80, -.86, -.76])
    plant("stone cover", [P.shrub(690 + j, .34, .032, t, 520, 20) for j, t in enumerate(("russet", "green", "deep"))], x, y, rng.uniform(.8, 1.05, 10), leaf, .08, .07)
    # underfoot: turf, creeping leaves and litter, only where the lens goes low
    n = 15000
    k = (rng.random(n) * len(lane) * .72).astype(int)                    # not up where he ends: there the low bushes close in
    x, y = lane[k, 0] + rng.normal(.30, .95, n), lane[k, 1] + rng.normal(-.2, .9, n)
    ok = np.ones(n, bool)
    for cx, cy, cr in clear:
        ok &= (x - cx) ** 2 + (y - cy) ** 2 > (cr * .80) ** 2
    x, y = x[ok], y[ok]
    kinds_ = [P.grass(600 + j, .070, 22, .30) for j in range(2)] + [P.shrub(610 + j, .10, .024, t, 80, 9) for j, t in enumerate(("green", "deep", "russet", "green", "deep", "russet"))]
    plant("turf", kinds_, x, y, rng.uniform(.5, 1.15, len(x)), leaf, .15, .05, .004)
    litter = []
    for j in range(3):
        H, r3 = P.Heap(), np.random.default_rng(640 + j)
        m = 26
        ax = P._n(np.c_[r3.normal(0, 1, (m, 2)), r3.normal(0, .18, m)])
        H.blades(np.c_[r3.normal(0, .10, (m, 2)), r3.uniform(.002, .012, m)], ax, P._n(np.cross(ax, [0, 0, 1.])), r3.uniform(.012, .030, m), .0055,
                 np.array([.15, .075, .035]) * r3.uniform(.5, 1.7, (m, 1)))
        litter.append(H.done())
    m = rng.random(len(x)) < .30
    plant("litter", litter, x[m], y[m], rng.uniform(.8, 1.5, m.sum()), leaf, .05, 0, 0)
    # the few that open the film, placed by hand on the painter's line
    hx = np.array([-.13, .10, -.30, .31, .02, -.44, .22, -.06, .42])
    hy = np.array([3.55, 3.95, 4.1, 3.7, 4.5, 3.6, 4.6, 5.0, 4.4])
    plant("first paintbrush", [P.paintbrush(560 + k, .36) for k in range(3)], hx[[0, 1, 4, 6, 7]], hy[[0, 1, 4, 6, 7]], np.array([1.25, 1.1, 1.2, 1.1, 1.2]), leaf, .05, .10)
    plant("first lupine", [P.lupine(570 + k, .44) for k in range(3)], hx[[2, 3, 5, 8]], hy[[2, 3, 5, 8]], np.array([1.1, 1.0, 1.1, 1.0]), leaf, .05, .08)

    # ---- the drop behind him: firs whose tops only just clear the brow, then ridge after ridge in the haze
    for k in range(26):
        a = math.radians(rng.uniform(182, 268))
        r_ = rng.uniform(24, 62)
        x, y = 0 + r_ * math.cos(a), 14 + r_ * math.sin(a)
        z = float(ground(x, y))
        if z > -2.5:
            continue
        o = bpy.data.objects.new(f"below {k}", bpy.data.objects[f"spire {k % 12}"].data)
        o.location, o.rotation_euler.z = (x, y, z), k * 1.7
        s.collection.objects.link(o)
    ridges = []
    for k, (far_, high, rough_) in enumerate(((150, -6.5, 5), (330, 0, 13), (700, 14, 30), (1500, 58, 62), (3000, 150, 110))):
        a = np.radians(np.linspace(150, 300, 1400))
        r2 = np.random.default_rng(40 + k)
        line_ = sum(np.sin(a * f * (1 + .15 * k) + r2.uniform(0, 6.3)) / f ** .95 for f in (5, 9, 17, 31, 57, 101, 190)) * 2.2
        line_ = high + rough_ * line_ + (r2.random(1400) ** 3 * (5.5 if k < 2 else 0))
        c, d_ = np.cos(a) * far_, np.sin(a) * far_
        v = np.r_[np.c_[c, d_, line_], np.c_[c, d_, line_ * 0 - 90 - far_ * .1]]
        i = np.arange(1399)
        m = scene.material(f"ridge {k}", (0, 0, 0), 1.0)
        fog = k / 4
        o = K.mesh(f"ridge {k}", v, np.c_[i, i + 1400, i + 1401, i + 1], None, m)
        o.visible_shadow = o.visible_diffuse = False
        ridges.append((next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"),
                       np.array([.030, .034, .046]) * (1 - fog) ** 1.5 + np.array([.62, .36, .22]) * fog ** 1.1))

    # ---- light: a low sun through a gap in the trees on the left, so it falls as a pool
    seen, lit = sky()
    lamp = bpy.data.lights.new("sun through the gap", "SPOT")
    lamp.color, lamp.shadow_soft_size, lamp.spot_blend = (1.0, .66, .33), .55, 1.0
    beam = bpy.data.objects.new("beam", lamp)
    beam.visible_camera = False
    s.collection.objects.link(beam)
    haze = bpy.data.lights.new("low sun", "SUN")
    haze.color, haze.angle = (1.0, .70, .42), .09
    low = bpy.data.objects.new("low sun", haze)
    s.collection.objects.link(low)
    scene.aim(low, (-20, 4, 10), (0, 20, 0))
    wash = bpy.data.lights.new("wash", "SPOT")                         # the same sun, softened by the trees, over the left of the wood
    wash.color, wash.shadow_soft_size, wash.spot_blend = (1.0, .74, .40), 1.6, 1.0
    broad = bpy.data.objects.new("wash", wash)
    s.collection.objects.link(broad)
    broad.visible_camera = False
    scene.aim(broad, (-13, 3, 13), (-3.4, 24, 3.6))
    wash.spot_size = math.radians(50)
    glade = bpy.data.lights.new("glade", "SPOT")                       # a second, thinner shaft down the middle of the meadow
    glade.color, glade.shadow_soft_size, glade.spot_blend, glade.spot_size = (1.0, .70, .40), .8, 1.0, math.radians(34)
    shaft = bpy.data.objects.new("glade", glade)
    s.collection.objects.link(shaft)
    shaft.visible_camera = False
    scene.aim(shaft, (-12, 1, 9), (-.5, 14.5, 1.0))
    cam = scene.camera((0, 0, 1.6), (0, 10, 1.6), LENS)
    cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 36.0
    cam.data.clip_start = .02

    # ---- timing
    T = take.spans
    t_climb, t_set, t_look, t_paint = (T[k][0] for k in ("climbing", "set on high", "he looks", "the painting"))
    G = lambda x, y, h: (x, y, float(ground(x, y)) + h)  # noqa: E731
    done = t_paint + 3.4                                                 # the painter's viewpoint is reached
    # metres walked: the front left hoof is in the air at 0 s, lands at 1 s, holds, and then he goes on
    way = Keys([(0, q0 - .125), (1.0, q0 + .004), (2.5, q0 + .03), (4.2, q0 + .95), (t_set + .4, -.72), (t_set + 2.0, .10), (t_set + 2.6, .30)])
    stand = buck.pose(neck=.10, look=-2.32, nod=.02)
    stood = walk.apply(stand, .30)
    head = buck.eye(stood)
    chest = np.array([base[0] + .10, base[1] + .10, base[2] + .92])
    far = EYE + ray(.5, .5) * 22
    C = lambda a, b, h: (p1[0] + a, p1[1] + b, floor(p1[0] + a, p1[1] + b) + h)  # noqa: E731   from the first hoof, h above the ground
    foot1 = p1 + (0, 0, .04)
    place = Keys([(0, C(.58, 1.18, .17)), (2.4, C(.62, 1.24, .19)), (t_climb + 1.5, C(.98, 1.42, .36)),
                  (t_climb + 3.3, C(1.50, .35, .50)), (t_set + 1.5, G(.52, 18.0, .85)), (t_look + 1.2, G(.30, 17.6, 1.34)),
                  (t_paint + .2, G(.27, 17.6, 1.38)), (done, tuple(EYE)), (take.seconds, tuple(EYE))])
    print("first hoof", p1, "base", base)
    lens = Keys([(0, 62.), (2.4, 60.), (t_climb + 2.0, 40.), (t_set + .6, 42.), (t_look + 1.6, 82.), (t_paint + .2, 85.), (done, LENS), (take.seconds, LENS)])
    stop = Keys([(0, 5.6), (t_climb + 1, 5.6), (t_look, 3.5), (t_paint + .3, 2.8), (done, 8.), (take.seconds, 8.)])
    warmth = Keys([(0, 0.), (2.2, .03), (t_climb + 1.6, .80), (t_set, 1.), (take.seconds, 1.)])

    def feet(q):
        """The middle of his front hooves, smoothed."""
        x, y, h = trail(min(q, 0))
        return np.array([x - .33 * math.sin(h), y + .33 * math.cos(h), float(ground(x, y)) + .22])

    def pose(t):
        # him
        q = way(t)
        up = ramp(t, t_set + .6, t_set + 2.4)
        round_ = ramp(t, t_look + .5, t_look + 2.0)
        flick = math.exp(-((t - t_look - .35) / .16) ** 2) + .7 * math.exp(-((t - done - 1.6) / .15) ** 2)
        going = 1 - up
        posed = buck.pose(neck=lerp(-.52, .10, up) + going * .035 * math.sin(4 * math.pi * q / gait.STRIDE), look=-2.32 * round_,
                          nod=lerp(-.16, .02, up), ears=(-.75 * flick, .10 * math.sin(1.3 * t)), breath=math.sin(1.7 * t),
                          tail=.35 * math.sin(3 * t) * math.exp(-((t - t_look + .3) / .8) ** 2))
        v = walk.apply(posed, q)
        K.move(body, v)
        K.comb(fur, coat.at(v))
        # wind, rolling in from the left with the light
        for o, rot, x, y, stir, ph in wild:
            gust = .55 + .45 * math.sin(.55 * t + .6)
            wave = np.sin(1.9 * t - .55 * x - .20 * y) + .45 * np.sin(4.3 * t - 1.1 * x + ph) + .18 * np.sin(8.1 * t + 2 * ph)
            r = rot.copy()
            r[:, 1] += stir * gust * (wave + .5) * .8
            r[:, 0] += stir * gust * .35 * np.sin(2.3 * t + ph)
            K.sway(o, r)
        # light: it comes up the hill behind him and catches his feet first
        g = warmth(t)
        f = feet(q)
        aim = lerp(tuple(f + (-1.6 + 1.5 * ramp(t, 2.0, t_climb + 1.4), -1.6 + 1.5 * ramp(t, 2.0, t_climb + 1.4), .1)), tuple(at + (-.9, -.2, .9)), ramp(t, t_set - .5, t_look))
        aim = np.array(aim)
        spot = np.array([-15.5, aim[1] - 15.0, aim[2] + 8.2])
        reach = np.linalg.norm(aim - spot)
        lamp.spot_size = 2 * math.atan(lerp(3.2, 6.3, ramp(t, t_set, t_paint)) / reach)
        lamp.energy = 72000 * g * lerp(1, .55, ramp(t, t_set, t_look) * (1 - ramp(t, t_paint + .5, done)))
        wash.energy = 62000 * g
        glade.energy = 24000 * g
        scene.aim(beam, tuple(spot), tuple(aim))
        haze.energy = .13 + .82 * g
        seen.default_value = lerp(.56, 1.15, g)
        lit.default_value = lerp(1.15, .95, g)
        for node, colour in ridges:
            node.inputs["Emission Color"].default_value = (*colour, 1)
            node.inputs["Emission Strength"].default_value = lerp(.50, 1.05, g)
        # camera
        see = np.array(lerp(tuple(foot1 + (0, 0, .10)), tuple(f), ramp(t, 2.3, t_climb + .9)))
        see = lerp(tuple(see), tuple(chest), ramp(t, t_climb + 3.0, t_set + 2.2))
        see = lerp(tuple(see), tuple(head + (-.10, 0, -.10)), ramp(t, t_set + 1.6, t_look + 1.6))
        see = np.array(lerp(tuple(see), tuple(far), ramp(t, t_paint + .2, done)))
        breathe = .006 * math.sin(.9 * t) * (1 - ramp(t, t_paint + 2, done))
        p = np.array(place(t)) + (breathe, 0, breathe * .7)
        scene.camera(tuple(p), tuple(see), lens(t), fstop=stop(t))
        cam.data.dof.focus_distance = lerp(float(np.linalg.norm(see - p)), 22., ramp(t, t_paint + .2, done))

    return pose


if __name__ == "__main__":
    take.main()
