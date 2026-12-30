"""There is a river (Psalm 46). A mountain stream at true scale, after the painting: simulated water over a rocky bed and a fallen log.
  python world.py LOOK CAM out.jpg [--h 870] [--spp 48]      LOOK: fog dawn full     CAM: wide log low
Run sim.py once first. All sizes are metres; plants are grown at the height they need and never stretched."""
import bpy, math, sys, argparse, os, numpy as np
from mathutils import Vector
import plants4 as pl, sim
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('look'); ap.add_argument('cam'); ap.add_argument('out'); ap.add_argument('--h', type=int, default=870); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--t', type=float, default=3.); ap.add_argument('--blend', default=''); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--png', action='store_true'); ap.add_argument('--crop', type=float, nargs=4); ap.add_argument('--film', type=int, nargs='+', help='frames, or START END -STEP')
A = ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
LOOKS = {
 'full': dict(sun=13., sc=(1, .90, .74), el=44, az=30, sky=1.9, hdr='rooitou_park_1k.hdr', rot=0., dens=.017, near=23., cool=(1.9, 2.05, 2.15), warm=(2.6, 2.4, 2.0), k=.7, glow=.3, ev=.1),
 'dawn': dict(sun=17., sc=(1, .64, .34), el=16, az=13, sky=1.6, hdr='kiara_1_dawn_1k.hdr', rot=0., dens=.026, near=12., cool=(.95, .92, .96), warm=(4.2, 2.3, 1.05), k=1., glow=1.6, ev=.1),
 'fog':  dict(sun=.4, sc=(1, .9, .8), el=25, az=20, sky=2.1, hdr='forest_slope_1k.hdr', rot=0., dens=.050, near=9., cool=(.85, .98, 1.06), warm=(1.4, 1.32, 1.2), k=.3, glow=.0, ev=.1)}
K = LOOKS[A.look]; rng = np.random.default_rng(46); ground = sim.ground; xl, xr = sim.xl, sim.xr
sm = sim.sm
# ---- scene
bpy.ops.wm.read_factory_settings(use_empty=True); S_ = bpy.context.scene; C = S_.collection
def link(o, c=None): (c or C).objects.link(o); return o
def mesh(name, V, F, tone=None, kind=None, mats=(), uv=None, smooth=False):
    m = bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); F = np.asarray(F); m.loops.add(F.size); m.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
    for x in mats: m.materials.append(x)
    if kind is not None: m.polygons.foreach_set('material_index', np.asarray(kind, np.int32))
    m.polygons.foreach_set('use_smooth', np.full(len(F), smooth)); m.update(); m.validate()
    if tone is not None: m.attributes.new('tone', 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(tone, np.float32))
    for k, v in (uv or {}).items(): a = m.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32))
    return m
