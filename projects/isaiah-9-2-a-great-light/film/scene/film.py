"""Isaiah 9:2, A Great Light. One continuous shot. Stages and approvals: BLENDER_FILM_WORKFLOW.md in the blender-portfolio repo.

  python film.py storyboard            (bpy wheel; or: blender -b -P film.py -- storyboard)
  storyboard --only 3 9 | looks --only 2 5 | stills --only 9 | motion | final --test | final | events | check

Metres. The camera climbs a rock face and looks over its lip, down a gorge toward +Y. The storm opens above the far
end and the edge of the sunlight comes down the gorge toward us.
"""
import math
import os
import sys
from pathlib import Path

FILM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(FILM / "tools"), str(Path(__file__).parent)]

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from flightkit import nature, scene  # noqa: E402
from flightkit.curves import Keys  # noqa: E402
from flightkit.take import Beat, Event, Take  # noqa: E402
from animals import Herd  # noqa: E402
import birds  # noqa: E402
import people  # noqa: E402
import plants  # noqa: E402

# One shot. The beats only name what the light is doing.
take = Take(FILM, beats=[
    Beat("the deep", 3.4, at=(0.25, 0.8), action="Almost black. We fly down a narrow cleft in the rock; far ahead, one grey sliver",
         camera="Low and quick, close to the walls"),
    Beat("the brink", 2.4, at=(0.75,), action="Out through the opening. A gorge under a black storm, one small family on the edge",
         camera="Bursts out, slows, starts to rise"),
    Beat("the tearing", 2.4, at=(0.75,), action="The storm turns and is torn from top to bottom. The far cliffs catch fire",
         camera="Floats upward behind the family"),
    Beat("the rout", 3.4, at=(0.5,), action="Light drives down the gorge. The dark surges back once, and breaks",
         camera="Still rising, drifting right"),
    Beat("upon them", 3.4, at=(0.15, 0.8), action="It reaches the family, then fills everything. The verse",
         camera="Settles to rest"),
    Beat("stillness", 2.0, at=(0.6,), action="Nothing moves but the leaves and the water. The verse comes in and rests",
         camera="At rest"),
], events=[
    Event("out of the cleft", "the deep", 3.2),
    Event("storm tears", "the tearing", 0.2),
    Event("dark surges back", "the rout", 0.9),
    Event("light reaches the family", "upon them", 0.3),
    Event("verse", "stillness", 0.0),
])
PAINT = 0.5                 # strength of the oil-paint pass: 1 as first made, 0 off. Halved so small things survive
SUN = (11.0, 17.0)          # elevation, heading to the right of +Y: low, through the opening, so everything is lit from behind
OPENING = (10.0, 15.0)      # where the storm opens: elevation, heading


