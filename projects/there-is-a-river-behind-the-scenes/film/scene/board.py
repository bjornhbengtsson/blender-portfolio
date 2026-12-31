"""River making-of, storyboard frames.   python board.py [numbers]   ->  raw/NN.png, track.json"""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from load import load; import where
only = [int(a) for a in sys.argv[1:]]; BT = where.CACHE
HH = int(os.environ.get('H', 960)); SPP = int(os.environ.get('SPP', 24))
G = load(HH); import bpy, numpy as np, cv2
from mathutils import Vector, noise as mn
from bpy_extras.object_utils import world_to_camera_view
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
S = bpy.context.scene; r = S.render; cam = S.camera; sim, M, N, D = G['sim'], G['M'], G['N'], G['D']; ground = sim.ground; sm = sim.sm; ob = bpy.data.objects
r.resolution_x, r.resolution_y = HH*9//16, HH; r.image_settings.file_format = 'PNG'; S.cycles.samples = SPP; S.cycles.use_denoising = True; r.use_persistent_data = False; cam.data.dof.use_dof = False
EYE, AIM, FV = G['Cw'][:3]; FV2 = math.degrees(2*math.atan(math.tan(math.radians(FV/2))*1920/1738))      # the film's picture sits whole in the middle of the taller frame
# ---- fog that can be let out of the scene when the lens leaves the painter's place
fg = bpy.data.node_groups['Fog']; mx = next(n for n in fg.nodes if n.type == 'MIX_SHADER'); FOGV = fg.nodes.new('ShaderNodeValue'); mu = fg.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; fg.links.new(mx.inputs[0].links[0].from_socket, mu.inputs[0]); fg.links.new(FOGV.outputs[0], mu.inputs[1]); fg.links.new(mu.outputs[0], mx.inputs[0]); FOGV.outputs[0].default_value = 1
def mat(name, fn): return G['material'](name, fn, fog=False)
def clay(k):
    P = k.n('ShaderNodeNewGeometry', 'Position'); n = k.noise(P, 9., 5.); return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': k.mix(k.ramp(n, .3, .7), (.40, .33, .26), (.56, .47, .38)), 'Roughness': .85, 'Normal': k.n('ShaderNodeBump', 0, {'Strength': .25, 'Distance': .01, 'Height': k.noise(P, 60., 4.)})})
def strata(k):
    P = k.n('ShaderNodeNewGeometry', 'Position'); z = k.sep(P)[2]; w = k.noise(k.v('MULTIPLY', P, (.35, .35, .5)), 1., 4.); q = k.xyz(0., 0., k.m('ADD', k.m('MULTIPLY', z, 2.6), k.m('MULTIPLY', w, 1.6))); a = k.noise(q, 1., 3.); g_ = k.noise(P, 16., 7., rough=.65)
    c = k.mix(k.ramp(a, .35, .65), (.13, .080, .048), (.36, .245, .150)); c = k.mix(k.m('MULTIPLY', k.ramp(g_, .56, .66), .6), c, (.33, .27, .21)); return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': c, 'Roughness': .92, 'Normal': k.n('ShaderNodeBump', 0, {'Strength': 1., 'Distance': .06, 'Height': k.m('ADD', g_, k.m('MULTIPLY', a, .8))})})
def bare(k):
    P = k.n('ShaderNodeNewGeometry', 'Position'); n = k.noise(P, 1.6, 7., rough=.6); f = k.noise(P, 30., 5., rough=.7); c = k.mix(k.ramp(n, .3, .7), (.15, .095, .058), (.27, .185, .118)); return k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': c, 'Roughness': .9, 'Normal': k.n('ShaderNodeBump', 0, {'Strength': .8, 'Distance': .05, 'Height': k.m('ADD', n, k.m('MULTIPLY', f, .3))})})