way = Vector((math.sin(math.radians(K['az']))*math.cos(math.radians(K['el'])), math.cos(math.radians(K['az']))*math.cos(math.radians(K['el'])), math.sin(math.radians(K['el']))))
class N:
    def __init__(s, tree): s.t = tree
    def n(s, k, out=0, inp=None, **a):
        x = s.t.nodes.new(k); [setattr(x, i, j) for i, j in a.items()]
        for i, v in (inp or {}).items():
            q = x.inputs[i]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
            else: q.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and q.type == 'RGBA' else v
        return x.outputs[out] if out is not None else x
    def m(s, op, a, b=0, c=0, clamp=False): return s.n('ShaderNodeMath', 0, {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp)
    def v(s, op, a, b=(0, 0, 0)): return s.n('ShaderNodeVectorMath', 'Value' if op == 'DOT_PRODUCT' else 'Vector', {0: a, ('Scale' if op == 'SCALE' else 1): b}, operation=op)
    def mix(s, k, a, b, blend='MIX'): return s.n('ShaderNodeMix', 2, {0: k, 6: a, 7: b}, data_type='RGBA', blend_type=blend)
    def ramp(s, x, a, b, lo=0., hi=1.): return s.n('ShaderNodeMapRange', 0, {0: x, 1: a, 2: b, 3: lo, 4: hi}, interpolation_type='SMOOTHSTEP')
    def noise(s, vec, scale=1., det=3., w=0., out=0, rough=.5): return s.n('ShaderNodeTexNoise', out, {'Vector': vec, 'W': w, 'Scale': scale, 'Detail': det, 'Roughness': rough}, noise_dimensions='4D')
    def attr(s, a): return s.n('ShaderNodeAttribute', 'Fac', attribute_name=a)
    def xyz(s, x, y=0., z=0.): return s.n('ShaderNodeCombineXYZ', 0, {0: x, 1: y, 2: z})
    def sep(s, v): return s.n('ShaderNodeSeparateXYZ', None, {0: v}).outputs
T = A.t
def fogcolor(k, view):
    d = k.v('DOT_PRODUCT', view, tuple(way)); a = k.m('POWER', k.m('MAXIMUM', d, 0), 7); b = k.m('POWER', k.m('MAXIMUM', d, 0), 60)
    c = k.mix(k.m('MULTIPLY', a, K['k'], clamp=True), K['cool'], K['warm']); return k.mix(k.m('MULTIPLY', b, K['glow']*.45, clamp=True), c, tuple(min(q*1.5, 3) for q in K['warm']))
def foggroup():
    g = bpy.data.node_groups.new('Fog', 'ShaderNodeTree'); g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader'); k = N(g)
    i, o = g.nodes.new('NodeGroupInput'), g.nodes.new('NodeGroupOutput'); geo = k.n('ShaderNodeNewGeometry', None); P = geo.outputs['Position']; view = k.v('SCALE', geo.outputs['Incoming'], -1.)
    dist = k.n('ShaderNodeCameraData', 'View Distance'); z = k.sep(P)[2]
    q = k.v('ADD', k.v('MULTIPLY', P, (.16, .10, .42)), (-T*.05+3, 0, 0)); n = k.ramp(k.noise(q, 1., 4., T*.05), .30, .72, .18, 1.75)
    hug = k.m('ADD', .45, k.m('MULTIPLY', .9, k.m('EXPONENT', k.m('MULTIPLY', k.m('MAXIMUM', k.m('SUBTRACT', z, 2.2), 0), -.30))))
    f = k.m('SUBTRACT', 1, k.m('EXPONENT', k.m('MULTIPLY', k.m('MULTIPLY', k.m('MULTIPLY', k.m('MAXIMUM', k.m('SUBTRACT', dist, K['near']), 0), -K['dens']), n), hug)))
    f = k.m('MULTIPLY', f, k.n('ShaderNodeLightPath', 'Is Camera Ray')); e = k.n('ShaderNodeEmission', 0, {0: fogcolor(k, view)}); m = k.n('ShaderNodeMixShader', 0, {0: f, 1: i.outputs[0], 2: e}); g.links.new(m, o.inputs[0]); return g
FOG = foggroup()
def material(name, fn, fog=True):
    m = bpy.data.materials.new(name); m.node_tree.nodes.clear(); k = N(m.node_tree); s = fn(k)
    if fog: x = m.node_tree.nodes.new('ShaderNodeGroup'); x.node_tree = FOG; m.node_tree.links.new(s, x.inputs[0]); s = x.outputs[0]
    m.node_tree.links.new(s, k.n('ShaderNodeOutputMaterial', None).inputs[0]); m.use_transparent_shadow = name in ('mist', 'water') ; return m
D = np.load(os.path.join(HERE, 'stream.npz')); gx, gy = D['gx'], D['gy']; DX = sim.DX
from scipy.ndimage import gaussian_filter
def foliage(dark, light, glow, trans=.42, rough=.42, hue=.35):
    def fn(k):
        t = k.attr('tone'); r = k.n('ShaderNodeObjectInfo', 'Random'); P = k.n('ShaderNodeNewGeometry', 'Position'); patch = k.ramp(k.noise(P, .9, 2.), .35, .65)
        v = k.m('ADD', k.m('ADD', k.m('MULTIPLY', t, .5), k.m('MULTIPLY', r, .22)), k.m('MULTIPLY', patch, .28)); c = k.mix(v, dark, light); old = k.m('MULTIPLY', k.ramp(t, .93, .97), hue); c = k.mix(old, c, (.22, .13, .03))
        a = k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': c, 'Roughness': rough, 'Specular IOR Level': .45}); b = k.n('ShaderNodeBsdfTranslucent', 0, {0: k.mix(.8, c, glow)}); return k.n('ShaderNodeMixShader', 0, {0: trans, 1: a, 2: b})
    return fn
def bark(a, b, scale=14.):
    def fn(k):
        P = k.n('ShaderNodeTexCoord', 'Object'); n = k.noise(k.v('MULTIPLY', P, (1, 1, .2)), scale, 6., rough=.62); return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': k.mix(k.ramp(n, .35, .65), a, b), 'Roughness': .9, 'Normal': k.n('ShaderNodeBump', 0, {'Strength': .8, 'Distance': .02, 'Height': n})})
    return fn
MOSS = lambda k, P: k.mix(k.ramp(k.noise(P, 55., 4., rough=.6), .3, .7), (.022, .034, .006), (.14, .17, .025))
def stone(k):
    geo = k.n('ShaderNodeNewGeometry', None); P = geo.outputs['Position']; r = k.n('ShaderNodeObjectInfo', 'Random'); W = k.m('MULTIPLY', r, 9); n = k.noise(P, 6., 8., W, rough=.66); fine = k.noise(P, 60., 5., W, rough=.7); up = k.sep(geo.outputs['Normal'])[2]
    c = k.mix(k.ramp(n, .32, .70), (.045, .042, .038), (.25, .235, .21)); c = k.mix(k.m('MULTIPLY', r, .5), c, k.mix(n, (.06, .04, .025), (.27, .19, .12))); c = k.mix(k.m('MULTIPLY', k.ramp(fine, .55, .72), .45), c, (.36, .35, .32))
    wet = k.m('SUBTRACT', 1, k.ramp(k.m('ADD', k.attr('dry'), k.m('MULTIPLY', k.m('SUBTRACT', n, .5), .22)), .03, .13)); c = k.mix(k.m('MULTIPLY', wet, .72), c, (.012, .011, .009))
    ms = k.m('MULTIPLY', k.ramp(k.m('ADD', up, k.m('MULTIPLY', k.m('SUBTRACT', n, .5), 2.2)), .45, .95), k.m('MULTIPLY', k.attr('moss'), k.m('SUBTRACT', 1, k.m('MULTIPLY', wet, .8)))); c = k.mix(ms, c, MOSS(k, P))
    h = k.m('ADD', n, k.m('MULTIPLY', fine, k.m('ADD', .22, k.m('MULTIPLY', ms, .5)))); return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': c, 'Roughness': k.m('SUBTRACT', .85, k.m('MULTIPLY', wet, .62)), 'Normal': k.n('ShaderNodeBump', 0, {'Strength': .8, 'Distance': .035, 'Height': h})})
def cobble(k):
    P = k.n('ShaderNodeNewGeometry', 'Position'); r = k.n('ShaderNodeObjectInfo', 'Random'); n = k.noise(P, 14., 6., k.m('MULTIPLY', r, 9), rough=.62); c = k.mix(r, (.034, .020, .010), (.150, .088, .040)); c = k.mix(k.m('MULTIPLY', k.ramp(n, .45, .70), .55), c, (.022, .016, .010)); return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': c, 'Roughness': .38, 'Normal': k.n('ShaderNodeBump', 0, {'Strength': .5, 'Distance': .02, 'Height': n})})
def creature(k): return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': k.n('ShaderNodeAttribute', 0, attribute_name='col'), 'Roughness': .30, 'Specular IOR Level': .6})
def soil(k):
    P = k.n('ShaderNodeNewGeometry', 'Position'); n = k.noise(P, 4., 8., rough=.65); f = k.noise(P, 38., 5., rough=.7); c = k.mix(k.ramp(n, .3, .7), (.014, .010, .007), (.070, .047, .028)); c = k.mix(k.ramp(f, .58, .70), c, (.13, .095, .055)); c = k.mix(k.m('MULTIPLY', k.ramp(n, .50, .60), k.attr('land')), c, MOSS(k, P)); c = k.mix(k.attr('gravel'), c, k.mix(k.ramp(f, .35, .65), (.060, .048, .032), (.235, .190, .130)))
    return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': c, 'Roughness': .85, 'Normal': k.n('ShaderNodeBump', 0, {'Strength': 1., 'Distance': .05, 'Height': k.m('ADD', n, k.m('MULTIPLY', f, .35))})})
def logmat(k):
    geo = k.n('ShaderNodeNewGeometry', None); P = geo.outputs['Position']; q = k.xyz(k.attr('along'), k.attr('cx'), k.attr('cy')); n = k.noise(P, 3.2, 6., rough=.62); g1 = k.noise(k.v('MULTIPLY', q, (3., 13., 13.)), 1., 7., rough=.68); g2 = k.noise(k.v('MULTIPLY', q, (9., 42., 42.)), 1., 4., rough=.6); fine = k.noise(P, 120., 5., rough=.7); up = k.sep(geo.outputs['Normal'])[2]; wet = k.attr('wet'); rot = k.attr('rot')
    c = k.mix(k.ramp(g1, .30, .70), (.300, .215, .155), (.620, .500, .395)); c = k.mix(k.m('MULTIPLY', k.ramp(g2, .52, .72), .55), c, (.175, .125, .090)); c = k.mix(k.m('MULTIPLY', k.ramp(n, .50, .66), .55), c, (.42, .385, .345)); c = k.mix(k.m('MULTIPLY', k.ramp(n, .47, .34), .5), c, (.34, .185, .105))      # sun-bleached tan, silver where it has weathered, warm where it hasn't
    c = k.mix(k.m('MULTIPLY', k.attr('check'), .9), c, (.022, .015, .011)); c = k.mix(k.m('MULTIPLY', k.attr('knot'), .85), c, (.050, .028, .018)); c = k.mix(k.attr('barky'), c, k.mix(fine, (.050, .036, .027), (.165, .125, .095)))
    c = k.mix(rot, c, k.mix(k.ramp(g2, .32, .68), (.045, .017, .010), (.300, .125, .062))); c = k.mix(k.m('MULTIPLY', wet, .62), c, (.016, .011, .008))
    ms = k.m('MULTIPLY', k.ramp(k.m('ADD', k.m('MULTIPLY', up, -.35), k.m('MULTIPLY', n, 1.9)), 1.02, 1.22), k.m('SUBTRACT', 1, wet)); c = k.mix(k.m('MULTIPLY', ms, .8), c, MOSS(k, P))
    shade = k.ramp(k.attr('along'), -2.75, -1.35, .36, 1.); c = k.v('MULTIPLY', c, k.xyz(shade, k.m('POWER', shade, .97), k.m('POWER', shade, .93)))     # value falls off toward the frame's edge so the eye goes to the water
    h = k.m('ADD', k.m('ADD', k.m('MULTIPLY', g1, .7), k.m('MULTIPLY', g2, .6)), k.m('MULTIPLY', fine, .22)); return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': c, 'Roughness': k.m('SUBTRACT', .88, k.m('MULTIPLY', wet, .62)), 'Normal': k.n('ShaderNodeBump', 0, {'Strength': .9, 'Distance': .014, 'Height': h})})
TIMES = []
def clock(k): v = k.t.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = T; TIMES.append(v); return v.outputs[0]
PX_ = .0065; UW, UH = int((gx[-1]-gx[0]+DX)/PX_)*PX_, int((gy[-1]-gy[0]+DX)/PX_)*PX_
FOAM = bpy.data.images.load(os.path.join(HERE, 'foam', '0000.png')); FOAM.colorspace_settings.name = 'Non-Color'
def water(k):
    t = clock(k); tm = lambda q: k.m('MULTIPLY', t, q); P = k.n('ShaderNodeNewGeometry', 'Position'); dp, sp = k.attr('depth'), k.attr('speed'); ps = k.sep(P)
    im = k.t.nodes.new('ShaderNodeTexImage'); im.image = FOAM; im.extension = 'CLIP'; im.interpolation = 'Cubic'; k.t.links.new(k.xyz(k.m('MULTIPLY', k.m('SUBTRACT', ps[0], float(gx[0]-DX/2)), 1/UW), k.m('MULTIPLY', k.m('SUBTRACT', ps[1], float(gy[0]-DX/2)), 1/UH)), im.inputs[0]); ch = k.n('ShaderNodeSeparateColor', None, {0: im.outputs[0]}).outputs; fo, lump, fine = ch[0], ch[1], ch[2]
    q = k.v('ADD', k.v('MULTIPLY', P, (1., .62, 1.)), k.xyz(0., tm(.22), 0.)); big = k.noise(q, 4.2, 5., tm(.42), rough=.56); run = k.ramp(sp, .06, .45); froth = k.noise(k.v('ADD', P, k.xyz(0., tm(.35), 0.)), 70., 5., tm(1.2), rough=.72)
    h = k.m('ADD', k.m('MULTIPLY', big, k.m('SUBTRACT', 1., k.m('MULTIPLY', run, .55))), k.m('MULTIPLY', run, k.m('ADD', k.m('MULTIPLY', lump, .85), k.m('MULTIPLY', fine, .42)))); nm = k.n('ShaderNodeBump', 0, {'Strength': .8, 'Distance': .055, 'Height': h})
    ca = k.noise(k.v('ADD', P, k.xyz(0., tm(.10), 0.)), 5.2, 2., tm(.35), rough=.5); cau = k.m('MULTIPLY', k.m('POWER', k.m('SUBTRACT', 1., k.m('MULTIPLY', k.m('ABSOLUTE', k.m('SUBTRACT', ca, .5)), 6.), clamp=True), 3.), 1.05); shw = k.n('ShaderNodeLightPath', 'Is Shadow Ray')      # the net of light that ripples throw on the stones
    tint = k.mix(k.ramp(dp, .04, .62), (.97, .97, .94), (.60, .80, .82)); tint = k.v('SCALE', tint, k.m('ADD', 1., k.m('MULTIPLY', shw, k.m('SUBTRACT', k.m('MULTIPLY', cau, .75), .12)))); milky = k.m('MULTIPLY', k.ramp(fo, .04, .55), .55)      # bubbles just under the surface turn clear water jade
    under = k.n('ShaderNodeMixShader', 0, {0: k.m('ADD', k.ramp(dp, .30, .62, 0, .10), milky, clamp=True), 1: k.n('ShaderNodeBsdfTransparent', 0, {0: tint}), 2: k.n('ShaderNodeBsdfDiffuse', 0, {0: k.mix(k.ramp(fo, .02, .4), (.05, .15, .24), (.40, .56, .63))})})
    clear = k.n('ShaderNodeMixShader', 0, {0: k.m('MULTIPLY', k.m('MULTIPLY', k.n('ShaderNodeFresnel', 0, {'IOR': 1.33, 'Normal': nm}), 1.8, clamp=True), k.m('SUBTRACT', 1., shw)), 1: under, 2: k.n('ShaderNodeBsdfGlossy', 0, {0: (.62, .84, 1.12), 1: .07, 'Normal': nm})})
    micro = k.noise(k.v('ADD', P, k.xyz(0., tm(.35), 0.)), 230., 3., tm(2.), rough=.7)      # single bubbles, which is what the eye looks for up close
    strand = k.noise(k.v('ADD', k.v('MULTIPLY', P, (1., .7, 1.)), k.xyz(0., tm(.35), 0.)), 24., 5., tm(.9), rough=.68)
    ctr = lambda q_, a_: k.m('MULTIPLY', k.m('SUBTRACT', q_, .5), a_)
    lace = k.m('ADD', k.m('ADD', k.m('MULTIPLY', k.m('MINIMUM', fo, .95), .74), .04), k.m('ADD', ctr(strand, 1.9), k.m('ADD', ctr(micro, 1.0), k.m('ADD', ctr(fine, .45), ctr(froth, 1.3))))); f = k.m('MULTIPLY', k.m('MULTIPLY', k.ramp(lace, .30, .74), k.ramp(fo, .05, .20)), .94)
    fn = k.n('ShaderNodeBump', 0, {'Strength': .9, 'Distance': .03, 'Height': k.m('ADD', k.m('ADD', k.m('MULTIPLY', lace, 1.3), k.m('MULTIPLY', lump, .5)), k.m('ADD', k.m('MULTIPLY', froth, .45), k.m('MULTIPLY', micro, .16)))})
    wh = k.n('ShaderNodeMixShader', 0, {0: .35, 1: k.n('ShaderNodeBsdfDiffuse', 0, {0: k.mix(k.ramp(lace, .42, 1.02), (.42, .60, .74), (.90, .97, 1.)), 'Normal': fn}), 2: k.n('ShaderNodeBsdfTranslucent', 0, {0: (.74, .85, .88)})}); return k.n('ShaderNodeMixShader', 0, {0: f, 1: clear, 2: wh})
def drop(k): return k.n('ShaderNodeMixShader', 0, {0: .45, 1: k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': (.86, .91, .94), 'Roughness': .22, 'Specular IOR Level': .7}), 2: k.n('ShaderNodeBsdfTranslucent', 0, {0: (.86, .93, .96)})})
M = {n: material(n, f) for n, f in dict(
 willow=foliage((.040, .085, .016), (.155, .215, .038), (.46, .62, .06), .48), willow2=foliage((.022, .050, .022), (.085, .125, .050), (.24, .36, .07), .38), broad=foliage((.050, .105, .018), (.17, .25, .036), (.52, .70, .06), .5, .38), fern=foliage((.030, .075, .012), (.10, .17, .025), (.34, .52, .05), .45),
 sedge=foliage((.040, .070, .016), (.15, .185, .045), (.40, .48, .08), .4), dry=foliage((.13, .085, .030), (.30, .21, .085), (.48, .32, .12), .35), petal=foliage((.34, .022, .055), (.56, .050, .13), (.80, .09, .18), .5, .5, 0.),
 fir=foliage((.028, .056, .026), (.090, .142, .054), (.24, .36, .07), .30, .5, .25), firb=foliage((.036, .066, .052), (.105, .155, .118), (.22, .32, .18), .28, .5, .15), firg=foliage((.044, .072, .018), (.150, .188, .042), (.40, .48, .07), .33, .5, .3), rust=foliage((.075, .045, .024), (.21, .125, .070), (.38, .22, .10), .28, .6, 0.),
 golden=foliage((.080, .095, .024), (.215, .215, .060), (.54, .52, .12), .42, .5, .25), rholeaf=foliage((.018, .040, .014), (.070, .110, .032), (.18, .28, .05), .25, .32, .2), rhored=foliage((.33, .012, .035), (.58, .030, .085), (.85, .06, .14), .45, .5, 0.),
 splint=bark((.070, .028, .016), (.36, .175, .095), 26.), stem=bark((.028, .018, .011), (.085, .056, .034), 30.), bark=bark((.040, .030, .023), (.150, .120, .095)), grey=bark((.10, .095, .09), (.33, .315, .30), 20.), stone=stone, cobble=cobble, creature=creature, soil=soil, logm=logmat, water=water, drop=drop).items()}
def grid(nx, ny): i = np.arange(nx*ny).reshape(ny, nx); return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
# ---- ground
hx = np.concatenate([np.linspace(-34, -4, 70)[:-1], np.linspace(-4, 5, 300), np.linspace(5, 38, 70)[1:]]); hy = np.concatenate([np.linspace(-1, 14, 430), np.linspace(14, 32, 130)[1:], np.linspace(32, 95, 70)[1:]]); X, Y = np.meshgrid(hx, hy); Z = ground(X, Y)
land = sm(0, .3, np.maximum(xl(Y)-X, X-xr(Y))); link(bpy.data.objects.new('ground', mesh('ground', np.stack([X, Y, Z], -1).reshape(-1, 3), grid(len(hx), len(hy)), mats=[M['soil']], smooth=True, uv=dict(land=land.ravel(), gravel=((1-land)*sm(10.3, 9.8, Y)*(1+1.1*np.exp(-((X-.45)/1.1)**4-((Y-4.72)/.46)**4))).ravel()))))
# ---- water surface from the simulation; where it leaves the log and falls free the drops take over
h, bed = D['h'], D['bed']; surf = np.where(h > .004, bed+h, bed-.03); from scipy.ndimage import distance_transform_edt as edt; wetc = h > .008; dist_, near_ = edt(~wetc, return_indices=True); level = np.where(wetc, bed+h, (bed+h)[tuple(near_)]-.004*dist_); zs = gaussian_filter(level, .6); GX, GY = np.meshgrid(gx, gy); spd = np.hypot(D['vx'], D['vy']); P, V, F, S = D['P'], D['V'], D['F'], D['S']
dens = np.histogram2d(P[:, 1], P[:, 0], bins=[len(gy), len(gx)], range=[[gy[0]-DX/2, gy[-1]+DX/2], [gx[0]-DX/2, gx[-1]+DX/2]], weights=F)[0]; dens = np.where(GY > sim.yaxis(GX)+.36, 0, gaussian_filter(dens, 1.6)); plume = .95*np.exp(-((GX-.75-.12*np.sin(GY*2.2))/(.55+.22*np.clip(6.2-GY, 0, 9)))**2)*np.exp(-np.clip(6.1-GY, 0, 9)/2.1)*(GY < 6.5); foam = np.maximum(plume, 1)*0+np.clip(dens/6.5, 0, 1)**.6; foam = np.maximum(foam*np.clip((GY-4.0+.5*sim.fb(GX, GY, 2.2, 4, 21))/2.1, 0, 1)**1.2, plume)
from scipy.ndimage import zoom as zm; import cv2 as cv2_
fnx, fny = 2*len(gx)-1, 2*len(gy)-1; fx_, fy_g = np.linspace(gx[0], gx[-1], fnx), np.linspace(gy[0], gy[-1], fny); FX, FY = np.meshgrid(fx_, fy_g); fin = lambda q, m=cv2_.INTER_LINEAR: cv2_.remap(np.asarray(q, np.float32), ((FX-gx[0])/DX).astype(np.float32), ((FY-gy[0])/DX).astype(np.float32), m)
rl_ = FY-sim.yaxis(FX); mound = .075*np.exp(-((rl_+.88)/.26)**2)*np.exp(-((FX-.30)/.72)**4)*(1+.35*np.sin(FX*7.3)); Zf, Hf, Sf, Df = fin(zs, cv2_.INTER_CUBIC)+mound, fin(h), fin(np.clip(spd/2.2, 0, 1)), fin(dist_); FQ = grid(fnx, fny); zf = Zf.ravel()[FQ]; nearlog = (FY-sim.yaxis(FX)).ravel()[FQ].mean(1) > -.70
ok = (Df.ravel()[FQ].max(1) < np.where(nearlog, 3, 7)) & (np.ptp(zf, axis=1) < np.where(nearlog, .025, .21)); wmesh = mesh('water', np.stack([FX, FY, Zf], -1).reshape(-1, 3), FQ[ok], mats=[M['water']], smooth=True, uv=dict(depth=Hf.ravel(), speed=Sf.ravel())); link(bpy.data.objects.new('water', wmesh))
heave = (np.clip(Sf*1.7, 0, 1)*np.clip(Hf/.05, 0, 1)*np.clip((FY-3.4)/2.2, .15, 1)*np.clip((-rl_-.45)/1.5, 0, 1)**.8); WCO = np.stack([FX, FY, Zf], -1).astype(np.float32); FMX, FMY = ((FX-gx[0]+DX/2)/PX_-.5).astype(np.float32), ((FY-gy[0]+DX/2)/PX_-.5).astype(np.float32)
def swell(path):
    im = np.flipud(cv2_.imread(path)).astype(np.float32)/255; im = cv2_.GaussianBlur(im, (0, 0), 1.6); l_, f_o = (cv2_.remap(im[..., c_], FMX, FMY, cv2_.INTER_LINEAR) for c_ in (1, 2)); co = WCO.copy(); co[..., 2] += heave*((l_-.5)*.17+f_o*.040); wmesh.vertices.foreach_set('co', co.ravel()); wmesh.update()
swell(os.path.join(HERE, 'foam', '0000.png'))
up = np.linspace(-6, 3, 90); uy = np.linspace(13.37, 17, 40); UX, UY = np.meshgrid(up, uy); link(bpy.data.objects.new('water up', mesh('water up', np.stack([UX, UY, 0*UX+float(np.median(surf[(GY > 13.2) & (h > .1)]))], -1).reshape(-1, 3), grid(90, 40), mats=[M['water']], smooth=True, uv=dict(depth=np.full(3600, .4), speed=np.zeros(3600), foam=np.zeros(3600)))))
nx_ = np.linspace(-3.5, 4.6, 80); ny_ = np.linspace(-1.2, 2.23, 40); UX, UY = np.meshgrid(nx_, ny_); link(bpy.data.objects.new('water near', mesh('water near', np.stack([UX, UY, 0*UX+float(np.median(surf[(GY < 2.6) & (h > .1)]))], -1).reshape(-1, 3), grid(80, 40), mats=[M['water']], smooth=True, uv=dict(depth=np.full(3200, .4), speed=np.zeros(3200), foam=np.zeros(3200)))))
# ---- drops: a point cloud with real velocities, so the shutter draws them into threads and spray
TB = np.random.default_rng(8); TBu = TB.random(1 << 16).astype(np.float32); TBn = TB.normal(size=(1 << 16, 3)).astype(np.float32)      # each drop keeps its own luck from frame to frame
DUP = 9
def cloud(P, V, F, S, I):
    ya = sim.yaxis(P[:, 0]); rel = P[:, 1]-ya; fall = rel > -.75; j = ((F > .035) | fall) & (P[:, 1] < sim.ledge(P[:, 0])[0]+.12); P, V, F, S, I = P[j], V[j], F[j], S[j], I[j]
    ij = np.clip(((P[:, 1]-gy[0])/DX).round().astype(int), 0, len(gy)-1), np.clip(((P[:, 0]-gx[0])/DX).round().astype(int), 0, len(gx)-1); above = P[:, 2]-surf[ij]; calm_ = np.clip((P[:, 1]-4.6)/1.7, .0, 1); keep = ((h[ij] > .006) | (above > .06)) & (TBu[I % 65536] < calm_**1.8) & ((above > .045) | (P[:, 1] > sim.yaxis(P[:, 0])-.72)); P, V, F, S, I, above, calm_ = P[keep], V[keep], F[keep], S[keep], I[keep], above[keep], calm_[keep]     # none left sitting on dry stone
    air = above > .035; S = S*np.where(air, .75, (.50+.35*calm_)*np.clip(.45+np.linalg.norm(V, axis=1)*.45, .45, 1.15)); rp = np.repeat(np.flatnonzero(air), DUP); c_ = np.tile(np.arange(DUP), len(rp)//DUP); k_ = (I[rp].astype(np.int64)*31+c_*7919) % 65536; P2 = P[rp]+TBn[k_]*[.010, .007, .007]+V[rp]*(TBu[k_]*.04-.02)[:, None]
    S = np.concatenate([S, S[rp]/.75*(.22+.30*TBu[(k_+977) % 65536])]); P = np.concatenate([P, P2]); V = np.concatenate([V, V[rp]]); F = np.concatenate([F, F[rp]]); return (P+[0, 0, .002]).astype(np.float32), V.astype(np.float32), (S*np.where(P[:, 1] > sim.yaxis(P[:, 0])-.75, 1.05, .55+.75*F)).astype(np.float32)
def pour(pc, P, V, rad):
    pc.clear_geometry(); pc.vertices.add(len(P)); pc.vertices.foreach_set('co', P.ravel()); pc.attributes.new('rad', 'FLOAT', 'POINT').data.foreach_set('value', rad); pc.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V.ravel()); pc.update()
pc = bpy.data.meshes.new('drops'); pour(pc, *cloud(P, V, F, S, np.random.default_rng(4).integers(0, 1 << 20, len(P)))); o = link(bpy.data.objects.new('drops', pc))
rng.random(1)
g = bpy.data.node_groups.new('drops', 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); k = N(g); i_, o_ = g.nodes.new('NodeGroupInput'), g.nodes.new('NodeGroupOutput'); ra = g.nodes.new('GeometryNodeInputNamedAttribute'); ra.data_type = 'FLOAT'; ra.inputs[0].default_value = 'rad'; mp = g.nodes.new('GeometryNodeMeshToPoints'); g.links.new(i_.outputs[0], mp.inputs['Mesh']); g.links.new(ra.outputs[0], mp.inputs['Radius']); se = g.nodes.new('GeometryNodeSetMaterial'); se.inputs['Material'].default_value = M['drop']; g.links.new(mp.outputs[0], se.inputs[0]); g.links.new(se.outputs[0], o_.inputs[0]); md = o.modifiers.new('drops', 'NODES'); md.node_group = g
print('drops', len(P), flush=True)
# ---- the log
def make_log():
    from scipy.ndimage import gaussian_filter as gf
    r = np.random.default_rng(5); n, m = 1300, 150; x = np.linspace(-4.3, 1.95, n); ly, lz, lr = sim.logtop(x); wet_ = sm(-1.05, -.70, x)
    a = np.linspace(0, 2*np.pi, m, endpoint=False); c = np.stack([x, ly, lz], 1); ax = np.gradient(c, axis=0); ax /= np.linalg.norm(ax, axis=1)[:, None]; u = np.cross(ax, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(u, ax)
    nz = lambda sa, sr: (lambda q: q/q.std())(gf(r.normal(size=(n, m)), (sa, sr), mode=('reflect', 'wrap'))); X_, A_ = x[:, None], a[None]
    rot = np.exp(-((X_+1.30)/.30)**2)*(1+.25*nz(18, 8)); rot = np.clip(rot, 0, 1)                    # where it cracked its back: soft red-brown wood, splinters standing up
    bark_ = sm(.75, 1.05, nz(38, 9)-.75*np.sin(A_)+.2*nz(7, 4))*(1-rot); bare = 1-bark_              # a few last plates of bark, mostly underneath
    check = np.exp(-(nz(75, 1.5)/.085)**2)*sm(.15, .9, nz(55, 7)); soft_ = nz(60, 14); grit = nz(4, 1.); spl = nz(16, 1.1)
    kn = np.zeros((n, m)); ring = np.zeros((n, m)); da = lambda q: (A_-q+np.pi) % (2*np.pi)-np.pi
    for x0, a0, s0 in ((-3.95, 2.7, .024), (-3.62, 1.35, .034), (-3.05, 2.35, .026), (-2.72, 1.75, .022), (-2.30, 2.6, .032), (-1.98, 1.5, .024), (-1.36, 1.75, .050)):
        q = np.hypot((X_-x0)/1.5, da(a0)*sim.LR)/s0; kn += np.exp(-q**2*.55); ring += np.exp(-((q-.35)/.5)**2)
    e = (x[-1]-x)[:, None]; jag = .06+.10*np.abs(np.sin(a*2.5+1))+.05*np.abs(np.sin(a*9))
    rr = lr[:, None]*(1+.035*np.sin(A_*2+X_*.7)+.018*np.sin(A_*5+X_*1.1))+.0045*soft_-.012*check*bare+bark_*(.012+.003*grit)+.0009*grit+.026*kn-.018*ring+rot*(.016*np.maximum(spl, -.6)-.006); rr = rr*np.clip((e+.02)/jag[None], .02, 1)**.3
    AA = np.broadcast_to(A_, (n, m)); V_ = c[:, None]+rr[..., None]*(np.cos(AA)[..., None]*u[:, None]+np.sin(AA)[..., None]*w[:, None]); i = np.arange(n*m).reshape(n, m); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); fl = lambda q: np.broadcast_to(q, (n, m)).ravel()
    link(bpy.data.objects.new('log', mesh('log', V_.reshape(-1, 3), f, mats=[M['logm']], smooth=True, uv=dict(along=fl(X_), cx=fl(np.cos(A_+.35*X_)), cy=fl(np.sin(A_+.35*X_)), wet=fl(wet_[:, None]), barky=bark_.ravel(), rot=rot.ravel(), check=np.clip(check, 0, 1).ravel(), knot=np.clip(ring, 0, 1).ravel()))))
    for _ in range(26):      # splinters at the break
        x0 = -1.28+r.normal(0, .15); y0, z0, r0 = sim.logtop(x0); b = r.uniform(.2, 2.6); d = np.array([r.choice([-1, 1])*r.uniform(.6, 1.), -np.cos(b)*.35, np.sin(b)*.45]); p = pl.curve(np.array([x0, y0-np.cos(b)*r0*.93, z0+np.sin(b)*r0*.93]), d, r.uniform(.05, .17), r, 0, 5, .06); t = pl.tube(p, np.linspace(.009, .0015, 5), 4, .5); link(bpy.data.objects.new('splinter', mesh('splinter', t[0], t[1], mats=[M['splint']])))
    x0 = -1.36; y0, z0, r0 = sim.logtop(x0); p = pl.curve([x0, y0, z0+r0*.7], [-.25, -.15, 1], .19, r, 0, 12, .07); s_ = np.linspace(0, 1, 12); t = pl.tube(p, .034*(1+.9*np.exp(-s_*6)-.35*s_)*(1+r.normal(0, .07, 12)), 12, .5); t[0][-12:] += r.normal(0, .010, (12, 3)); link(bpy.data.objects.new('burl', mesh('burl', t[0], t[1], mats=[M['splint']], smooth=True)))
make_log()
# the rock lip behind the trunk: water slides over it, then breaks on the trunk below
lx, ls = np.linspace(-1.6, 2.2, 330), np.linspace(0, 1, 90); LX_, LS_ = np.meshgrid(lx, ls); fy_, tz_ = sim.ledge(LX_); face = np.clip(LS_/.62, 0, 1); back = np.clip((LS_-.62)/.38, 0, 1); rough_ = .075*sim.fb(LX_*1.3, LS_*2.2+LX_*.2, 4.2, 6, 12)+.02*sim.fb(LX_, LS_*1.6, 17., 4, 13)
LY_ = fy_+.03-.10*(1-face)+rough_*(1-back)*(face < 1)+.60*back; LZ_ = .80+(tz_-.012-.80)*np.sin(face*np.pi/2)**.8-.55*back**2.2; link(bpy.data.objects.new('ledge', mesh('ledge', np.stack([LX_, LY_, LZ_], -1).reshape(-1, 3), grid(330, 90), mats=[M['stone']], smooth=True, uv=dict(moss=np.zeros(LX_.size), dry=np.full(LX_.size, -.1)))))
r_ = np.random.default_rng(9); p = pl.curve([.70, 11.24, 2.13], [.46, -.80, -.50], 1.40, r_, 0, 14, .05); t = pl.tube(p, np.linspace(.040, .022, 14), 10, .5); link(bpy.data.objects.new('drift', mesh('drift', t[0], t[1], mats=[M['stem']], smooth=True)))
# ---- stones
cu_ = [int(rng.integers(12, 20)) for _ in range(14)]; RK = {n_: [pl.rock(100+i, n_, cu_[i], .035, 1.) for i in range(14)] for n_ in (44, 26, 15)}     # small stones get small meshes
def put_rock(x, y, r, hf, lift, lvl, moss):
    q = RK[44 if r > .19 else 26 if r > .10 else 15][rng.integers(14)]; a = rng.uniform(0, 6.28); c, s = math.cos(a), math.sin(a); v = q[0]@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])*[r*1.06, r*1.06, r*hf*1.05]; z0 = float(ground(x, y))+lift; me = mesh('stone', v, q[1], mats=[M['stone']], smooth=True, uv=dict(moss=np.full(len(v), moss), dry=v[:, 2]+z0-lvl)); o = link(bpy.data.objects.new('stone', me)); o.location = (x, y, z0)
lv = lambda x, y: float(surf[min(max(int((y-gy[0])/DX), 0), len(gy)-1), min(max(int((x-gx[0])/DX), 0), len(gx)-1)]) if gy[0] < y < gy[-1] else 0
wl = lambda y: float(np.interp(y, [0, 6.2, 6.6, 7.4, 8.5, 9.2, 11, 11.5, 20], [.02, .02, .2, .5, .58, .95, 1.0, 2.1, 2.12]))
for x, y, r, hf, l in D['R']: put_rock(x, y, r, hf, l, wl(y), rng.choice([0, .4, 1.], p=[.4, .3, .3]))
for _ in range(120): y = rng.uniform(1., 6.4); s = rng.random() < .55; r = float(np.clip(rng.lognormal(-2.2, .6), .04, .42)); x = float(xl(y))-rng.normal(.02, .22) if s else float(xr(y))+rng.normal(.02, .22); put_rock(x, y, r, rng.uniform(.6, 1.), -.3*r, .02, rng.choice([0, .5, 1.]))
bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); top_ = lambda x, y: (lambda h_: h_[1].z if h_[0] else 0.)(S_.ray_cast(dg_, (x, y, 1.), (0, 0, -1)))      # find the top of the crawdad's rock
PB = [mesh(f'pebble{i}', q[0]*[1.2, .9, .6], q[1], mats=[M['stone']], smooth=True, uv=dict(moss=np.zeros(len(q[0])), dry=np.full(len(q[0]), -.1))) for i, q in enumerate(pl.rock(60+i, 14, 9, .04, 1.) for i in range(8))]
SWAY = []
CP = [(-1.02+a_, 5.12+b_) for a_, b_ in ((.02, -.05), (.07, -.05), (-.03, -.05), (.02, 0.), (.02, -.10))]; CH = [top_(*q_) for q_ in CP]; CZ = CH[0]+.002; CTX = CTY = 0.; print('rock top', [round(q_, 3) for q_ in CH])
import creatures as cr_
def living(name, geo):
    me = bpy.data.meshes.new(name); o = link(bpy.data.objects.new(name, me)); me.materials.append(M['creature']); inhabit(me, geo); return o
