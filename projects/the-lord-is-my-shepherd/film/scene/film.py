"""The LORD is my Shepherd. The painting, in depth and in the wind, from the painter's own viewpoint.
Run 1_segment.py, 2_layers.py, 3_robe.py first (LAYERS folder), then: python film.py stills --at 3.2 | final | video final"""
import os, sys
from pathlib import Path
FILM = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(FILM / "tools"), str(FILM / "scene")]
import json, bpy, numpy as np
from scipy.ndimage import map_coordinates
from flightkit import scene, tiers
from flightkit.take import Beat, Event, Take
from motion import *
L = os.environ.get("LAYERS", str(FILM / "layers"))
for k, n in (("storyboard", 8), ("still", 48), ("motion", 4), ("final", 9)): tiers.TIERS[k] = tiers.TIERS[k]._replace(samples=n)
FPS = 24
take = Take(FILM, fps=FPS, beats=[Beat("walk", SECONDS, action="The Shepherd walks on; wind, flock and clouds move", camera="Painter's viewpoint, very slow follow", at=(0, .25, .5, .75, .99))])
INFO = json.load(open(f"{L}/layers.json")); BUL = np.load(f"{L}/bulge.npz"); SUN = (1660., 325.)
W2, H2 = 2100., 1260.

def image(name, data=False):
    i = bpy.data.images.load(f"{L}/{name}.png", check_existing=True)
    if data: i.colorspace_settings.name = "Non-Color"
    i.alpha_mode = "CHANNEL_PACKED"; return i