def cutwater(k): return k.n('ShaderNodeMixShader', 0, {0: .55, 1: k.n('ShaderNodeBsdfTransparent', 0, {0: (.55, .78, .84)}), 2: k.n('ShaderNodeBsdfPrincipled', 0, {'Base Color': (.05, .17, .24), 'Roughness': .12})})
def speed(k):      # the raw simulation: every drop coloured by how fast it is going
    v = k.attr('spd'); c = k.mix(k.ramp(v, .15, 1.3), (.015, .10, .42), (.10, .62, .95)); c = k.mix(k.ramp(v, 1.3, 3.4), c, (1., .93, .78)); return k.n('ShaderNodeEmission', 0, {0: c, 1: k.ramp(v, .1, 3., .5, 2.6)})
CLAY, STRATA, BARE, CUTW, SPEED = (mat(n, f) for n, f in (('clay', clay), ('strata', strata), ('bare', bare), ('cutwater', cutwater), ('speed', speed)))
for m_ in (SPEED,): m_.cycles.emission_sampling = 'NONE'
# ---- the island: the world cut to what the painter's view needs
YK = [.3, 4., 8., 12., 18., 26., 36.]; LK = [-2.5, -5.0, -6.6, -7.4, -8.4, -8.8, -8.6]; RK_ = [4.6, 5.6, 6.8, 7.8, 9.0, 9.6, 9.6]
wob = lambda y, p: .22*math.sin(y*1.1+p)+.10*math.sin(y*2.9+2*p)+.05*math.sin(y*7.3+p)
Lx = lambda y: np.interp(y, YK, LK)+np.vectorize(wob)(y, 1.); Rx = lambda y: np.interp(y, YK, RK_)+np.vectorize(wob)(y, 4.)
Y0, Y1 = .3, 36.
def inside(x, y, pad=.15): return Y0+pad < y < Y1-pad and Lx(y)+pad < x < Rx(y)-pad
def island():
    ys = np.concatenate([np.linspace(Y0, 14, 560), np.linspace(14, Y1, 260)[1:]]); u = np.linspace(0, 1, 420); L, R_ = Lx(ys), Rx(ys); X = L[:, None]+(R_-L)[:, None]*u; Y = np.repeat(ys[:, None], len(u), 1); fr = np.vectorize(wob)(X[0]*1.3, 2.)*.7
    Y = Y+fr*np.clip(1-(Y-Y0)/1.2, 0, 1)-fr*np.clip(1-(Y1-Y)/1.5, 0, 1); Z = ground(X, Y); xl, xr = sim.xl(Y), sim.xr(Y); land = sm(0, .3, np.maximum(xl-X, X-xr)); grav = (1-land)*sm(10.3, 9.8, Y)*(1+1.1*np.exp(-((X-.45)/1.1)**4-((Y-4.72)/.46)**4)); ny, nx = X.shape
    G['link'](ob.new('island', G['mesh']('island', np.stack([X, Y, Z], -1).reshape(-1, 3), G['grid'](nx, ny), mats=[M['soil']], smooth=True, uv=dict(land=land.ravel(), gravel=grav.ravel()))))
    idx = np.arange(nx*ny).reshape(ny, nx); ring = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]]); P = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)[ring]; c = np.array([.3, 17., 0]); m = len(ring); rows = 26; V = []
    for j in range(rows):
        q = j/(rows-1); deep = -2.3-.5*math.sin(3*q); z = P[:, 2]*(1-q)+deep*q; inn = .10*q+.10*q**4; w = np.array([mn.noise(Vector((p[0]*.8, p[1]*.8, zz*1.7))) for p, zz in zip(P, z)])*.17*min(1, q*6); d = P[:, :2]-c[:2]; n_ = d/np.linalg.norm(d, axis=1)[:, None]; V.append(np.c_[P[:, :2]-n_*(inn*1.6-w)[:, None], z])
    V = np.concatenate(V); i = np.arange(m); F = np.concatenate([np.stack([j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i], 1) for j in range(rows-1)]); G['link'](ob.new('strata', G['mesh']('strata', V, F, mats=[STRATA], smooth=True)))
    lvl = ob['water near'].data.vertices[0].co.z; x = np.linspace(-2.3, 4.4, 300); yf = Y0+np.vectorize(wob)(x*1.3, 2.)*.7-.004; zb = np.minimum(ground(x, yf), lvl); vv = np.concatenate([np.c_[x, yf, 0*x+lvl], np.c_[x, yf, zb]]); ok = np.flatnonzero((zb[:-1] < lvl-.005) & (zb[1:] < lvl-.005)); G['link'](ob.new('water face', G['mesh']('water face', vv, np.stack([ok, ok+1, ok+301, ok+300], 1), mats=[CUTW], smooth=True)))
    nx_, ny_ = np.linspace(-2.6, 4.5, 90), np.linspace(0, 1, 30); XX = np.repeat(nx_[None], 30, 0); f0 = Y0+np.vectorize(wob)(nx_*1.3, 2.)*.7; YY = f0+(2.23-f0)*ny_[:, None]; G['link'](ob.new('water cut', G['mesh']('water cut', np.stack([XX, YY, 0*XX+lvl], -1).reshape(-1, 3), G['grid'](90, 30), mats=[M['water']], smooth=True, uv=dict(depth=np.full(2700, .4), speed=np.zeros(2700), foam=np.zeros(2700)))))
