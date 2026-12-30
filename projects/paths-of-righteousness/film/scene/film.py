"""Paths of Righteousness. Stages and approvals: BLENDER_FILM_WORKFLOW.md in the blender-portfolio repo.

  blender -b -P film.py -- storyboard            (or: python film.py storyboard, with the bpy wheel)
  storyboard --only 3 9 | stills --only 9 | motion --engine cycles | final --test | final | events | check

EYE is the painter's viewpoint and where() turns a place on the canvas into a place on the hill, so the trail,
rocks, trees and the mountain's outline stand where they were painted. Fog is worked out per surface from its
distance, not as a volume: it is free of noise and costs almost nothing.
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILM = HERE.parents[0]
sys.path[:0] = [str(FILM / "tools"), str(HERE)]

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import blend as K  # noqa: E402
import critters  # noqa: E402
import deer as D  # noqa: E402
import flora as P  # noqa: E402
from flightkit import scene  # noqa: E402
from flightkit.curves import Keys, lerp, ramp  # noqa: E402
from flightkit.nature import _fbm  # noqa: E402
from flightkit.take import Beat, Event, Take  # noqa: E402

ASPECT = 1918 / 2560                                   # the painting, width over height
EYE = np.array([0., 0., 1.60])
UP = math.radians(5.0)
HALF = math.tan(math.radians(30))                      # half the frame height at 1 m
LENS = 18 / HALF                                       # 36 mm tall sensor
CREST = 8.6                                            # metres from the painter to where the trail goes over
import os  # noqa: E402
ANT_WAY = np.array([(-.590, 3.030), (-.525, 3.062), (-.450, 3.085), (-.375, 3.130), (-.330, 3.215)])
CRITTER = os.environ.get("CRITTER", "butterfly")          # butterfly, ant or snail: the small life in the opening
SHRINK = {"storyboard": int(os.environ.get("BOARD", 540)), "still": 1080, "motion": 288, "final": 1080, "grey": 270}

take = Take(FILM, beats=[
    Beat("the low place", 4.0, action="Fog. Only the ground in front of us: dirt, a root, small stones. No way ahead to be seen",
         camera="Close to one small living thing, almost still", at=(.10, .85)),
    Beat("he restores my soul", 7.0, action="Light touches the trail and the colour comes back into the ground",
         camera="Lifts slowly, like a head being raised, from the dirt to standing", at=(.40, .75)),
    Beat("the painting", 4.0, action="The fog opens and the mountain is there, as painted",
         camera="Rests at the painter's own viewpoint; only wind and fog move", at=(.10, .80)),
    Beat("he leads me", 11.0, action="The light goes ahead up the trail, and we follow it past the edge of the canvas",
         camera="An unhurried uphill walk, about 0.9 m a second. Eyes drop to the footing, then lift at the crest", at=(.40, .80)),
    Beat("for his name's sake", 6.0, action="Over the crest: the trail goes on, down and away toward the mountain. The verse appears in the fog",
         camera="Slows and comes to rest", at=(.25, 1.0)),
], events=[Event("light touches the trail", "he restores my soul", .6), Event("mountain first seen", "he restores my soul", 6.0),
           Event("painting frame", "the painting", 0.0), Event("first step", "he leads me", .4),
           Event("over the crest", "for his name's sake", .3), Event("verse", "for his name's sake", 1.8)])


# ---- the hill, and the painter's view of it
def ground(x, y):
    """Up to the crest, over it, down through a meadow to the foot of the mountain."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    up = .56 * np.clip(y / CREST, -1, None) ** 1 * (y > 0) + .02 * np.minimum(y, 0)
    over = np.maximum(y - CREST + .5, 0)
    down = 7.5 * (1 - np.exp(-np.maximum(over - .3, 0) / 26)) + .075 * over + .56 / CREST * over
    z = up - down * np.clip(over / 2.5, 0, 1)
    z = z + .045 * np.sin(1.3 * x + .7 * np.sin(.8 * y)) * np.sin(.9 * y + 1) + .02 * np.sin(3.1 * x + 1) * np.sin(2.7 * y)
    z = z + .22 * np.tanh(np.maximum(np.abs(x - .5) - 1.6, 0) * .5)      # the banks stand a little above the trail
    far = np.maximum(y - 25, 0)
    return z + 1.6 * np.sin(.06 * x + 1.3) * np.sin(.05 * y) * np.clip(far / 30, 0, 1)


def ray(u, w):
    a, b = (2 * u - 1) * HALF * ASPECT, (1 - 2 * w) * HALF
    c, s = math.cos(UP), math.sin(UP)
    return np.array([a, c - b * s, s + b * c])


def where(u, w):
    """The place on the hill seen at (u, w) on the canvas."""
    d = ray(u, w)
    t = np.linspace(.5, 14, 6000)
    p = EYE + d * t[:, None]
    below = p[:, 2] < ground(p[:, 0], p[:, 1])
    return p[np.argmax(below)] if below.any() else p[np.argmin(np.abs(p[:, 1] - CREST))]


def canvas(x, y, z):
    """Where points land on the canvas."""
    q = np.stack([x, y, z], -1) - EYE
    c, s = math.cos(UP), math.sin(UP)
    f, h = np.maximum(q[..., 1] * c + q[..., 2] * s, 1e-3), -q[..., 1] * s + q[..., 2] * c
    return (q[..., 0] / f / HALF / ASPECT + 1) / 2, (1 - h / f / HALF) / 2


# the trail's two edges on the canvas, top to bottom, then where it goes beyond the picture
EDGES = [(.700, .515, .650), (.735, .500, .735), (.780, .440, .765), (.830, .360, .775), (.880, .200, .740), (.930, .02, .56), (.985, -.16, .42)]
_mid = [((where(a, w) + where(b, w)) / 2)[:2].tolist() + [abs(where(b, w)[0] - where(a, w)[0]) / 2] for w, a, b in EDGES]
_line = np.array([[1.1, 150, .8], [7, 112, .7], [2, 84, .65], [-6.5, 62, .62], [-4., 44, .60], [2.2, 31, .56], [2.9, 21, .54], [1.4, 14, .50], [_mid[0][0] + .12, 10.6, .50]] + _mid
                 + [[-2.4, 1.9, .75], [-4.6, 1.0, .7], [-8, .5, .7]])
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(_line[:, :2], axis=0).T))]
_keys = Keys([(s, tuple(p)) for s, p in zip(_s, _line)])
TRAIL = np.array([_keys(s) for s in np.r_[np.linspace(0, _s[8], 220), np.linspace(_s[8], _s[-1], 200)[1:]]])


def trail(x, y):
    """Distance to the middle of the trail as a share of its half width: below 1 is on it."""
    x, y = np.ravel(x), np.ravel(y)
    out = np.empty(len(x))
    for i in range(0, len(x), 20000):
        d = np.hypot(x[i:i + 20000, None] - TRAIL[None, :, 0], y[i:i + 20000, None] - TRAIL[None, :, 1]) / TRAIL[None, :, 2]
        out[i:i + 20000] = d.min(1)
    return out


# Dirt that spills out of the trail, on the canvas (across, down, metres, how much): the golden bay on the left, the bare ground among the rocks on the right
BARE = [(where(u, w)[:2], m, k) for u, w, m, k in ((.40, .765, .60, .95), (.33, .785, .45, .75), (.47, .725, .40, .7), (.76, .80, .55, .9), (.86, .795, .50, 1.15), (.95, .80, .45, 1.2), (.80, .845, .35, .9), (.72, .755, .45, .6))]


def worn(x, y):
    """trail(), but as feet and rain leave it: bays, spits and bare patches. Below about 1.1 it is dirt."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.random.default_rng(77)
    k = trail(x, y).reshape(x.shape)
    k = k + .62 * _fbm(x * .75 + 5, y * .75 + 5, r, 3) * np.clip(k - .3, 0, 1) + .42 * _fbm(x * 2.6 + 5, y * 2.6 + 5, r, 4) * np.clip(k - .3, 0, 1)
    for (cx, cy), m, much in BARE:
        k = k - much * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / m ** 2)
    return np.maximum(k, 0)


def surface(x, y):
    """The ground as it is drawn: the hill, with the trail worn into it. Returns height, share of trail, and the noise behind both."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.random.default_rng(5)
    n1, n2, n3 = _fbm(x * .9 + 40, y * .9 + 40, r, 5), _fbm(x * 4 + 90, y * 4 + 90, r, 5), _fbm(x * .45 + 70, y * 1.1 + 70, r, 3)
    k = worn(x, y) + .20 * n1 + .42 * n2
    on = np.clip((1.30 - k) / .42, 0, 1)
    on = on * on * (3 - 2 * on)
    return ground(x, y) - .055 * on + (.017 * n2 + .030 * n1) * (.35 + .65 * on), on, k, n1, n2, n3


