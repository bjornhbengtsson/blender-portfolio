"""The Shepherd being made, in one shot, from the saved sculpting stages. python timelapse.py first last | still f"""
import sys,os,time; sys.path.insert(0,'.')
import bpy,numpy as np,studio as S,hair as R,mathutils
from ewe_rig import key
FPS=24; LEN=int(14.6*FPS); W,H=[int(q) for q in os.environ.get('RES','720x900').split('x')]; SPP=int(os.environ.get('SPP','7'))
L=lambda n:np.load('stages/%s.npz'%n); z=np.load('figure_w4.npz'); sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
hv=z['head_v'].astype(np.float32); sk=[L(n)['skin_v'] for n in('003_cast','004_secondary','005_tertiary','007_secondary','008_tertiary','014_stylized')]
def fit(a,b):
    ca,cb=a.mean(0),b.mean(0); A,B=a-ca,b-cb; U,D,Vt=np.linalg.svd(A.T@B); d=np.sign(np.linalg.det(U@Vt)); Rm=(U*[1,1,d])@Vt; s=(D*[1,1,d]).sum()/(A**2).sum(); return lambda p:((p-ca)@Rm*s+cb).astype(np.float32)
T=fit(sk[-1][::50],hv[::50]); print('head fit mm',np.abs(T(sk[-1])-hv).mean()*1000); sk=[T(q) for q in sk]+[hv]; g=L('002_gnm_mean'); gv=T(g['skin_v'])
by=[L('000_base')['body_v'],L('001_mh_pass1')['body_v']]; tn=[L('%03d_tunic_f%03d'%q) for q in((14,1),(15,30),(16,62),(17,90),(18,128))]; by.append(tn[-1]['body_v']); by=[b+[0,0,0] for b in by]; by[0]=by[0]+np.array([0,0,by[2][:,2].max()-by[0][:,2].max()]); by[1]=by[1]+np.array([0,0,by[2][:,2].max()-by[1][:,2].max()]); by=[b.astype(np.float32) for b in by[1:]]
tv=[q['tunic_v'] for q in tn]; mv=[L(n)['mantle_v'] for n in('019_mantle_f001','020_mantle_f014','021_mantle_f028','022_mantle_f042','023_mantle_f056','024_mantle_f080','025_mantle_f100','026_mantle_f122')]+[z['mantle_v'].astype(np.float32)]
lk=L('015_locks'); lh,lb=T(lk['hair_v']),T(lk['beard_v']); k=np.random.RandomState(1).permutation(len(z['hair']))[:24000]; hr=z['hair'][k][:,::4].astype(np.float32); bd=z['beard'][:,::2].astype(np.float32)
def morph(A,u): u=np.clip(u,0,1)*(len(A)-1); i=min(int(u),len(A)-2); w=sm(u-i); return A[i]*(1-w)+A[i+1]*w
def grow(P,u):
    n=P.shape[1]; s=np.linspace(0,1,n)*np.clip(u,.02,1)*(n-1); i=np.minimum(s.astype(int),n-2); w=(s-i)[None,:,None]; return P[:,i]*(1-w)+P[:,i+1]*w
S.reset(W,H,SPP); sc=bpy.context.scene; sc.cycles.max_bounces=2; sc.cycles_curves.shape='RIBBONS'
c=S.clay(); t_=S.clay('tunic',(.47,.45,.42),.85); m_=S.clay('mantle',(.36,.345,.33),.9); d_=S.clay('hair',(.27,.258,.245),.6); st=S.clay('strap',(.25,.235,.22),.6); O={}
def me(n,V,F,q,th=0):
    O[n]=S.mesh(n,V,F,q); 
    if th: x=O[n].modifiers.new('t','SOLIDIFY'); x.thickness=th; x.offset=1