def smooth(a, b, x):
    t = np.clip((np.asarray(x) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---- ground
def river(y):
    """Centre of the river."""
    y = np.asarray(y, float)
    return 14 + 46 * np.sin(y / 125 - 0.9) * smooth(20, 200, y) + 30 * np.sin(y / 310)


class Gorge:
    """A river gorge with limestone walls, z = 0 at the gravel."""
    x0, x1, y0, y1 = -560.0, 560.0, 34.0, 2300.0

    def __init__(self):
        ys = self.y0 + (self.y1 - self.y0) * np.linspace(0, 1, 1000) ** 1.5
        fine, n = np.arange(self.x0, self.x1, 0.6), 1000
        X, H = np.empty((n, len(ys))), np.empty((n, len(ys)))
        for lo in range(0, len(ys), 128):
            y = ys[lo:lo + 128]
            h = self.height(*np.meshgrid(fine, y, indexing="ij"))
            step = np.hypot(0.6, np.diff(h, axis=0)) * np.where(np.abs(fine[1:, None]) < 330, 1.0, 0.4)
            along = np.vstack([np.zeros(len(y)), np.cumsum(step, 0)])
            for j in range(len(y)):
                X[:, lo + j] = np.interp(np.linspace(0, along[-1, j], n), along[:, j], fine)
                H[:, lo + j] = np.interp(X[:, lo + j], fine, h[:, j])
        Y = np.broadcast_to(ys, X.shape)
        P = np.stack([X, Y, H], -1)
        nrm = normals(P)
        steep = smooth(0.84, 0.5, nrm[..., 2])
        rng = np.random.default_rng(77)
        # tall buttresses and cracks, then broken ledges
        push = nature._fbm(Y / 26 + X / 80 + 9, H / 130 + 5, rng, 6, ridged=True) * 4.0
        push += nature._fbm(Y / 70 + 3, H / 14 + 70, rng, 5) * 3.0
        push += blocks(Y + 0.4 * X, H, 24, 17, 1) * 5 + blocks(Y + 0.4 * X, H, 8, 6, 2) * 2.4 + blocks(Y, H, 3.5, 2.6, 3) * 1.3
        steep = smooth(0.74, 0.42, nrm[..., 2]) * smooth(3, 16, H)
        flat = nrm * [1, 1, 0]                                   # sideways only, so ledges never fold over each other
        self.xyz = P + flat * (push * steep)[..., None]
        self.normal = normals(self.xyz)

    @staticmethod
    def height(x, y):
        rng = np.random.default_rng(12)
        f = lambda s, o=5, **k: nature._fbm(x / s + 40, y / s + 40, rng, o, **k)  # noqa: E731
        big, mid, small = f(260, 5), f(75, 5), f(12, 4)
        off = x - river(y)
        d = np.abs(off) + 40 * mid + 70 * big
        left = off < 0
        mouth = smooth(1500, 2250, y)
        wide = np.where(left, 66, 96) + 260 * mouth
        top = np.where(left, 215, 118) * (1 + 0.55 * big) * (1 - 0.9 * mouth)
        s = np.clip((d - wide) / 170, 0, 1.7)
        h = top * (0.20 * smooth(0, 0.36, s) + 0.46 * smooth(0.33, 0.43, s) + 0.24 * smooth(0.60, 0.68, s) + 0.14 * np.clip(s - 0.66, 0, 1))
        h += 0.5 * small + 1.2 * mid + 0.8
        h += 0.030 * np.clip(np.abs(off) - 20, 0, 90)
        return h - 4.2 * smooth(19, 9, np.abs(off) + 5 * mid)


def blocks(a, b, w, h, seed):
    """Limestone breaks along joints: each block of a broken grid sits a little in or out, 0 to 1."""
    rng = np.random.default_rng(seed)
    warp = nature._fbm(a / (w * 3) + 3, b / (h * 3) + 3, rng, 3)
    j = np.floor((b + warp * h * 1.2) / h).astype(int)
    shift = rng.random(256)
    i = np.floor((a + warp * w * 1.4) / w + shift[j & 255]).astype(int)
    return rng.random((256, 256))[i & 255, j & 255]


def normals(P):
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


def cleft_x(y):
    return 1.5 * np.sin(np.asarray(y) / 6.5) * smooth(4, -6, y)


def cleft():
    """The narrow passage the camera flies through, a rough tube open at the front."""
    a, y = np.meshgrid(np.linspace(0, 2 * np.pi, 520), np.linspace(-46, 7.4, 1300), indexing="ij")
    w = 1.55 + 0.35 * np.sin(y / 3.7) + 1.1 * smooth(1, 7.4, y)
    h = 3.6 + 0.7 * np.sin(y / 5.1 + 1) + 0.8 * smooth(1, 7.4, y)
    P = np.stack([cleft_x(y) + w * np.cos(a) * (1 - 0.35 * np.clip(np.sin(a), 0, 1)), y, 40.9 + h * np.sin(a)], -1)
    P[..., 2] = np.maximum(P[..., 2], 38.35 + 0.0 * y)
    out = np.stack([np.cos(a), 0 * a, np.sin(a)], -1)
    rng = np.random.default_rng(15)
    u = np.where(a > np.pi, 2 * np.pi - a, a) * 3.2
    push = nature._fbm(y / 3 + 3, u / 4 + 3, rng, 8, ridged=True) * 0.30 + nature._fbm(y / 8 + 30, u / 1.1 + 9, rng, 7) * 0.5
    push += blocks(y, u, 2.2, 1.2, 14) * 0.45 + blocks(y, u, 0.8, 0.45, 15) * 0.16
    return P + out * (push + 0.05)[..., None]


def brink(x):
    """How far forward the ledge runs: a promontory on the left for the family."""
    return 19 + 2.0 * np.sin(x / 5.0) + 9 * smooth(8.5, 2.5, np.abs(x - 2.2) + 1.2 * np.sin(x * 1.3))


def ledge():
    """The rock the camera climbs, its top, and its drop into the gorge, as one sheet."""
    xs, s = np.linspace(-34, 34, 1150), np.linspace(0, 1, 900)
    x, u = np.meshgrid(xs, s, indexing="ij")
    end = brink(x)
    # up the face, over the lip, along the top, down the front
    y = np.interp(u, [0, 0.42, 0.46, 0.80, 0.84, 1.0], [5.2, 5.6, 6.4, 0, 0, 0]) * (u <= 0.46) + (u > 0.46) * (
        6.4 + (end - 6.4) * np.clip((u - 0.46) / 0.34, 0, 1) + 4 * smooth(0.80, 1.0, u))
    z = np.interp(u, [0, 0.42, 0.46, 0.80, 0.84, 1.0], [27.0, 37.6, 38.2, 35.0, 33.0, 4.0])
    z = z + 8.2 * smooth(6.6, 1.8, np.abs(x - 2.2) + 0.7 * np.sin(y * 0.9 + x)) * smooth(13.5, 24.5, y + 0.8 * np.sin(x * 0.8)) * (u < 0.9)          # a crag to stand on
    P = np.stack([x, y, z], -1)
    n = normals(P)
    rng = np.random.default_rng(5)
    v = np.where(u < 0.46, z, y * 0.6 + 40)
    steep = smooth(0.8, 0.4, np.abs(n[..., 2]))
    push = nature._fbm(x / 3.2, v / 9, rng, 8, ridged=True) * 0.42 * (0.35 + steep)
    push += nature._fbm(x / 7 + 30, v / 1.3 + 9, rng, 7) * 0.85 * (0.12 + steep)
    push += nature._fbm(x / 9 + 60, v / 9 + 9, rng, 7) * 1.0
    push += (blocks(x, v, 2.6, 1.5, 4) * 0.55 + blocks(x, v, 0.9, 0.55, 5) * 0.20 + blocks(x, v, 0.35, 0.22, 6) * 0.07) * (0.25 + steep)
    return P + n * push[..., None]


def grid(name, xyz, mat):
    a, b = xyz.shape[:2]
    i = np.arange(a * b).reshape(a, b)
    faces = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    return mesh_object(name, xyz.reshape(-1, 3), faces, mat)


def make_mesh(name, v, faces):
    faces = np.asarray(faces)
    k = faces.shape[1]
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    me.shade_smooth()
    return me


def mesh_object(name, v, faces, mat):
    me = make_mesh(name, v, faces)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


# ---- small node language
class Nodes:
    def __init__(self, tree):
        self.t = tree
        tree.nodes.clear()

    def n(self, kind, out=0, props=None, **inputs):
        node = self.t.nodes.new(kind)
        for k, v in (props or {}).items():
            setattr(node, k, v)
        for k, v in inputs.items():
            self.put(node.inputs[int(k[1:]) if k[0] == "i" and k[1:].isdigit() else k.replace("_", " ")], v)
        return node if out is None else node.outputs[out]

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        else:
            sock.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and sock.type == "RGBA" else v

    def m(self, op, a, b=0.0, clamp=False):
        return self.n("ShaderNodeMath", props={"operation": op, "use_clamp": clamp}, i0=a, i1=b)

    def ramp(self, v, a, b, lo=0.0, hi=1.0):
        return self.n("ShaderNodeMapRange", props={"interpolation_type": "SMOOTHSTEP"}, i0=v, i1=a, i2=b, i3=lo, i4=hi)

    def mix(self, f, a, b, kind="MIX"):
        return self.n("ShaderNodeMix", 2, {"data_type": "RGBA", "blend_type": kind}, i0=f, i6=a, i7=b)

    def value(self, name, v=0.0):
        node = self.t.nodes.new("ShaderNodeValue")
        node.name = node.label = name
        node.outputs[0].default_value = v
        return node.outputs[0]


def cloth_material():
    mat = bpy.data.materials.new("people")
    mat.use_nodes = True
    k = Nodes(mat.node_tree)
    part = k.n("ShaderNodeAttribute", 2, {"attribute_name": "part"})
    rnd = k.n("ShaderNodeObjectInfo", "Random")
    own = k.n("ShaderNodeObjectInfo", "Color")
    obj = k.n("ShaderNodeTexCoord", "Object")

    def pick(value, colors):
        r = k.n("ShaderNodeValToRGB", None)
        r.color_ramp.interpolation = "CONSTANT"
        el = r.color_ramp.elements
        while len(el) < len(colors):
            el.new(0.5)
        for i, c in enumerate(colors):
            el[i].position, el[i].color = i / len(colors), (*c, 1)
        k.put(r.inputs[0], value)
        return r.outputs[0]
    robe = pick(rnd, [(.46, .39, .28), (.30, .22, .13), (.52, .46, .36), (.24, .15, .08)])
    mantle = pick(k.m("FRACT", k.m("MULTIPLY", rnd, 7.31)), [(.50, .43, .33), (.20, .06, .04), (.33, .25, .16), (.08, .11, .17), (.40, .28, .13), (.55, .50, .42)])
    mantle = own
    sep = k.n("ShaderNodeSeparateXYZ", None, i0=obj)
    stripe = k.ramp(k.m("SINE", k.m("MULTIPLY", sep.outputs[2], 60.0)), 0.55, 0.75, 0.0, 0.35)
    mantle = k.mix(stripe, mantle, (.06, .04, .03))
    col = robe
    for i, c in ((1, mantle), (2, (.28, .15, .09)), (3, (.03, .02, .015)), (4, (.12, .07, .035)), (5, (.10, .05, .03))):
        col = k.mix(k.m("COMPARE", part, float(i)), col, c)
    weave = k.n("ShaderNodeTexNoise", 0, Vector=obj, Scale=9.0, Detail=9.0)
    col = k.mix(k.ramp(weave, 0.35, 0.7, 0.0, 0.5), col, k.mix(1.0, col, (.45, .42, .38), "MULTIPLY"))
    dust = k.ramp(sep.outputs[2], 0.45, 0.02, 0.0, 0.6)
    col = k.mix(dust, col, (.30, .25, .19))
    fine = k.n("ShaderNodeTexNoise", 0, Vector=obj, Scale=120.0, Detail=3.0)
    bump = k.n("ShaderNodeBump", 0, Height=k.m("ADD", weave, k.m("MULTIPLY", fine, 0.25)), Strength=0.35, Distance=0.02)
    b = k.n("ShaderNodeBsdfPrincipled", 0, Base_Color=col, Roughness=0.9, Normal=bump, Sheen_Weight=0.25, Sheen_Roughness=0.5)
    k.n("ShaderNodeOutputMaterial", None, i0=b)
    return mat


def sculpt(name):
    """A family member's mesh. family.npz is kept with the film, so Blender needs no extra packages; delete it to resculpt."""
    store = Path(__file__).parent / "family.npz"
    if not store.exists():
        import people                                                     # needs scikit-image
        people.build(store)
    with np.load(store) as z:
        return tuple(z[f"{name}_{k}"] for k in "vfplj")


def turn_to(a, b):
    """The smallest rotation that takes direction a to direction b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    if c < -0.9999:
        return -np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


# Where an arm goes, for the left arm (the right is mirrored): shoulder to elbow, then elbow to hand. Forward is +y.
ARMS = {"shade": ((-0.17, 0.20, 0.08), (0.24, 0.12, 0.17)),       # a hand up against the glare
        "chest": ((-0.05, 0.01, -0.27), (0.19, 0.07, 0.13)),      # a hand to the heart
        "open": ((-0.17, 0.05, -0.21), (-0.13, 0.17, -0.07)),     # lowered and held out from his side, palm toward the light
        "reach": ((-0.05, 0.22, -0.16), (0.00, 0.27, 0.09)),      # half lifted toward it
        "gather": ((-0.14, -0.02, -0.24), (-0.17, 0.07, -0.19)),  # out and down, to a child at her side
        "cling": ((-0.12, 0.04, -0.22), (-0.16, 0.10, 0.03))}     # holding on to someone's robe


class Body:
    """Moves a sculpted figure: arms at the shoulder and elbow, the head, a turn of the trunk, the weight shifting, and
    wind in the cloth. head > 1 gives a child's proportions: a larger head on shorter legs, at the same height."""

    def __init__(self, v, part, limb, joints, head=1.0):
        self.v, self.limb = v.astype(float), limb
        self.k = k = joints[0][2] / 1.39
        self.joints = joints.reshape(2, 3, 3).astype(float)
        u = self.v / k
        z, solid = u[:, 2], (part != 4)
        self.head = smooth(1.42, 1.54, z) * solid * (limb == 0)
        self.trunk = np.where(limb > 0, 1.0, smooth(0.85, 1.35, z))
        self.stand = smooth(0.0, 0.3, z)
        loose = np.where(part == 1, smooth(1.38, 0.75, z) * smooth(0.05, -0.12, u[:, 1]), 0.45 * smooth(0.95, 0.15, z))
        self.loose = loose * solid * (part != 2) * (limb == 0)
        legs = (1.19 - 0.27 * head) / 0.92
        grow = 1 + (head - 1) * smooth(1.43, 1.52, z) * solid
        self.rest = u
        self.grown = np.stack([u[:, 0] * grow, (u[:, 1] - 0.02) * grow + 0.02,
                               np.minimum(z, 0.92) * legs + np.clip(z, 0.92, 1.45) - 0.92 + np.maximum(z - 1.45, 0) * head], 1)
        self.scale = np.stack([grow, grow, np.where(z < 0.92, legs, np.where(z < 1.45, 1.0, head))], 1)

    def at(self, t, wind, turn, lift=0.0, yaw=0.0, twist=0.0, lean=0.0, side=0.0, arms=None):
        p, k = self.v.copy(), self.k
        for s, moves in (arms or {}).items():
            S, E, H = self.joints[s]
            e, h = (E - S) / k, (H - E) / k
            for name, w in moves:
                te, th = (np.array(q) * [1 if s == 0 else -1, 1, 1] for q in ARMS[name])
                e, h = e + (te - e) * w, h + (th - h) * w
            R1 = turn_to(E - S, e)
            E1 = S + R1 @ (E - S)
            R2 = turn_to(R1 @ (H - E), h)
            up, fore = self.limb == 1 + 2 * s, self.limb == 2 + 2 * s
            p[up] = S + (p[up] - S) @ R1.T
            p[fore] = E1 + ((p[fore] - E) @ R1.T) @ R2.T
        neck = 1.45 * k
        a, y, z = lift * self.head, p[:, 1].copy(), p[:, 2] - neck
        p[:, 1], p[:, 2] = y * np.cos(a) - z * np.sin(a), neck + y * np.sin(a) + z * np.cos(a)
        for a in (yaw * self.head, twist * self.trunk):
            x, y = p[:, 0].copy(), p[:, 1].copy()
            p[:, 0], p[:, 1] = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
        a, y, z = -lean * self.stand, p[:, 1].copy(), p[:, 2].copy()                # forward is +y
        p[:, 1], p[:, 2] = y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a)
        a, x, z = side * self.stand, p[:, 0].copy(), p[:, 2].copy()
        p[:, 0], p[:, 2] = x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a)
        # it blows from the light, back toward us
        d = np.array([-0.45 * math.cos(turn) - 0.9 * math.sin(turn), 0.45 * math.sin(turn) - 0.9 * math.cos(turn)])
        flap = self.loose * wind * (0.6 + 0.4 * np.sin(5.5 * p[:, 2] / k - 7.5 * t + 6 * p[:, 0]))
        p[:, :2] += flap[:, None] * d
        p[:, 2] += 0.35 * flap
        return (self.grown + self.scale * (p / k - self.rest)) * k