def paint_of(x, y, lift=.2):
    """Colour of the painting where this spot appears, softly blurred, sRGB 0 to 1."""
    img = bpy.data.images.load(str(HERE / "painting.jpg"), check_existing=True)
    if img.size[0] != 135:
        img.scale(135, 180)
    a = np.array(img.pixels[:], np.float32).reshape(180, 135, 4)[::-1, :, :3]
    u, w = canvas(x, y, ground(x, y) + lift)
    j = np.abs(((u * 135).astype(int) + 135) % 270 - 135)
    return a[np.clip((w * 180).astype(int), 0, 179), np.clip(j, 0, 134)]


# ---- fog
# Where the cloud comes down to on the canvas. Below it the mountain shows; above it there is more mountain, not sky.
FOG_LINE = [(0, .30), (.30, .27), (.38, .258), (.415, .270), (.45, .288), (.50, .315), (.56, .338), (.64, .352), (.70, .350), (.755, .328), (.80, .322), (.88, .36), (1.0, .40)]
WISPS = [(.17, .462, .20, .050), (1.02, .50, .24, .085)]              # banks of cloud lying on it: across, down, half width, half height


class Air:
    """The colour of the fog in every direction, and the dials that pose() turns."""

    def __init__(self):
        g = self.group = bpy.data.node_groups.new("air", "ShaderNodeTree")
        g.interface.new_socket("Direction", in_out="INPUT", socket_type="NodeSocketVector")
        g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
        N = K.Nodes(g)
        i, o = N("NodeGroupInput"), N("NodeGroupOutput")
        d = N("ShaderNodeVectorMath", {0: (i, 0)}, operation="NORMALIZE")
        sep = N("ShaderNodeSeparateXYZ", {0: (d, 0)})
        side = N("ShaderNodeMapRange", {"Value": (sep, 0), "From Min": -.40, "From Max": .42}, interpolation_type="SMOOTHSTEP")
        across = N("ShaderNodeMix", {0: (side, 0), 6: (.70, .72, .80, 1), 7: (.66, .73, .74, 1)}, data_type="RGBA")
        high = N("ShaderNodeMapRange", {"Value": (sep, 2), "From Min": .0, "From Max": .55}, interpolation_type="SMOOTHSTEP")
        tall = N("ShaderNodeMix", {0: (high, 0), 6: (across, 2), 7: (.74, .72, .68, 1)}, data_type="RGBA")
        cloud = N("ShaderNodeTexNoise", {"Vector": (d, 0), "Scale": 3.2, "Detail": 5., "Roughness": .5}, noise_dimensions="4D")
        soft = N("ShaderNodeMapRange", {"Value": (cloud, 0), "From Min": .3, "From Max": .7, "To Min": .93, "To Max": 1.06})
        lit = N("ShaderNodeVectorMath", {0: (tall, 2), 1: (soft, 0)}, operation="MULTIPLY")
        s = np.array(ray(.60, .20))
        dot = N("ShaderNodeVectorMath", {0: (d, 0), 1: tuple(s / np.linalg.norm(s))}, operation="DOT_PRODUCT")
        halo = N("ShaderNodeMapRange", {"Value": (dot, "Value"), "From Min": .72, "From Max": 1.0}, interpolation_type="SMOOTHERSTEP")
        amount = N("ShaderNodeMath", {0: (halo, 0), 1: 0.}, operation="MULTIPLY")
        warm = N("ShaderNodeMix", {0: (amount, 0), 6: (lit, 0), 7: (1.25, 1.06, .80, 1)}, data_type="RGBA")
        bright = N("ShaderNodeVectorMath", {0: (warm, 2), "Scale": 1.}, operation="SCALE")
        g.links.new(bright.outputs[0], o.inputs[0])
        self.drift, self.sun, self.bright = cloud.inputs["W"], amount.inputs[1], bright.inputs["Scale"]
        self.near, self.hill, self.veil = [], [], []

    def _over(self, m, shader):
        """nodes for a material whose surface is to be seen through fog; returns the mix to drive."""
        t = m.node_tree
        N = K.Nodes(t)
        m.cycles.emission_sampling = "NONE"                               # the fog glow is only seen, never a lamp: saves most of the set-up time
        out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        geo, lp = N("ShaderNodeNewGeometry"), N("ShaderNodeLightPath")
        away = N("ShaderNodeVectorMath", {0: (geo, "Incoming"), "Scale": -1.}, operation="SCALE")
        air = N("ShaderNodeGroup")
        air.node_tree = self.group
        t.links.new(away.outputs[0], air.inputs[0])
        glow = N("ShaderNodeEmission", {0: (air, 0)})
        seen = N("ShaderNodeMath", {0: (lp, 0)}, operation="MULTIPLY")
        mix = N("ShaderNodeMixShader", {0: (seen, 0), 2: (glow, 0)})
        t.links.new(shader, mix.inputs[1])
        t.links.new(mix.outputs[0], out.inputs[0])
        return N, geo, seen

    def through(self, m):
        """Fog by distance."""
        out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
        N, geo, seen = self._over(m, out.inputs[0].links[0].from_socket)
        cam = N("ShaderNodeCameraData")
        past = N("ShaderNodeMath", {0: (cam, "View Distance"), 1: 1.2}, operation="SUBTRACT")
        past = N("ShaderNodeMath", {0: (past, 0), 1: 0.}, operation="MAXIMUM")
        thin = N("ShaderNodeMath", {0: (past, 0), 1: -.02}, operation="MULTIPLY")
        e = N("ShaderNodeMath", {0: (thin, 0)}, operation="EXPONENT")
        f = N("ShaderNodeMath", {0: 1., 1: (e, 0)}, operation="SUBTRACT")
        m.node_tree.links.new(f.outputs[0], seen.inputs[1])
        self.near.append(thin.inputs[1])
        return m

    def mountain(self, name, scale=1.0):
        """Blue with distance, then white where the cloud lies on it. The cloud drifts."""
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        N = K.Nodes(t)
        N("ShaderNodeOutputMaterial")
        col = N("ShaderNodeAttribute", attribute_name="col")
        geo = N("ShaderNodeNewGeometry")
        pale = N("ShaderNodeTexNoise", {"Vector": (geo, "Position"), "Scale": .034, "Detail": 4.})
        lean = N("ShaderNodeVectorMath", {0: (geo, "Position"), 1: (.050, .050, .026)}, operation="MULTIPLY")
        broken = N("ShaderNodeTexNoise", {"Vector": (lean, 0), "Scale": 1., "Detail": 7., "Roughness": .62, "Distortion": 1.6})
        both = N("ShaderNodeMath", {0: (broken, 0), 1: 1.5, 2: (pale, 0)}, operation="MULTIPLY_ADD")
        tone = N("ShaderNodeMapRange", {"Value": (both, 0), "From Min": 1.03, "From Max": 1.47})
        blue = N("ShaderNodeMix", {0: (tone, 0), 6: (.045, .195, .405, 1), 7: (.40, .72, .94, 1)}, data_type="RGBA")
        d = N("ShaderNodeBsdfDiffuse", {0: (col, 0)})
        haze = N("ShaderNodeEmission", {0: (blue, 2)})
        body = N("ShaderNodeMixShader", {0: .68, 1: (d, 0), 2: (haze, 0)})
        N, geo, seen = self._over(m, body.outputs[0])
        shift = N("ShaderNodeVectorMath", {0: (geo, "Position"), 1: (0, 0, 0)}, operation="ADD")
        flat = N("ShaderNodeVectorMath", {0: (shift, 0), 1: (.0060, .0060, .0130)}, operation="MULTIPLY")
        n = N("ShaderNodeTexNoise", {"Vector": (flat, 0), "Scale": 1., "Detail": 6., "Roughness": .55, "Distortion": .4}, noise_dimensions="4D")
        z = N("ShaderNodeSeparateXYZ", {0: (geo, "Position")})
        crown = N("ShaderNodeMapRange", {"Value": (z, 2), "From Min": 105., "From Max": 215., "To Min": 0., "To Max": 0.}, interpolation_type="SMOOTHSTEP")
        foot = N("ShaderNodeMapRange", {"Value": (z, 2), "From Min": -24., "From Max": -4., "To Min": .42, "To Max": 0.}, interpolation_type="SMOOTHSTEP")
        a = N("ShaderNodeMath", {0: (n, 0), 1: (crown, 0)}, operation="ADD")
        a = N("ShaderNodeMath", {0: (a, 0), 1: (foot, 0)}, operation="ADD")
        a = N("ShaderNodeMath", {0: (a, 0), 1: 0.}, operation="ADD")
        f = N("ShaderNodeMapRange", {"Value": (a, 0), "From Min": .40, "From Max": .80, "To Min": .17, "To Max": 1.}, interpolation_type="SMOOTHSTEP")
        # the cloud the painter saw: worked out in his own view, so its edge falls where he painted it
        M = lambda op, a, b=0., c=0.: N("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op)  # noqa: E731
        q = N("ShaderNodeVectorMath", {0: (geo, "Position"), 1: tuple(EYE)}, operation="SUBTRACT")
        q = N("ShaderNodeSeparateXYZ", {0: (q, 0)})
        c_, s_ = math.cos(UP), math.sin(UP)
        deep = M("ADD", (M("MULTIPLY", (q, 1), c_), 0), (M("MULTIPLY", (q, 2), s_), 0))
        high = M("ADD", (M("MULTIPLY", (q, 1), -s_), 0), (M("MULTIPLY", (q, 2), c_), 0))
        u = M("MULTIPLY_ADD", (M("DIVIDE", (q, 0), (deep, 0)), 0), .5 / HALF / ASPECT, .5)
        w = M("MULTIPLY_ADD", (M("DIVIDE", (high, 0), (deep, 0)), 0), -.5 / HALF, .5)
        line = N("ShaderNodeFloatCurve", {"Value": (u, 0)})
        cv = line.mapping.curves[0]
        cv.points[0].location, cv.points[1].location = FOG_LINE[0], FOG_LINE[-1]
        for at in FOG_LINE[1:-1]:
            cv.points.new(*at)
        line.mapping.update()
        rag = M("MULTIPLY_ADD", (n, 0), .16, -.080)                         # the edge is torn, and drifts
        over = M("ADD", (M("SUBTRACT", (line, 0), (w, 0)), 0), (rag, 0))
        lift = M("ADD", (over, 0), 0.)
        veil = N("ShaderNodeMapRange", {"Value": (lift, 0), "From Min": -.030, "From Max": .032}, interpolation_type="SMOOTHSTEP")
        total = M("MAXIMUM", (f, 0), (veil, 0))
        long_ = N("ShaderNodeVectorMath", {0: (shift, 0), 1: (.011, .011, .030)}, operation="MULTIPLY")
        torn = N("ShaderNodeTexNoise", {"Vector": (long_, 0), "Scale": 1., "Detail": 7., "Roughness": .6, "Distortion": .8})
        for uu, ww, a_, b_ in WISPS:
            dx, dy = M("MULTIPLY_ADD", (u, 0), 1 / a_, -uu / a_), M("MULTIPLY_ADD", (w, 0), 1 / b_, -ww / b_)
            rr = M("ADD", (M("MULTIPLY", (dx, 0), (dx, 0)), 0), (M("MULTIPLY", (dy, 0), (dy, 0)), 0))
            rr = M("MULTIPLY_ADD", (torn, 0), -4.6, (rr, 0))
            total = M("MAXIMUM", (total, 0), (N("ShaderNodeMapRange", {"Value": (rr, 0), "From Min": -.9, "From Max": -2.7, "To Max": .86}, interpolation_type="SMOOTHSTEP"), 0))
        t.links.new(total.outputs[0], seen.inputs[1])
        self.veil.append((lift.inputs[1], veil.inputs["To Max"]))
        self.hill.append((shift.inputs[1], n.inputs["W"], a.inputs[1]))
        return m


def craggy(seed, size):
    """Broken granite: the washed boulder of flora.py, split along a few flat planes so it keeps its edges."""
    v, f, c = P.boulder(seed, (1, 1, 1), 6)
    r = np.random.default_rng(seed + 50)
    for _ in range(9):
        d, cut = P._n(r.normal(size=3)), r.uniform(.50, .78)
        k = v @ d - cut - .05 * np.sin(9 * (v @ P._n(r.normal(size=3))))
        v = v - d * np.maximum(k, 0)[:, None] * .93
    return v * np.asarray(size) * 1.25, f, c


def tint(made, c, gain=1.0):
    v, f, col = made
    return v, f, np.clip(col * np.array(c) * gain, 0, 1)


@take.scene
def build(look):
    s = bpy.context.scene
    tier = next((k for k, n in {"storyboard": 25, "still": 64, "motion": 12, "final": 192, "grey": 8}.items() if s.cycles.samples == n), "storyboard")
    wide = SHRINK[tier]
    s.render.resolution_x, s.render.resolution_y = wide, round(wide / ASPECT / 2) * 2
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.transmission_bounces, s.cycles.glossy_bounces = 3, 2, 2, 1
    s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, .03
    if tier == "final":
        s.cycles.samples, s.cycles.adaptive_threshold = 128, .025
    if tier == "motion":
        s.cycles.samples, s.cycles.max_bounces, s.cycles.adaptive_threshold = 8, 2, .08
    s.cycles.sample_clamp_indirect = 2.0
    s.view_settings.look = "AgX - Punchy"
    s.view_settings.exposure = .55
    rng = np.random.default_rng(23)
    few = .45 if tier == "motion" else 1.                              # the rough pass thins grass and forest: instances cost time
    air = Air()
    leaf, needle = air.through(K.leafy("leaf", .35, .5, .30)), air.through(K.leafy("needle", .20, .6, .18))
    stone, soil = air.through(K.leafy("stone", 0, .8, .15, 1.3)), air.through(K.leafy("soil", 0, .95, 0, 1.6))
    wood = air.through(K.leafy("wood", 0, .8, .12, 1.0))
    wild = []

    # ---- ground: ochre on the trail, dark under the plants
    def land(name, xs, ys, lower=0.):
        gx, gy = np.meshgrid(xs, ys, indexing="ij")
        x, y = gx.ravel(), gy.ravel()
        z, on, k, n1, n2, n3 = surface(x, y)
        z = z - lower
        warm = np.clip(.42 + 1.5 * n2 + 1.5 * n3, 0, 1)[:, None]
        dirt = np.array([.095, .034, .010]) * (1 - warm) + np.array([.56, .285, .062]) * warm
        dirt = dirt * (1 - .35 * np.clip(1 - k, 0, 1)[:, None] * (n1[:, None] < 0))
        duff = np.clip(1.25 - .55 * k + 1.1 * n2 + .5 * n1, 0, 1)[:, None]                  # under the plants: needles and old leaves near the trail, dark soil further in
        dark = (np.array([.045, .030, .015]) * (1 - duff) + np.array([.24, .115, .028]) * duff) * (1 + .7 * n2[:, None])
        i = np.arange(len(x)).reshape(gx.shape)
        q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        K.mesh(name, np.c_[x, y, z], q, np.clip(dirt * on[:, None] + dark * (1 - on[:, None]), 0, 1), soil, True)
    land("hill", np.linspace(-7, 7, 470), np.linspace(-2, 14, 540))
    land("meadow", np.r_[-160:-20:30j, -19:-9:20j, -8.8:8.8:260j, 9:19:20j, 20:160:30j], np.r_[13.9:45:460j, 45.3:80:120j, 81:240:70j], .02)

    def spots(n, u0, u1, w0, w1):
        """Random places on the hill inside a box on the canvas."""
        x, y = rng.uniform(-9, 9, 40 * n), rng.uniform(1.2, 10.5, 40 * n)
        u, w = canvas(x, y, ground(x, y))
        ok = np.flatnonzero((u > u0) & (u < u1) & (w > w0) & (w < w1))[:n]
        return x[ok], y[ok], u[ok], w[ok]

    # ---- granite, where it is painted
    clear = []
    for (u, w), size, seed in [((.795, .865), (.27, .22, .17), 11), ((.905, .895), (.30, .22, .15), 5), ((.965, .975), (.34, .26, .20), 8),
                               ((.905, .820), (.25, .20, .15), 21), ((.985, .790), (.42, .30, .24), 31), ((.655, .702), (.30, .20, .13), 41),
                               ((.775, .845), (.12, .09, .07), 51), ((.545, .905), (.10, .07, .05), 61), ((.075, .925), (.15, .10, .06), 71),
                               ((.335, .915), (.16, .06, .035), 81), ((.42, .925), (.20, .055, .05), 82), ((.51, .835), (.09, .07, .045), 83),
                               ((.505, .885), (.13, .06, .035), 84), ((1.12, .86), (.4, .3, .25), 85)]:
        p = where(u, w)
        rv, rf, rc = craggy(seed, size)
        o = K.mesh(f"granite {seed}", rv, rf, np.clip((rc / .22) ** 1.5 * (.30, .32, .33), 0, 1), stone, True)
        o.location, o.rotation_euler.z = (p[0], p[1], float(surface(p[:1], p[1:2])[0][0]) + size[2] * .30), seed * .7 if seed < 80 else .5
        clear.append((p[0], p[1], max(size[:2]) * .9))

    def plant(name, makers, x, y, size, mat, lean=.12, stir=.10, sink=.02, kind=None):
        protos = [K.mesh("p", *m, mat, mat is leaf, link=False) for m in makers]
        if CRITTER == "ant" and name in ("pebbles", "gravel", "edge stones", "litter", "edge litter"):      # it picks a clear way between the stones
            q = np.stack([np.interp(np.linspace(0, 4, 60), range(5), ANT_WAY[:, i]) for i in (0, 1)], 1)
            off = np.array([np.hypot(*(q - (a, b)).T).min() for a, b in zip(x, y)])
            ok = off > (.012 + 1.2 * np.broadcast_to(size, len(x)) if "litter" not in name else .055)
            x, y, size, kind = x[ok], y[ok], np.broadcast_to(size, len(ok))[ok], kind if kind is None else kind[ok]
            sink = sink if np.ndim(sink) == 0 else sink[ok]
        n = len(x)
        rot = np.c_[rng.normal(0, lean, (n, 2)), rng.uniform(0, 6.283, n)]
        o = K.instances(name, protos, np.c_[x, y, surface(x, y)[0] - sink], rot, size, rng.integers(0, len(protos), n) if kind is None else kind)
        if stir:
            wild.append((o, rot, x, y, stir, rng.uniform(0, 6.283, n)))
        return o

    # ---- stones, chips and needles bedded in the dirt
    peb = [tint(P.boulder(900 + k, (1, .72, .42), 3), c, 1.7) for k, c in enumerate(((1.35, 1.0, .62), (1.5, 1.2, .8), (1.2, .8, .45), (1.1, 1.05, 1.0)))]
    n = 9000
    k = rng.integers(200, len(TRAIL), n)
    x, y = TRAIL[k, 0] + rng.normal(0, .60, n) * TRAIL[k, 2], TRAIL[k, 1] + rng.normal(0, .35, n)
    size = np.minimum(.0065 * (1 + rng.pareto(1.8, n)), .060)
    plant("pebbles", peb, x, y, size, stone, .3, 0, size * .12)
    k = rng.integers(200, len(TRAIL), 26000)                             # gravel
    gx_, gy_ = TRAIL[k, 0] + rng.normal(0, .55, 26000) * TRAIL[k, 2], TRAIL[k, 1] + rng.normal(0, .35, 26000)
    plant("gravel", [tint(P.boulder(940 + k, (1, .8, .55), 2), c, g) for k, (c, g) in enumerate((((1.5, .85, .40), 1.3), ((1.3, .7, .3), .8), ((1.4, 1.1, .75), 1.6)))],
          gx_, gy_, rng.uniform(.0022, .0062, 26000), stone, .3, 0, .0012)
    chips = []
    for j in range(4):
        H, r3 = P.Heap(), np.random.default_rng(640 + j)
        m, g = 9, 26                                                       # curled leaves lying flat, and fir needles
        th = r3.uniform(0, 6.283, m)
        ax = P._n(np.c_[np.cos(th), np.sin(th), r3.normal(0, .07, m)])
        ln = r3.uniform(.014, .034, m)
        H.leaves(np.c_[r3.normal(0, .12, (m, 2)), r3.uniform(.002, .006, m)], ax, P._n(np.cross(ax, np.array([0, 0, 1.]) + r3.normal(0, .22, (m, 3)))), ln, ln * r3.uniform(.13, .24, m),
                 np.array([.40, .185, .050]) * r3.uniform(.35, 1.45, (m, 1)))
        th = r3.uniform(0, 6.283, g)
        ax = P._n(np.c_[np.cos(th), np.sin(th), r3.normal(0, .05, g)])
        H.blades(np.c_[r3.normal(0, .12, (g, 2)), r3.uniform(.001, .004, g)], ax, P._n(np.cross(ax, [0, 0, 1.])), r3.uniform(.014, .028, g), .0008, np.array([.30, .13, .040]) * r3.uniform(.4, 1.5, (g, 1)))
        chips.append(H.done())
    m = rng.random(n) < .22 * few
    plant("litter", chips, x[m], y[m], rng.uniform(.7, 1.5, m.sum()), leaf, .05, 0, .002)

    # ---- bleached roots across the trail, and on the bank to the right
    for j, (pts, r) in enumerate([([(.505, .702), (.512, .735), (.528, .757), (.60, .775)], .020), ([(.595, .700), (.625, .712), (.655, .722)], .017),
                                  ([(.44, .765), (.475, .778), (.50, .790)], .011), ([(.60, .775), (.635, .79)], .014), ([(.70, .812), (.745, .795)], .012),
                                  ([(.52, .745), (.56, .752)], .010), ([(.875, .78), (.865, .815), (.858, .845), (.88, .862)], .013),
                                  ([(.875, .78), (.93, .805), (.955, .84), (.99, .85)], .014), ([(.865, .815), (.90, .80)], .009),
                                  ([(.22, .945), (.245, .965), (.26, 1.0)], .013), ([(.36, .895), (.355, .93)], .010), ([(.50, .702), (.55, .7045), (.61, .70)], .016)]):
        p = np.array([where(*q) for q in pts])
        n_ = 150
        t = np.linspace(0, 1, n_)
        q = np.stack([np.interp(t, np.linspace(0, 1, len(p)), p[:, i]) for i in range(3)], 1)
        r3 = np.random.default_rng(j)
        for _ in range(260):                                               # no corners
            q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        L_ = np.hypot(*(q[-1] - q[0])[:2])
        wob = sum(np.sin(t * f * L_ + r3.uniform(0, 6.3)) * w for f, w in ((5, .022), (11, .011), (23, .005)))
        across = P._n(np.gradient(q, axis=0))[:, [1, 0, 2]] * (-1, 1, 0)
        q += across * wob[:, None]
        dive = np.sin(t * 7 * L_ + r3.uniform(0, 6.3)) * .55 + np.sin(t * 17 * L_ + j) * .25                        # in and out of the dirt
        ends = np.clip(np.minimum(t, 1 - t) / .10, 0, 1)
        rad = r * (1.0 - .55 * t) * (1 + .22 * np.sin(31 * t * L_ + j) + .12 * np.sin(67 * t * L_)) * (.25 + .75 * ends)
        q[:, 2] = surface(q[:, 0], q[:, 1])[0] + r * (.05 + .55 * dive) - r * 1.4 * (1 - ends)
        v, f = P._tube(q, rad, 14)
        grain = np.tile(r3.uniform(.55, 1.25, 14), n_) * np.repeat(1 + .25 * np.sin(t * 90 * L_), 14) * r3.uniform(.85, 1.15, len(v))      # bark in long streaks
        v = v + P._n(v - np.repeat(q, 14, 0)) * (np.repeat(rad, 14) * .22 * (np.tile(r3.uniform(-1, 1, 14), n_)))[:, None]
        K.mesh(f"root {j}", v, f, np.clip(np.array([.42, .25, .115]) * grain[:, None], 0, 1), wood, True)
        for k in range(int(5 * L_) + 1):                                   # rootlets
            i0 = r3.integers(15, n_ - 15)
            d = across[i0] * r3.choice([-1, 1]) + P._n(q[i0 + 1] - q[i0]) * r3.uniform(.3, 1.2)
            m_ = np.linspace(0, 1, 16)[:, None]
            w_ = q[i0] + P._n(d) * m_ * r3.uniform(.10, .32) + across[i0] * .03 * np.sin(m_ * 6 + k)
            w_[:, 2] = surface(w_[:, 0], w_[:, 1])[0] + .003 - .012 * m_[:, 0] ** 2
            v, f = P._tube(w_, r * .30 * (1.05 - m_[:, 0]), 6)
            K.mesh(f"rootlet {j} {k}", v, f, np.full((len(v), 3), (.36, .20, .09)), wood, True)

    def free(x, y, edge=1.12, pad=1.0):
        ok = worn(x, y) > edge
        for cx, cy, cr in clear:
            ok &= (x - cx) ** 2 + (y - cy) ** 2 > (cr * pad) ** 2
        return ok

    # ---- the bank on the left: leaves going yellow, thick down to the trail
    teal = (1.15, 1.0, 2.9)
    greens = [tint(P.shrub(300 + j, .55, .029, k, 1500, 34), c, g) for j, (k, c, g) in enumerate((("deep", teal, 2.6), ("green", (.75, .80, 2.4), 1.9), ("deep", (1.1, 1.0, 2.6), 1.6), ("bright", (.75, .80, 2.3), 1.7),
                                                                                              ("gold", (1.1, 1.0, .5), 1.2), ("gold", (1.3, .85, .4), 1.3)))]
    top_u = [-1.2, -.3, 0, .2, .35, .45, .51, .53]
    top_w = [.50, .54, .575, .590, .630, .668, .692, .70]

    def height_to(line_u, line_w, x, y, tall):
        u, _ = canvas(x, y, ground(x, y))
        line = np.interp(u, line_u, line_w)
        z = EYE[2] + y * np.tan(UP + np.arctan((1 - 2 * line) * HALF))
        return (z - ground(x, y)) / tall
    x, y = rng.uniform(-9, 1.0, 5200), rng.uniform(1.2, 9.6, 5200)
    u, w = canvas(x, y, ground(x, y))
    ok = free(x, y, 1.22) & (u < .54) & ((w < .90) | (x < -2.6)) & ~((np.abs(x) < 1.0) & (y < 3.4))
    x, y, u, w = x[ok], y[ok], u[ok], w[ok]
    size = np.clip(height_to(top_u, top_w, x, y, .55), .25, 2.1) * rng.uniform(.45, 1.12, len(x)) * (1 + .35 * _fbm(x * .8 + 9, y * .8 + 9, np.random.default_rng(2), 3))
    k_ = worn(x, y)
    size = np.minimum(size, .16 + .62 * np.clip(k_ - 1.05, 0, 2.6) ** 1.15 * rng.uniform(.6, 1.35, len(x)))              # low and broken at the trail, not a wall
    keep = rng.random(len(x)) < np.clip(.30 + .75 * (k_ - 1.1), .22, 1)
    x, y, u, w, size = x[keep], y[keep], u[keep], w[keep], size[keep]
    c = paint_of(x, y)
    turned = (c[:, 0] - c[:, 2] > .16) & (rng.random(len(x)) < .36) | (rng.random(len(x)) < .10)
    kind = np.where(turned, rng.choice([4, 4, 5], len(x)), rng.choice(4, len(x), p=(.36, .24, .28, .12)))
    plant("left bank", greens, x, y, size, leaf, .12, .07, .03, kind)

    # taller things standing out of it, so it does not look clipped: stalks gone to straw
    straw = [tint(P.grass(360 + j, .80, 26, d), c, g) for j, (d, c, g) in enumerate(((.95, (1.25, .85, .45), 1.4), (.15, teal, 1.5), (.7, (1.1, .85, .6), 1.2)))]
    j = rng.random(len(x)) < .16
    plant("stalks", straw, x[j], y[j], np.minimum(size[j] * rng.uniform(.8, 1.25, j.sum()), 1.8), leaf, .12, .10, .03, rng.choice(3, j.sum(), p=(.36, .34, .30)))

    # upright stems going over to straw and ochre: what gives the painted bank its strokes
    j = rng.random(len(x)) < .62
    plant("turning stems", [P.stalks(370 + k, .62, t) for k, t in enumerate((.06, .20, .42, .02, .12, .70))], x[j], y[j], np.minimum(size[j] * rng.uniform(.85, 1.3, j.sum()), 1.7), leaf, .10, .08, .03)

    # ---- grass and low leaves: along both edges, and between the rocks
    blades = [tint(P.grass(400 + j, .34, 70, .10), c, g) for j, (c, g) in enumerate(((teal, 1.2), ((.8, .85, 2.2), 1.2), (teal, .8), ((1.1, .9, .8), 1.3)))]
    x, y = rng.uniform(-6, 6, 16000), rng.uniform(.9, 10.2, 16000)
    k = trail(x, y)
    ok = free(x, y, 1.02, .9) & (rng.random(len(x)) < few * np.clip(1.5 - .35 * k, .18, 1))
    x, y, k = x[ok], y[ok], k[ok]
    plant("grass", blades, x, y, rng.uniform(.35, .95, len(x)) * np.clip(.45 + .5 * (k - 1), .4, 1), leaf, .14, .16, .03, rng.choice(4, len(x), p=(.34, .30, .24, .12)))
    x, y, u, w = spots(1500, .42, 1.25, .72, 1.08)
    ok = free(x, y, 1.12) & ~((x > -.75) & (x < .25) & (y < 3.0))
    x, y, u = x[ok], y[ok], u[ok]
    low = [tint(P.shrub(330 + j, .22, .024, k, 420, 20), c, g) for j, (k, c, g) in enumerate((("deep", teal, 2.2), ("green", (.75, .80, 2.4), 1.6), ("deep", (1.1, 1.0, 2.6), 1.9), ("gold", (1.15, .85, .6), 1.0)))]
    plant("right verge", low, x, y, rng.uniform(.5, 1.25, len(x)), leaf, .12, .08, .02, rng.choice(4, len(x), p=(.36, .27, .27, .10)))
    x, y, _, _ = spots(420, .44, .80, .885, 1.10)
    ok = free(x, y, .1, .8) & (y < 4.0) & ~((x > -.75) & (x < .02) & (y < 2.9))
    plant("front tufts", blades[:3], x[ok], y[ok], rng.uniform(.35, .72, ok.sum()), leaf, .16, .14, .02)

    # ---- the ragged edge: what grows, lies and has rolled between the trail and the bank
    n = 60000
    x, y = rng.uniform(-6, 5, n), rng.uniform(1.2, 10.4, n)
    k_ = worn(x, y)
    edge = np.exp(-((k_ - 1.25) / .42) ** 2) * (k_ > .72)
    clump = np.clip(.5 + 1.5 * _fbm(x * 1.7 + 3, y * 1.7 + 3, np.random.default_rng(8), 3), 0, 1) ** 1.6                    # in patches, with bare dirt between
    clearof = np.ones(n, bool)
    for cx, cy, cr in clear:
        clearof &= (x - cx) ** 2 + (y - cy) ** 2 > (cr * .85) ** 2
    lens_ = (np.abs(x + .35) < .55) & (y < 3.0)
    def some(share, by):
        m = clearof & ~lens_ & (rng.random(n) < share * by)
        return x[m], y[m], m.sum()
    a_, b_, m = some(.080, edge * clump)
    plant("edge seedlings", low + greens[4:5], a_, b_, rng.uniform(.18, .75, m), leaf, .22, .08, .012, rng.choice(5, m, p=(.28, .22, .22, .16, .12)))
    a_, b_, m = some(.075, edge * clump)
    plant("edge tufts", blades, a_, b_, rng.uniform(.18, .55, m), leaf, .22, .14, .012, rng.choice(4, m, p=(.30, .28, .20, .22)))
    a_, b_, m = some(.022, edge * clump)
    plant("edge stems", [P.stalks(380 + k, .42, t, 4) for k, t in enumerate((.3, .8, 1.1))], a_, b_, rng.uniform(.4, .95, m), leaf, .22, .10, .012)
    a_, b_, m = some(.20, np.clip(1.9 - k_, 0, 1) * np.clip(k_ - .5, 0, 1) * 1.6)
    plant("edge litter", chips, a_, b_, rng.uniform(.7, 1.6, m), leaf, .10, 0, .001)
    a_, b_, m = some(.050, edge)
    size = np.minimum(.013 * (1 + rng.pareto(1.6, m)), .085)
    plant("edge stones", peb, a_, b_, size, stone, .35, 0, size * .22)
    sticks = []
    for j in range(5):                                                     # bleached twigs, forked and lying anyhow
        H, r3 = P.Heap(), np.random.default_rng(70 + j)
        for f_ in range(3):
            t = np.linspace(0, 1, 12)[:, None]
            a0 = 0. if f_ == 0 else r3.choice([-1, 1]) * r3.uniform(.4, .9)
            p0 = np.array([0, 0, .006]) if f_ == 0 else np.array([r3.uniform(.08, .22), 0, .007])
            path = p0 + np.array([math.cos(a0), math.sin(a0), 0]) * t * (.34 if f_ == 0 else .15) + np.array([0, 1, 0]) * .02 * np.sin(5 * t + j) + np.array([0, 0, 1]) * .022 * np.sin(3 * t + f_)
            v, f = P._tube(path, (.0052 if f_ == 0 else .0028) * (1.1 - .8 * t[:, 0]), 6)
            H.add(v, f, np.array([.56, .38, .18]) * r3.uniform(.7, 1.2))
        sticks.append(H.done())
    a_, b_, m = some(.013, edge)
    plant("twigs", sticks, a_, b_, rng.uniform(.5, 1.5, m), wood, .08, 0, .001)

    # ---- the low firs massed on the right
    cold = (.75, 1.05, 1.75)
    kinds = [P.mat_fir(200 + k) for k in range(5)]
    right_u, right_w = [.54, .58, .62, .66, .72, .80, .88, .95, 1.0, 1.3, 2], [.69, .665, .635, .575, .545, .535, .535, .555, .565, .55, .52]
    x, y = rng.uniform(.4, 10, 1100), rng.uniform(4.2, 10.8, 1100)
    u, w = canvas(x, y, ground(x, y))
    rx, ry = _line[8, 0], 9.55                                         # where the walk ends: nothing at the lens there
    ok = free(x, y, 1.5) & (u > .56) & (w < .765) & ~((np.hypot(x - rx, y - ry - .6) < 2.9) & (y > 9.2))
    x, y = x[ok], y[ok]
    size = np.clip(height_to(right_u, right_w, x, y, .95), .25, 1.7) * rng.uniform(.55, 1.08, len(x))
    size = np.minimum(size, .20 + .62 * np.clip(worn(x, y) - 1.35, 0, 3))
    plant("low firs", kinds, x, y, size, needle, .22, .02, .05)

    # ---- the trees that are painted one by one
    def tree(name, u, top, far, made_for, sway=.006):
        d = ray(u, top)
        p = EYE + d * far / d[1]
        z0 = float(ground(p[0], p[1]))
        o = K.mesh(name, *made_for(p[2] - z0), needle)
        o.location = (p[0], p[1], z0 - .1)
        trees.append((o, sway, rng.uniform(0, 6)))
        return o
    trees = []
    dark = lambda seed, wd: (lambda h: tint(P.fir(seed, h, wd, ragged=.2, dense=1.9, needle=1.35), (.95, .95, 1.1), .62))  # noqa: E731
    arms = [tint(P.mat_fir(240 + k, 1.0, 1, (-.06, .06)), (.62, .56, .50), .34) for k in range(5)]

    def big_tree(name, u, top, far, spread, first, n, arms=arms, ragged=0.):
        """A fir near enough to see its branches: a trunk hung with whole boughs, drooping low down and lifting at the top."""
        d = ray(u, top)
        p = EYE + d * far / d[1]
        z0 = float(ground(p[0], p[1]))
        h = p[2] - z0
        zs = np.linspace(0, h, 20)
        v, f = P._tube(np.c_[p[0] + 0 * zs, p[1] + 0 * zs, z0 - .1 + zs], np.linspace(.011 * h, .006, 20), 10)
        K.mesh(name, v, f, np.full((len(v), 3), (.050, .038, .030)), wood, True)
        short = n                                                          # as many short ones again, to clothe the trunk
        q = np.r_[np.sort(rng.uniform(first, .985, n)), rng.uniform(first, .97, short)]
        n += short
        size = spread * (1 - q) ** .75 * rng.uniform(.65 - .3 * ragged, 1.15 + .35 * ragged, n) + .07 * spread
        size[-short:] *= .50
        rot = np.c_[rng.normal(0, .25, n), np.interp(q, [0, .6, 1], [.34, .12, -.55]) + rng.normal(0, .12, n), np.arange(n) * 2.39996 + rng.normal(0, .3, n)]
        pos = np.c_[np.full(n, p[0]), np.full(n, p[1]), z0 + q * h]
        o = K.instances(name + " boughs", [K.mesh("p", *m, needle, link=False) for m in arms], pos, rot, size, rng.integers(0, 5, n))
        wild.append((o, rot, pos[:, 0] + 2 * q, pos[:, 1], .022, rng.uniform(0, 6.283, n)))
    cool_arms = [tint(P.mat_fir(245 + k, 1.0, 1, (-.06, .06)), (.80, .92, .84), .78) for k in range(5)]
    big_tree("leaning tree", .738, .268, 10.2, .98, .03, 190, cool_arms, 1.)
    big_tree("small tree", .463, .556, 9.9, .46, .03, 80, cool_arms, .5)
    big_tree("dark tree", -.13, -.75, 6.4, 2.5, .10, 420)
    big_tree("dark tree behind", -.03, .37, 8.4, 1.5, .02, 120)
    big_tree("dark tree low", .115, .435, 9.4, 1.0, .02, 90)
    tree("dark tree left", -.35, -.2, 8.6, dark(124, .2), .004)
    tree("right edge", 1.22, .30, 11.5, lambda h: tint(P.fir(125, h, .22, ragged=.3, dense=2.0, needle=1.2), (.8, 1.05, 1.5), 1.2))
    tree("right edge 2", 1.55, .12, 13, lambda h: tint(P.fir(126, h, .2, ragged=.3, dense=1.8, needle=1.3), (.8, 1.05, 1.5), 1.1))

    # ---- beyond the crest: a meadow the trail runs through, and firs standing in the fog
    n = 7000
    x, y = rng.normal(0, 1, n) * 9, 9.4 + 60 * rng.random(n) ** 1.7
    ok = trail(x, y) > 1.35
    x, y = x[ok], y[ok]
    size = rng.uniform(.4, 1.0, len(x)) * np.clip(.5 + (y - 9) / 40, .5, 1.6)
    size *= np.where(np.abs(x - np.interp(y, [9, 21], [1, 2.9])) < 1.6, .6, 1)
    plant("meadow plants", greens, x, y, size, leaf, .12, .05, .03, rng.choice(6, len(x), p=(.27, .2, .2, .1, .15, .08)))
    n = 9000
    x, y = rng.normal(1.5, 4.5, n), 9.2 + 28 * rng.random(n) ** 1.6
    ok = (trail(x, y) > 1.1) & (rng.random(n) < few)
    plant("meadow grass", blades, x[ok], y[ok], rng.uniform(.5, 1.2, ok.sum()), leaf, .14, .13, .02)
    far = [tint(P.fir(230 + k, 6, .17, ragged=.3, dense=1.2, needle=1.6), (.8, 1.05, 1.5), 1.1) for k in range(5)]
    x, y = rng.uniform(-60, 60, 420), 14 + 130 * rng.random(420) ** 1.1
    u, w = canvas(x, y, ground(x, y))
    size = rng.uniform(.45, 1.5, 420)
    lane = (u > .22) & (u < .66)
    size[lane] = np.minimum(size[lane], (EYE[2] - y[lane] * .105 - ground(x[lane], y[lane])) / 6)     # out of the painting's open middle
    at_ = np.array([1.3, 9.5])                                           # an open line from the end of the walk to the buck, and firs close round him
    way_ = (spot_ := np.array([-7.0, 42.5])) - at_
    t_ = np.clip(((x - at_[0]) * way_[0] + (y - at_[1]) * way_[1]) / (way_ @ way_), 0, 1)
    shows = np.hypot(x - at_[0] - t_ * way_[0], y - at_[1] - t_ * way_[1]) > 1.9
    x, y, size, shows = np.r_[x, spot_[0] - 2.6, spot_[0] + 2.4, spot_[0] - .6, spot_[0] + 1.0], np.r_[y, spot_[1] + 1.2, spot_[1] + 2.6, spot_[1] + 4.5, spot_[1] + 6.5], np.r_[size, .85, .62, 1.05, .8], np.r_[shows, True, True, True, True]
    ok = shows & (trail(x, y) > 3.2) & (size > .22) & ~((np.abs(x - 2) < 5) & (y < 26))
    plant("firs in the fog", far, x[ok], y[ok], size[ok], needle, .03, .008, .1)

    # ---- the buck of Hinds' Feet on High Places, standing off the trail in the fog
    base = np.array([*spot_, float(ground(*spot_)) - .02])
    head_ = math.radians(72)
    turn_ = np.array([[math.cos(head_), -math.sin(head_), 0], [math.sin(head_), math.cos(head_), 0], [0, 0, 1]])
    buck = D.Deer()
    coat = D.Coat(buck, 35000)
    hide = air.through(K.leafy("hide", 0, .7, 0))
    body = K.mesh("buck", buck.v @ turn_.T + base, buck.f, buck.color * .8, hide, True)
    fur = K.hair("fur", coat.at(buck.v) @ turn_.T + base, coat.color, .0016, air.through(K.leafy("coat", .22, .5, 0)))

    # ---- the mountain: a broad summit that the painting hides. Bjorn drew the true outline, 29 December 2026; FOG_LINE gives the painted shape
    out_u = [-1.6, -.9, -.3, 0, .10, .19, .265, .31, .35, .388, .43, .481, .506, .536, .575, .616, .633, .67, .705, .72, .78, .82, .87, .92, .96, 1.05, 1.3, 1.9, 2.6]
    out_w = [.50, .47, .56, .555, .535, .510, .440, .405, .350, .287, .262, .235, .207, .181, .176, .176, .190, .210, .230, .255, .310, .355, .388, .415, .430, .47, .44, .50, .52]
    az, rr = np.meshgrid(np.linspace(-1.6, 2.6, 640), np.linspace(0, 1.35, 260), indexing="ij")
    line = np.interp(az, out_u, out_w)
    a, b = (2 * az - 1) * HALF * ASPECT, (1 - 2 * line) * HALF
    c_, s_ = math.cos(UP), math.sin(UP)
    dy, dz = c_ - b * s_, s_ + b * c_
    R = 130 + 490 * rr                                                   # ridge at 620 m
    ridge = EYE[2] + dz / dy * 620 - 13                                    # the trees make up the last metres
    t_ = np.clip(rr, 0, 1)
    X, Y = a / dy * R, R
    r = np.random.default_rng(9)
    rough = _fbm(X / 150 + 30, Y / 260 + 30, r, 6, ridged=True)
    rough = (rough - rough.mean()) / rough.std()
    Z = -24 + (ridge + 24) * (t_ ** 1.25) + rough * 22 * np.sin(np.pi * np.clip(t_, 0, 1)) ** .8 - np.maximum(rr - 1, 0) * 420
    Z = np.where(rr < .02, -24, Z)
    v = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(len(v)).reshape(X.shape)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    rockm, treem = air.mountain("mountain rock"), air.mountain("mountain trees")
    K.mesh("mountain", v, q, np.full((len(v), 3), (.38, .44, .48)), rockm, True)
    n = 46000
    ai, ri = rng.uniform(60, 600, n), 258 * rng.random(n) ** 1.0 / 1.35 * 1.03
    i0, j0 = ai.astype(int), ri.astype(int)
    p = np.stack([X[i0, j0] + rng.uniform(-3, 3, n), Y[i0, j0], Z[i0, j0]], -1)
    j0 = np.minimum(j0, 200)
    thick = _fbm(p[:, 0] / 60 + 11, p[:, 2] / 45 + 11, np.random.default_rng(3), 4)
    ok = (thick > -.42) & (rng.random(n) < few)
    p = p[ok]
    u_, w_ = canvas(p[:, 0], p[:, 1], p[:, 2])
    p = p[w_ > np.interp(u_, *np.array(FOG_LINE).T) - .30]                     # none where the cloud is always thick
    small = [tint(P.fir(260 + k, 6, .15, ragged=.2, dense=.75, needle=2.6), (.45, .75, 1.15), .8) for k in range(4)]
    protos = [K.mesh("p", *m, treem, link=False) for m in small]
    K.instances("forest", protos, p - (0, 0, 1), np.c_[rng.normal(0, .03, (len(p), 2)), rng.uniform(0, 6.283, len(p))], rng.uniform(1.1, 2.7, len(p)), rng.integers(0, 4, len(p)))

    # ---- light: white fog all round, a soft sun behind it, and the light that goes ahead on the trail
    w_ = s.world.node_tree
    w_.nodes.clear()
    N = K.Nodes(w_)
    co, lp = N("ShaderNodeTexCoord"), N("ShaderNodeLightPath")
    sky = N("ShaderNodeGroup")
    sky.node_tree = air.group
    w_.links.new(co.outputs["Generated"], sky.inputs[0])
    seen, lit = N("ShaderNodeBackground", {0: (sky, 0), 1: 1.}), N("ShaderNodeBackground", {0: (sky, 0), 1: 1.})
    N("ShaderNodeOutputWorld", {0: (N("ShaderNodeMixShader", {0: (lp, 0), 1: (lit, 0), 2: (seen, 0)}), 0)})
    sun = bpy.data.lights.new("sun behind the fog", "SUN")
    sun.color, sun.angle = (1., .90, .74), .14
    so = bpy.data.objects.new("sun", sun)
    s.collection.objects.link(so)
    scene.aim(so, (9, 12, 24), (0, 6, 0))
    lamp = bpy.data.lights.new("the light ahead", "SPOT")
    lamp.color, lamp.shadow_soft_size, lamp.spot_blend = (1., .74, .38), .7, 1.
    beam = bpy.data.objects.new("beam", lamp)
    beam.visible_camera = False
    s.collection.objects.link(beam)
    cam = scene.camera((0, 0, 1.6), (0, 10, 1.6), LENS)
    cam.data.sensor_fit, cam.data.sensor_height = "VERTICAL", 36.
    cam.data.clip_start, cam.data.clip_end = .02, 3000

    # ---- timing
    T = take.spans
    t_up, t_paint, t_walk, t_rest = (T[k][0] for k in list(T)[1:])
    end = take.seconds
    G = lambda x, y, h: (x, y, float(ground(x, y)) + h)  # noqa: E731
    on = lambda y: float(np.interp(y, TRAIL[::-1, 1][TRAIL[::-1, 1] > 2.6], TRAIL[::-1, 0][TRAIL[::-1, 1] > 2.6]))  # noqa: E731   the trail's middle
    straight = lambda k: tuple(EYE + ray(.5, .5) * k)  # noqa: E731
    # ---- the small life in the opening
    from mathutils.bvhtree import BVHTree
    slab = bpy.data.objects["granite 82"]
    bpy.context.view_layer.update()
    hit = BVHTree.FromPolygons([slab.matrix_world @ v.co for v in slab.data.vertices], [tuple(f.vertices) for f in slab.data.polygons])

    def top(x, y):
        h = hit.ray_cast((x, y, 5.), (0, 0, -1.))[0]
        return max(h.z if h else -9., float(surface(np.array([x]), np.array([y]))[0][0]))
    def drawn(x, y):
        """Height of the hill mesh itself, between its points."""
        a, b = (x + 7) / 14 * 469, (y + 2) / 16 * 539
        i, j = int(a), int(b)
        px, py = np.array([i, i + 1, i, i + 1]) * 14 / 469 - 7, np.array([j, j, j + 1, j + 1]) * 16 / 539 - 2
        z = surface(px, py)[0]
        return float((z[0] * (1 - a % 1) + z[1] * (a % 1)) * (1 - b % 1) + (z[2] * (1 - a % 1) + z[3] * (a % 1)) * (b % 1))
    dawn = t_up + .7
    seat = (-.315, 3.505)
    seat = (*seat, top(*seat))
    if CRITTER == "butterfly":
        G2 = lambda x, y, h: (x, y, float(ground(x, y)) + h)  # noqa: E731
        live = critters.butterfly(air, seat, [(t_up + 3.2, (seat[0] + .02, seat[1] + .10, seat[2] + .13)), (t_up + 4.0, G2(-.12, 4.3, .62)), (t_up + 5.0, G2(.30, 5.6, 1.05)),
                                              (t_up + 6.2, G2(.62, 7.2, 1.15)), (t_up + 7.6, G2(1.0, 9.0, 1.45)), (t_up + 10., G2(1.5, 13.5, 3.2)), (t_up + 14., G2(2.2, 24., 6.5))], (dawn, t_up + 2.75))
    elif CRITTER == "ant":
        rail = Keys([(q, tuple(p_)) for q, p_ in zip((0., .07, .15, .24, .34), ANT_WAY)] + [(.6, (-.30, 3.47))])
        live = critters.ant(air, rail, drawn)
    else:
        live = critters.snail(air, (seat[0], seat[1], seat[2] - .0008), math.radians(-68), (dawn,))
    # the lens starts close to it, a little above, and looks past it into the fog
    sub, near_, above = {"butterfly": ((seat[0], seat[1], seat[2] + .030), .33, 13.), "snail": ((seat[0], seat[1], seat[2] + .020), .235, 11.),
                         "ant": ((-.468, 3.080, float(surface(np.array([-.468]), np.array([3.080]))[0][0]) + .010), .165, 22.)}[CRITTER]
    sub, tip_ = np.array(sub), math.radians(above)
    start_ = sub + near_ * np.array([-.10 * math.cos(tip_), -math.cos(tip_), math.sin(tip_)])
    aim_ = sub + (.0, .0, near_ * .085)

    place = Keys([(0, tuple(start_)), (t_up + 2.1, tuple(start_ + (.004, -.020, .006))), (t_up + 4.3, G(-.20, 1.55, .78)), (t_paint, tuple(EYE)), (t_walk, tuple(EYE)),
                  (end, tuple(EYE))])
    a1, a2 = where(.50, .80), where(.56, .72)
    see = Keys([(0, tuple(aim_)), (t_up + 2.1, tuple(aim_)), (t_up + 4.5, tuple(a2 + (0, 0, .25))), (t_paint, straight(9)), (end, straight(9))])
    lens = Keys([(0, 50.), (t_up + 2.1, 50.), (t_paint, LENS), (end, LENS)])
    stop = Keys([(0, 9.), (t_up + 2.1, 9.), (t_paint, 11.), (end, 11.)])
    fog = Keys([(0, .30), (t_up + .5, .25), (t_up + 4.2, .13), (t_paint - .6, .030), (t_paint + 1.5, .0065), (t_rest, .0055), (end, .0048)])
    cloud = Keys([(0, .60), (t_paint - 2.6, .50), (t_paint + 1.2, -.085), (t_walk + 1, -.085), (t_rest + 1, -.09), (end, -.10)])
    glow = Keys([(0, 0.), (t_walk + 5, .0), (t_rest + 1.5, .75), (end, .95)])
    lead = Keys([(0, 3.0), (t_up + 2., 3.9), (t_paint, 5.4), (t_walk + .6, 6.0), (t_walk + 5.5, 8.8), (t_rest - 1., 13.), (t_rest + 3.5, 22.), (end, 25.)])      # metres up the hill
    warmth = Keys([(0, 0.), (t_up + .2, 0.), (t_up + 2.2, 1.), (end, 1.)])

    # ---- the walk. Everything a body does is driven by metres walked, not by seconds, so the feet never slide
    foot = np.array([(0, 0), (.03, .8), (on(3.4) * .55, 2.4), (on(4.4) * .9, 4.4), (on(6.0), 6.0), (on(7.4), 7.4), (on(8.6), 8.6), (on(9.5), 9.5)])
    along = Keys([(q, tuple(p)) for q, p in zip(np.r_[0, np.cumsum(np.hypot(*np.diff(foot, axis=0).T))], foot)])
    far_ = along.t[-1]
    clock = np.arange(t_walk, end + .01, .01)
    set_off, halt = t_walk + .4, t_rest + 1.7
    pace = np.array([ramp(c, set_off, set_off + 1.7) * (1 - ramp(c, halt - 2.6, halt)) * (1 - .10 * math.exp(-((c - t_walk - 4.6) / .8) ** 2)) for c in clock])      # a little care at the root
    gone = np.cumsum(pace) / pace.sum() * far_                            # metres walked
    pace = pace / pace.sum() * far_ / .01                                 # metres a second
    print(f"walk: {far_:.1f} m, {pace.max():.2f} m/s at most, {pace.max() / .56:.2f} steps a second")

    def soften(v, width):
        k = np.exp(-.5 * (np.arange(-3 * width, 3 * width + .01, .01) / width) ** 2)
        n = len(k) // 2
        return np.convolve(np.r_[np.full(n, v[0]), v, np.full(n, v[-1])], k / k.sum(), "valid")[:len(v)]
    way = np.array([along(q) for q in gone])
    level = soften(np.array([float(ground(*p)) for p in way]) + np.interp(gone, [0, 1.2, far_], [EYE[2] - float(ground(0, 0)), 1.60, 1.66]), .28)     # knees take out the bumps
    ahead = np.array([on(min(p[1] + 5.5, 19)) - p[0] for p in way]) / 5.5
    turn = soften(np.degrees(np.arctan(ahead)) * .8 * np.clip(gone / 2.5, 0, 1) * (1 - np.clip((gone - 7.5) / 2, 0, 1)), .7)
    settle = Keys([(t_walk, 5.), (t_walk + .8, 5.), (t_walk + 3.4, -9.), (t_walk + 5.4, -8.), (t_walk + 7.4, -3.), (t_rest - 1.2, -4.5), (t_rest + 2.2, -1.2), (end, -.6)])      # degrees up or down

    def walker(t):
        """Eye and aim of someone walking: up over each standing leg, a lean from foot to foot, and a gaze that stays steadier than the head."""
        k = lambda v: float(np.interp(t, clock, v))  # noqa: E731
        q, much = k(gone) / .56, k(pace) / pace.max()
        x, y = k(way[:, 0]), k(way[:, 1])
        beat = 2 * math.pi * q
        p = np.array([x + .017 * much * math.sin(beat / 2), y + .010 * much * math.sin(beat + .9), k(level) - .019 * much * math.cos(beat) - .004 * much * math.cos(2 * beat + .6)])
        idle = ramp(t, t_walk, t_walk + 1.5)                               # breath and small drift, also when standing
        up = settle(t) + much * .16 * math.sin(beat + .5) + idle * (.16 * math.sin(1.35 * t) + .10 * math.sin(2.9 * t + 1))
        side = k(turn) - much * .22 * math.sin(beat / 2 + .4) + idle * (.22 * math.sin(.83 * t + 2) + .10 * math.sin(2.1 * t))
        a, e = math.radians(side), math.radians(up)
        roll = math.radians(much * .32 * math.sin(beat / 2 - .3) + idle * .10 * math.sin(.7 * t))
        return p, p + 9 * np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)]), roll

    def pose(t):
        live(t)
        for o, rot, x, y, stir, ph in wild:
            gust = .55 + .45 * math.sin(.55 * t + .6)
            wave = np.sin(1.7 * t - .55 * x - .20 * y) + .45 * np.sin(4.1 * t - 1.1 * x + ph) + .16 * np.sin(7.7 * t + 2 * ph)
            q = rot.copy()
            q[:, 1] += stir * gust * (wave + .5) * .7
            q[:, 0] += stir * gust * .35 * np.sin(2.3 * t + ph)
            K.sway(o, q)
        for o, much, ph in trees:
            o.rotation_euler = (much * math.sin(.9 * t + ph), much * 1.4 * math.sin(.7 * t + 2 * ph), 0)
        # fog
        air.drift.default_value, air.sun.default_value = .035 * t, glow(t)
        air.bright.default_value = lerp(.85, 2.1, ramp(t, 1.5, t_paint))
        for k in air.near:
            k.default_value = -fog(t)
        for shift, churn, thick_ in air.hill:
            shift.default_value, churn.default_value, thick_.default_value = (-5.5 * t, 0, -1.6 * t), .022 * t, cloud(t)
        for v_, thick_ in air.veil:                                        # from the crest it thins, and the summit shows through
            thin = ramp(t, t_rest - 4., t_rest + 3.)
            v_.default_value = .5 * (1 - ramp(t, t_paint - 2.4, t_paint + 1.2)) - .030 * thin
            thick_.default_value = 1 - .30 * thin
        # the buck: he hears us come over the crest, and looks
        turn = ramp(t, t_rest + .5, t_rest + 1.9)
        flick = math.exp(-((t - t_rest - .3) / .15) ** 2) + .8 * math.exp(-((t - t_rest - 3.9) / .14) ** 2)
        v = buck.pose(neck=.10 - .10 * (1 - turn), look=1.88 * turn, nod=.02, ears=(-.7 * flick, .10 * math.sin(1.3 * t)), breath=math.sin(1.7 * t))
        K.move(body, v @ turn_.T + base)
        K.comb(fur, coat.at(v) @ turn_.T + base)
        # light
        g = warmth(t)
        y = lead(t)
        x = on(y)
        aim = np.array([x, y, float(ground(x, y))])
        spot = aim + (5.5, 5.0, 13.)
        lamp.spot_size = 2 * math.atan(lerp(1.0, 2.6, ramp(t, t_walk, t_rest + 2)) / np.linalg.norm(spot - aim))
        lamp.energy = 90000 * g * lerp(.45, 1., ramp(t, t_walk, t_walk + 2.5))
        scene.aim(beam, tuple(spot), tuple(aim))
        sun.energy = lerp(.35, 6.5, ramp(t, t_up, t_paint))
        lit.inputs[1].default_value = lerp(1.05, .55, ramp(t, t_up, t_paint))
        # camera
        p, q = np.array(place(t)), np.array(see(t))
        roll = 0.
        if t > t_walk:
            p, q, roll = walker(t)
        scene.camera(tuple(p), tuple(q), lens(t), fstop=stop(t), roll=roll)
        cam.data.dof.focus_distance = lerp(float(np.linalg.norm(sub - p)), 9., ramp(t, t_up + 2.6, t_paint - .5))

    return pose


if __name__ == "__main__":
    take.main()
