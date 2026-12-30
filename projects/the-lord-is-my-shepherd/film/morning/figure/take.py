"""One unbroken shot. python take.py frames|test t1 t2 ... ; env RES SPP. Renders every 2nd frame of 24; interp.py fills between"""
import os,sys,time; ARG=sys.argv[1:]; sys.argv=['x']; src=open('last3.py').read(); os.environ.setdefault('COLOR','1'); os.environ.setdefault('HEMR','1.30')
import numpy as np
def rp(a,b): global src; assert a in src,a[:60]; src=src.replace(a,b,1)
i=src.index("pt=W.parts(F);"); head=src[:src.index("import rest; MR_")]
head=head.replace("exec(compile(src,'board','exec'))","src=src.replace(\"17.,.014,\",\"17.,.040,\"); exec(compile(src,'board','exec'))",1)
a="for x,y,k in((1.35"; j=head.index(a); k_=head.index("\n",j); head=head[:j]+"for x,y,k in [(r_.uniform(.9,3.1),r_.uniform(-12.2,-10.7),r_.uniform(.30,.52)) for _ in range(34)]:"+head[k_:]
head=head.replace(".3<o.location.x<3.2 and -5.2<o.location.y<-.5",".2<o.location.x<3.4 and -5.4<o.location.y<1.2")
exec(compile(head,'take','exec'))
import act; from nz import fbm
sm5=act.S5; ez=lambda t,a,b:float(sm5((t-a)/(b-a))); TE=act.T_END
MA=np.load('act_mats.npy'); PRE=54; TUN,MAN=np.load('act_tunic.npy',mmap_mode='r'),np.load('act_mantle.npy',mmap_mode='r')
class Pick:
    def __init__(s,a): s.a=a; s.f=0
    def __getitem__(s,i): return s.a[s.f+PRE]
_bm=K.Bind(W.z['mantle_v'].astype(float),bone=K.BONE['spine02'])
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as gf_
def clear_of(D,T,gap=.014):
    cy=np.median(T[:,1]); b=T[(T[:,1]>cy)&(T[:,2]<1.15)]; tr=cKDTree(b[:,[0,2]]); d,i=tr.query(D[:,[0,2]],k=14); m=b[i,1].max(1)+gap; ps=np.where((D[:,1]>cy-.02)&(d[:,0]<.03)&(D[:,2]<1.12),np.maximum(m-D[:,1],0),0).reshape(W.nv,W.nx); ps=np.maximum(gf_(ps,2.5),ps); ps=np.maximum(gf_(ps,2.),gf_(ps,1.)); D=D.copy(); D[:,1]+=ps.ravel(); return D
class Hem(Pick):
    """while the words are read the cloak hangs as it was made, only breathing in the wind; it joins the moving cloth as he steps off"""
    def __getitem__(s,i):
        A=np.asarray(s.a[s.f+PRE],float); t=s.f/24.; w=1-ez(t,2.7,4.6)
        if w<=0: return A
        D=_bm(MA[s.f]).reshape(A.shape); h=np.clip((1.30-D[:,2])/.80,0,1)**1.6; x=D[:,0]; a=.7+.3*np.sin(t*.9); D=D.copy(); D[:,1]+=h*a*(.020*np.sin(x*7.-t*2.1)+.010*np.sin(x*15.-t*3.3+1.)+.012*np.sin(t*1.3)); D[:,0]+=h*a*(.014*np.sin(t*1.25+x*3.)-.010); D[:,2]+=h*.004*np.sin(x*9-t*2.4); return clear_of(D*w+A*(1-w),np.asarray(TUN[s.f+PRE],float))