me('base',by[0],L('000_base')['body_f'],c); me('gnm',gv,g['skin_f'],c); me('gnme',T(g['eyes_v']),g['eyes_f'],c); me('skin',sk[0],z['head_f'],c); me('body',z['body_v'],z['body_f'],c); me('eyes',z['eyes_v'],z['eyes_f'],S.clay('e',(.55,.54,.52),.12)); me('lockh',lh,lk['hair_f'],d_); me('lockb',lb,lk['beard_f'],d_); me('tun0',tv[0],tn[0]['tunic_f'],t_,.0015); _f=tn[0]['body_f']; _z=by[-1][:,2]; me('tun0b',tn[-1]['body_v'],_f[(_z[_f]<1.555).all(1)],c); me('tunic',z['tunic_v'],z['tunic_f'],t_,.0015); me('mantle',mv[0],z['mantle_f'],m_,.0035); me('belt',z['belt_v'],z['belt_f'],S.clay('belt',(.26,.25,.24),.8)); me('sandal',z['sandal_v'],z['sandal_f'],st); me('staff',z['staff_v'],z['staff_f'],S.clay('st',(.30,.28,.26),.7)); me('rod',z['rod_v'],z['rod_f'],S.clay('rod',(.27,.25,.235),.65)); me('band',z['band_v'],z['band_f'],m_)
for n,P,a,b,q in(('hair',hr,.00016,.00005,d_),('beard',bd,.0001,.00003,d_),('brow',z['brow'],.00008,.00002,d_),('lash',z['lash'],.00006,.00001,d_),('fringe',z['fringe'],.0007,.0004,m_),('tassel',z['tassel'],.0013,.001,m_)): O[n]=R.curves(n,P,a,b,q)
S.mesh('floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],S.clay('fl',(.05,.052,.057),.9)); S.rig((0,-.05,.95),1.05); bpy.context.view_layer.update(); LG=[o for o in bpy.data.objects if o.type=='LIGHT']; L0=[o.matrix_world.copy() for o in LG]
cam=bpy.data.cameras.new('c'); cam.lens=85; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def put(n,V): O[n].data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); O[n].data.update()
def putc(n,P): O[n].data.attributes['position'].data.foreach_set('vector',np.asarray(P,np.float32).ravel()); O[n].data.update_tag()
nk=hv[:,2].min()
def frame(f):
    t=f/FPS; on={}; vis=lambda n,a,b=99.: on.__setitem__(n,a<=t<b)
    vis('base',0,1.7); vis('gnm',1.7,2.1); vis('gnme',1.7,2.1); vis('skin',2.1); vis('eyes',2.1); vis('body',9.0)
    vis('lockh',4.4,5.35); vis('lockb',4.55,5.35); vis('hair',5.35); vis('beard',5.35); vis('brow',4.7); vis('lash',5.0); vis('tun0',6.7,9.0); vis('tun0b',1.7,9.0); vis('tunic',9.0); vis('belt',9.0); vis('mantle',9.35); vis('band',11.5); vis('fringe',11.75); vis('tassel',12.0); vis('sandal',9.2); vis('staff',12.6); vis('rod',12.9)
    for n,o in O.items(): o.hide_render=not on.get(n,True)
    if on['base']: put('base',morph(by,(t-.25)/1.3))
    if on['skin']: put('skin',morph(sk,(t-2.1)/2.1))
    if on['lockh']:
        ch=hv.mean(0)+[0,.01,.04]; put('lockh',ch+(lh-ch)*(.72+.28*sm((t-4.4)/.55))); cb=ch+[0,0,-.05]; put('lockb',cb+(lb-cb)*(.80+.20*sm((t-4.55)/.55)))
    if on['hair'] and t<7.2: putc('hair',grow(hr,.12+.88*sm((t-5.35)/1.1))); putc('beard',grow(bd,.12+.88*sm((t-5.35)/.9)))
    elif on['hair']: putc('hair',hr); putc('beard',bd)
    if on['tun0b']: u=(t-6.7)/2.1; put('tun0b',morph(TB,u) if t>=6.7 else TB[-1]*(1-sm((t-6.1)/.6))+TB[0]*sm((t-6.1)/.6))
    if on['tun0']: put('tun0',morph(tv,(t-6.7)/2.1))
    if on['mantle']: put('mantle',morph(mv,(t-9.35)/2.0))
    az=np.radians(key(t,[(0,-34),(1.7,-18),(4.4,28),(6.6,10),(9.0,62),(11.4,182),(12.5,190),(14.2,344),(14.6,346)])); pull=key(t,[(0,0),(7.3,0),(9.1,1.),(15.5,1.)]); at=np.array([-.03,-.05,1.575+(.93-1.575)*pull]); D=2.35+(6.3-2.35)*pull; el=.05
    for o,M in zip(LG,L0): o.matrix_world=mathutils.Matrix.Rotation(az*.85,4,'Z')@M      # the lights go round with us, so the form always reads
    p=at+D*np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]); co.location=p; co.rotation_euler=mathutils.Vector(at-p).to_track_quat('-Z','Y').to_euler()
TB=[q['body_v'] for q in tn]
a=sys.argv[1:]; os.makedirs('tl',exist_ok=True); fs=[int(x) for x in a[1:]] if a[0]=='still' else range(int(a[0]),min(int(a[1]),LEN))
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=94
for f in fs:
    p=('tl/%04d.jpg' if a[0]!='still' else 'tls_%d.jpg')%f
    if a[0]!='still' and os.path.exists(p): continue
    t0=time.time(); frame(f); sc.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True); print('frame',f,round(time.time()-t0,1),flush=True)