def inhabit(me, geo):
    v, f, c_ = geo; me.clear_geometry(); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[c_, np.ones(len(c_))].astype(np.float32).ravel()); me.update()
CX, CY = -1.02, 5.12; craw = living('crawdad', cr_.crawdad(0.)); fish = living('trout', cr_.trout(0.))
def creatures(t):
    inhabit(craw.data, cr_.crawdad(t, .185)); q_ = min(max((t-9.6)/3., 0), 1); craw.location = (CX+.02, CY-.05, CZ); craw.rotation_euler = (CTX, CTY, -1.05+.10*math.sin(t*.5))
    u_ = 1.45*(1-math.exp(-max(t-4.4, 0)/4.2)); ph = lambda s_: (1.45-1.30*s_+.05*math.sin(s_*5), 5.16-.44*s_+.10*math.sin(s_*5.), -.125+.012*math.sin(s_*7)); a_, b_ = ph(u_-.02), ph(u_+.02); inhabit(fish.data, cr_.trout(t, .40)); fish.location = ph(u_); fish.rotation_euler = (0, 0, math.atan2(b_[1]-a_[1], b_[0]-a_[0]))      # out of the white water, through the clear
def put(me, x, y, s=1., rz=None, sink=.03, tilt=.06, z=None):
    o = bpy.data.objects.new(me.name, me); o.location = (x, y, (float(ground(x, y)) if z is None else z)-sink); o.rotation_euler = (rng.normal(0, tilt), rng.normal(0, tilt), rng.uniform(0, 6.283) if rz is None else rz); o.scale = (s, s, s); SWAY.append(o); return link(o)
