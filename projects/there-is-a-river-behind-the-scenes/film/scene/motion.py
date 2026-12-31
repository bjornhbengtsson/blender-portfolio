"""The making-of, moving.   Frames are named by their 24th of a second on its own clock, on which the painting's title does not wait.
One clock for everything. Two worlds: the film's own (A) and the piece cut out of it (B). They change places only while the lens is at the painter's eye."""
import sys, os
args = sys.argv[1:] if __name__ == '__main__' else []; sys.argv = ['board.py']; os.environ.setdefault('H', '512'); os.environ.setdefault('SPP', '4')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); BOARD_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board.py')
exec(compile(open(BOARD_, encoding='utf-8').read().split("if __name__ == '__main__'")[0], 'board.py', 'exec'))
from scipy.interpolate import PchipInterpolator as PC
OUTD = os.environ.get('OUT') or where.OUT; os.makedirs(OUTD, exist_ok=True)
e = lambda a, b, t: float(np.clip((t-a)/(b-a), 0, 1)**2*(3-2*np.clip((t-a)/(b-a), 0, 1)))
# ---- materials that can turn from one thing into another on a dial
def dial(): return bpy.data.node_groups.new('dial', 'ShaderNodeTree')
VAL = {}
def blendmat(name, fa, fb):
    m = bpy.data.materials.new(name); m.node_tree.nodes.clear(); k = N(m.node_tree); v = m.node_tree.nodes.new('ShaderNodeValue'); VAL[name] = v.outputs[0]; m.node_tree.links.new(k.n('ShaderNodeMixShader', 0, {0: v.outputs[0], 1: fa(k), 2: fb(k)}), k.n('ShaderNodeOutputMaterial', None).inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
W_ = G; EARTH = blendmat('earth', bare, W_['soil']); ROCK = blendmat('rock', clay, W_['stone']); CREAT = blendmat('creat', clay, W_['creature']); DROP = blendmat('dropm', speed, W_['drop'])
def setv(n, x): VAL[n].default_value = x
nt = M['water'].node_tree; sepc = next(n for n in nt.nodes if n.type == 'SEPARATE_COLOR'); FOAMV = nt.nodes.new('ShaderNodeValue'); fm = nt.nodes.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; to = [l.to_socket for l in sepc.outputs[0].links]; nt.links.new(sepc.outputs[0], fm.inputs[0]); nt.links.new(FOAMV.outputs[0], fm.inputs[1])
for q in to: nt.links.new(fm.outputs[0], q)
sun = next(o for o in ob if o.type == 'LIGHT').data; SUN0 = sun.energy; dn = next(n for n in bpy.data.node_groups['drops'].nodes if n.bl_idname == 'GeometryNodeSetMaterial').inputs['Material']
ob['island'].data.materials[0] = EARTH
# ---- stones: each one's own shape, reached from a ball by way of flat cuts
ST = []
for o in K['stone']:
    if not o['in']: continue
    me = SHAPE[o.name]; v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); mid = (v.max(0)+v.min(0))/2; ex = np.ptp(v, axis=0)/2; d = (v-mid)/ex; d /= np.linalg.norm(d, axis=1)[:, None]; r_ = np.random.default_rng(int(o['luck']*1e6)); R0 = np.full(len(v), 1.06)
    for _ in range(15): c_ = r_.normal(size=3); c_ /= np.linalg.norm(c_); hh = (((v-mid)/ex)@c_).max()*.97; q = d@c_; R0 = np.where(q > .05, np.minimum(R0, hh/np.maximum(q, .05)), R0)
    m2 = me.copy(); m2.materials[0] = ROCK; ST.append((o, m2, mid+d*ex*.95, mid+d*ex*R0[:, None], v))
def stones_at(t):
    """balls swell from 28.8 s, are cut from 31.4, weathered by 34"""
    for o, m2, a, b, c in ST:
        l = o['luck']; y = o.location.y; s = e(28.2+l*1.4, 29.2+l*1.4, t); o.data = m2; o.hide_render = s < .01; o.scale = (max(s, .01),)*3; p, w = e(31.0+l*1.5, 31.8+l*1.5, t), e(32.6+l*1.2, 33.8+l*1.2, t)
        if (p, w) != getattr(stones_at, 'c', {}).get(o.name): m2.vertices.foreach_set('co', ((a*(1-p)+b*p)*(1-w)+c*w).astype(np.float32).ravel()); m2.update(); stones_at.c[o.name] = (p, w)