W.TU,W.MA=Pick(TUN),Hem(MAN); K.mats=lambda f:(MA[int(f)],0.)
bC=K.Bind(K.C0+K.OFF,k=3); c=bC(MA[-1]).mean(0); th_=.12; RZ=np.array([[np.cos(th_),np.sin(th_),0],[-np.sin(th_),np.cos(th_),0],[0,0,1.]]); wld=lambda v:(np.asarray(v,float)-[c[0],c[1],0])@RZ+[HX,Y0,0]
CUR=('hair','beard','brow','lash','fringe','tassel'); RI=K.BONE['spine05']
def he(f):
    W.TU.f=W.MA.f=f; o={n:wld(v) for n,v in W.parts(f).items()}
    for n,v in o.items():
        if n in CUR:                         # strands may come up a few short when the hem shifts: repeat the last
            m_=len(O[n].data.curves); v=v if len(v)==m_ else np.concatenate([v,np.repeat(v[-1:],max(m_-len(v),0),0)])[:m_]
            W.putc(O[n],v)
        else: W.put(O[n],v)
    return o
q3=bpy.data.materials['clay'].node_tree.nodes['Principled BSDF'].inputs; q3['Base Color'].default_value=(.27,.165,.105,1); q3['Subsurface Weight'].default_value=.06
sys.path.insert(0,'/home/claude/flock3'); import show as F2, glory
SC=.88; col=1; EW={}; q_=float(os.environ.get('WOOL','.6'))
gd=lambda x,y:float(ground(x,y))
# ---- John
J0=np.array([1.42,-2.85]); JY0=-2.20; JYF=-1.18; JS=SC*1.14
fw=lambda y:np.array([np.sin(y),-np.cos(y)]); hp=wld(np.array([[.512,-.205,.885]])+[0,c[1]-(-.1315),0])[0]
A,U=F2.POSES['awake'],F2.POSES['rising']; ST=dict(neck=0.,head=0.)
def mixp(a,b,w):
    o={k:a.get(k,0.)*(1-w)+b.get(k,0.)*w for k in('z','x','pitch','roll','neck','nyaw','head','hyaw','hroll')}; return o
SLP=dict(z=-.372,roll=.12,neck=-1.36,nyaw=.36,head=.92,hyaw=.22,hroll=.10); AWK=dict(z=-.372,roll=.12,neck=-.10,nyaw=.10,head=.14,hyaw=.05); WAT=dict(z=-.372,roll=.10,neck=.12,nyaw=.62,head=.10,hyaw=.34)
RIS=dict(z=-.115,pitch=-.34,x=.03,neck=-.15,nyaw=.40,head=.10,hyaw=.18); STA=dict(neck=.0,head=.10,nyaw=.34,hyaw=.14); WLK=dict(neck=-.10,head=.08); END=dict(neck=.45,head=.12,nyaw=-.05,hyaw=-.02)
tw=(('wake',6.3,7.9),('watch',7.9,9.3),('up1',9.5,10.6),('up2',10.6,11.6),('go',11.7,12.6),('come',14.3,15.7))
def jpath():
    """he walks a short curve to the hand; distance along it drives the feet"""
    pf=np.array([.0,.0]); return pf