def acting(name, t):
    """What each of them does as the light comes: (pose for Body.at, how far they move across the ledge).
    Quiet: nobody gestures at the sky. They stop, look, and it reaches them."""
    s = lambda a, b: float(smooth(a, b, t))                                   # noqa: E731
    breath = {"father": 0.0, "mother": 1.7, "son": 3.1, "daughter": 4.4}[name]
    pose = dict(side=0.012 * math.sin(0.8 * t + breath), lean=0.008 * math.sin(0.55 * t + 2 * breath))
    move = (0.0, 0.0, 0.0)
    if name == "father":        # stands his ground; rocks back as it tears, shades his eyes when it arrives, then lets the hand fall open
        pose["lift"] = 0.12 * s(6.2, 7.6) + 0.10 * s(11.8, 13.5)
        pose["lean"] += -0.05 * s(6.5, 7.3) * (1 - s(8.4, 10.4)) - 0.03 * s(9.4, 9.8) * (1 - s(9.9, 10.8))
        pose["arms"] = {0: [("shade", s(11.1, 12.5) * (1 - s(13.4, 14.6))), ("open", s(13.4, 14.6))]}
    elif name == "mother":      # a hand to her heart, then she looks down for the child and draws her in, and looks up again
        down = s(8.2, 9.1) * (1 - s(10.6, 12.0))
        pose["lift"] = 0.08 * s(6.8, 8.2) + 0.14 * s(12.2, 14.0) - 0.20 * down
        pose["yaw"] = 0.55 * down
        pose["lean"] += 0.035 * s(12.0, 14.0)
        pose["arms"] = {1: [("chest", s(7.2, 8.6))], 0: [("gather", s(8.4, 9.7))]}
    elif name == "son":         # the first to see it: up on his toes, a glance at his father, a hand half lifted
        ask = s(9.5, 10.1) * (1 - s(10.5, 11.3))
        pose["lift"] = 0.16 * s(5.9, 7.0) + 0.08 * s(12.0, 13.5) - 0.06 * ask
        pose["yaw"] = 0.65 * ask
        pose["lean"] += 0.06 * s(6.1, 7.3)
        pose["twist"] = 0.15 * ask
        pose["arms"] = {0: [("reach", 0.85 * s(11.6, 13.0))]}
    else:                       # the small one: runs in against her mother and hides her face, then peeps out
        hide, peep = s(6.3, 7.4), s(11.8, 13.4)
        run = min(max((t - 6.3) / 1.1, 0.0), 1.0)                 # four quick little steps, not a glide
        step = math.sin(4 * math.pi * run) * math.sin(math.pi * run)
        pose["twist"] = -0.55 * hide * (1 - 0.75 * peep)
        pose["yaw"] = -0.30 * hide * (1 - peep) + 0.35 * peep
        pose["lift"] = -0.10 * hide * (1 - peep) + 0.24 * peep
        pose["lean"] += 0.05 * hide * (1 - peep) + 0.10 * math.sin(math.pi * run)
        pose["side"] += 0.09 * step
        pose["arms"] = {1: [("cling", hide)]}
        move = (0.24 * run, 0.22 * run, 0.035 * abs(step))
    return pose, move


def river_material():
    """Moving water: dark and glassy where it is deep, pale and broken over the shallows, running toward us."""
    mat = bpy.data.materials.new("river")
    mat.use_nodes = True
    n = Nodes(mat.node_tree)
    across, along, depth = n.n("ShaderNodeSeparateXYZ", None, i0=n.n("ShaderNodeAttribute", 1, {"attribute_name": "flow"})).outputs
    time = n.value("time")

    def moving(speed, size, stretch, detail, rough=0.55):
        v = n.n("ShaderNodeCombineXYZ", 0, X=across, Y=n.m("ADD", along, n.m("MULTIPLY", time, speed)), Z=n.m("MULTIPLY", time, 0.12))
        v = n.n("ShaderNodeMapping", 0, Vector=v, Scale=(1 / size, stretch / size, 1.0))
        return n.n("ShaderNodeTexNoise", 0, Vector=v, Scale=1.0, Detail=detail, Roughness=rough)
    swell, ripple = moving(2.4, 2.6, 0.35, 4.0), moving(3.2, 0.45, 0.55, 5.0, 0.6)
    deep = n.ramp(depth, 0.05, 1.7)
    broken = n.m("MULTIPLY", n.ramp(moving(3.6, 1.5, 0.14, 8.0, 0.65), 0.60, 0.76), n.ramp(depth, 1.5, 0.2, 0.0, 0.75))
    broken = n.m("MAXIMUM", broken, n.ramp(depth, 0.14, 0.03, 0.0, 0.5))                  # a thin pale line along the banks
    col = n.mix(deep, (.150, .135, .095), (.012, .030, .034))                             # silt and gravel showing through, then depth
    col = n.mix(broken, col, (.60, .63, .62))
    bump = n.n("ShaderNodeBump", 0, Height=n.m("ADD", swell, n.m("MULTIPLY", ripple, 0.4)), Strength=0.30, Distance=0.10)
    b = n.n("ShaderNodeBsdfPrincipled", 0, Base_Color=col, Roughness=n.ramp(broken, 0, 1, 0.045, 0.55), Normal=bump,
            Alpha=n.ramp(depth, -0.03, 0.06), IOR=1.33)
    n.n("ShaderNodeOutputMaterial", None, i0=b)
    return mat