stones_at.c = {}
# ---- the lens
FEND = math.degrees(2*math.atan(math.tan(math.radians(G['VERSE'][2]/2))*1920/1738))      # the film's own last picture, whole, in the taller frame
back = lambda d: tuple(Vector(EYE)-(Vector(AIM)-Vector(EYE)).normalized()*d); DOWN = (.05, 11, .74)      # standing a step behind the canvas, looking a little low, so it hangs high and leaves room under it
CAM = dict(
 one=[(0, (.52, 6.95, 1.20), (.36, 10.6, .92), 52), (8, (.50, 7.25, 1.24), (.36, 10.6, .98), 52)],
 two=[(13.5, EYE, AIM, FV2), (15.9, EYE, AIM, FV2), (18.2, (.15, -5.6, 4.1), (.2, 9, 1.7), 46), (21.3, (-23, -30.5, 25.5), (1., 14.6, .2), 46), (24.3, (20, -25, 11.5), (2.0, 14.6, .8), 46), (27.6, (-15, -24, 19.), (.8, 13., .2), 46), (30.4, *H1), (32.6, (-1.7, 4.0, 1.0), (-.35, 7.3, .5), 46), (35.4, *H2), (37.2, (1.2, 8.4, 2.0), (-.6, 11.1, 1.95), 49),
      (38.6, (1.25, 9.1, 1.30), (.15, 11.3, 1.72), 46), (40.4, (1.2, 8.9, 1.32), (.2, 11.2, 1.68), 46), (44.2, (.75, 1.9, 3.0), (.45, 8.4, .75), 52), (46.8, (.95, 3.7, 1.7), (.42, 8.5, .88), 52), (51., (.9, 4.4, 1.2), (.38, 8.6, .92), 52), (53.8, (.55, 5.7, .80), (-1.35, 8.1, 1.02), 46), (57., (.25, 6.6, 1.15), (-1.7, 9.2, 1.7), 46), (60.2, (-1.05, 9.55, 2.62), (-2.6, 11.6, 2.75), 40), (63.6, (1.2, 12.9, 4.3), (-1.2, 24, 5.7), 56),
      (66.9, (-.52, 4.25, .58), (-1.03, 5.02, .13), 37), (69.8, (-.62, 4.43, .48), (-1.03, 5.03, .13), 37), (72.2, (.20, 3.5, .86), (.17, 4.86, -.12), 38), (73.6, (.06, 3.5, .86), (.03, 4.88, -.12), 38), (77., (15, -31, 15), (2, 15, 1.9), 46), (79.8, (.6, -7.4, 5.2), (.1, 10, 1.4), 46), (82., back(.62), DOWN, FV2), (85.6, back(.52), DOWN, FV2), (86.8, EYE, AIM, FV2), (87.1, EYE, AIM, FV2), (89.8, (.17, .45, 1.98), (.05, 11, 1.28), 50), (90.4, (.17, .47, 1.98), (.05, 11, 1.28), 50), (94.8, *G['VERSE'][:2], FEND), (103.1, *G['VERSE'][:2], FEND)])