island()
ISL = ['island', 'strata', 'water face', 'water cut']; FULL = ['ground', 'water near']
kind = lambda o: o.name.split('.')[0].rstrip('0123456789').split('(')[0].strip()
c0, r0 = np.array(sim.logtop(-4.29)[:2]), float(sim.logtop(-4.29)[2]); an = np.linspace(0, 6.2832, 41)[:-1]; ax_ = np.array([1, sim.PLAN, -sim.TILT]); ax_ = ax_/np.linalg.norm(ax_); u_ = np.cross(ax_, [0, 0, 1.]); u_ /= np.linalg.norm(u_); w_ = np.cross(u_, ax_)
G['link'](ob.new('burl cap', G['mesh']('burl cap', np.array([[-4.285, *c0]]+[np.array([-4.285, *c0])+r0*1.03*(math.cos(a)*u_+math.sin(a)*w_) for a in an]), np.array([(0, 2*i+1, 2*i+2, (2*i+2) % 40+1) for i in range(20)]), mats=[M['splint']])))
ALL = [o for o in ob if o.type == 'MESH' and o.name not in ISL+FULL]; K = {}
for o in ALL: K.setdefault(kind(o), []).append(o); o['s'] = o.scale[0]; o['in'] = bool(inside(o.location.x, o.location.y)) if o.location.length > 0 else True
fir_near = lambda o: o.location.y < 36
PLANTS = ['broad', 'dry', 'fern', 'fir', 'greyw', 'low', 'rhodo', 'sedge', 'tall', 'young', 'near fir', 'boughs']; ROCKS = ['stone', 'pebble']; WET = ['water', 'water up', 'drops']; LOG = ['log', 'burl', 'burl cap', 'splinter', 'drift', 'ledge']
rs = np.random.default_rng(1)
for o in ALL: o['luck'] = float(rs.random())
MATS = {o.name: o.data.materials[0] for o in ALL if len(o.data.materials)}
SHAPE = {o.name: o.data for o in K['stone']}
def reset(isl):
    for o in ALL: o.hide_render = isl and not o['in']; o.scale = (o['s'],)*3
    for n in ISL: ob[n].hide_render = not isl
    for n in FULL: ob[n].hide_render = isl
    ob['island'].data.materials[0] = M['soil']; ob['log'].data.materials[0] = M['logm']; ob['ledge'].data.materials[0] = M['stone']; dg = bpy.data.node_groups['drops']; next(n for n in dg.nodes if n.bl_idname == 'GeometryNodeSetMaterial').inputs['Material'].default_value = M['drop']
    for o in K['stone']: o.data = SHAPE[o.name]
    ob['crawdad'].data.materials[0] = M['creature']; FOGV.outputs[0].default_value = 0 if isl else 1; r.film_transparent = False; ob['shade'].hide_render = False; ob['water'].data = WM; S.view_settings.exposure = G['K']['ev']
WM = ob['water'].data
def hide(kinds):
    for q in kinds:
        for o in K.get(q, []): o.hide_render = True