CZ_ = None
PBW = []
for m_ in PB: q_ = m_.copy(); q_.materials[0] = M['cobble']; PBW.append(q_)
for _ in range(620): y = rng.uniform(1.2, 5.9); x = float(xl(y))+abs(rng.normal(0, 1.15)); ((x-.45)/1.15)**2+((y-4.72)/.46)**2 > 1 and put(PBW[rng.integers(8)], x, y, float(np.clip(rng.lognormal(-2.35, .42), .05, .17)), sink=.04, tilt=.18)
for _ in range(3600): y = rng.uniform(.6, 10.4); x = rng.uniform(float(xl(y))-.1, float(xr(y))+.1); (((x-.45)/1.15)**2+((y-4.72)/.46)**2 > 1 or rng.random() < .10) and put(PB[rng.integers(8)], x, y, float(np.clip(rng.lognormal(-2.9, .5), .015, .15)), sink=.0, tilt=.25)
# ---- plants, each kind where it would grow
def var(prefix, parts, mats): return [mesh(f'{prefix}{i}', p[0], p[1], p[2], p[3], [M[m] for m in mats]) for i, p in enumerate(parts)]
B = dict(tall=var('tall', [pl.willow(i, 1.75, 15) for i in range(4)], ['stem', 'willow']), grey=var('greyw', [pl.willow(10+i, 1.45, 14, .055, .24) for i in range(3)], ['stem', 'willow2']), low=var('low', [pl.willow(20+i, .95, 15, .055, .34, 1.1, .7) for i in range(4)], ['stem', 'willow']),
 broad=var('broad', [pl.broad(i) for i in range(5)], ['stem', 'broad']), fern=var('fern', [pl.fern(i, rng.uniform(.45, .7)) for i in range(5)], ['stem', 'fern']), sedge=var('sedge', [pl.sedge(i, rng.uniform(.35, .6)) for i in range(6)], ['sedge', 'sedge']), dry=var('dry', [pl.sedge(20+i, .5, 60) for i in range(3)], ['dry', 'dry']), bloom=var('bloom', [pl.bloom(i, .8) for i in range(4)], ['stem', 'willow', 'petal']))