def painted_material(name, fleece=0.0):
    """For the animals: their own colour at every point (the col attribute), eyes that shine, and a little nap."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    n = Nodes(mat.node_tree)
    col = n.n("ShaderNodeAttribute", "Color", {"attribute_name": "col"})
    part = n.n("ShaderNodeAttribute", 2, {"attribute_name": "part"})
    nap = n.n("ShaderNodeTexNoise", 0, Vector=n.n("ShaderNodeNewGeometry", "Position"), Scale=22.0, Detail=4.0)
    eye = n.m("COMPARE", part, 3.0)
    n.n("ShaderNodeOutputMaterial", None, i0=n.n("ShaderNodeBsdfPrincipled", 0, Base_Color=col, Roughness=n.ramp(eye, 0, 1, 0.85, 0.08),
                                                 Normal=n.n("ShaderNodeBump", 0, Height=nap, Strength=fleece, Distance=0.02)))
    return mat


def painted(name, animals, mat):
    """One object for a flock or herd, from anything with at(t), faces, color and part."""
    o = mesh_object(name, animals.at(0.0), animals.faces, mat)
    o.data.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[animals.color, np.ones(len(animals.color))].astype(np.float32).ravel())
    o.data.attributes.new("part", "INT", "POINT").data.foreach_set("value", animals.part)
    return o


def rock_material(name, wet=0.0, scale=1.0, turf=0.0):
    """Pale limestone, darkened by vertical stains and by plants wherever it is not steep."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    k = Nodes(mat.node_tree)
    pos = k.n("ShaderNodeNewGeometry", "Position")
    up = k.n("ShaderNodeSeparateXYZ", 2, i0=k.n("ShaderNodeNewGeometry", "Normal"))

    def noise(size, stretch=(1., 1., 1.), detail=5.0):
        v = k.n("ShaderNodeMapping", 0, {"vector_type": "POINT"}, Vector=pos, Scale=tuple(a / size for a in stretch))
        return k.n("ShaderNodeTexNoise", 0, Vector=v, Scale=1.0, Detail=detail, Roughness=0.62)
    stone = k.mix(k.ramp(noise(26 * scale), 0.35, 0.65), (.43, .345, .235), (.29, .24, .18))
    stone = k.mix(k.ramp(noise(9 * scale, (1., 1., .10)), 0.50, 0.68, 0, 0.8), stone, (.085, .075, .065))     # stains
    stone = k.mix(k.ramp(noise(5 * scale, (.25, .25, 2.5)), 0.52, 0.66, 0, 0.55), stone, (.13, .105, .08))    # bedding
    stone = k.mix(k.ramp(noise(18 * scale, (1., 1., .5)), 0.60, 0.72, 0, 0.6), stone, (.34, .19, .085))       # iron
    # joints: limestone splits into blocks, dark in the cracks
    warp = k.n("ShaderNodeVectorMath", 0, {"operation": "ADD"}, i0=pos, i1=k.n("ShaderNodeVectorMath", 0, {"operation": "SCALE"},
               i0=k.n("ShaderNodeTexNoise", 1, Vector=pos, Scale=0.28 / scale, Detail=8.0), Scale=7.0 * scale))

    def joints(size):
        v = k.n("ShaderNodeMapping", 0, Vector=warp, Scale=(1 / size, 1 / size, 1.5 / size))
        return k.ramp(k.n("ShaderNodeTexVoronoi", 0, {"feature": "DISTANCE_TO_EDGE"}, Vector=v, Scale=1.0), 0.0, 0.11)
    split = k.m("MULTIPLY", joints(5.5 * scale), k.m("ADD", 0.45, k.m("MULTIPLY", joints(1.9 * scale), 0.55)))
    stone = k.mix(k.m("MULTIPLY", k.ramp(split, 0.6, 0.0, 0, 0.75), k.ramp(noise(13 * scale), 0.46, 0.62)), stone, (.06, .047, .035))
    stone = k.mix(k.ramp(up, 0.15, 0.60, 0, 0.22), stone, (.60, .52, .40))                 # bleached where it faces the sky
    stone = k.mix(k.ramp(up, -0.05, -0.50, 0, 0.45), stone, (.07, .055, .04))              # dark under overhangs
    green = k.mix(k.ramp(noise(6 * scale), 0.35, 0.65), (.060, .078, .022), (.16, .135, .045))
    green = k.mix(k.ramp(noise(1.6 * scale), 0.45, 0.70, 0, 0.7), green, (.25, .21, .10))  # dry straw among the green
    gravel = k.mix(k.ramp(noise(1.2 * scale), 0.4, 0.6), (.36, .32, .26), (.20, .18, .15))
    low = k.ramp(k.n("ShaderNodeSeparateXYZ", 2, i0=pos), 1.7, 0.9)
    flat = k.mix(low, green, gravel)
    # where plants take hold: on what is not steep, reaching into the cracks, with a ragged edge at every size and a
    # rim of bare earth between the turf and the stone
    def about(size, much):
        return k.m("MULTIPLY", k.m("SUBTRACT", noise(size * scale), 0.5), much)
    ragged = k.m("ADD", about(7, 0.5), k.m("ADD", about(1.3, 0.30), about(0.3, 0.16)))
    grow = k.m("ADD", k.m("ADD", up, ragged), k.ramp(split, 0.5, 0.0, 0, 0.10))
    cover = k.ramp(grow, 0.745 - turf, 0.80 - turf)             # turf: more of it under grass, less bare pale stone
    earth = k.m("MULTIPLY", k.ramp(grow, 0.66 - turf, 0.74 - turf), 0.75)
    col = k.mix(cover, k.mix(earth, stone, (.105, .082, .055)), flat)
    bed = noise(3 * scale, (.2, .2, 3.0), 4.0)                                             # limestone lies in beds
    # broad forms only: fine many-layered noise here reads as crumpled paper once the paint pass is light
    relief = k.m("ADD", k.m("MULTIPLY", bed, 0.6), k.m("ADD", k.m("MULTIPLY", noise(4.5 * scale, detail=1.0), 0.6),
                 k.m("MULTIPLY", split, 0.32)))
    relief = k.m("MULTIPLY", relief, k.m("SUBTRACT", 1.0, k.m("MULTIPLY", cover, 0.65)))   # turf is soft, not craggy
    bump = k.n("ShaderNodeBump", 0, Height=relief, Strength=0.60, Distance=0.4 * scale)
    b = k.n("ShaderNodeBsdfPrincipled", 0, Base_Color=k.mix(max(wet * 0.45, turf * 2.2), col, (.02, .02, .02)), Normal=bump,
            Roughness=k.ramp(noise(2.0 * scale, (1., 1., .2)), 0.4, 0.62, 0.9 - 0.62 * wet, 0.92))
    if turf:
        b.node.inputs["Specular IOR Level"].default_value = 0.15     # no glancing sheen off the ledge at the family's feet
    k.n("ShaderNodeOutputMaterial", None, i0=b)
    return mat