def grow(kinds, f):
    """f(x, y) -> 0..1; nothing shows below .02"""
    for q in kinds:
        for o in K.get(q, []):
            a = f(o.location.x, o.location.y); a = min(max(a*1.35-o['luck']*.35, 0), 1); a = a*a*(3-2*a)
            if a < .02: o.hide_render = True
            else: o.scale = (o['s']*a,)*3
FL = np.load(BT+'/flood.npz')
def flood(t):
    """the first water down the empty bed, from the film's own solver, t seconds after the pool spills"""
    i = min(int(np.searchsorted(FL['t'], t)), len(FL['t'])-1); h = FL['h'][i].astype(float); bed = FL['bed']; gx, gy = FL['gx'], FL['gy']; wet = h > .006; d, near = edt(~wet, return_indices=True); w_ = np.clip(h, 0, .25)**1.5+1e-7*(h > 1e-4); wide = gaussian_filter(w_, 3.2)+1e-12; lev = gaussian_filter(w_*(bed+h), 3.2)/wide; tight = gaussian_filter(w_, 1.3)+1e-12; mix_ = np.clip((np.hypot(*np.gradient(lev))/.03-.25)/.5, 0, 1); z = gaussian_filter(np.where(tight > 1e-9, lev*(1-mix_*.5)+gaussian_filter(w_*(bed+h), 1.3)/tight*mix_*.5, lev), .8); near_wet = gaussian_filter(wet.astype(float), 1.2); into = np.clip(edt(wet)/9., 0, 1)**.7; low = np.minimum(z, gaussian_filter(np.minimum(bed, z), 1.2)+.012); z = gaussian_filter(low+(z-low)*into, .7);      # its front edge runs along the ground
         # water lies flat and stones stand through it, instead of a film draped over each one
    X, Y = np.meshgrid(gx, gy); f = cv2.INTER_LINEAR
    ny, nx = X.shape; up = lambda a, m=cv2.INTER_CUBIC: cv2.resize(a.astype(np.float32), (2*nx-1, 2*ny-1), interpolation=m); X2, Y2 = np.meshgrid(np.linspace(gx[0], gx[-1], 2*nx-1), np.linspace(gy[0], gy[-1], 2*ny-1)); Z2 = up(z); W = up(near_wet, f); Q = G['grid'](2*nx-1, 2*ny-1); ok = (W.ravel()[Q].min(1) > .22) & (np.ptp(Z2.ravel()[Q], axis=1) < .10); sp = np.hypot(FL['vx'][i], FL['vy'][i])
    ob['water'].data = G['mesh']('flood', np.stack([X2, Y2, Z2], -1).reshape(-1, 3), Q[ok], mats=[M['water']], smooth=True, uv=dict(depth=up(np.maximum(z-bed, 0), f).ravel(), speed=up(np.clip(sp/2.2, 0, 1), f).ravel())); return h
def drops(f, keep=None, raw=False):
    d = np.load(f'{G["HERE"]}/drops/{f:04d}.npz'); P, V, F, Sz, I = d['P'], d['V'].astype(np.float32), d['F'].astype(np.float32), d['S'], d['I']
    if raw: q = (P, V, np.clip(Sz*1.1, .003, .008))
    else: q = G['cloud'](P, V, F, Sz, I)
    if keep is not None: j = keep(q[0]); q = tuple(a[j] for a in q)
    G['pour'](ob['drops'].data, *q); ob['drops'].data.attributes.new('spd', 'FLOAT', 'POINT').data.foreach_set('value', np.linalg.norm(q[1], axis=1).astype(np.float32))
def foam(f):
    fp = f'{G["HERE"]}/foam/{f:04d}.png' if f is not None else BT+'/blank.png'; G['FOAM'].filepath = fp; G['FOAM'].reload()
    if ob['water'].data == WM: G['swell'](fp)