CLOCK = []                                             # value nodes stepped by the brush clock, and the cloud phases
def paint(name, own_colour, box=None, clouds=False, boil=3.2):
    """Bjorn's paint, unlit. Strokes shift a little along their own direction, redrawn 8 times a second."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new
    def math(op, a, b=0., c=0.):
        n = N("ShaderNodeMath"); n.operation = op
        for s, v in zip(n.inputs, (a, b, c)):
            if hasattr(v, "is_output"): K(v, s)
            else: s.default_value = v
        return n.outputs[0]
    def vec(op, a, b=None, scale=None):
        n = N("ShaderNodeVectorMath"); n.operation = op; K(a, n.inputs[0])
        if b is not None:
            if hasattr(b, "is_output"): K(b, n.inputs[1])
            else: n.inputs[1].default_value = b
        if scale is not None:
            if hasattr(scale, "is_output"): K(scale, n.inputs["Scale"])
            else: n.inputs["Scale"].default_value = scale
        return n.outputs[0]
    def tex(img, v, ext="EXTEND"):
        n = N("ShaderNodeTexImage"); n.image = img; n.extension = ext; n.interpolation = "Cubic" if ext == "EXTEND" else "Linear"; K(v, n.inputs[0]); return n
    def value(kind): n = N("ShaderNodeValue"); CLOCK.append((n, kind)); return n.outputs[0]
    uv = N("ShaderNodeUVMap"); uv.uv_map = "full"; uv = uv.outputs[0]
    noise = N("ShaderNodeTexNoise"); noise.noise_dimensions = "4D"; noise.inputs["Scale"].default_value = 1; noise.inputs["Detail"].default_value = 1
    K(vec("MULTIPLY", uv, (W2 / 26, H2 / 26, 1)), noise.inputs["Vector"]); K(value("brush"), noise.inputs["W"])
    s = N("ShaderNodeSeparateColor"); K(tex(image("strokes", True), uv, "CLIP" if 0 else "EXTEND").outputs[0], s.inputs[0])
    d = N("ShaderNodeCombineXYZ"); K(math("MULTIPLY", math("SUBTRACT", s.outputs[0], .5), 2 / W2), d.inputs[0]); K(math("MULTIPLY", math("SUBTRACT", s.outputs[1], .5), 2 / H2), d.inputs[1])
    n01 = math("SUBTRACT", noise.outputs[0], .5); wob = vec("SCALE", d.outputs[0], scale=math("MULTIPLY", n01, boil * 4))
    base = vec("ADD", uv, wob); src = image(own_colour or "painting")
    if clouds:                                         # two copies drift and cross-fade, so clouds travel without stretching
        fl = N("ShaderNodeAttribute"); fl.attribute_name = "drift"; col = []
        for k in "ab": col.append(tex(src, vec("ADD", base, vec("SCALE", fl.outputs["Vector"], scale=value("phase_" + k)))).outputs[0])
        mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; K(value("mix"), mx.inputs[0]); K(col[0], mx.inputs[6]); K(col[1], mx.inputs[7]); colour = mx.outputs[2]
    else: colour = tex(src, base).outputs[0]
    sh = N("ShaderNodeAttribute"); sh.attribute_name = "shade"
    gain = math("MULTIPLY", sh.outputs["Fac"], math("ADD", 1, math("MULTIPLY", n01, .08 if clouds else .16)))
    em = N("ShaderNodeEmission"); K(colour, em.inputs[0]); K(gain, em.inputs[1])
    if box: cu = N("ShaderNodeUVMap"); cu.uv_map = "crop"; a = tex(image(name, False), cu.outputs[0], "CLIP").outputs[1]
    elif name == "sky": a = None
    else: a = tex(src, uv).outputs[1]
    out = N("ShaderNodeOutputMaterial")
    if a is None: K(em.outputs[0], out.inputs[0])
    else:
        tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); K(a, mx.inputs[0]); K(tr.outputs[0], mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], out.inputs[0])
    return m

def sheet(name, px, py, P, quads, mat, box=None):
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], [tuple(q) for q in quads.tolist()]); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li)
    def uv(n, u, v): l = me.uv_layers.new(name=n); l.data.foreach_set("uv", np.stack([u[li], v[li]], -1).astype(np.float32).ravel())
    uv("full", px / W2, 1 - py / H2)
    if box: uv("crop", (px - box[0]) / (box[2] - box[0]), 1 - (py - box[1]) / (box[3] - box[1]))
    me.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", np.ones(len(P), np.float32)); me.materials.append(mat); return o

def grid(x0, y0, x1, y1, step):
    gx, gy = np.r_[np.arange(x0, x1, step), x1], np.r_[np.arange(y0, y1, step), y1]; X, Y = np.meshgrid(gx, gy); w = len(gx)
    j, i = np.meshgrid(np.arange(len(gy) - 1), np.arange(w - 1), indexing="ij"); q = (j * w + i).ravel(); return X.ravel().astype(float), Y.ravel().astype(float), np.stack([q, q + 1, q + w + 1, q + w], -1)

def normals(P, Q):
    n = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]]); v = np.zeros_like(P)
    for k in range(4): np.add.at(v, Q[:, k], n)
    v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9; return v * np.where(v[:, 1:2] > 0, -1, 1)      # facing the viewer

def put(o, P, shade=None):
    o.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
    if shade is not None: o.data.attributes["shade"].data.foreach_set("value", shade.astype(np.float32))
    o.data.update()

# Which way each sheep is heading (metres over the shot: right, away), how it waddles, and heads that graze: neck pivot, reach, degrees
AMBLE = dict(s1=(.03, .04), s2=(.10, .16), s3=(.16, .20), s4=(.22, .15), s5=(-.03, -.02), s5b=(.05, .08), s6=(-.04, -.04), s7=(.05, .08), s8=(-.05, .03), s9=(.0, .03), s10=(.02, .035), s11=(.10, .10), s12=(.03, .05),
             s13=(.18, .2), s13b=(.12, .15), s13c=(.1, .1), s14=(-.06, .04), s15=(-.10, -.01), s16=(.12, .18), s17=(.15, .2), s18=(.2, .1), s19=(.24, .05), s20=(-.13, -.02), s21=(-.05, -.01))
HEADS = dict(s15=((1405, 1075), (1375, 1140), 75, 7.), s21=((1985, 1070), (1970, 1110), 45, 7.), s20=((1800, 925), (1745, 940), 42, 6.), s5=((975, 740), (930, 740), 42, 5.), s6=((1150, 720), (1130, 705), 36, 5.))

@take.scene
def build(look):
    CLOCK.clear(); sc = bpy.context.scene; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.cycles.use_denoising = False
    sc.cycles.transparent_max_bounces = 40; sc.cycles.max_bounces = 1; sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; sc.cycles.filter_width = 1.2
    gr = Ground(L); Z = gr.z; h, w = gr.d.shape; X, Y, Q = grid(0, 0, int(W2), int(H2), STEP); parts = []
    # sky
    sky = sheet("sky", X, Y, world(X, Y, Z["sky"].ravel()), Q, paint("sky", "sky", clouds=True, boil=2.6))
    r = np.hypot(X - SUN[0], Y - SUN[1]); keep = ease((r - 130) / 260) * ease((470 - Y) / 150) * ease((np.hypot(X - 1112, Y - 78) - 18) / 85)        # the sun and moon stay put
    dr = np.stack([-62 * keep * (1 - .35 * Y / 450) / W2, -(5 * keep * np.sin(X / 260)) / H2, 0 * X], -1); sky.data.attributes.new("drift", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", dr.astype(np.float32).ravel())
    glow = np.exp(-(r / 330) ** 2)
    hills = sheet("hills", X, Y, world(X, Y, Z["hills"].ravel()), Q, paint("hills", "hills", boil=2.4)); beam = np.exp(-((X - 1690) / 130) ** 2 - ((Y - 540) / 60) ** 2) + .7 * np.exp(-((X - 1840) / 60) ** 2 - ((Y - 660) / 60) ** 2)
    # ground: grass bends, rocks do not
    gx, gy, gq = grid(0, 0, int(W2), int(H2), 6); gd = map_coordinates(gr.d, [gy / STEP, gx / STEP], order=1, mode='nearest')
    keepq = (gy[gq] > np.interp(gx[gq], [0, 120, 300, 600, 900, 1200, 1500, 2100], [-9, -9, 170, 380, 450, 560, 650, 670])).any(1); used = np.unique(gq[keepq]); re = -np.ones(len(gx), int); re[used] = np.arange(len(used)); gx, gy, gd, gq = gx[used], gy[used], gd[used], re[gq[keepq]]
    gP = world(gx, gy, gd); ground = sheet("ground", gx, gy, gP, gq, paint("ground", "ground"))
    soft = lambda a, b, c, d, s: (1 / (1 + np.exp(-(gx - a) / s))) * (1 / (1 + np.exp((gx - c) / s))) * (1 / (1 + np.exp(-(gy - b) / s))) * (1 / (1 + np.exp((gy - d) / s)))
    stiff = np.clip(soft(-99, -99, 235, 380, 14) + soft(705, 490, 910, 610, 9) + soft(1950, 1170, 2200, 1300, 12) + soft(540, 480, 670, 525, 8), 0, 1); rs = np.random.RandomState(7)
    tall = (1 - stiff) * (.35 + .65 * ease((gy - 560) / 450)); p1, p2 = rs.uniform(0, 6.28, 2)
    # flock
    flock = []
    for n, v in INFO.items():
        if n in ("shepherd",): continue
        b = v["box"]; st = max(4, (b[2] - b[0]) // 34); x, y, q = grid(*b, st); B = BUL[n]; bb = B[np.clip((y - b[1]).astype(int), 0, B.shape[0] - 1), np.clip((x - b[0]).astype(int), 0, B.shape[1] - 1)]
        P = world(x, y, v["depth"] - v["bulge"] * bb); o = sheet(n, x, y, P, q, paint(n, None, b), b); flock.append((n, o, x, y, P, q, bb, v["depth"], rs.uniform(0, 6.28), rs.uniform(.85, 1.2)))
    R = np.load(f"{L}/robe.npz"); rP, rQ, rm = R["rest"].astype(float), R["faces"], R["move"]; rx, ry = R["px"].astype(float), R["py"].astype(float); b = INFO["shepherd"]["box"]
    robe = sheet("shepherd", rx, ry, rP, rQ, paint("shepherd", None, b, boil=2.6), b); n0 = normals(rP, rQ); lamp = np.array([.80, -.32, .50]); lamp /= np.linalg.norm(lamp)
    hair = np.exp(-(((rx - 372) / 62) ** 2 + ((ry - 175) / 55) ** 2))

    def turn(P, piv, a): c, s = np.cos(a), np.sin(a); q = P - piv; return piv + np.stack([c * q[:, 0] + s * q[:, 2], q[:, 1], -s * q[:, 0] + c * q[:, 2]], -1)
    def pose(t):
        tick = np.floor(t * 8 + 1e-6)                  # the brush clock
        ph = (t / 9.0 + .5) % 1; pb = (ph + .5) % 1; vals = dict(brush=float(tick * 3.7), phase_a=ph - .5, phase_b=pb - .5, mix=float(abs(2 * ph - 1)))
        for n, k in CLOCK: n.outputs[0].default_value = vals[k]
        put(sky, world(X, Y, Z["sky"].ravel()), 1 + glow * (.10 + .05 * np.sin(2 * np.pi * t / 5.2) * ease(t / 1.5)))
        put(hills, world(X, Y, Z["hills"].ravel()), 1 + beam * .16 * np.sin(2 * np.pi * t / 6.1) * ease(t / 1.5))
        on = ease(t / .8); g = gust(t, gP[:, 0]) * on
        px = 2 * np.pi * (gP[:, 0] / .85 - t / 1.5) + 1.1 * np.sin(gP[:, 1] * 1.7 + p1); py = 2 * np.pi * (gP[:, 0] / .23 + gP[:, 1] * .7 - t / .62) + p2
        a = tall * g * (5.5 + 3.2 * np.sin(px) + 1.3 * np.sin(py)); P = gP.copy(); P[:, 0] += a / F * gd; P[:, 2] += -.22 * a / F * gd
        off, roll = body(gr, t); ft = feet(gr, t); c = FOOT0 + path(gr, t)
        shadow = .38 * ease((c[1] - FOOT0[1]) / .25) * np.exp(-((gP[:, 0] - c[0] + .10) / .34) ** 2 - ((gP[:, 1] - c[1] - .02) / .30) ** 2)      # low sun ahead of him, so his shade falls back to the left
        put(ground, P, (1 + tall * g * .085 * np.sin(px + .7)) * (1 - shadow))
        for n, o, x, y, P0, q, bb, d, f0, sp in flock:
            P = P0.copy(); sh = np.ones(len(P))
            if n == "bluerock": put(o, P, sh); continue
            if n in ("footL", "footR"):
                of, lift = ft[n == "footR"]; k = np.clip((y - y.min()) / np.ptp(y), 0, 1); P = P + of; P[:, 2] += .03 * lift * k * (1 if n == "footR" else 1); put(o, P, sh); continue
            if n == "staff":                            # planted, then swung forward with every second step
                s, p = stride(t); P = turn(P + off, P0.mean(0) + off + [0, 0, .25], np.radians(1.6) * np.sin(p + .6) * on); P[:, 2] += .012 * max(0, np.sin(p)) * on; put(o, P, sh); continue
            foot = np.array([P0[:, 0].mean(), d, P0[:, 2].min()]); k = np.clip((P0[:, 2] - foot[2]) / np.ptp(P0[:, 2]), 0, 1)
            ax, ay = AMBLE[n]; step = 2 * np.pi * t * .62 * sp + f0; go = t / SECONDS + .10 * (np.sin(step) - np.sin(f0)) / 2   # moves in small shuffles
            size = d / 6
            hd = HEADS.get(n)
            if hd:
                (nx, ny), (cx, cy), rad, deg = hd; wt = ease(1.6 - np.hypot(x - cx, (y - cy) * .8) / rad / 1.25); piv = world(np.array(nx, float), np.array(ny, float), np.array(d))
                nod = on * (.6 * np.sin(2 * np.pi * t / 2.9 * sp + f0) - .6 * np.sin(f0) * 0 + .3 * np.sin(2 * np.pi * t / .74 + f0) * (np.sin(2 * np.pi * t / 2.9 * sp + f0) < .1)); P = P + (turn(P, piv, np.radians(deg) * nod) - P) * wt[:, None]
            P = turn(P, foot, on * np.radians(1.3) * np.sin(step)); P[:, 0] += on * .014 * np.sin(step + .5) * k
            br = on * .012 * np.sin(2 * np.pi * t / 2.6 * sp + f0); P[:, 0] += (P0[:, 0] - foot[0]) * br; P[:, 1] -= bb * .02 * br
            wl = np.sin(2 * np.pi * (P0[:, 0] / (.11 * size + .05) + P0[:, 2] / .3 - t / .9) + f0); gg = gust(t, P0[:, 0].mean()) * on; P[:, 0] += bb * gg * wl * 1.5 / F * d; sh = 1 + .05 * bb * gg * wl       # wind in the wool
            P[:, 0] += on * ax * go; P[:, 1] += on * ay * go
            if ay > 0: P[:, 2] += on * ay * go * .10
            put(o, P, sh)
        i = min(t * FPS, len(rm) - 1); a, fr = int(i), i - int(i); mv = rm[a] * (1 - fr) + rm[min(a + 1, len(rm) - 1)] * fr
        P = rP + mv; gg = float(gust(t, -1.)) * on; hz = np.sin(2 * np.pi * (rP[:, 2] / .22 + t / 1.15)); P[:, 0] += hair * gg * (.010 + .007 * hz)
        sh = 1 + 1.15 * ((normals(P, rQ) @ lamp) - (n0 @ lamp)); P = turn(P, FOOT0, roll) + off
        put(robe, P, np.clip(sh, .62, 1.5))
        s, _ = stride(t); e = float(s) / WALK
        cam = np.array([.02 * e, .12 * e, 0]); scene.camera(tuple(cam), tuple(cam + np.array([0, 10, .0])), lens=36 * F / 2090); sc.camera.data.shift_y = 24 / 2090        # keep the space above his head
    return pose

if __name__ == "__main__": take.main()