JF=[None]
def jstate(t):
    ph={n:ez(t,a,b) for n,a,b in tw}; p=mixp(SLP,AWK,ph['wake']); p=mixp(p,WAT,ph['watch']); p=mixp(p,RIS,ph['up1']); p=mixp(p,STA,ph['up2']); p=mixp(p,WLK,ph['go']); p=mixp(p,JF[0] or END,ph['come'])
    br=.0035*np.sin(2*np.pi*t/3.1); p['z']+=br*(1-ph['up1']); p['neck']+=.012*np.sin(2*np.pi*t/3.1+.6)
    if t>15.7: p['neck']+=.02*np.sin((t-15.7)*1.7); p['hyaw']+=.03*np.sin((t-15.7)*1.1)
    u=ez(t,11.6,15.3); s=u; P1=JP[1]; Pm=J0+fw(-.9)*.35; pos=(1-u)**2*J0+2*u*(1-u)*Pm+u*u*P1; yaw=JY0+(-.62-JY0)*ez(t,11.2,13.3)+(JYF+.62)*ez(t,13.4,15.3); dist=np.linalg.norm(P1-J0)*1.05*u
    lids=1-ez(t,5.7,6.6); lids=max(lids,*(float(np.exp(-((t-b)/.07)**2)) for b in(7.4,9.0,13.1,17.2,19.6))); look=(.02+.10*ez(t,7.5,8.6),.02+.14*ez(t,7.5,8.6))
    if t<9.5: p.update(plant=0,legs=A['legs'])
    elif t<10.6: p.update(plant=0,legs=A['legs'],mix=(dict({k:U[k] for k in('z','pitch','x','plant','legs')}),ph['up1']))
    elif t<11.6: p.update(plant=1,legs=U['legs'],mix=(dict(plant=1),ph['up2']))
    else:
        am=ez(t,11.6,12.3)*(1-ez(t,14.6,15.4)); STR=.58*JS; duty=.64; L={}
        turn=(ez(t+.05,11.2,13.3)-ez(t-.05,11.2,13.3))
        for k,o in(('hL',0.),('fL',.25),('hR',.5),('fR',.75)):
            q=(dist/STR+o+.1)%1; a=duty*.58/2
            if q<duty: x,l,to=a-2*a*q/duty,0.,.45*max(0,(q/duty-.75)/.25)
            else: r_=(q-duty)/(1-duty); x,l,to=-a+2*a*float(act.S5(r_)),.055*np.sin(np.pi*r_)**1.2,.8*np.sin(np.pi*r_)*(1-.5*r_)
            L[k]=dict(foot=(x*am,0,0),lift=l*am,toe=to*am)
        p.update(plant=1,legs=L); p['z']+=-.008*am+.006*am*np.sin(4*np.pi*dist/STR); p['neck']+=.05*am*np.sin(4*np.pi*dist/STR+.8); p['roll']+=.02*am*np.sin(2*np.pi*dist/STR)
    return p,pos,yaw,lids,look
JP=[J0,np.array([.95,-3.95])]
def make(ci,p,pos,yaw,lids,look,dens,close,t,scale):
    if ci in EW:
        for o in EW[ci].obs:
            d=o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.hair_curves).remove(d)
    wv=np.array([-.62,.78]); cy,sy=np.cos(-(yaw-np.pi/2)),np.sin(-(yaw-np.pi/2)); wl=(wv[0]*cy-wv[1]*sy,wv[0]*sy+wv[1]*cy)
    EW[ci]=F2.Ewe(ci,(pos[0],pos[1],gd(*pos)),yaw-np.pi/2,colour=1,ground=ground,scale=scale,lids=lids,look=look,close=close,dens=dens,wind=.20,t=t,wdir=wl,**p); return EW[ci]
MUZ=(.185,0,-.060)
if ARG[0]!='none':                                                       # find the neck and the place that bring his muzzle to the hand
    lo,hi=-.3,.72
    for _ in range(7):
        md=(lo+hi)/2; e=F2.Ewe(10,(1.,-3.95,gd(1.,-3.95)),JYF-np.pi/2,colour=1,ground=ground,scale=JS,close=False,dens=.002,**dict(END,neck=md)); h=e.head(MUZ); [bpy.data.objects.remove(o) for o in e.obs]; lo,hi=(md,hi) if h[2]<hp[2] else (lo,md)
    JF[0]=dict(END,neck=md); JP[1]=np.array([1.,-3.95])+(hp-h)[:2]; print('line john ends',JP[1],'neck',md,'gap z',hp[2]-h[2],'hand',hp,flush=True)
# ---- the others hold their places; the lamb and the matriarch live a little
for ci,x,y,yaw,pose,k in NEAR:
    if ci in(10,9 if 0 else 10): continue
    k=dict(k); look=k.pop('look',(0.,0.)); x+=HX; y+=Y0; EW[ci]=F2.Ewe(ci,(x,y,gd(x,y)),yaw-np.pi/2,colour=1,ground=ground,scale=SC,look=look,close=ci==1,lids=1. if pose=='asleep' else 0.,dens=q_*(.5 if ci in(0,4,1) else .32),**dict(F2.POSES[pose],**k)); gc.collect()