im = cv2.imread(G['HERE']+'/foam/0100.png'); im[..., 2] = 0; cv2.imwrite(BT+'/blank.png', im)
def light(fr, sky=1.): G['fv'].outputs[0].default_value = fr; G['dim'].default_value = G['K']['sky']*sky
def look(p, at, fov): cam.location = p; cam.rotation_euler = (Vector(at)-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov)
def speedy(): dg = bpy.data.node_groups['drops']; next(n for n in dg.nodes if n.bl_idname == 'GeometryNodeSetMaterial').inputs['Material'].default_value = SPEED
def stones(stage):
    """stage(o) -> 0 round clay, 1 cut by planes, 2 weathered, 3 the film's stone"""
    pl = G['pl']; C_ = {}
    for o in K['stone']:
        s = stage(o)
        if s >= 3: continue
        me = SHAPE[o.name]; v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); ext = np.ptp(v, axis=0)/2; mid = (v.max(0)+v.min(0))/2; sd = int(o['luck']*8); key = (s, sd)
        if key not in C_: C_[key] = pl.rock(100+sd, 44, (0, 14, 14)[s], (0., 0., .035)[s], 1.)
        q = C_[key]; w = q[0]/np.abs(q[0]).max(0)*ext*(.92 if s == 0 else 1)+mid; o.data = G['mesh']('st', w, q[1], mats=[CLAY], smooth=s != 1)
def canvas(d=1.7):
    f, u = (Vector(AIM)-Vector(EYE)).normalized(), Vector((0, 0, 1)); s_ = f.cross(u).normalized(); u = s_.cross(f); hh = d*math.tan(math.radians(FV/2)); hw = hh*1080/1738; c = Vector(EYE)+f*d; bpy.context.view_layer.update()
    return [[q.x, 1-q.y, q.z] for q in (world_to_camera_view(S, cam, c+s_*a*hw+u*b*hh) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1)))]
BAREALL = PLANTS+WET+['crawdad', 'trout']
def empty(): reset(True); hide(BAREALL); ob['water face'].hide_render = ob['water cut'].hide_render = True; ob['island'].data.materials[0] = BARE
def f_dry(): reset(False); hide(WET+['crawdad', 'trout']); flood(0.); ob['water'].hide_render = False; light(17, .5); S.view_settings.exposure = .9; look((.62, 6.0, .92), (.42, 9.4, .74), 50); G['FOAM'].filepath = BT+'/blank.png'; G['FOAM'].reload()
def f_first():
    f_dry(); h = flood(5.1); foam(None); light(15, .62); ob['drops'].hide_render = False; ix = lambda P: h[np.clip(((P[:, 1]-FL['gy'][0])/.03).astype(int), 0, h.shape[0]-1), np.clip(((P[:, 0]-FL['gx'][0])/.03).astype(int), 0, h.shape[1]-1)]
    drops(60, lambda P: (P[:, 1] > 10.6) | ((ix(P) > .008) & (P[:, 1] > 7.2)))