one = lambda kd, x, y, s0=.8, s1=1.15, **a: put(B[kd][rng.integers(len(B[kd]))], x, y, rng.uniform(s0, s1), **a)
def fill(n, kd, x0, x1, y0, y1, ok, s0=.8, s1=1.15, sep=.0, **a):
    P_ = []
    for _ in range(n*12):
        if len(P_) >= n: break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if not ok(x, y) or (sep and any((x-p)**2+(y-q)**2 < sep**2 for p, q in P_)): continue
        P_.append((x, y)); one(kd, x, y, s0, s1, **a)
eL = lambda x, y: float(xl(y))-x; eR = lambda x, y: x-float(xr(y)); E = lambda x, y: max(eL(x, y), eR(x, y)); clump = lambda x, y, s=1.1, p=0: float(sim.fb(x+p, y-p, s, 3, 31))
offlog = lambda x, y: not (-.75 if x > -1.1 else -.16) < y-float(sim.logtop(x)[0]) < (.28 if x > -1.1 else .15)
# right bank: tall willow behind, broad leaves and fern spilling to the stones
fill(34, 'tall', 2.0, 7.5, 5.6, 12.5, lambda x, y: eR(x, y) > .85, .62, 1.12, .42); fill(16, 'grey', 1.8, 7, 7, 13, lambda x, y: eR(x, y) > .7 and offlog(x, y), .6, 1., .5); fill(26, 'low', 1.4, 5, 5.2, 12, lambda x, y: .40 < eR(x, y) < 1.3 and offlog(x, y), .6, 1.05, .30)
fill(26, 'low', 1.3, 4.6, 5.9, 9.8, lambda x, y: .06 < eR(x, y) < .9, .45, .85, .24); fill(40, 'fern', 1.3, 4.6, 5.7, 9.8, lambda x, y: .02 < eR(x, y) < 1.0, .5, 1.0, .1); fill(60, 'broad', 1.3, 4.6, 5.8, 9.8, lambda x, y: .10 < eR(x, y) < 1.2, .5, 1.0, .1)
# left bank stays lower, so the log is seen
fill(20, 'low', -4.6, -.6, 5.4, 8.8, lambda x, y: eL(x, y) > .40 and clump(x, y, 1.5, 4) > -.15, .42, .82, .42); fill(5, 'grey', -4.5, -1.2, 6.4, 8.6, lambda x, y: eL(x, y) > .8, .42, .55, .8); fill(7, 'tall', -6, -2.6, 4.0, 6.0, lambda x, y: eL(x, y) > 1.7, .5, .62, .7); pass
fill(130, 'broad', .8, 6, 4.6, 13.5, lambda x, y: .16 < eR(x, y) < 2.4 and offlog(x, y) and clump(x, y) > -.18, .55, 1.05); fill(34, 'broad', -5, 0, 3.6, 8.9, lambda x, y: .22 < eL(x, y) < 2.6 and clump(x, y, 1.7, 6) > .0, .45, .95, .2, tilt=.16); fill(90, 'sedge', -4.5, 0, 3, 9.6, lambda x, y: .1 < eL(x, y) < 2.6, .7, 1.3, tilt=.2); fill(150, 'fern', -5, 5.5, 4.2, 13, lambda x, y: .10 < E(x, y) < 1.9 and offlog(x, y) and clump(x, y, 1.3, 7) > -.05, .6, 1.15)
fill(620, 'sedge', -5, 6, 2.6, 14, lambda x, y: .03 < E(x, y) < 1.6 and offlog(x, y) and clump(x, y, 1.6, 3) > -.2, .55, 1.2, tilt=.16); fill(110, 'dry', -5, 6, 2.6, 14, lambda x, y: .03 < E(x, y) < 1.4 and offlog(x, y), .5, 1., tilt=.2)
fill(150, 'sedge', -4, 0, 3.2, 8.5, lambda x, y: .2 < eL(x, y) < 2.8, .6, 1.2, tilt=.2); fill(40, 'fern', -4, 0, 3.6, 8.5, lambda x, y: .3 < eL(x, y) < 2.8, .6, 1.)
# around the log: moss-loving things on it, ground cover tight against both sides, blades hanging over the edge
yl = lambda x: float(sim.logtop(x)[0])
for _ in range(170): x = rng.uniform(-5.2, -.95); one('sedge', x, yl(x)+rng.uniform(.15, .75), .45, .95, tilt=.28)
for _ in range(46): x = rng.uniform(-5.2, -1.0); one('fern', x, yl(x)+rng.uniform(.16, 1.0), .45, .95, tilt=.2)
for _ in range(40): x = rng.uniform(-5.2, -1.0); one('broad', x, yl(x)+rng.uniform(.2, 1.3), .35, .75, tilt=.15)
for _ in range(20): x = rng.uniform(-5.4, -1.3); one('low', x, yl(x)+rng.uniform(.5, 1.9), .32, .62)
for _ in range(100): x = rng.uniform(-5.2, -1.15); one('sedge', x, yl(x)-rng.uniform(.17, .9), .22, .50, tilt=.25)
for _ in range(30): x = rng.uniform(-5.2, -1.15); one('fern', x, yl(x)-rng.uniform(.2, 1.), .24, .46, tilt=.2)
for _ in range(34): x = rng.uniform(-5.2, -1.2); one('broad', x, yl(x)-rng.uniform(.18, .8), .26, .48)
for x0 in (-4.55, -3.7, -2.75, -2.35, -1.65):       # seedlings rooted in the rotting top
    for _ in range(5): x = x0+rng.normal(0, .10); one(('sedge', 'fern', 'broad')[rng.integers(3)], x, yl(x)+rng.normal(0, .04), .16, .34, z=float(sim.logtop(x)[1])+float(sim.logtop(x)[2])*.96, sink=.02, tilt=.3)