pool=[6,2,0,4,11,8,6,0]; last=-1; r=np.random.RandomState(3)
for x,y,a in FAR_:
    x+=HX; y+=Y0; q=pool[r.randint(len(pool))]; q=pool[(pool.index(q)+3)%len(pool)] if q==last else q; last=q; e=EW[q]; k=e.D['scale']*SC*r.uniform(.92,1.05); m=mathutils.Matrix.Translation((x,y,gd(x,y)))@mathutils.Matrix.Rotation(a-np.pi/2,4,'Z')@mathutils.Matrix.Scale(k,4)
    for o in e.obs:
        if o.name.startswith(('eye','dab','lash','lid')): continue
        n_=bpy.data.objects.new('far',o.data); n_.matrix_world=m; sc.collection.objects.link(n_)
# anemones where John sleeps
fl=[o for o in sc.collection.objects if o.name.split('.')[0] in('anemone','daisy') and np.hypot(o.location.x+1.4,o.location.y+2.75)<1.15]; print('flowers',len(fl),flush=True)
for o in fl:
    x,y=J0[0]+(o.location.x+1.4)*-1.-.10,J0[1]+(o.location.y+2.75)+.42; n_=bpy.data.objects.new('anemone_j',o.data); n_.scale=o.scale; n_.rotation_euler=o.rotation_euler; n_.location=(x,y,gd(x,y))
    if np.hypot((x-J0[0])/.62,(y-J0[1])/.42)>1. and np.hypot(x+.2,y+2.9)>.35 : sc.collection.objects.link(n_)
GR=N.GR
# near grass moves; far grass stands still, so it is only built once
_d=np.hypot(GR['x']-.2,GR['y']-.6); NEARG=(_d<6.2)&(GR['y']<.9); keepF=(~NEARG)&(GR['y']<.9)
_t0=W.GR; gob=O['grass']; W.putc(gob,W.grass(137)); far=gob.copy(); far.data=gob.data.copy(); far.name='grass_far'; sc.collection.objects.link(far); far.data.remove_curves(indices=np.flatnonzero(~keepF).tolist()); gob.data.remove_curves(indices=np.flatnonzero(~NEARG).tolist())
n0=len(GR['x']); GR={k:(v[NEARG] if hasattr(v,'shape') and v.shape[:1]==(n0,) else v) for k,v in GR.items()}; print('grass near',len(GR['x']),'far',int(keepF.sum()),flush=True)
# lower, thinner grass between us and where he sleeps
_p=np.array([.1,.5]); _q=J0; _u=np.clip(((np.stack([GR['x'],GR['y']],-1)-_p)@(_q-_p))/((_q-_p)@(_q-_p)),0,1); _e=np.linalg.norm(np.stack([GR['x'],GR['y']],-1)-_p-_u[:,None]*(_q-_p),axis=1); _k=np.maximum((1-sm(_e,.30,.75))*sm(_u,.35,.75),.62*(1-sm(np.hypot((GR['x']-.45)/1.5,(GR['y']+1.1)/1.5),.55,1.))); GR['P']=GR['P'].copy(); GR['P']=GR['P'][:,:1]+(GR['P']-GR['P'][:,:1])*(1-.62*_k)[:,None,None]; GR['L']=GR['L']*(1-.62*_k)
def grassf(t,sx,sy,jp,jy,lie):
    x,y=GR['x'],GR['y']; q=np.stack([x+1.5*t,y-1.15*t],-1); g=.55+.75*noise(q/1.7,41)+.35*noise(q/.6,42); fl=.16*np.sin(t*7+x*7+y*5); b=(np.clip(g,.05,1.5)*.50+fl*np.clip(g,0,1))*GR['s']; tt=np.linspace(0,1,GR['P'].shape[1])[None,:]**1.6; o=GR['P'].copy(); d=(b*GR['L'])[:,None]*tt; o[...,0]-=.74*d; o[...,1]+=.60*d; o[...,2]-=.34*np.abs(b)[:,None]*d; pr=np.zeros((len(x),2)); f_=np.zeros(len(x))
    for cx,cy,yaw,rx,ry,k in((sx,sy,0,.24,.32,.75),(J0[0],J0[1],JY0,.34,.62,1.),(jp[0],jp[1],jy,.22,.50,.6)):
        m=(np.abs(x-cx)<1.1)&(np.abs(y-cy)<1.1); dx,dy=x[m]-cx,y[m]-cy; e,s=np.cos(-yaw),np.sin(-yaw); u,v=dx*e-dy*s,dx*s+dy*e; r_=np.hypot(u/rx,v/ry)+1e-3; w=k*(1-sm(r_,.75,1.45)); pr[m]+=np.stack([dx,dy],-1)/(np.hypot(dx,dy)[:,None]+.05)*w[:,None]; f_[m]=np.maximum(f_[m],w)
    h=o[...,2]-o[:,:1,2]; o[...,:2]+=(pr*GR['L'][:,None]*.55)[:,None]*tt[...,None]; o[...,2]=o[:,:1,2]+h*(1-.80*f_)[:,None]
    if CL[0] is not None:                        # nothing brushes the lens
        p,a=CL[0]; u=(o-p)@(a-p)/((a-p)@(a-p)); dd=np.linalg.norm(o-p-np.clip(u,0,1)[...,None]*(a-p),axis=-1); hit=((u<1)&(dd<.10+.22*np.clip(u,0,1))).any(1); o[hit]=o[hit][:,:1]+(o[hit]-o[hit][:,:1])*.18
    return o
