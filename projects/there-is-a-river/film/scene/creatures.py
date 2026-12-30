"""The two small lives in the stream. Each is rebuilt from a pose, so they move by themselves. Metres; +x is forward, z up."""
import numpy as np
nrm = lambda a: a/(np.linalg.norm(a, axis=-1, keepdims=True)+1e-9); Z = np.array([0, 0, 1.])
class Build:
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def add(s, v, f, c): v = np.asarray(v, float); s.V.append(v); s.F.append(np.asarray(f)+s.n); s.C.append(np.broadcast_to(np.asarray(c, float), (len(v), 3))); s.n += len(v)
    def loft(s, p, ry, rz, col, m=14, up=Z, power=1.):
        """tube with an oval section: ry sideways, rz upward"""
        p = np.asarray(p, float); n = len(p); t = nrm(np.gradient(p, axis=0)); w = nrm(np.cross(np.broadcast_to(up, t.shape), t)); u = np.cross(t, w); a = np.linspace(0, 2*np.pi, m, endpoint=False); c, d = np.cos(a), np.sin(a); c, d = np.sign(c)*abs(c)**power, np.sign(d)*abs(d)**power
        ry, rz = (np.broadcast_to(np.asarray(q, float), n)[:, None, None] for q in (ry, rz)); v = p[:, None]+ry*c[None, :, None]*w[:, None]+rz*d[None, :, None]*u[:, None]; i = np.arange(n*m).reshape(n, m); f = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4)
        col = np.asarray(col, float); col = np.repeat(col[:, None], m, 1).reshape(-1, 3) if col.ndim == 2 else col; s.add(v.reshape(-1, 3), f, col); return a
    def plate(s, a, b, wa, wb, col, th=.0012, k=7, up=Z):
        """a thin rounded blade from a to b"""
        t = np.linspace(0, 1, k); p = np.asarray(a)+(np.asarray(b)-np.asarray(a))*t[:, None]; r = (wa+(wb-wa)*np.sin(t*1.9)/np.sin(1.9))*np.sqrt(np.clip(1-((t-.45)/.56)**6, .02, 1)); s.loft(p, r, th, col, 10, up)
    def out(s): return np.concatenate(s.V), np.concatenate(s.F), np.concatenate(s.C)