PATH = {k_: PC([q[0] for q in v], np.array([[*q[1], *q[2], q[3]] for q in v], float)) for k_, v in CAM.items()}
def lens(t): v = PATH['one' if t < 8 else 'two'](t); look(v[:3], v[3:6], v[6]); return v
FT_, FY_ = [0, 1.6, 3.2, 4.9, 6.5, 8.5, 9.5], [10.9, 10.15, 9.34, 7.93, 6.28, 3., .3]      # how far the first water really gets, seconds after it spills
def frame_no(t): return int(round((100+(t-13.5)*24) if t < 27 else (t-38)*24 if t < 54.5 else 100+(t-54.5)*24 if t < 68 else (240+(t-70.8)*24 if t < 75 else (t-75)*24 if t < 86.9 else 22+(t-86.9)*24) if t >= 70.8 else 300+(t-68)*24)) % 432
def breathe(t):      # ripples run and the plants sway: the film's own clock and wind (pose() in world.py)
    for v in G['TIMES']: v.outputs[0].default_value = 3+t
    x, y, se, sr = G['sp_'][:, 0], G['sp_'][:, 1], G['se_'], G['sr_']; gust = .5+.5*np.sin(t*1.25-x*.42+y*.20); am = G['sa_']*(.45+.55*gust)*1.25; wx = am*(.55*gust+.75*np.sin(t*4.2*(.8+.4*np.sin(sr)**2)+sr-x*.8)); wy = am*.5*np.sin(t*3.3+sr*1.7); cz, sz = np.cos(se[:, 2]), np.sin(se[:, 2])
    ex, ey = se[:, 0]+wy*cz-wx*sz, se[:, 1]-wy*sz-wx*cz
    for i, (o, _) in enumerate(G['SW']): o.rotation_euler = (float(ex[i]), float(ey[i]), float(se[i, 2]))
FAR = [o for q in ('fir', 'young') for o in K[q] if not o['in']]; SOFT = [q for q in PLANTS if q not in ('fir', 'young', 'boughs')]
mode = [None]; BEAMS = S.compositing_node_group
def world_a():
    if mode[0] != 'A':
        for n_, m_ in WHOLE.items(): ob[n_].data = m_
        reset(False); mode[0] = 'A'; S.view_settings.exposure = G['K']['ev']; sun.energy = SUN0; S.compositing_node_group = BEAMS; FOAMV.outputs[0].default_value = 1; r.film_transparent = False; dn.default_value = M['drop']; ob['crawdad'].data.materials[0] = M['creature']
def world_b():
    if mode[0] != 'B':
        reset(True); mode[0] = 'B'; ob['shade'].hide_render = True; ob['island'].data.materials[0] = EARTH; ob['ledge'].data.materials[0] = ROCK; dn.default_value = DROP; light(-9.); r.image_settings.color_mode = 'RGBA'; hide(['boughs']); ob['drift'].data.materials[0] = M['stem']
        for o, m2, *_ in ST: o.data = m2
import unfold; GARDEN = unfold.Garden(bpy); WHOLE = {o.name: o.data for q in SOFT for o in K[q]}
def unfurl(o, a):
    o.hide_render = a < .012
    if a >= .012: o.data, z = GARDEN.stage(WHOLE[o.name], a); o.scale = (o['s']*z,)*3
def size(o, a, tall=False):
    o.hide_render = a < .015
    if a >= .015: o.scale = (o['s']*a**(1.35 if tall else 1.),)*2+(o['s']*a,)
LEAD = 1.15      # the solver needs this long to bring the pool over the log; the drops are already falling, so start it early
LEVEL = []
def level_river():      # the settled river with the flat surface of the first flood, for the shots with the lens just above it
    if not LEVEL: flood(8.7); LEVEL.append(ob['water'].data)
    return LEVEL[0]