for _ in range(26): x = rng.uniform(-5, -1.1); r0 = float(np.clip(rng.lognormal(-2.5, .4), .04, .17)); put_rock(x, yl(x)+rng.choice([-1, 1])*rng.uniform(.2, .55), r0, .8, -.35*r0, -9, 1.)
# both banks of the pool above the log, down to the water
fill(330, 'sedge', -7, 3.4, 11.65, 15.5, lambda x, y: -.03 < E(x, y) < .8, .5, 1.1, tilt=.3); fill(60, 'fern', -6, 3.4, 11.7, 15, lambda x, y: .03 < E(x, y) < .9, .5, .95, tilt=.25); fill(50, 'broad', -6, 3.4, 11.7, 15, lambda x, y: .08 < E(x, y) < 1., .4, .8, tilt=.2)
for _ in range(30):
    y = rng.uniform(11.6, 14.5); q = rng.random() < .4; x = float(xl(y))-rng.uniform(-.05, .15) if q else float(xr(y))+rng.uniform(-.05, .15); put_rock(x, y, float(rng.uniform(.06, .2)), .8, -.05, 2.12, 1.)
# brush grown up in front of the trunk. Each plant is chosen by how high it must reach: most stop at its belly, a few cross it
hgt = {'low': .95, 'tall': 1.75, 'broad': .75, 'fern': .45, 'sedge': .47}
def reach(kd, x, y, top): one(kd, x, y, *(2*[float(np.clip((top-float(ground(x, y)))/hgt[kd], .18, 1.15))]), tilt=.10)
for i in range(46): x = -3.5+2.35*(i+rng.random())/46; reach('low' if i % 3 else 'broad', x, yl(x)-rng.uniform(.26, .62), float(sim.logtop(x)[1])+rng.uniform(-.27, -.09))
for x in (-2.36, -2.28): reach('low', x, yl(x)-rng.uniform(.28, .45), float(sim.logtop(x)[1])+rng.uniform(.16, .34))
for x in (-1.22, -1.12, -1.02, -1.3): reach('low', x, yl(x)-rng.uniform(.32, .6), float(sim.logtop(x)[1])-rng.uniform(.06, .16))
for _ in range(34): x = rng.uniform(-5.2, -2.2); one(('broad', 'fern', 'sedge')[rng.integers(3)], x, yl(x)-rng.uniform(.7, 1.7), .55, .95, tilt=.15)
for _ in range(30): x = rng.uniform(-3.6, -1.1); reach('sedge', x, yl(x)-rng.uniform(.2, .5), float(sim.logtop(x)[1])+rng.uniform(-.15, .12))
# the meadow behind the log
fill(1500, 'sedge', -12, 12, 11.7, 21, lambda x, y: E(x, y) > .06 and offlog(x, y), .7, 1.35, tilt=.14); fill(330, 'broad', -10, 10, 11.9, 20, lambda x, y: E(x, y) > .3 and clump(x, y, .8, 5) > .05, .5, .9); fill(130, 'low', -11, 11, 13, 23, lambda x, y: E(x, y) > .4 and clump(x, y, .6, 2) > .0, .5, 1.); fill(70, 'grey', -14, 14, 16, 26, lambda x, y: E(x, y) > .5, .7, 1.2)
B['rhodo'] = var('rhodo', [pl.rhodo(i, 1.05) for i in range(4)], ['stem', 'rholeaf', 'rhored'])
for i in range(34):      # a dark flowering belt that slopes down toward the water, lime shrubs breaking through it
    t = i/33; x = -6.2+5.2*t+rng.normal(0, .15); one('rhodo', x, yl(x)+1.15+rng.uniform(0, 1.3), .72-.16*t, 1.0-.18*t)