CL=[None]
# ---- camera: one move
from scipy.interpolate import PchipInterpolator as PI
G_=gd(HX,Y0); BAND=[None]
def camera(t,o):
    b0=BAND[0]+np.array([0.,0,0.])
    ts=[0,3.0,4.4,6.2,8.6,11.5,15.,18.,22.]
    P=np.array([b0+[.17,.96,.03],b0+[.05,1.00,.06],b0+[.02,1.14,.13],[-.10,.42,G_+.74],[.02,.52,G_+.80],[.06,.62,G_+.98],[.02,.66,G_+1.18],[.0,.70,G_+1.24],[.0,.86,G_+1.28]])
    A=np.array([b0+[.05,0,.01],b0+[-.02,0,.02],b0+[-.02,-.6,.16],[.30,-3.4,G_+.84],[.42,-3.4,G_+.74],[.16,-3.9,G_+.86],[-.42,Y0,G_+1.0],[-.58,Y0,G_+1.03],[-.60,Y0,G_+1.06]])
    L=np.array([52,50,42,33,34,34.5,35,35,35.]); F_=np.array([.95,1.0,1.9,3.0,3.5,3.9,4.7,4.8,4.9]); S_=np.array([5.,5.,4.5,4.,4.5,5.6,7.,7.,7.])
    I=lambda v:PI(ts,v)(t); hh=np.array([.0035*np.sin(t*.9)+.002*np.sin(t*2.1),0,.003*np.sin(t*1.2+1)]); return I(P)+hh,I(A)+hh*.4,float(I(L)),float(I(F_)),float(I(S_))