def state(t):
    fno = frame_no(t); breathe(t)
    if t < 8:
        world_a(); f = t-1.3; hide(['crawdad', 'trout', 'water up']); S.cycles.sample_clamp_direct = 1.5; light(17, .5+.16*e(2, 7, t)); S.view_settings.exposure = .9; h = flood(max(f+LEAD, 0) if f > 0 else 0); foam(100+int(t*24)); FOAMV.outputs[0].default_value = .5; d = ob['drops']; d.hide_render = f < .15; fr = np.interp(f+LEAD, FT_, FY_)-.15
        ix = lambda P: h[np.clip(((P[:, 1]-FL['gy'][0])/.03).astype(int), 0, h.shape[0]-1), np.clip(((P[:, 0]-FL['gx'][0])/.03).astype(int), 0, h.shape[1]-1)]
        if f >= .15: drops(int(f*24), lambda P: ((P[:, 1] > 10.6) & (P[:, 2] > 2.05-4.9*f*f)) | ((ix(P) > .008) & (P[:, 1] > fr) & (P[:, 1] <= 10.6)))
        ob['water up'].hide_render = False; return
    S.cycles.sample_clamp_direct = 0; G['creatures']((t-61.2) if t > 40 else 9.)
    if t < 15.9 or t >= 86.9:
        if mode[0] == 'A0': mode[0] = None
        world_a(); hide([]); ob['water'].data = WM; S.view_settings.exposure = G['K']['ev']; FOAMV.outputs[0].default_value = 1; light(-4.8); foam(fno); drops(fno); FOGV.outputs[0].default_value = (1-.75*e(14.6, 15.9, t)) if t < 20 else .25+.75*e(86.9, 88.6, t); return
    world_b(); ob['water'].data = level_river() if 45 < t < 60 else WM; S.view_settings.exposure = G['K']['ev']; FOGV.outputs[0].default_value = .25*(1-e(16., 17.5, t)) if t < 40 else .25*e(81., 82.3, t)
    away = 1-e(16., 17.8, t) if t < 40 else e(80.2, 82., t)
    for o in FAR: size(o, away)
    sink = e(24.6, 27.2, t); back = t >= 27.2
    r.film_transparent = 36.55 < t < 47.05
    # -- light
    dark = e(36.6, 38.2, t)*(1-e(45.2, 47., t)); sun.energy = SUN0*(1-.985*dark); G['dim'].default_value = G['K']['sky']*(1-.93*dark)
    setv('earth', 1-e(25.6, 27.2, t) if t < 40 else e(45.6, 47.5, t)); setv('rock', 1-e(26., 26.8, t) if t < 27.5 else e(33.4, 35.4, t)); setv('dropm', 1 if t < 30 else e(45.4, 46.8, t)); setv('creat', 1 if t < 40 else e(67.4, 69., t))
    # -- plants
    for q in SOFT+['fir', 'young']:
        for o in K[q]:
            if not o['in']: continue
            l, x, y = o['luck'], o.location.x, o.location.y; bank = max(float(sim.xl(y))-x, x-float(sim.xr(y)), 0)
            if not back: a = 1-e(24.4+l*.7, 25.4+l*1.3+(.5 if q in ('fir', 'young') else 0), t)
            elif q in ('fir', 'young', 'near fir'): s0 = 61.+max(y-18, 0)*.10+l*.8; a = e(s0, s0+1.9, t)
            elif q == 'rhodo': a = e(56.8+l*.8, 58.6+l*.9, t)
            else: s0 = 51.9+min(bank, 6)*.6+l*1.5+(1.1 if y > 11.6 else 0); a = e(s0, s0+2.2, t)
            if back and q in SOFT and q != 'near fir': unfurl(o, a)
            else: size(o, a, True)
    GARDEN.tidy()
    # -- stones, pebbles, log
    if back: stones_at(t)
    else:
        for o, m2, a_, b_, c_ in ST: s = 1-e(25.4+o['luck']*.6, 26.4+o['luck']*.7, t); size(o, s)
        stones_at.c.clear()
    for o in K['pebble']:
        if o['in']: size(o, 1-e(25.2+o['luck']*.6, 26.+o['luck']*.7, t) if not back else e(35.2+o['luck']*.9, 35.9+o['luck']*.9, t))
    lg = 3.2*(1-e(33.6, 35.6, t))**2 if back else 0; gone = (not back and t > 26.3) or (back and t < 33.4)
    for n_ in ('log', 'burl', 'splinter', 'burl cap'):
        for o in K.get(n_, []): o.hide_render = gone; o.location.z = lg
    size(ob['ledge'], 1.); ob['ledge'].location.z = 0 if t < 25.4 else -1.6*e(25.4, 26.4, t) if not back else -1.6*(1-e(31.8, 33.4, t)); ob['ledge'].hide_render = 26.4 < t < 31.8; ob['drift'].hide_render = 25.6 < t < 36.4
    # -- water
    wz = -.5*e(24.6, 26., t) if not back else -.35*(1-e(45.2, 47., t)); wet = t < 26. or t > 45.2
    for n_ in ('water', 'water up', 'water cut', 'water face'): ob[n_].hide_render = not wet; ob[n_].location.z = wz
    fo = 1-e(24.4, 25.2, t) if not back else e(48.2, 50.6, t)*(.66+.34*e(56., 62., t)); FOAMV.outputs[0].default_value = fo; foam(fno)
    d = ob['drops']; d.hide_render = 25.2 < t < 38.1
    if not d.hide_render:
        if t < 26: drops(fno); thin = fo
        elif t < 46.9:
            f = t-38.1; fr = np.interp(f, FT_, FY_); k_ = .12+.88*e(38.4, 41., t); drops(fno, None, raw=True); me = d.data; n = len(me.vertices); P = np.empty(n*3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); ra = np.empty(n, np.float32); me.attributes['rad'].data.foreach_get('value', ra); L_ = np.random.default_rng(5).random(n)
            ok = np.where(P[:, 1] > 10.5, (P[:, 2] > 2.05-4.9*f*f) & (L_ < k_), P[:, 1] > fr+.75*L_**2+.16*np.sin(P[:, 0]*4.1)+.10*np.sin(P[:, 0]*9.7+1)) & (P[:, 1] > .6); me.attributes['rad'].data.foreach_set('value', np.where(ok, ra, 0)*(1-e(45.4, 46.9, t))); me.update(); thin = None
        else: drops(fno); thin = e(47.6, 50., t)*(.8+.2*e(56., 62., t))
        if thin is not None and thin < 1:
            me = d.data; ra = np.empty(len(me.vertices), np.float32); me.attributes['rad'].data.foreach_get('value', ra); me.attributes['rad'].data.foreach_set('value', ra*max(thin, 0)); d.hide_render = thin < .02
    cw = ob['crawdad']; cw.data.materials[0] = CREAT; cw.hide_render = 25.6 < t < 64.; ob['trout'].hide_render = 25.6 < t < 64.