for x, dy, q in ((-2.9, 1.0, .85), (-2.5, .8, .78), (-2.1, 1.05, .74), (-1.75, .7, .62), (-2.35, 1.4, .9)): put(B['low'][rng.integers(4)], x, yl(x)+dy, q)
rng.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': 261611986100682726711791104177397055008, 'inc': 110613725210073610656388938790337288503}, 'has_uint32': 1, 'uinteger': 917491404}     # the stand Bjorn approved: nothing planted above may reshuffle it
# ---- firs: spires. Each is grown at close to the height it needs
CAMS = {'bank': ((.15, -1.1, 2.18), (-2.1, 11, 2.1), 15, 0), 'wide': ((.15, -1.1, 2.18), (.05, 11, 1.95), 46, 0), 'log': ((.95, 6.1, 1.55), (.02, 11.3, 1.78), 40, 5.1), 'low': ((.55, 3.3, .32), (.25, 11, 1.62), 44, 4.2)}
HS = (7, 10, 13, 17); FT = {}
def firmesh(H, kind, wild=1.):
    b = min(HS, key=lambda q: abs(math.log(q/H))); i = ('fir', 'firg', 'firb', 'rust').index(kind); v = int(rng.integers({'fir': 2, 'firg': 2, 'firb': 1, 'rust': 1}[kind])); key = (b, kind, v)
    if key not in FT: p = pl.fir(500+b*7+i+97*v, b, (.178, .205, .165, .160)[i]*(1.25 if b < 9 else 1.)*(1, .84, 1.16)[v], (1.55, 1.45, 1.6)[v], .06, .012, .25, {7: .60, 10: .48, 13: .38, 17: .28}[b], fat={7: 1.35, 10: 1.6, 13: 1.9, 17: 2.4}[b]); FT[key] = mesh(f'fir{key}', p[0], p[1], p[2], p[3], [M['bark'], M[kind]]); print(key, len(p[1]), flush=True)
    return FT[key], H/b
Cw = CAMS['wide']; f_ = .5/math.tan(math.radians(Cw[2]/2)); pit = math.atan2(Cw[1][2]-Cw[0][2], Cw[1][1]-Cw[0][1])
def tree(u, top, d, kind):
    u, top, d = u+rng.normal(0, .012), top+rng.normal(.004, .020), d*rng.uniform(.90, 1.12)
     # u across the frame 0..1, top: where the tip sits, 0 is the top of the frame
    y = Cw[0][1]+d; x = Cw[0][0]+(u-.5)*(1591/2560)/f_*d; H = max(2., Cw[0][2]+d*math.tan(pit+math.atan((.5-top)/f_))-float(ground(x, y)))
    if kind == 'snag': m = var(f'snag{u}', [pl.snag(int(u*999), H)], ['grey'])[0]; s = 1.
    else: m, s = firmesh(H, kind)
    o = put(m, x, y, s, tilt=.016 if d < 38 else .012); return H
for a in ((.245, .085, 25, 'fir'), (.300, .060, 27, 'rust'), (.330, .012, 28, 'fir'), (.365, .055, 26, 'firg'), (.232, .24, 23, 'firg'), (.270, .17, 23.5, 'fir'), (.405, .13, 25, 'firg'), (.440, .20, 24, 'fir'), (.385, .24, 22, 'fir'), (.475, .10, 33, 'firb'), (.330, .25, 21.5, 'firg'), (.510, .19, 27, 'fir'), (.545, .065, 34, 'firb'), (.575, .12, 32, 'firb'), (.560, .23, 24, 'fir'), (.605, .17, 28, 'firb'), (.632, .060, 33, 'firb'), (.655, .22, 25, 'firg'), (.672, .085, 34, 'firb'), (.690, .16, 27, 'fir'), (.705, .20, 28, 'firg'), (.740, .25, 26, 'firg'), (.480, .27, 23, 'firg'), (.620, .29, 22.5, 'firg'),
 (.775, .225, 42, 'firb'), (.805, .235, 43, 'firb'), (.875, .30, 48, 'firb'), (.945, .14, 40, 'firb'), (.985, .10, 36, 'firb'), (.955, .20, 38, 'firb'), (1.03, .13, 33, 'fir'), (.06, .30, 20, 'firg'), (.17, .335, 22, 'firg')): tree(*a)
for i in range(30): tree(rng.uniform(.235, .74), rng.uniform(.15, .30), rng.uniform(19, 25), ('fir', 'firg', 'firb', 'fir', 'firg', 'firg')[i % 6])
for _ in range(120): d = rng.uniform(40, 72); u = rng.uniform(-.1, .80); tree(u, rng.uniform(.14, .30)+.10*max(0, u-.5)+(.16 if u < .24 else 0), d, ('firb', 'fir')[rng.integers(2)])
# the upper left of the canvas: a full dark fir at the frame's edge, a second beside it, and golden limbs hanging in from a nearer tree
def near(u, top, d, slim, kind, seed):
    y = Cw[0][1]+d; x = Cw[0][0]+(u-.5)*(1591/2560)/f_*d; H = Cw[0][2]+d*math.tan(pit+math.atan((.5-top)/f_))-float(ground(x, y)); p = pl.fir(seed, H, slim, 1.7, .0, .01, .16, .8, fat=1.15); put(mesh('near fir', p[0], p[1], p[2], p[3], [M['bark'], M[kind]]), x, y, 1., tilt=.012); print('near', round(H, 1), len(p[1]), flush=True)
near(.012, .125, 13.4, .43, 'fir', 901); near(.115, .235, 14.8, .40, 'firg', 902)
def at_canvas(u, top, d): return (Cw[0][0]+(u-.5)*(1591/2560)/f_*d, Cw[0][1]+d, Cw[0][2]+d*math.tan(pit+math.atan((.5-top)/f_)))
rb = np.random.default_rng(12); it = []
for v0, u1, v1, fu in ((-.01, .060, .030, .8), (.018, .125, .062, .8), (.045, .150, .092, .9), (.070, .175, .078, 1.), (.092, .165, .118, .8), (.112, .120, .132, .7), (.118, .205, .152, .8), (.140, .170, .176, .5)):
    d0 = rb.uniform(7.6, 8.8); it.append((at_canvas(-.10, v0, d0+.3), at_canvas(u1*.92, v1, d0-rb.uniform(0, .5)), fu))
p = pl.boughs(7, it); link(bpy.data.objects.new('boughs', mesh('boughs', p[0], p[1], p[2], p[3], [M['stem'], M['golden']]))); print('boughs', len(p[1]), flush=True)
YG = [mesh(f'young{i}', p[0], p[1], p[2], p[3], [M['bark'], M['firg' if i % 2 else 'fir']]) for i, p in enumerate(pl.fir(800+i, h_, .165, 1.05, .0, .02, .13, .8) for i, h_ in enumerate((1.3, 1.9, 2.6, 3.4, 4.4, 2.2)))]
for _ in range(95):
    y = rng.uniform(14.5, 25); x = rng.uniform(-9, 9)
    if E(x, y) > .5: put(YG[rng.integers(6)], x, y, rng.uniform(.85, 1.15), tilt=.03)
# ---- light
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = K['sun']; sun.data.color = K['sc']; sun.data.angle = math.radians(.9); el = math.radians(max(K['el'], 26)); lit = Vector((way.x, way.y, 0)).normalized()*math.cos(el)+Vector((0, 0, math.sin(el))); sun.rotation_euler = lit.to_track_quat('Z', 'Y').to_euler(); link(sun)
w = S_.world = bpy.data.worlds.new('sky'); k = N(w.node_tree); w.node_tree.nodes.clear(); view = k.v('SCALE', k.n('ShaderNodeNewGeometry', 'Incoming'), -1.); env = k.n('ShaderNodeTexEnvironment', None); env.image = bpy.data.images.load(os.path.join(HERE, K['hdr'])); ro = k.n('ShaderNodeVectorRotate', 0, {'Vector': view, 'Angle': math.radians(K['rot'])}, rotation_type='Z_AXIS'); w.node_tree.links.new(ro, env.inputs[0])
hd = k.n('ShaderNodeVectorMath', 'Vector', {0: env.outputs[0], 1: (lambda q_: k.xyz(q_, q_, q_))(k.m('SUBTRACT', 6., k.m('MULTIPLY', k.n('ShaderNodeLightPath', 'Is Glossy Ray'), 4.6)))}, operation='MINIMUM'); w.node_tree.links.new(k.n('ShaderNodeMixShader', 0, {0: k.n('ShaderNodeLightPath', 'Is Camera Ray'), 1: k.n('ShaderNodeBackground', 0, {0: hd, 1: K['sky']}), 2: k.n('ShaderNodeBackground', 0, {0: fogcolor(k, view), 1: 1.})}), k.n('ShaderNodeOutputWorld', None).inputs[0])
loc, at, fov, foc = CAMS[A.cam]; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(c); S_.camera = c; c.location = loc; c.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(fov); c.data.clip_start = .02
if foc: c.data.dof.use_dof = True; c.data.dof.focus_distance = foc; c.data.dof.aperture_fstop = 4.
r = S_.render; r.engine = 'CYCLES'; q = S_.cycles; q.samples = A.spp; q.use_light_tree = False; [setattr(m_.cycles, 'emission_sampling', 'NONE') for m_ in bpy.data.materials]; q.use_adaptive_sampling = True; q.adaptive_threshold = .03; q.use_denoising = True; q.max_bounces = 6 if not A.film else 4; q.diffuse_bounces = 3 if not A.film else 2; q.glossy_bounces = 2; q.transmission_bounces = 3; q.transparent_max_bounces = 12; q.sample_clamp_indirect = 3; q.caustics_reflective = q.caustics_refractive = False
r.use_motion_blur = True
if A.crop: r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = A.crop[0], A.crop[2], 1-A.crop[3], 1-A.crop[1]
r.motion_blur_shutter = .5; r.fps = 30; r.resolution_y = A.h; r.resolution_x = round(A.h*(1.35 if A.cam == 'bank' else 1591/2560)/2)*2; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95; r.filepath = os.path.abspath(A.out)
if False:
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); sp = world_to_camera_view(S_, c, c.location+way*1000); g = bpy.data.node_groups.new('Beams', 'CompositorNodeTree'); S_.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); rl = g.nodes.new('CompositorNodeRLayers'); gl = g.nodes.new('CompositorNodeGlare'); ou = g.nodes.new('NodeGroupOutput'); gl.inputs['Type'].default_value = 'Sun Beams'
    for a_, v_ in dict(Threshold=2.2, Strength=.16, Maximum=6., Size=.5).items(): gl.inputs[a_].default_value = v_
    gl.inputs['Sun Position'].default_value = (sp.x, sp.y); g.links.new(rl.outputs[0], gl.inputs[0]); g.links.new(gl.outputs[0], ou.inputs[0])