def crawdad(t, L=.105):
    """body length L without claws. t in seconds: it feels about with its antennae, lifts a claw, shifts its weight"""
    B = Build(); red, dark, tip, pale = np.array([.26, .062, .026]), np.array([.105, .032, .020]), np.array([.62, .17, .045]), np.array([.42, .20, .10]); k = L; breathe = .0012*np.sin(t*2.1); H = .021+breathe
    x = np.linspace(-.02, .55, 18); q = np.clip((x+.02)/.57, 0, 1); w = .135*np.sin(np.clip(q*1.3+.85, 0, 1.55))**.8*(1-.93*np.clip((q-.62)/.38, 0, 1)**1.5); col = red*(1-.45*np.exp(-((q-.42)/.035)**2))[:, None]+dark*.25*np.sin(q*40)[:, None]*.4
    B.loft(np.stack([x*k, 0*x, H+.045*k*np.sin(q*2.6)], 1), w*k, w*k*.80*(1-.30*q), np.clip(col, .01, 1), 18)
    z0 = H; px = 0.     # tail: six overlapping rings, curling down
    for i in range(6):
        a, b = -.02-.066*i, -.02-.066*(i+1)-.018; r = .118-.0085*i; xs = np.linspace(a, b, 6); z = H+(.012-.010*(i/5)**1.6*2.2)*k*2-.0; B.loft(np.stack([xs*k, 0*xs, np.full(6, z)-np.linspace(0, .004, 6)*k*4*(i/5)], 1), r*k*np.array([.90, 1, 1.02, 1.0, .96, .80]), r*k*.70*np.array([.90, 1, 1.02, 1.0, .96, .80]), np.stack([red*.95, red, red*1.05, red*.9, dark*1.3, dark]), 16)
    tz = H-.010*k; fan = .06*np.sin(t*.9)
    for a, l in ((0, .15), (.45+fan, .155), (-.45-fan, .155), (.88+fan, .14), (-.88-fan, .14)): d = np.array([-np.cos(a), np.sin(a), -.18]); p0 = np.array([-.41*k, .03*k*np.sign(a), tz]); B.plate(p0, p0+d*l*k, .030*k, .062*k, red*.9 if abs(a) < .1 else red*1.05, .006*k)
    for sg in (-1, 1):
        for i in range(4):      # walking legs: hip, knee, foot on the stone
            hx = (.30-.085*i)*k; sw = .02*k*np.sin(t*1.3+i*1.7+sg); a = np.radians(62-38*i); hip = np.array([hx, sg*.10*k, H*.85]); knee = hip+np.array([np.cos(a)*.10, sg*.17, 0])*k+Z*(.055*k+sw*.5); foot = np.array([hx+np.cos(a)*.26*k+sw, sg*.40*k, .001]); s_ = np.linspace(0, 1, 9)[:, None]; p = (1-s_)**2*hip+2*s_*(1-s_)*(knee*1.35-.175*(hip+foot))+s_**2*foot; B.loft(p, np.linspace(.017, .005, 9)*k, np.linspace(.017, .005, 9)*k, np.linspace(red, pale, 9), 7)
        up = (.5+.5*np.sin(t*.85+(0 if sg > 0 else 2.2)))**2; open_ = .10+.30*(.5+.5*np.sin(t*1.25+sg)); sh = np.array([.40*k, sg*.10*k, H]); el = sh+np.array([.17, sg*.22, .06+.10*up])*k; wr = el+np.array([.23, -sg*.02, .02+.14*up])*k     # claws
        s_ = np.linspace(0, 1, 8)[:, None]; B.loft(sh+(el-sh)*s_, np.linspace(.028, .042, 8)*k, np.linspace(.028, .042, 8)*k, np.linspace(red, red*1.1, 8), 10); B.loft(el+(wr-el)*s_, np.array([.034, .046, .052, .054, .052, .046, .038, .030])*k, np.array([.034, .046, .052, .054, .052, .046, .038, .030])*k, np.linspace(red, tip*.8, 8), 10)
        d = nrm(np.array([1., -sg*.22, .10+.35*up])); sd = nrm(np.cross(Z, d)); palm = wr+d*.17*k; s_ = np.linspace(0, 1, 9)[:, None]; B.loft(wr+(palm-wr)*s_, np.array([.030, .058, .078, .090, .096, .098, .097, .092, .080])*k, np.array([.026, .044, .054, .060, .062, .062, .060, .055, .048])*k, np.linspace(red*1.1, tip, 9), 14)
        for q_, ang in ((1, .10), (-1, -open_)):
            r0 = palm-d*.02*k+sd*sg*q_*.045*k; e = nrm(d+sd*sg*q_*(abs(ang)*.9 if q_ < 0 else .12)); l = (.23 if q_ > 0 else .21)*k; s1 = np.linspace(0, 1, 9)[:, None]; p = r0+e*l*s1-sd*sg*q_*.045*k*s1**2; B.loft(p, np.linspace(.044, .006, 9)*k, np.linspace(.040, .006, 9)*k, np.concatenate([np.linspace(tip, tip*1.2, 6), np.linspace(tip*1.2, pale*1.6, 3)]), 10)
        a0 = np.array([.50*k, sg*.035*k, H+.045*k]); s_ = np.linspace(0, 1, 22); yaw = sg*(.55+.35*np.sin(t*1.1+sg*.9)); pit = .55+.20*np.sin(t*1.7+sg*2); p = a0+np.stack([np.cos(yaw+sg*s_*.7)*s_, np.sin(yaw+sg*s_*.7)*s_, pit*s_-.62*s_**2], 1)*.95*k; B.loft(p, np.linspace(.0085, .0022, 22)*k, np.linspace(.0085, .0022, 22)*k, np.linspace(red, tip, 22), 5)
        for o in (.10, .32): p = a0+np.stack([s_*np.cos(sg*o), s_*np.sin(sg*o), .35*s_-.2*s_**2+.06*np.sin(t*3+s_*3+o*9)*s_], 1)*.24*k; B.loft(p, np.linspace(.006, .002, 22)*k, np.linspace(.006, .002, 22)*k, red, 5)
        e0 = np.array([.47*k, sg*.060*k, H+.062*k]); a_ = np.linspace(0, np.pi, 7); B.loft(e0+np.stack([-np.cos(a_)*.021*k, 0*a_, 0*a_], 1), np.sin(a_)*.021*k+1e-5, np.sin(a_)*.021*k+1e-5, (.006, .005, .005), 9)
    return B.out()