def clear_lens(p):      # drops this close to the lens read as white paint on the stones, so they thin out
    me = ob['drops'].data; n = len(me.vertices)
    if ob['drops'].hide_render or not n: return
    P = np.empty(n*3, np.float32); me.vertices.foreach_get('co', P); ra = np.empty(n, np.float32); me.attributes['rad'].data.foreach_get('value', ra); d = np.linalg.norm(P.reshape(-1, 3)-np.asarray(p, np.float32), axis=1); me.attributes['rad'].data.foreach_set('value', ra*np.clip((d-1.5)/1.3, 0, 1)**.7); me.update()
def skyness(t): return 1-e(36.6, 38.2, t)*(1-e(45.2, 47., t))
def graphics_card():
    pf = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try: pf.compute_device_type = kind
        except TypeError: continue
        pf.refresh_devices()
        if any(d.type == kind for d in pf.devices):
            for d in pf.devices: d.use = d.type == kind
            S.cycles.device = 'GPU'; print('GPU', kind, [d.name for d in pf.devices if d.use], flush=True); return
    print('NO GPU FOUND: stopping, this would take days on the processor', flush=True); os._exit(3)
def frames():
    """Every 24th of a second but the painting alone, which is laid on afterwards. Even ones first, so half way through there is a whole film to look at."""
    n = [n for n in range(103*24) if not 192 <= n < 324]; return [i for i in n if i % 2 == 0]+[i for i in n if i % 2]
def draw(numbers, most=10**6):
    """Draws the missing ones among numbers, at most `most`. Returns how many are still missing."""
    r.use_persistent_data = os.environ.get('RIVER_PERSIST', '1') == '1'; bpy.context.preferences.edit.use_global_undo = False; tp = OUTD+'/track.json'; T = json.load(open(tp)) if os.path.exists(tp) else {}
    left = [n for n in numbers if not os.path.exists(f'{OUTD}/{n:05d}.png')]; done = 0
    for n in left[:most]:
        p = f'{OUTD}/{n:05d}.png'; t = n/24; t0 = time.time(); state(t); clear_lens(lens(t)[:3]) if t < 8 or t > 47 else lens(t); t1 = time.time(); r.filepath = p[:-4]+'.part.png'; bpy.ops.render.render(write_still=True); os.replace(r.filepath, p); T[str(n)] = canvas(); json.dump(T, open(tp+'.new', 'w')); os.replace(tp+'.new', tp); done += 1; dt = time.time()-t0; print(f'frame {n} {t1-t0:.1f} {dt:.1f} s | {len(left)-done} left, about {(len(left)-done)*dt/3600:.1f} h', flush=True)
    return len(left)-done
if __name__ == '__main__':      # python motion.py N N N, on the processor, for stills
    draw([int(a) for a in args])