def f_eye(): reset(False); light(-4.8); foam(200); drops(200); G['creatures'](9.); look(EYE, AIM, FV2)
def world(p, at, fov, **k): reset(True); light(-9.); foam(200); drops(200); G['creatures'](9.); ob['shade'].hide_render = True; hide(['boughs']); look(p, at, fov)
def f_leave(): world((.15, -5.6, 4.1), (.2, 9, 1.7), 46)
def f_isle(): world((-23., -30.5, 25.5), (1.0, 14.6, .2), 46)
def f_side(): world((23., -21.5, 10.), (2.6, 14.5, .4), 46)
def f_bare(): empty(); ob['shade'].hide_render = True; light(-9.); hide(ROCKS+LOG); look((-23., -30.5, 25.5), (1.0, 14.6, .2), 46)
H1 = ((-2.35, 3.05, .95), (-.55, 6.6, .28), 46)
def f_clay(): empty(); hide(LOG+['pebble']); stones(lambda o: 0); light(-9.); look(*H1)
def f_cut(): empty(); hide(LOG); stones(lambda o: 1 if o['luck'] < .45 else 2 if o['luck'] < .8 else 0); hide(['pebble']); light(-9.); look(*H1)
H2 = ((1.15, 7.9, 2.35), (-1.25, 10.9, 2.05), 50)
def f_log(): empty(); hide(['pebble']); ob['ledge'].data.materials[0] = CLAY; light(-9.); look(*H2)
def f_drop1(): empty(); light(34., .16); ob['drops'].hide_render = False; drops(12, lambda P: (P[:, 1] > 10.5) & (np.random.default_rng(2).random(len(P)) < .22), raw=True); speedy(); r.film_transparent = True; look((1.25, 9.1, 1.30), (.15, 11.3, 1.72), 46)
def f_drops(): empty(); light(34., .13); ob['drops'].hide_render = False; drops(200, lambda P: P[:, 1] > .6, raw=True); speedy(); r.film_transparent = True; look((.75, 1.9, 3.0), (.45, 8.4, .75), 52)
H3 = ((.95, 4.1, 1.25), (.42, 8.6, .92), 52)
def f_glass(): empty(); light(-9.); ob['water'].hide_render = False; ob['water up'].hide_render = False; ob['island'].data.materials[0] = M['soil']; foam(None); look(*H3)
def f_foam(): f_glass(); foam(200); ob['drops'].hide_render = False; drops(200); look(*H3)
H4 = ((.55, 5.7, .75), (-1.35, 8.1, 1.02), 46)
near = lambda x, y: 1-abs(min(max(float(sim.xl(y))-x, x-float(sim.xr(y))), 9.))/9
def running(): reset(True); light(-9.); foam(200); drops(200); G['creatures'](9.); hide(PLANTS)
def show(kinds): [setattr(o, 'hide_render', not o['in']) for q in kinds for o in K.get(q, [])]
def f_fern1(): running(); show(PLANTS); hide(['fir', 'young', 'near fir', 'boughs', 'rhodo']); grow(['fern', 'broad', 'sedge', 'dry', 'low', 'tall', 'greyw'], lambda x, y: .62-.10*max(float(sim.xl(y))-x, x-float(sim.xr(y)))); look(*H4)
def f_fern2(): running(); show(PLANTS); hide(['fir', 'young', 'near fir', 'boughs']); look(*H4)
def f_rose(): running(); show(PLANTS); hide(['fir', 'young', 'near fir', 'boughs']); look((-1.05, 9.55, 2.62), (-2.6, 11.6, 2.75), 40)
def f_firs(): running(); show(PLANTS); hide(['boughs']); grow(['fir', 'young'], lambda x, y: 1.12-(y-17)/16 if y < 40 else 0); look((1.6, 13.2, 4.3), (-1.2, 24., 5.7), 56)
def f_craw(c=True): reset(True); light(-9.); foam(200); drops(200); G['creatures'](9.); ob['crawdad'].data.materials[0] = M['creature'] if c else CLAY; look((-.60, 4.40, .50), (-1.03, 5.02, .13), 37)
def f_trout(): reset(True); light(-9.); foam(260); drops(260); G['creatures'](10.8); p = ob['trout'].location; look((p.x+.12, p.y-1.3, .86), (p.x+.16, p.y+.02, -.12), 37)
def f_whole(): world((15., -31., 15.), (2.0, 15.0, 1.9), 46)
def f_home(): world((.6, -7.4, 5.2), (.1, 10, 1.4), 46)
def f_end():
    reset(False); light(-4.8); foam(400); drops(400); G['creatures'](16.); a, b, v = G['VERSE']; look(a, b, 52)
F = dict(enumerate([f_dry, f_first, None, f_eye, f_leave, f_isle, f_side, f_bare, f_clay, f_cut, f_log, f_drop1, f_drops, f_glass, f_foam, f_fern1, f_fern2, f_rose, f_firs, lambda: f_craw(False), f_craw, f_trout, f_whole, f_home, f_end], 1))
if __name__ == '__main__':
    os.makedirs(BT+'/raw', exist_ok=True); tp = BT+'/track.json'; T = json.load(open(tp)) if os.path.exists(tp) else {}
    for n in only or F:
        if F[n] is None: continue
        t0 = time.time(); F[n](); r.filepath = f'{BT}/raw/{n:02d}.png'; T[str(n)] = canvas(); bpy.ops.render.render(write_still=True); json.dump(T, open(tp, 'w')); print('BOARD', n, round(time.time()-t0), 's', flush=True)