def trout(t, L=.30, beat=1.35):
    """a small trout, tail sweeping slowly"""
    B = Build(); n = 46; s = np.linspace(0, 1, n); amp = (.012+.085*np.clip(s-.18, 0, 1)**1.5*1.6)*L; yy = amp*np.sin(2*np.pi*(s*.95-t*beat)); x = -s*L; prof = np.interp(s, [0, .03, .10, .22, .38, .55, .72, .86, .93, 1], [.012, .045, .080, .108, .116, .100, .068, .040, .034, .030])*L; wid = np.interp(s, [0, .03, .10, .22, .38, .6, .8, .93, 1], [.012, .034, .052, .062, .062, .046, .024, .010, .004])*L; m = 22
    p = np.stack([x, yy, 0*x], 1); a = np.linspace(0, 2*np.pi, m, endpoint=False); up = np.sin(a); rng = np.random.default_rng(5); back, side, belly, rose = np.array([.030, .028, .012]), np.array([.17, .125, .050]), np.array([.55, .42, .24]), np.array([.40, .12, .06]); C = np.where(up[None, :, None] > .25, back+(side-back)*np.clip((1-up[None, :, None])/.75, 0, 1), side+(belly-side)*np.clip((.25-up[None, :, None])/.8, 0, 1)); C = np.broadcast_to(C, (n, m, 3)).copy(); band = np.exp(-((up-.08)/.16)**2)[None, :, None]*np.clip(s*3, 0, .55)[:, None, None]; C = C*(1-band)+rose*band
    sp = (rng.random((n, m)) < .17) & (up[None] > .05); C[sp] = (.016, .014, .010); before = B.n; B.loft(p, wid, prof, (0, 0, 0), m); B.C[-1] = C.reshape(-1, 3)
    at = lambda q: np.array([np.interp(q, s, x), np.interp(q, s, yy), 0]); top = lambda q: np.interp(q, s, prof)
    def fin(rows, col):      # rows of points, sheet
        v = np.array(rows, float); h, w = v.shape[:2]; i = np.arange(h*w).reshape(h, w); B.add(v.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), col)
    q = np.linspace(.40, .55, 9); fin([[at(k)+Z*(top(k)*.9+h*.075*L*np.sin((k-.38)/.19*2.2)**.6)-np.array([h*.035*L, 0, 0]) for k in q] for h in (0, .5, 1)], (.13, .12, .05)); q = np.linspace(.68, .77, 6); fin([[at(k)-Z*(top(k)*.9+h*.055*L)-np.array([h*.04*L, 0, 0]) for k in q] for h in (0, .5, 1)], (.34, .20, .09))
    tl = yy[-1]+np.outer(np.linspace(0, 1, 7), np.ones(9))*.13*L*np.cos(2*np.pi*(.98-t*beat))*-.75; h = np.linspace(-1, 1, 9); u = np.linspace(0, 1, 7); fin([[(-L-u_*(.11+.05*abs(h_)**1.5)*L, tl[i, j], h_*(.030+.105*u_**.8)*L) for j, h_ in enumerate(h)] for i, u_ in enumerate(u)], (.16, .13, .06))
    for sg in (-1, 1): b = at(.24)+np.array([0, sg*.055*L, -.045*L]); w_ = .5+.25*np.sin(t*2.3+sg); fin([[b+np.array([-(j*.018+i*.045)*L, sg*(i*.05)*L*w_, -(i*.028+j*.004)*L]) for j in range(4)] for i in range(4)], (.38, .23, .10))
    for sg in (-1, 1): e = np.array([-.075*L, np.interp(.075, s, yy)+sg*.040*L, .020*L]); a_ = np.linspace(0, np.pi, 6); B.loft(e+np.stack([-np.cos(a_)*.013*L, 0*a_, 0*a_], 1), np.sin(a_)*.013*L+1e-6, np.sin(a_)*.013*L+1e-6, (.01, .008, .006), 8)
    return B.out()
if __name__ == '__main__':
    import bpy, math, sys
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    for nm, (v, f, c), loc in (('c', crawdad(1.2), (0, 0, 0)), ('t', trout(.3), (.16, .25, .06))):
        me = bpy.data.meshes.new(nm); me.from_pydata(v.tolist(), [], f.tolist()); [setattr(p, 'use_smooth', True) for p in me.polygons]; at = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); m = bpy.data.materials.new(nm); b = m.node_tree.nodes['Principled BSDF']; an = m.node_tree.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'col'; m.node_tree.links.new(an.outputs[0], b.inputs[0]); b.inputs['Roughness'].default_value = .32; me.materials.append(m); o = bpy.data.objects.new(nm, me); o.location = loc; S.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=3); l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.6, .4, 0); S.collection.objects.link(lo); S.world = bpy.data.worlds.new('w'); S.world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .7, 1)
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(c); c.location = (.42, -.30, .30); c.rotation_euler = (Vector((.03, .07, .02))-c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 50; S.camera = c; r = S.render; r.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 900, 640; r.image_settings.file_format = 'JPEG'; r.filepath = '//test.jpg'; bpy.ops.render.render(write_still=True)