def leaf_material():
    mat = bpy.data.materials.new("leaves")
    mat.use_nodes = True
    k = Nodes(mat.node_tree)
    leaf = k.n("ShaderNodeAttribute", 2, {"attribute_name": "leaf"})
    rnd = k.n("ShaderNodeObjectInfo", "Random")
    patch = k.n("ShaderNodeTexNoise", 0, Vector=k.n("ShaderNodeTexCoord", "Object"), Scale=0.9, Detail=3.0)
    green = k.mix(rnd, (.045, .085, .018), (.12, .14, .028))
    green = k.mix(k.ramp(patch, 0.4, 0.62, 0, 0.7), green, (.21, .155, .035))
    # bark: deep furrows running up the trunk, plates between them, lichen on some of it
    grain = k.n("ShaderNodeMapping", 0, {"vector_type": "POINT"}, i0=k.n("ShaderNodeTexCoord", "Object"), i3=(1.0, 1.0, 0.16))
    cells = k.n("ShaderNodeTexVoronoi", 0, {"feature": "DISTANCE_TO_EDGE"}, Vector=grain, Scale=9.0)
    fine = k.n("ShaderNodeTexNoise", 0, Vector=grain, Scale=30.0, Detail=5.0)
    ridge = k.m("ADD", k.ramp(cells, 0.0, 0.16), k.m("MULTIPLY", fine, 0.5))
    wood = k.mix(k.ramp(ridge, 0.25, 1.1), (.012, .009, .007), (.115, .090, .066))
    wood = k.mix(k.ramp(patch, 0.55, 0.70, 0, 0.55), wood, (.13, .14, .085))
    col = k.mix(leaf, wood, green)
    rough = k.n("ShaderNodeBump", 0, Strength=1.0, Distance=0.05, Height=k.m("MULTIPLY", ridge, k.m("SUBTRACT", 1.0, leaf)))
    d = k.n("ShaderNodeBsdfPrincipled", 0, Base_Color=col, Roughness=k.mix(leaf, (.9, .9, .9), (.62, .62, .62)), Normal=rough)
    t = k.n("ShaderNodeBsdfTranslucent", 0, i0=k.mix(1.0, col, (.85, 1.0, .35), "MULTIPLY"))
    k.n("ShaderNodeOutputMaterial", None, i0=k.n("ShaderNodeMixShader", 0, i0=k.m("MULTIPLY", leaf, 0.58), i1=d, i2=t))
    return mat


def storm():
    """Turner's sky: cloud wound into a vortex around the place where it opens. pose sets the named values."""
    world = bpy.context.scene.world
    world.use_nodes = True
    k = Nodes(world.node_tree)
    sep = k.n("ShaderNodeSeparateXYZ", None, i0=k.n("ShaderNodeTexCoord", "Generated"))
    x, y, z = sep.outputs
    hole, power, day, turn = (k.value(n) for n in ("hole", "power", "day", "turn"))
    e, a = (math.radians(v) for v in OPENING)
    fwd = k.m("MAXIMUM", y, 0.08)
    p = k.m("SUBTRACT", k.m("DIVIDE", x, fwd), math.tan(a))
    p = k.m("DIVIDE", p, k.value("slit", 1.0))
    q = k.m("MULTIPLY", k.m("SUBTRACT", k.m("DIVIDE", z, fwd), math.tan(e) / math.cos(a)), 1.35)
    r = k.m("SQRT", k.m("ADD", k.m("MULTIPLY", p, p), k.m("MULTIPLY", q, q)))
    th = k.m("ADD", k.m("ARCTAN2", q, p), k.m("ADD", k.m("MULTIPLY", k.m("LOGARITHM", k.m("ADD", r, 0.12), math.e), 1.5), turn))
    out_r = k.m("MULTIPLY", k.m("POWER", r, 0.75), 1.7)
    arm = k.n("ShaderNodeCombineXYZ", 0, i0=k.m("MULTIPLY", k.m("COSINE", th), out_r), i1=k.m("MULTIPLY", k.m("SINE", th), out_r), i2=0.0)
    sweep = k.n("ShaderNodeTexNoise", 0, {"noise_dimensions": "4D"}, Vector=arm, W=k.m("MULTIPLY", turn, 0.5), Scale=1.5, Detail=10.0, Roughness=0.60, Distortion=0.35)
    flat = k.n("ShaderNodeCombineXYZ", 0, i0=p, i1=q, i2=0.0)
    lump = k.n("ShaderNodeTexNoise", 0, {"noise_dimensions": "4D"}, Vector=flat, W=k.m("MULTIPLY", turn, 0.8), Scale=2.6, Detail=11.0, Roughness=0.62, Distortion=0.9)
    c = k.m("ADD", k.m("MULTIPLY", sweep, 0.45), k.m("MULTIPLY", lump, 0.55))
    tone = k.ramp(c, 0.41, 0.60)
    night = k.mix(tone, (.010, .015, .022), (.085, .098, .105))
    night = k.mix(k.ramp(sweep, 0.55, 0.72, 0, 0.6), night, (.080, .050, .028))
    lit = k.mix(tone, (.045, .050, .060), (.50, .36, .20))
    lit = k.mix(k.ramp(sweep, 0.56, 0.74, 0, 0.75), lit, (.34, .115, .035))
    lit = k.mix(k.ramp(lump, 0.52, 0.38, 0, 0.9), lit, (.10, .21, .42))        # torn blue
    near = k.m("POWER", math.e, k.m("DIVIDE", r, k.m("MULTIPLY", k.m("ADD", hole, 0.10), -1.7)))
    sky = k.mix(k.m("MULTIPLY", day, k.m("ADD", 0.12, k.m("MULTIPLY", near, 0.95)), True), night, lit)
    ragged = k.m("ADD", r, k.m("MULTIPLY", k.m("SUBTRACT", k.m("ADD", k.m("MULTIPLY", c, 0.4), k.m("MULTIPLY", lump, 0.6)), 0.5), 1.7))
    gap = k.m("MULTIPLY", k.ramp(ragged, 1.0, 0.0), k.ramp(hole, 0.0, 0.05))
    gap = k.n("ShaderNodeMapRange", props={"interpolation_type": "SMOOTHSTEP"}, i0=ragged, i1=k.m("ADD", hole, 0.10), i2=k.m("SUBTRACT", hole, 0.16), i3=0.0, i4=1.0)
    core = k.m("POWER", math.e, k.m("DIVIDE", r, k.m("MULTIPLY", k.m("ADD", hole, 0.02), -0.55)))
    gold = k.mix(core, (1.0, .43, .11), (1.0, .84, .56))
    glow = k.m("MULTIPLY", power, k.m("ADD", k.m("MULTIPLY", k.m("MULTIPLY", gap, k.ramp(c, 0.40, 0.60, 0.45, 1.25)), k.m("ADD", 0.55, k.m("MULTIPLY", core, 8.0))), k.m("MULTIPLY", near, 0.22)))
    light = k.mix(glow, (0., 0., 0.), gold)
    light.node.clamp_factor = False
    out = k.mix(1.0, sky, light, "ADD")
    k.n("ShaderNodeOutputWorld", None, i0=k.n("ShaderNodeBackground", 0, i0=out))
    return world.node_tree.nodes


def sun_lamp(name, color, angle):
    data = bpy.data.lights.new(name, "SUN")
    data.color, data.angle = color, math.radians(angle)
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    return o


def toward(elevation, heading):
    e, a = math.radians(elevation), math.radians(heading)       # heading 0 is +Y, positive to the right
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def cloud_shadow(toward_sun):
    """A sheet between sun and ground whose ragged edge is where the light has got to. front: metres down the gorge."""
    mat = bpy.data.materials.new("cloud shadow")
    mat.use_nodes = True
    k = Nodes(mat.node_tree)
    pos = k.n("ShaderNodeSeparateXYZ", None, i0=k.n("ShaderNodeNewGeometry", "Position"))
    drop = k.m("DIVIDE", k.m("SUBTRACT", pos.outputs[2], 40.0), toward_sun.z)
    gy = k.m("SUBTRACT", pos.outputs[1], k.m("MULTIPLY", drop, toward_sun.y))
    gx = k.m("SUBTRACT", pos.outputs[0], k.m("MULTIPLY", drop, toward_sun.x))
    front = k.value("front", 9000.0)
    far = k.m("MULTIPLY", k.ramp(gy, -40.0, 700.0), 1.0)
    big = k.n("ShaderNodeTexNoise", 0, Vector=k.n("ShaderNodeCombineXYZ", 0, i0=gx, i1=gy), Scale=0.006, Detail=5.0)
    rag = k.m("MULTIPLY", k.m("SUBTRACT", big, 0.5), k.m("ADD", 30.0, k.m("MULTIPLY", far, 520.0)))
    a = k.m("SUBTRACT", k.m("ADD", gy, rag), front)
    soft = k.m("ADD", 6.0, k.m("MULTIPLY", far, 500.0))            # a long fade far off: no ruled line of lit air across the sky
    clear = k.ramp(k.m("DIVIDE", a, soft), 0.0, 1.0)
    patch = k.n("ShaderNodeTexNoise", 0, Vector=k.n("ShaderNodeCombineXYZ", 0, i0=gx, i1=gy), Scale=0.011, Detail=3.0)
    leak = k.n("ShaderNodeTexNoise", 0, Vector=k.n("ShaderNodeCombineXYZ", 0, i0=gx, i1=k.m("ADD", gy, 777.0)), Scale=0.016, Detail=2.0)
    clear = k.m("MULTIPLY", clear, k.ramp(patch, 0.47, 0.60, 1.0, 0.30))                   # cloud still drifting over what is lit
    clear = k.m("MAXIMUM", clear, k.m("MULTIPLY", k.ramp(leak, 0.64, 0.70), k.ramp(k.m("DIVIDE", a, soft), -9.0, -1.0, 0.0, 0.85)))   # shafts breaking through ahead of it
    k.n("ShaderNodeOutputMaterial", None, i0=k.n("ShaderNodeBsdfTransparent", 0, i0=k.mix(clear, (0., 0., 0.), (1., 1., 1.))))
    c = Vector((0, 900, 40)) + toward_sun * 9500
    u = toward_sun.cross(Vector((0, 0, 1))).normalized()
    v = toward_sun.cross(u).normalized()
    o = mesh_object("cloud shadow", [tuple(c + u * i * 20000 + v * j * 20000) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], mat)
    for ray in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"):
        setattr(o, f"visible_{ray}", False)
    return mat.node_tree.nodes["front"].outputs[0]