S_.view_settings.view_transform = 'AgX'; S_.view_settings.look = 'AgX - Medium High Contrast'; S_.view_settings.exposure = K['ev']; print('objects', len(bpy.data.objects), flush=True)
if A.blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend), compress=True); sys.exit()
creatures(7.)
if not A.film: bpy.ops.render.render(write_still=True); sys.exit()
# ==== the film: light comes down the valley with the water, and what the stream passes is made glad (Psalm 46:4)
FPS_, LEN_ = 24, 13.; DUP = 5
ez = lambda a, b, t: (lambda x: x*x*x*(x*(6*x-15)+10))(min(1., max(0., (t-a)/(b-a))))
CK = [(0., (.42, 7.35, 1.92), (.12, 11.2, 1.72), 42.), (.5, (.36, 3.1, 1.95), (.10, 11.2, 1.62), 45.), (1., Cw[0], Cw[1], Cw[2])]
VERSE = ((.15, -1.1, 2.18), (.05, 11, .74), 52.)     # settles a little lower, leaving still water for the words
def camera(t):
    q = .035*min(t/2.2, 1)*0+ez(.9, 8.6, t); a, b, c0 = CK; lp = lambda p, r, s_: tuple((1-q)**2*u+2*q*(1-q)*(2*v-.5*u-.5*w_)+q*q*w_ for u, v, w_ in zip(p, r, s_)); e = ez(8.0, 10.6, t); fin_ = lambda p, r: tuple(u+(v-u)*e for u, v in zip(p, r)); return fin_(lp(a[1], b[1], c0[1]), VERSE[0]), fin_(lp(a[2], b[2], c0[2]), VERSE[1]), (a[3]+(c0[3]-a[3])*q)*(1-e)+VERSE[2]*e
front = lambda t: 27.-14.4*ez(-.8, 2.6, t)-17.4*ez(1.9, 8.4, t)      # how far down the stream the light has come
gm = bpy.data.materials.new('shade'); gm.node_tree.nodes.clear(); k = N(gm.node_tree); P_ = k.n('ShaderNodeNewGeometry', 'Position'); GZ = 34.; sx, sy = lit.x/lit.z, lit.y/lit.z; ps = k.sep(P_); fv = gm.node_tree.nodes.new('ShaderNodeValue'); wob = k.noise(P_, .22, 3.); yg = k.m('ADD', k.m('SUBTRACT', ps[1], GZ*sy-1.*sy), k.m('MULTIPLY', k.m('SUBTRACT', wob, .5), 5.)); op = k.ramp(k.m('SUBTRACT', yg, fv.outputs[0]), -1.6, 1.8, .012, 1.)
gm.node_tree.links.new(k.n('ShaderNodeBsdfTransparent', 0, {0: k.xyz(op, op, op)}), k.n('ShaderNodeOutputMaterial', None).inputs[0]); go = link(bpy.data.objects.new('shade', mesh('shade', [(-60, -30, GZ), (90, -30, GZ), (90, 120, GZ), (-60, 120, GZ)], [(0, 1, 2, 3)], mats=[gm]))); go.visible_camera = go.visible_diffuse = go.visible_glossy = go.visible_transmission = False
amps = dict(sedge=.085, dry=.09, fern=.055, broad=.045, low=.040, tall=.032, greyw=.034, rhodo=.022, young=.010, fir=.0045, near=.006); SW = [(o, next((v for q_, v in amps.items() if o.data.name.startswith(q_)), 0.)) for o in SWAY]; SW = [q_ for q_ in SW if q_[1]]; sp_ = np.array([o.location for o, _ in SW]); se_ = np.array([o.rotation_euler for o, _ in SW]); sa_ = np.array([a for _, a in SW]); sr_ = np.random.default_rng(3).uniform(0, 6.28, len(SW)); near_s = np.array([math.exp(-(max(0., E(float(p[0]), float(p[1])))/1.6)**2) for p in sp_])
dim = next(n for n in S_.world.node_tree.nodes if n.type == 'BACKGROUND' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type == 'VECT_MATH').inputs[1]
def pose(f):
    t = f/FPS_; a, b, fo_ = camera(t); c.location = a; c.rotation_euler = (Vector(b)-Vector(a)).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(fo_); fr_ = front(t); fv.outputs[0].default_value = fr_; dim.default_value = K['sky']*(.62+.38*ez(.4, 7.6, t))
    for v in TIMES: v.outputs[0].default_value = 3+t
    x, y = sp_[:, 0], sp_[:, 1]; gust = .5+.5*np.sin(t*1.25-x*.42+y*.20); since = y-fr_; glad = near_s*np.exp(-np.clip(since, 0, 99)/3.5)*np.clip((since+1)/1.5, 0, 1); am = sa_*(.45+.55*gust+2.4*glad); w1 = np.sin(t*4.2*(.8+.4*np.sin(sr_)**2)+sr_-x*.8); wx_ = am*(.55*gust+.75*w1); wy_ = am*.5*np.sin(t*3.3+sr_*1.7)
    cz, sz = np.cos(se_[:, 2]), np.sin(se_[:, 2]); rx = wy_*cz-wx_*0+(-wx_*0); tx, ty = wy_, -wx_      # lean toward -x with the wind, in each plant's own spun frame
    ex = se_[:, 0]+tx*cz+ty*sz; ey = se_[:, 1]-tx*sz+ty*cz
    for i, (o, _) in enumerate(SW): o.rotation_euler = (float(ex[i]), float(ey[i]), float(se_[i, 2]))
    creatures(t); fp_ = os.path.join(HERE, 'foam', f'{f:04d}.png'); FOAM.filepath = fp_; FOAM.reload(); swell(fp_)
    d = np.load(os.path.join(HERE, 'drops', f'{f:04d}.npz')); pour(pc, *cloud(d['P'], d['V'].astype(np.float32), d['F'].astype(np.float32), d['S'], d['I']))
r.fps = FPS_; r.use_persistent_data = True; c.data.dof.use_dof = False; os.makedirs(A.out, exist_ok=True)
import time
if A.gpu:
    pf = bpy.context.preferences.addons['cycles'].preferences; found = None
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try: pf.compute_device_type = kind
        except TypeError: continue
        pf.refresh_devices()
        if any(d_.type == kind for d_ in pf.devices):
            for d_ in pf.devices: d_.use = d_.type == kind
            found = kind; print('GPU', kind, [d_.name for d_ in pf.devices if d_.use], flush=True); break
    if not found: print('NO GPU FOUND: stopping, this would take days on the processor', flush=True); sys.stdout.flush(); os._exit(3)
    q.device = 'GPU'; q.adaptive_threshold = .012
if A.png: r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.image_settings.compression = 25
for f in A.film if len(A.film) != 3 or A.film[2] >= 0 else range(A.film[0], A.film[1], -A.film[2]):
    p = os.path.join(os.path.abspath(A.out), f'{f:05d}.png' if A.png else f'f_{f:04d}.jpg')
    if os.path.exists(p): continue
    t0 = time.time(); pose(f); t1 = time.time(); r.filepath = p[:-4]+'.part'+p[-4:]; bpy.ops.render.render(write_still=True); os.replace(r.filepath, p); dt_ = time.time()-t0; left = sum(not os.path.exists(os.path.join(os.path.abspath(A.out), f'{j:05d}.png')) for j in range(432)) if A.gpu else 0; print('frame', f, round(t1-t0, 1), round(dt_, 1), 's', f'| {left} left, about {left*dt_/3600:.1f} h' if A.gpu else '', flush=True)