im=sc.render.image_settings; im.file_format='PNG'; im.color_mode='RGB'; im.color_depth='16'; import cv2
KL_=bpy.data.lights.new('face','AREA'); KL_.size=.6; KL_.color=(1,.86,.68); KLo=bpy.data.objects.new('face',KL_); sc.collection.objects.link(KLo)
wn_=sc.world.node_tree; azn=[n for n in wn_.nodes if n.type=='MATH' and n.operation=='ADD' and abs(n.inputs[1].default_value-.5)<1e-6 and not n.inputs[1].is_linked]; print('sky nodes',len(azn))
BIRD=[o for o in sc.collection.objects if o.name.startswith(('stork','bird'))]; BF=[o for o in sc.collection.objects if o.name.startswith(('butterfly','bbody'))]
_o=he(0); BAND[0]=_o['band'].reshape(-1,3).mean(0); print('band',BAND[0],'birds',len(BIRD),flush=True)
def frame(f,name,raw=False):
    t=f/24.; t0=time.time(); o=he(f); sp=wld(bC(MA[f]))[:].mean(0); t1=time.time()
    p,pos,yaw,lids,look=jstate(t); e=make(10,p,pos,yaw,lids,look,.30*q_/.6,True,t,JS); t2=time.time()
    if t>2.: ln=NEAR[3]; make(1,dict(F2.POSES['adore'],neck=.06+.05*np.sin(t*.8),hyaw=.10+.16*np.sin(t*.5+1),nyaw=.30+.1*np.sin(t*.5+.6),head=.13+.05*np.sin(t*1.1)),(ln[1]+HX,ln[2]+Y0),ln[3],float(np.exp(-((t%3.7-1.8)/.07)**2)),(0,0),.30,True,t,SC)
    P,A_,ln_,fd,fs=camera(t,o); CL[0]=(P,P+(A_-P)*min(1.,1.6/np.linalg.norm(A_-P))); W.putc(O['grass'],grassf(t,sp[0],sp[1],pos,yaw,t<9.5)); W.look(O,tuple(P),tuple(A_),ln_); d=O['cam'].data.dof; d.use_dof=True; d.focus_distance=fd; d.aperture_fstop=fs
    h=e.head(); KLo.location=h+np.array([.35,1.2,.35]); KLo.rotation_euler=(mathutils.Vector(h)-KLo.location).to_track_quat('-Z','Y').to_euler(); KL_.energy=3.5
    for n in azn: n.inputs[1].default_value=.5+.00035*t
    for b in BIRD: b.location=(-.55*t*2,-.2*t,.02*np.sin(t))
    sc.cycles.seed=f; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); mem('mem'); t3=time.time(); sc.render.filepath='/tmp/tk_%s.png'%name; bpy.ops.render.render(write_still=True); t4=time.time(); glory.finish('/tmp/tk_%s.png'%name,name if '/' in name else '/tmp/tk_%s.jpg'%name) if 0 else glory.finish('/tmp/tk_%s.png'%name,OUT+'/%s.jpg'%name); print('frame',f,'him %.1f john %.1f rest %.1f render %.1f'%(t1-t0,t2-t1,t3-t2,t4-t3),flush=True)
OUT=os.environ.get('OUT','take'); os.makedirs(OUT,exist_ok=True); sc.render.use_persistent_data=False
if os.environ.get('PROF'):
    _l=[time.time(),'']
    def _st(*a):
        s_=str(a[0]) if a else ''; k_=s_[:0]+' '.join(s_.split('|')[-1].split()[:4])
        if k_!=_l[1]: print('  prof %.1f'%(time.time()-_l[0]),k_[:80],flush=True); _l[0]=time.time(); _l[1]=k_
    bpy.app.handlers.render_stats.append(_st)
    if os.environ.get('SPP2'): sc.cycles.samples=int(os.environ['SPP2'])
print('settings',sc.cycles.use_adaptive_sampling,sc.cycles.adaptive_threshold,sc.cycles.max_bounces,sc.cycles.use_denoising,sc.cycles.denoiser,sc.render.threads,sc.cycles.use_auto_tile,flush=True)
if ARG[0]=='test':
    for a in ARG[1:]: frame(int(round(float(a)*24)),'t%05.2f'%float(a))
elif ARG[0]=='list':
    for f in [int(x) for x in open(ARG[1]).read().split()]:
        if os.path.exists(OUT+'/%04d.jpg'%f): continue
        frame(f,'%04d'%f)
elif ARG[0]=='frames':
    a,b,s_=int(ARG[1]),int(ARG[2]),int(ARG[3])
    for f in range(a,b,s_):
        if os.path.exists(OUT+'/%04d.jpg'%f): continue
        frame(f,'%04d'%f)
print('done',flush=True)