def finish():
    """Rays from the opening, bloom, then a light oil-paint pass, on the compositor effect stack."""
    s = bpy.context.scene

    def effect(name, make):
        g = bpy.data.node_groups.new(name, "CompositorNodeTree")
        for io in ("INPUT", "OUTPUT"):
            g.interface.new_socket("Image", in_out=io, socket_type="NodeSocketColor")
        k = Nodes(g)
        k.n("NodeGroupOutput", None, i0=make(k, k.n("NodeGroupInput")))
        s.compositor_effects.new(name).node_group = g
        return g

    def rays(k, im):
        node = k.n("CompositorNodeGlare", None, Image=im, Type="Sun Beams", Threshold=0.8, Strength=0.0, Clamp=True, Maximum=6.0)
        node.name = "beams"
        return node.outputs["Image"]
    out = effect("rays", rays)
    effect("bloom", lambda k, im: k.n("CompositorNodeGlare", "Image", Image=im, Type="Bloom", Threshold=1.5, Strength=0.45, Size=0.8, Tint=(1.0, .86, .66)))
    # warm lights, cool shadows, before the paint
    effect("grade", lambda k, im: k.n("CompositorNodeColorBalance", 0, i0=im, i4=(.97, .99, 1.05), i6=(1.0, 1.0, .99), i8=(1.04, 1.01, .96)))
    paint = float(os.environ.get("FILM_PAINT", PAINT))             # FILM_PAINT=0.5 tries another strength without editing this
    size = 2.4 * paint * s.render.resolution_x * s.render.resolution_percentage / 100 / 960
    if size >= 0.5:
        effect("paint", lambda k, im: k.n("CompositorNodeKuwahara", 0, Image=im, Type="Anisotropic", Size=size, Uniformity=3, Sharpness=0.75, Eccentricity=1.4))
    return out.nodes["beams"]


@take.scene
def build(look):
    s = bpy.context.scene
    s.view_settings.look = "AgX - High Contrast"
    s.view_settings.exposure = -0.7                                  # room for the light: the land sits dark until it arrives
    s.cycles.max_bounces, s.cycles.sample_clamp_indirect, s.cycles.volume_bounces = 4, 3.0, 0
    s.cycles.transparent_max_bounces = 6
    root = s.collection

    # ---- land
    gorge, rock = Gorge(), rock_material("limestone")
    half = gorge.xyz.shape[0] // 2
    split = int(np.median(np.abs(gorge.xyz[..., 0] - river(gorge.xyz[..., 1])).argmin(0)))
    left, right = grid("gorge left", gorge.xyz[:split + 1], rock), grid("gorge right", gorge.xyz[split:], rock)
    del half
    edge = ledge()
    grid("cleft", cleft(), rock_material("cleft rock", wet=0.45, scale=0.10))
    front_rock = grid("ledge", edge, rock_material("near rock", wet=0.1, scale=0.13, turf=0.3))
    rng = np.random.default_rng(3)
    hx, hy = np.meshgrid(np.linspace(-6500, 6500, 700), np.linspace(2500, 7500, 260), indexing="ij")
    peak = nature._fbm(hx / 2100 + 4, hy / 2100 + 9, rng, 8, ridged=True)
    hh = -60 + smooth(2500, 4600, hy) * (380 + 520 * peak) * (0.45 + 0.55 * smooth(300, 2600, np.abs(hx - 700)))
    grid("far mountains", np.stack([hx, hy, hh], -1), rock_material("far rock", scale=9.0))
    # the river: a strip that follows the channel, so the water knows which way it runs and how deep it is
    wy, wo = np.meshgrid(34 + 2266 * np.linspace(0, 1, 1200) ** 1.5, np.linspace(-34, 34, 86), indexing="ij")
    wx = river(wy) + wo
    depth = -0.7 - Gorge.height(wx, wy)
    stream = grid("river", np.stack([wx, wy, np.full_like(wx, -0.7)], -1), river_material())
    stream.data.attributes.new("flow", "FLOAT_VECTOR", "POINT").data.foreach_set(
        "vector", np.stack([wo, wy, depth], -1).astype(np.float32).ravel())
    stream.visible_shadow = False

    # ---- birds
    flock = birds.Flock()
    wings = painted("birds", flock, painted_material("feathers"))

    # ---- a shepherd and his sheep on the far bank, and ibex on the ledges of the left wall. The far ones are a little
    # under twice life size: at 170 to 270 m a true sheep is 6 pixels
    rng = np.random.default_rng(21)
    placed = []
    for i in range(18):
        y = 272 + rng.normal(0, 14)                                       # Awassi sheep, on the open gravel between water and trees
        x = float(river(y)) + min(max(23.5 + rng.normal(0, 4.5), 18.5), 31.0)
        placed.append(dict(at=(x, y, float(Gorge.height(x, y)) - 0.02), heading=rng.uniform(0, 6.28), size=rng.uniform(1.7, 1.95),
                           does="walk" if i % 4 == 1 else "graze"))
    for a in placed:
        if a["does"] == "walk":
            a["heading"] = rng.uniform(-0.5, 0.9)                         # the walkers drift up the bank, not into the river
    herds = [Herd("sheep", placed, lambda x, y: float(Gorge.height(x, y)) - 0.02),
             Herd("ibex", [dict(at=(-51.96, 126.41, 37.45), heading=0.5, size=2.0, does="walk"),
                           dict(at=(-50.0, 129.3, 36.6), heading=1.3, size=1.8),
                           dict(at=(6.75, 240.46, 24.68), heading=1.75, size=2.1, does="watch")], seed=9)]   # the last on a grassy crag top above the river
    herds[1].pace[:] = 0.16
    beasts = [painted(name, h, painted_material(name, 0.5 if name == "sheep" else 0.15)) for name, h in zip(("sheep", "ibex"), herds)]
    cloth = cloth_material()
    v, faces, part, limb, joints = sculpt("father")
    me = make_mesh("shepherd", v, faces)
    me.attributes.new("part", "INT", "POINT").data.foreach_set("value", part.astype(np.int32))
    me.materials.append(cloth)
    herdsman = bpy.data.objects.new("shepherd", me)
    hy = 258.0                                                           # on the open gravel, between his flock and the water
    hx = float(river(hy)) + 15.0
    herdsman.location, herdsman.rotation_euler = (hx, hy, float(Gorge.height(hx, hy)) - 0.02), (0, 0, -0.5)
    herdsman.scale, herdsman.color = (1.9, 1.9, 1.9), (.13, .085, .06, 1)
    root.objects.link(herdsman)

    # ---- plants
    leaf = leaf_material()
    casts = [left, front_rock]

    winds, winds_by = [], {}

    def plant(name, made, per=4, reach=None):
        me = make_mesh(name, made[0], made[1])
        me.attributes.new("leaf", "FLOAT", "POINT").data.foreach_set("value", made[2].astype(np.float32))
        me.materials.append(leaf)
        winds.append((me, plants.Wind(made[0], made[2], per, reach, len(winds))))    # every kind of tree sways and flutters
        winds_by[name] = winds[-1][1]
        return me

    def place(me, at, size, turn, squash=1.0):
        o = bpy.data.objects.new(me.name, me)
        o.location, o.scale, o.rotation_euler = at, (size, size, size * squash), (0, 0, turn)
        root.objects.link(o)
        casts.append(o)
        return o
    wood = [plant(f"tree {i}", plants.tree(i, 9, 4, 60, 0.26, 1.25)) for i in range(5)]
    bush = [plant(f"shrub {i}", plants.shrub(i)) for i in range(4)]
    blades, meadow, tuft = [plants.grass(i) for i in range(4)], [], None
    rng = np.random.default_rng(8)
    P, N = gorge.xyz, gorge.normal
    clump = nature._fbm(P[..., 0] / 60 + 5, P[..., 1] / 60 + 5, np.random.default_rng(2), 4)
    near_river = np.abs(P[..., 0] - river(P[..., 1]))
    want = smooth(0.50, 0.80, N[..., 2]) * smooth(-0.16, 0.12, clump) * (P[..., 2] > 1.3) * (near_river > 21) * (P[..., 1] < 1500) * (np.abs(P[..., 0]) < 420)
    # the mesh is denser near the camera; undo that so trees are spread by area
    area = np.linalg.norm(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)), axis=-1)
    w = (want * area).ravel()
    pick = rng.choice(w.size, 6000, replace=False, p=w / w.sum())
    for q in P.reshape(-1, 3)[pick]:
        place(wood[rng.integers(5)], (q[0], q[1], q[2] - 0.4), float(rng.uniform(0.55, 1.35)), float(rng.uniform(0, 6.3)), float(rng.uniform(0.8, 1.25)))
    # the ledge: scrub in the cracks, thick along the lip, never where the family stands
    top = edge[:, 420:700].reshape(-1, 3)
    m = nature._fbm(top[:, 0] / 4 + 3, top[:, 1] / 4 + 3, np.random.default_rng(6), 4)
    clear = np.hypot((top[:, 0] - 2.2) / 3.4, (top[:, 1] - 22) / 5.0) > 1
    for meshes, count, lo, hi, thr in ((bush, 150, 0.35, 1.15, 0.05), (tuft, 1500, 0.5, 1.5, -0.12)):
        ok = np.flatnonzero((m > thr) & clear)
        for i in rng.choice(ok, count, replace=False):
            kind, size, turn = int(rng.integers(4)), float(rng.uniform(lo, hi)), float(rng.uniform(0, 6.3))
            if meshes is bush:
                place(bush[kind], top[i] - [0, 0, 0.05], size, turn)
            else:
                v, f, _ = blades[kind]
                spin = np.array([[math.cos(turn), -math.sin(turn), 0], [math.sin(turn), math.cos(turn), 0], [0, 0, 1]])
                meadow.append((v @ spin.T * size + top[i] - [0, 0, 0.05], f))
    # one mesh rather than 1500 objects
    starts = np.cumsum([0] + [len(v) for v, _ in meadow[:-1]])
    field = np.concatenate([v for v, _ in meadow])
    place(plant("meadow", (field, np.concatenate([f + n for (_, f), n in zip(meadow, starts)]), np.ones(len(field)))), (0, 0, 0), 1.0, 0.0)
    winds.pop()                                                          # the grass stays as it is

    def ground(x, y):
        d = np.hypot(edge[:, 400:760, 0] - x, edge[:, 400:760, 1] - y)
        return float(edge[:, 400:760][np.unravel_index(d.argmin(), d.shape)][2])
    oak = plant("oak", plants.tree(41, 13, 6, 200, 0.05, 0.62, lean=(-0.32, 0.10), shaped=True), 8)   # beside the camera: real leaf shapes
    place(oak, (17.5, 16.5, ground(17.5, 16.5) - 0.4), 1.0, 0.0)
    pine = plant("pine", plants.tree(7, 9.5, 5, 70, 0.10, 0.62, flat=0.75, lean=(0.12, 0.10)))
    place(pine, (-20.5, 19.5, ground(-20.5, 19.5) - 0.3), 1.0, 0.6)

    # ---- the family
    family = []
    for name, x, y, turn, tint in (("father", 2.6, 25.0, -0.25, (.50, .42, .30)), ("mother", 1.55, 24.7, -0.42, (.42, .075, .045)),
                                   ("son", 3.45, 24.5, 0.05, (.26, .25, .22)), ("daughter", 0.95, 24.1, -0.45, (.58, .46, .26))):
        v, f, part, limb, joints = sculpt(name)
        me = make_mesh(name, v, f)
        me.attributes.new("part", "INT", "POINT").data.foreach_set("value", part.astype(np.int32))
        me.materials.append(cloth)
        o = bpy.data.objects.new(name, me)
        o.rotation_euler, o.color = (0, 0, turn), (*tint, 1)
        root.objects.link(o)
        family.append((name, o, Body(v, part, limb, joints, people.FAMILY[name].get("head", 1.0)), turn, (x, y)))

    # ---- light and air
    way = toward(*SUN)
    sun, cold = sun_lamp("sun", (1.0, .85, .64), 1.6), sun_lamp("storm light", (.42, .52, .95), 25)
    sun.rotation_euler = way.to_track_quat("Z", "Y").to_euler()
    cold.rotation_euler = toward(46, 236).to_track_quat("Z", "Y").to_euler()        # from behind us: just enough to see by
    cold.data.use_shadow = True
    front = cloud_shadow(way)
    air = bpy.data.materials.new("air")
    air.use_nodes = True
    k = Nodes(air.node_tree)
    k.n("ShaderNodeOutputMaterial", None, Volume=k.n("ShaderNodeVolumeScatter", 0, Color=(.90, .95, 1.0), Density=k.value("haze", 0.00016), Anisotropy=0.6))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1500, 200))
    box = bpy.context.view_layer.objects.active
    box.name, box.scale = "air", (9000, 3400, 480)
    box.data.materials.append(air)
    mouth = scene.area("mouth", (0.4, 9.5, 43.5), (0, -8, 40.5), 3.0, 1.0, color=(.62, .76, .95))     # grey light leaking into the cleft
    mouth.visible_camera = mouth.visible_volume_scatter = False
    sky = storm()
    beams = finish()

    # the flight: one unhurried glide down the cleft and out, slowing all the way into a long rise. Every curve only
    # ever goes one way, the camera never banks, and it looks far ahead, so nothing swings back or wobbles.
    # where it comes to rest. FILM_END=1, 2 or 3 tries another final frame: y and x on the ledge, height above the
    # family's feet, lens, heading and tilt in degrees
    feet = ground(2.1, 25.0)
    end = {"0": (9.5, 4.2, 47.4 - feet, 25.0, 4.05, 2.6),            # as first made: high and wide
           "1": (15.0, 0.1, 1.0, 35.0, 16.0, 4.1),                   # Friedrich: close behind them, they stand against the light
           "2": (9.0, 2.1, 1.3, 50.0, 6.0, 3.5),                     # from the mouth of the cleft, its walls as the frame
           "3": (11.0, 5.1, 0.6, 28.0, -3.3, 7.0),                   # Church: low and wide, mostly sky
           "4": (13.0, 0.0, 3.5, 28.0, 14.0, -4.2)}[os.environ.get("FILM_END", "0")]   # above and behind them, the opening low ahead
    ey, ex, ez, el, eh, et = end
    ez += feet
    ahead = Keys([(0, -27.5), (3.3, 1.0), (5.2, 5.6), (8.0, 5.6 + 0.45 * (ey - 5.6)), (15, ey)])
    rise = Keys([(0, 40.0), (3.3, 41.0), (5.6, 43.6), (8.5, 43.6 + 0.6 * (ez - 43.6)), (15, ez)])
    slide = Keys([(3.2, 0.0), (15, ex)])
    tilt = Keys([(0, 0.6), (3.3, 0.6), (8.0, 0.6 + 0.7 * (et - 0.6)), (15, et)])
    lens = Keys([(0, 19.0), (3.0, 19.0), (6.5, 19.0 + 0.8 * (el - 19.0)), (15, el)])
    heading = Keys([(0, 1.5), (4.6, 2.3), (15, eh)])
    reach = Keys([(0, 30000), (5.8, 14000), (6.4, 5000), (7.0, 1700), (8.0, 800), (9.0, 420), (9.7, 640), (10.7, 190), (12.0, 45), (13.0, -60), (15, -90)])
    hole = Keys([(0, -0.30), (5.8, -0.20), (7.2, 0.10), (9.5, 0.17), (12.0, 0.25), (15, 0.34)])
    power = Keys([(0, 0.0), (5.8, 0.0), (7.2, 0.8), (9.5, 0.95), (12.0, 1.0), (15, 1.1)])

    def aim(t):
        """Where the camera is and which way it looks: eye, forward."""
        y = ahead(t)
        eye = np.array((slide(t) + float(cleft_x(y)), y, rise(t)))
        a, inside = math.radians(tilt(t)), float(smooth(4.6, 1.6, t))
        turn = 0.6 * float(cleft_x(y + 14) - cleft_x(y)) / 14 * inside
        h = turn + math.radians(heading(t)) * (1 - inside)
        return eye, np.array((math.sin(h) * math.cos(a), math.cos(h) * math.cos(a), math.sin(a)))

    def view(t):
        eye, to = aim(t)
        return scene.camera(tuple(eye), tuple(eye + to), lens(t))

    def seen(t, px, py, far):
        """The point that shows at pixel (px, py) of a 1920x1080 frame at time t, far metres from the camera."""
        eye, to = aim(t)
        right = np.cross(to, (0, 0, 1.0))
        right /= np.linalg.norm(right)
        k = lens(t) / 36 * 1920
        ray = to + right * (px - 960) / k + np.cross(right, to) * (540 - py) / k
        return eye + ray / np.linalg.norm(ray) * far

    def gusting(t):
        return 0.25 + 0.75 * float(smooth(6.0, 7.2, t)) * (1 - 0.4 * float(smooth(10.5, 15, t)))

    # a dark frame of leaves around the last view: trees rooted outside the frame, leaning in over it
    framed = os.environ.get("FILM_FRAME", "1") == "1"
    if framed:
        for i, (px, py, far, tall, lean) in enumerate(((-300, 1150, 9.5, 8.5, (0.12, 0.0)), (2460, 1150, 11.0, 7.5, (-0.12, 0.0)),
                                                       (-250, 60, 8.5, 6.0, (0.9, 0.0)))):       # the last: a bough across the top
            foot = seen(15.0, px, py, far)
            bough = plant(f"frame {i}", plants.tree(51 + i, tall, 5 if i < 2 else 4, 170, 0.05, 0.8, lean=lean, shaped=True), 8)
            place(bough, tuple(foot), 1.0, 0.0)
            # they are set where the last view needs them, which is in mid air: a trunk carries each one down into the rock
            r = tall * 0.032
            if i < 2:
                low = np.array((foot[0] - lean[0] * 1.5, foot[1], ground(foot[0], foot[1]) - 0.8))
                path = [low + (foot - low) * u + (1.6 * math.sin(4.0 * u + i) * (1 - u) * u, 1.1 * math.sin(6.5 * u + 2 * i) * (1 - u) * u, 0)
                        for u in np.linspace(0, 1.03, 48)]
                u = np.linspace(0, 1, 48)
                v, f = plants._tube(path, r * (1 + 1.6 * (1 - u) ** 3 + 0.10 * np.sin(23 * u + i) + 0.07 * np.sin(51 * u)), 18)
                # buttress roots, burls and ribs: push the skin out unevenly so the outline is not a pipe
                ax = np.repeat(np.array(path), 18, 0)
                ang = np.tile(np.linspace(0, 2 * np.pi, 18, endpoint=False), 48)
                h = np.repeat(u, 18)
                swell = 0.55 * (1 - h) ** 5 * np.maximum(np.sin(3 * ang + i), 0) + 0.10 * np.sin(5 * ang + 9 * h) * np.sin(14 * h + i)
                v = ax + (v - ax) * (1 + swell)[:, None]
                stem = foot if i == 0 else stem
            else:
                path = [stem + (0.1, 0, 2.2) + (foot - stem - (0.1, 0, 2.2)) * u for u in np.linspace(0, 1.05, 5)]
                v, f = plants._tube(path, np.linspace(r * 1.5, r, 5), 7)
            place(plant(f"frame {i} trunk", (v, f, np.zeros(len(v)))), (0, 0, 0), 1.0, 0.0)
            winds.pop()
            if i == 1:
                spot, crown = np.array(foot), winds_by["frame 1"]

    # the bulbuls sit under the tip of the bough across the top, against the bright sky, and ride it as it sways
    if framed:
        spot, crown = np.array(foot), winds_by["frame 2"]
        eye, to = aim(15.0)
        side = np.cross(to, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        d = crown.v + spot - eye                                     # leaf tips too: the bough ends in leaves
        deep = d @ to
        k = lens(15.0) / 36 * 1920
        sx, sy = 960 + k * (d @ side) / deep, 540 - k * (d @ np.cross(side, to)) / deep
        reachx = np.percentile(sx[(sy > 0) & (sy < 500)], 97)
        picks = []
        for col in reachx - np.array((230, 170, 115, 60, 15)):
            near = np.flatnonzero((abs(sx - col) < 40) & (sy > 0) & (sy < 500))
            picks.append(near[np.argmax(sy[near])])
        print("BULBUL PIXELS", [(int(sx[i]), int(sy[i])) for i in picks])
        flock.perches = crown.v[picks] + spot + (0, 0, 0.02)
        rides = crown.reach[picks]
    else:
        spot, crown = np.array((17.5, 16.5, ground(17.5, 16.5) - 0.4)), winds_by["oak"]
        high = crown.v[:, 2].max()
        rides = 0.035 * high * np.clip((flock.perches[:, 2] - spot[2]) / high, 0, 1) ** 1.5
    flock.sway = lambda t: plants.push(flock.perches - spot, rides, t, gusting(t))
    print("PERCHES", np.round(flock.perches, 2).tolist())

    s.render.use_motion_blur, s.render.motion_blur_shutter = True, 0.5

    def pose(t):
        up = smooth(5.4, 13.0, t)
        front.default_value = reach(t)
        sky["hole"].outputs[0].default_value = hole(t)
        sky["power"].outputs[0].default_value = max(power(t), 0)
        sky["slit"].outputs[0].default_value = 0.42 + 0.58 * float(smooth(6.4, 10.5, t))      # torn from top to bottom, then wide
        sky["day"].outputs[0].default_value = 0.85 * float(up)
        sky["turn"].outputs[0].default_value = 0.035 * t + 0.30 * float(smooth(4.6, 12, t))
        mouth.data.energy = 260 * float(smooth(3.5, 2.6, t))
        sun.data.energy = 18.0
        # the air thickens as the light fills it: thin while the cloud is only torn, or the lit air shows as a ruled band
        air.node_tree.nodes["haze"].outputs[0].default_value = 0.00003 + 0.00013 * float(smooth(8.5, 12.5, t))
        cold.data.energy = (12.0 - 9.5 * float(smooth(4.0, 9.5, t))) * (1 - 0.3 * float(up))
        gust = 0.05 + 0.20 * float(smooth(6.0, 7.2, t)) * (1 - 0.55 * float(smooth(10.5, 15, t)))
        for me, wind in winds:
            me.vertices.foreach_set("co", wind.at(t, gusting(t)).astype(np.float32).ravel())
            me.update()
        stream.data.materials[0].node_tree.nodes["time"].outputs[0].default_value = t
        for o, lively in [(wings, flock)] + list(zip(beasts, herds)):
            o.data.vertices.foreach_set("co", lively.at(t).astype(np.float32).ravel())
            o.data.update()
        for name, o, body, turn_z, (x, y) in family:
            act, (dx, dy, dz) = acting(name, t)
            o.location = (x + dx, y + dy, ground(x + dx, y + dy) - 0.02 + dz)
            o.data.vertices.foreach_set("co", body.at(t, gust, turn_z, **act).astype(np.float32).ravel())
            o.data.update()
        # the camera is keyed half a frame either side, so the flight has true motion blur
        s.frame_set(1)
        step = 1 / 30
        for f in (0, 2, 1):
            c = view(min(max(t + (f - 1) * step, 0), take.seconds))
            c.rotation_mode = "QUATERNION"
            c.keyframe_insert("location", frame=f)
            c.keyframe_insert("rotation_quaternion", frame=f)
        s.frame_set(1)
        c.data.clip_start, c.data.clip_end = 0.05, 40000
        bpy.context.view_layer.update()
        from bpy_extras.object_utils import world_to_camera_view
        g = world_to_camera_view(s, c, c.location + toward(*OPENING) * 1000)
        beams.inputs["Sun Position"].default_value = (g.x, g.y)
        beams.inputs["Strength"].default_value = 0.20 * float(smooth(5.6, 9, t))

    return pose


if __name__ == "__main__":
    take.main()
