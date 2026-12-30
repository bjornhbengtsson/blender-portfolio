"""Clay walk among the flock. python walk_film.py first last [step] | still f"""
import sys, os, time; sys.path.insert(0,'.'); sys.path.append('/home/claude/world')
import bpy, numpy as np, pickle, walk as K, studio as S, hair as R, wind, folds, mathutils
from nz import noise, fbm, grid_faces, sm
W,H=[int(q) for q in os.environ.get('RES','1280x720').split('x')]; OUT=os.environ.get('OUT','wf'); SPP=int(os.environ.get('SPP','12')); z=np.load('figure_w4.npz'); w0=np.load('mantle.npz'); nx,nv=int(w0['nx']),int(w0['nv']); ref=dict(V=z['mantle_v'],F=z['mantle_f'],nx=nx,nv=nv); TU,MA=np.load('walk_tunic.npy',mmap_mode='r'),np.load('walk_mantle.npy',mmap_mode='r'); HB,RB=K.BONE['head'],K.BONE['root']
def ground(x,y):
    p=np.stack([x,y],-1); off=sm(np.abs(x+.05),.22,1.3); hill=.10*np.maximum(x-1.6,0)**1.2-.09*np.maximum(-x-2.2,0)**1.1; far=sm(np.hypot(x,y+2),9,40); return off*(.075*noise(p/1.7,21)+.03*noise(p/.6,22))+hill+far*(5.5*fbm(p/26.,5,5))+sm(np.hypot(x,y+2),45,130)*(16*fbm(p/70.,4,8)+7)
# --- figure parts
rs=np.random.RandomState(1); hs=rs.permutation(len(z['hair']))[:30000]; hair=z['hair'][hs][:,::2]; own=z['hair_own'][hs]; B={}
for n in ('body','head'): B[n]=K.Bind(z[n+'_v'])
for n in ('eyes',): B[n]=K.Bind(z[n+'_v'],bone=HB)
B['staff']=K.Bind(z['staff_v'],bone=K.BONE['staff']); B['sandal']=K.Bind(z['sandal_v']); B['belt']=K.Bind(z['belt_v'],bone=RB); B['rod']=K.Bind(z['rod_v'],bone=RB); Bh=K.Bind(hair,bone=HB); Bb=K.Bind(z['beard'],bone=HB); Bw=K.Bind(z['brow'],bone=HB); Bl=K.Bind(z['lash'],bone=HB); bz=z['belt_v'][:,2]; bdrop=np.clip((np.median(bz)-.05-bz)/.24,0,1); HR=len(z['fringe'])-28; Bt=K.Bind(z['fringe'][HR:],bone=RB)
def parts(f):
    M,_=K.mats(f); t=f/K.CYC; o={k:b(M) for k,b in B.items()}
    # the hanging ends of the sash swing with the hips and trail the step
    ang=.10*np.sin(2*np.pi*t-.9)+.035*np.sin(4*np.pi*t); fwd=-.02+.045*np.cos(4*np.pi*t-.6); bd=bdrop**1.3
    o['belt']=o['belt']+np.stack([ang*bd*.24,-fwd*bd-.012*bd,0*bd],-1); ends=Bt(M)+np.array([ang*.24,-fwd-.012,0])
    T=TU[f+K.PRE].astype(float)
    # lay the sash ends on the skirt, never inside it
    from scipy.spatial import cKDTree
    tl=np.flatnonzero(bdrop>.02); bv=o['belt']; q=T[(T[:,1]<np.median(bv[:,1])-.02)&(T[:,2]<bz.max())&(T[:,2]>bz.min()-.15)]; tr=cKDTree(q[:,[0,2]]); fy=q[tr.query(bv[tl][:,[0,2]],k=7)[1],1].min(1); nb=cKDTree(bv[tl][:,[0,2]]); lo=bv[tl,1][nb.query(bv[tl][:,[0,2]],k=24)[1]].max(1); sh=np.minimum(fy-.007-lo,0.); sh=sh[nb.query(bv[tl][:,[0,2]],k=90)[1]].mean(1)*np.clip(bdrop[tl]/.12,0,1); bv[tl,1]+=sh; ends[...,1]+=sh[nb.query(ends[:,0][:,[0,2]],k=20)[1]].mean(1)[:,None]
    G=MA[f+K.PRE].astype(float); o['tunic'],o['mantle']=T,G; w=dict(V=G,F=z['mantle_f'],nx=nx,nv=nv); o['band']=folds.letters(w,ref=ref)[0]
    fr=folds.fringe(w)[:,np.linspace(0,11,10).round().astype(int)]; o['fringe']=np.concatenate([fr[:HR],ends]) if len(fr)>=HR else np.concatenate([fr,ends]); o['tassel']=folds.tzitzit(w)
    h=wind.blow(Bh(M),(-.62,.78,.05),.30+.10*np.sin(2*np.pi*f/61.),t=f/24.,own=own); lowz=h[...,2].min(1)<1.62; q=h[lowz]
    for V,F in ((o['tunic'],z['tunic_f']),(o['mantle'],z['mantle_f'])): k=(V[F][:,:,2]>1.33).all(1); q=wind.clear(q,V,F[k],.004,.05)
    h[lowz]=q; o['hair'],o['beard'],o['brow'],o['lash']=h,Bb(M),Bw(M),Bl(M); return o
# --- flock
import flock, importlib; EWE=os.environ.get('EWE','a'); A=importlib.import_module('awassi_b' if EWE=='b' else 'awassi')
def flock_make():
    import ewes as E; out=[]
    for c_ in range(12):
        need={q[7] for q in SH if q[4]==c_}
        if not need: out.append((None,None)); continue
        S_=pickle.load(open('/home/claude/figure/ewes/%d.pkl'%c_,'rb')); o=S_['off']; F={n:(q if q.shape[1]==3 else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])) for n,q in S_['F'].items()}; ks=np.concatenate([F[n]+o[i] for i,n in enumerate(E.PARTS[:7])]); mi=[]
        for n in E.PARTS[:7]:
            m=np.zeros(len(F[n]),int)+{'hoof':2,'eyeL':3,'eyeR':3}.get(n,0)
            if n=='body': m[~S_['bare'][F['body']].any(1)]=1
            if n in('earL','earR'): m[F[n].min(1)>=26*30]=2
            mi.append(m)
        S_['tri']=ks; S_['mi']=np.concatenate(mi); per,cp=S_['p']['per'],S_['p']['cper']; kf=np.arange((o[8]-o[7])//8)%per<max(6,int(per*.42)); kc=np.arange((o[9]-o[8])//8)%cp<max(4,cp//2)
        keep=np.r_[np.ones(o[7],bool),np.repeat(kf,8),np.repeat(kc,8),np.zeros(o[10]-o[9],bool)]; L=dict(V=S_['V'][keep],w={k:v[keep] for k,v in S_['w'].items()},tri=ks,mi=S_['mi'],p=S_['p'],drop=S_['drop']); L['off']=np.r_[o[7],o[7]+keep[o[7]:o[8]].sum(),keep.sum(),keep.sum()]; S_['off']=o[7:11]; S_['w']={k:v.astype(np.float32) for k,v in S_['w'].items()}; L['w']={k:v.astype(np.float32) for k,v in L['w'].items()}; out.append((S_ if 0 in need else None,L if 1 in need else None)); del S_,L
    return out
# x, y beside him; turn; what it does; which ewe; size; its own rhythm; full wool or light
_r=np.random.RandomState(3)
SH=[(-1.16,-1.10,.05,'walk',0,1.,.1,0),(-1.10,.30,.12,'up',8,.97,.55,0),(-1.05,1.68,.02,'walk',4,1.,.8,1),(.86,-.66,.12,'up',9,.80,.3,0),(1.06,.52,-.06,'walk',4,1.0,.62,0),(.98,1.92,.02,'walk',7,.92,.15,1),(-1.80,-.42,.13,'walk',5,.93,.42,0),(-1.84,1.00,.05,'walk',6,1.0,.9,1),(1.66,-1.42,-.10,'nibble',6,.98,.7,0),(1.74,.02,-.03,'walk',2,1.08,.22,0),(1.66,1.42,-.05,'walk',0,.95,.5,1),(-.10,1.62,.0,'walk',7,.92,.35,1),(.30,2.95,.03,'walk',3,1.,.05,1),(2.42,-.62,-.12,'walk',5,.95,.95,1),(2.42,.86,-.08,'walk',8,.96,.6,1),(-2.46,.22,.10,'walk',3,1.,.27,1),(-2.50,1.62,.06,'walk',9,.88,.77,1),(-.62,-1.02,.10,'up',1,.58,.42,0)]
if os.environ.get('BEAT') in ('a','b'): SH=[(-1.15,-.85,.25,'graze',0,1.,.1,0),(-1.15,.62,-.15,'rest',3,.98,.55,0),(1.12,.50,.35,'rest',6,1.,.8,0),(.88,-.72,-.5,'up',9,.82,.3,0),(.15,-1.75,.4,'graze',4,1.,.2,1),(1.80,-.55,.7,'look',2,1.08,.4,1),(1.95,.95,-.2,'graze',8,.97,.6,1),(-1.85,-.25,-.35,'look',5,.93,.42,1),(-1.95,1.25,.35,'graze',0,1.,.9,1),(-.85,-2.25,-.3,'graze',7,.92,.7,1),(1.15,-2.15,.2,'look',5,.95,.22,1),(2.60,.15,.3,'rest',4,1.,.95,1),(-2.60,.65,.1,'rest',6,1.,.27,1),(-.62,.95,.5,'rest',1,.60,.33,0)]
if os.environ.get('BEAT')=='c': SH=[(.98,-.72,.42,'rest',3,1.,.1,0),(1.30,.62,-.2,'look',4,.98,.55,0),(-1.05,-.62,.2,'rest',6,1.,.8,0),(-.45,1.45,.4,'look',0,1.,.3,1),(2.15,.35,.5,'rest',7,.92,.4,1),(.75,2.05,-.3,'graze',5,.95,.6,1),(-1.15,.80,.5,'graze',8,.98,.42,1),(1.95,1.75,.2,'look',2,1.08,.9,1),(-1.85,.25,-.3,'graze',0,1.,.7,1)]
if os.environ.get('BEAT')=='solo': SH=[]
if os.environ.get('BEAT')=='all': SH=[(.80,-.02,-.62,'john',10,.86,.1,0),(-.62,-1.62,.10,'peter',11,1.04,.15,0),(-1.28,-.50,.20,'look',0,1.,.1,0),(.22,-1.22,-.04,'up',1,.60,.2,0),(1.88,.30,-.22,'look',2,1.10,.3,1),(1.72,-1.62,-.40,'rest',3,1.,.4,0),(-1.98,.55,.22,'look',4,1.,.5,1),(-2.30,-1.10,.40,'look',5,.92,.6,1),(2.52,-.72,-.42,'look',6,.98,.7,1),(1.36,1.02,-.10,'look',7,.92,.8,1),(-.92,1.10,.10,'look',8,.97,.9,1),(1.16,-1.10,-.18,'up',9,.82,.95,0)]
if os.environ.get('CAM')=='john': SH=[q for q in SH if q[4] not in(9,3,6)]
def spot(i,f):
    x,y,yaw,kind,var,sc,ph,lod=SH[i]; tt=f/24.; k=kind in('walk','nibble','up') and not os.environ.get('BEAT'); return x+(.035*np.sin(tt*.8+ph*9) if k else 0),y-K.v*f+(.05*np.sin(tt*.7+ph*7) if k else 0)
def sheep(i,f):
    x0,y0,yaw,kind,var,sc,ph,lod=SH[i]; S0=FL[var][lod]; tt=f/24.; x,y=spot(i,f); go=not os.environ.get('BEAT'); g=2*np.pi*(tt*K.v*24/(.66*sc)+ph) if go else None
    q=S0['p']; n0,h0,t0=q['neck'],q['head'],q['turn']
    if kind=='john': P=flock.pose(S0,.14,.24,-.62,None,.3,ph)
    elif kind=='peter': P=flock.pose(S0,.14,.06,.0,None,.3,ph)
    elif kind=='walk': P=flock.pose(S0,n0-.08+.04*np.sin(tt*2.6+ph*6),h0+.03*np.sin(tt*2.6+ph*5),t0*.6+.12*np.sin(tt*.7+ph*9),g,.30,tt*2.2+ph)
    elif kind=='nibble': P=flock.pose(S0,-.85+.06*np.sin(tt*2+ph*6),-.18+.05*np.sin(tt*4+ph),.10*np.sin(tt*.9+ph*4),g,.26,tt*2.2+ph)
    elif kind=='up': P=flock.pose(S0,max(n0,.0)+.03*np.sin(tt*2),h0+.10,(0 if os.environ.get('BEAT')=='all' else -.36 if x0>0 else .36)+.08*np.sin(tt*.9),g,.30,tt*2.4+ph)
    elif kind=='graze': P=flock.pose(S0,-1.05+.05*np.sin(tt*2+ph*6),-.22+.06*np.sin(tt*5+ph),.10*np.sin(tt*.9+ph*4),None,.3,tt*2.2+ph)
    elif kind=='rest': P=lying(flock.pose(S0,n0-.04+.02*np.sin(tt*1.1),h0+.02*np.sin(tt*1.3),t0,None,.3,tt*1.7),S0['drop'])
    else: P=flock.pose(S0,n0,h0,t0+.06*np.sin(tt*.6),None,.3,tt*2+ph)
    P=P*sc; c,s=np.cos(yaw-np.pi/2),np.sin(yaw-np.pi/2); X=P[:,0]*c-P[:,1]*s+x; Y=P[:,0]*s+P[:,1]*c+y; return np.stack([X,Y,P[:,2]+float(ground(np.array(x),np.array(y)))],-1)
GR={}
def grass(f):
    """gusts roll across the slope; blades bend from the root, tips most; bodies part the grass"""
    t=f/24.; q=np.stack([GR['x']+1.5*t,GR['y']-1.15*t],-1); g=.55+.75*noise(q/1.7,41)+.35*noise(q/.6,42); fl=.16*np.sin(t*9+GR['x']*7+GR['y']*5); b=(np.clip(g,.05,1.5)*.50+fl*np.clip(g,0,1))*GR['s']; tt=np.linspace(0,1,GR['P'].shape[1])[None,:]**1.6; o=GR['P'].copy(); d=(b*GR['L'])[:,None]*tt; o[...,0]-=.74*d; o[...,1]+=.60*d; o[...,2]-=.34*np.abs(b)[:,None]*d
    x,y=GR['x'],GR['y']; pr=np.zeros((len(x),2)); fl_=np.zeros(len(x)); my=-K.v*f
    for (cx,cy),yaw,rx,ry,k in [((-.03,my+.05),0,.24,.34,.75)]+[(spot(i,f),SH[i][2],.23*SH[i][5],.52*SH[i][5],1. if SH[i][3]=='rest' else .55) for i in range(len(SH))]:
        m=(np.abs(x-cx)<.9)&(np.abs(y-cy)<1.0); dx,dy=x[m]-cx,y[m]-cy; c,s=np.cos(-yaw),np.sin(-yaw); u,v=dx*c-dy*s,dx*s+dy*c; r=np.hypot(u/rx,v/ry)+1e-3; w=k*(1-sm(r,.75,1.45)); pr[m]+=np.stack([dx,dy],-1)/(np.hypot(dx,dy)[:,None]+.05)*w[:,None]; fl_[m]=np.maximum(fl_[m],w)
    tr=float(os.environ.get('TRAIL','.45'))*(1-sm(np.abs(x+.03),.12,.40))*sm(y-my,.1,.7); fl_=np.maximum(fl_,tr); h=o[...,2]-o[:,:1,2]; o[...,:2]+=(pr*GR['L'][:,None]*.55)[:,None]*tt[...,None]; o[...,2]=o[:,:1,2]+h*(1-.80*fl_)[:,None]; return o
def lying(P,drop):
    """folds a standing sheep down onto the grass, forelegs tucked under"""
    P=P.copy(); z_=P[:,2]-drop; k=np.clip((.27-P[:,2])/.27,0,1); P[:,2]=np.where(z_>.05,z_,.05*np.exp(np.minimum(z_-.05,0)/.10)); P[:,0]+=np.where(P[:,0]>0,.13,.02)*k; P[:,1]*=1+.13*np.clip((.33-z_)/.33,0,1); return P
def put(o,V): o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); o.data.update()
def putc(o,P): o.data.attributes['position'].data.foreach_set('vector',np.asarray(P,np.float32).ravel()); o.data.update_tag()
def setup():
    global FL; FL=flock_make(); S.reset(W,H,SPP); sc=bpy.context.scene; sc.cycles.max_bounces=3; [bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.type=='LIGHT']
    wd=sc.world or bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=[n for n in wd.node_tree.nodes if n.type=='BACKGROUND'][0]; [wd.node_tree.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value=(.30,.325,.36,1); bg.inputs[1].default_value=.75
    def sun(rot,e,a,c): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=a; l.color=c; ob=bpy.data.objects.new('s',l); ob.rotation_euler=rot; sc.collection.objects.link(ob)
    sun((np.radians(56),0,np.radians(48)),4.3,.04,(1,.97,.92)); sun((np.radians(64),0,np.radians(205)),1.1,.25,(.85,.92,1))
    o=parts(0); O={}; c=S.clay(); t=S.clay('tunic',(.47,.45,.42),.85); m=S.clay('mantle',(.36,.345,.33),.9); d=S.clay('hair',(.27,.258,.245),.6); lt=S.clay('strap',(.25,.235,.22),.6)
    for n,q in (('body',c),('head',c),('eyes',S.clay('e',(.55,.54,.52),.12)),('staff',S.clay('st',(.30,.28,.26),.7)),('sandal',lt),('belt',S.clay('belt',(.26,.25,.24),.8)),('rod',S.clay('rod',(.27,.25,.235),.65)),('tunic',t),('mantle',m),('band',m)): O[n]=S.mesh(n,o[n],z[n+'_f'],q,1 if n in ('tunic','mantle') else 0)
    for n,th in (('tunic',.0015),('mantle',.0035)): k=O[n].modifiers.new('t','SOLIDIFY'); k.thickness=th; k.offset=1
    for n,r0,r1,q in (('hair',.00014,.00005,d),('beard',.00010,.00003,d),('brow',.00008,.00002,d),('lash',.00006,.00001,d),('fringe',.0007,.0004,m),('tassel',.0013,.0010,m)): O[n]=R.curves(n,o[n],r0,r1,q)
    sc.cycles_curves.shape='RIBBONS'; g=np.r_[-np.geomspace(150,.1,150),np.geomspace(.1,150,150)]; X,Y=np.meshgrid(g,g-2.,indexing='ij'); S.mesh('land',np.stack([X,Y,ground(X,Y)],-1).reshape(-1,3),grid_faces(300,300),S.clay('land',(.30,.295,.28),.95))
    # wild ground: limestone breaking through, scrub, tall uncut grass with dry seed heads
    r=np.random.RandomState(7); u,v_=np.meshgrid(np.linspace(0,np.pi,26),np.arange(40)*2*np.pi/40,indexing='ij'); sp=np.stack([np.sin(u)*np.cos(v_),np.sin(u)*np.sin(v_),np.cos(u)],-1).reshape(-1,3); V=[];F=[]; n0=0
    for k in range(95):
        x,y=r.normal(0,6.5),r.uniform(-16,9); near=abs(x)<3.1
        s_=r.uniform(.03,.06) if near else r.uniform(.08,.32)*(2.2 if r.uniform()<.2 else 1); q=sp*(1+.34*noise(sp*1.4+k*9.,3)+.15*noise(sp*3.4+k*5.,4)+.05*noise(sp*9+k,6))[:,None]*[1,r.uniform(.7,1.2),r.uniform(.5,.8)]*s_; V.append(q+[x,y,float(ground(np.array(x),np.array(y)))-.15*s_]); F.append(grid_faces(26,40,True)+n0); n0+=len(q)
    S.mesh('stones',np.concatenate(V),np.concatenate(F),S.clay('stone',(.36,.355,.345),.9))
    n=330000; x=r.normal(0,1,n)*4.2; y=r.uniform(-15,9,n); xy=np.stack([x,y],-1); tuft=noise(xy/.42,31); big=noise(xy/2.3,33); keep=tuft*.8+big*.35+r.normal(0,.42,n)>-.18; x,y,tuft,big=x[keep],y[keep],tuft[keep],big[keep]; n=len(x); tall=np.clip(.55+.7*tuft+.5*big,.15,1.5); seedh=r.uniform(size=n)<.045; L=r.uniform(.07,.20,n)*(.6+.85*tall); L=np.where(seedh,r.uniform(.24,.44,n)*(.7+.35*tall),L); a=r.uniform(0,6.28,n)+1.2*noise(xy[keep]/.3,35); lean=r.uniform(.15,.75,n)*np.where(seedh,.45,1); tt=np.linspace(0,1,5)[None,:,None]; dr=np.stack([lean*np.cos(a)-.20,lean*np.sin(a)+.18,-.35*lean**2],-1)
    P=np.stack([x,y,ground(x,y)-.006],-1)[:,None]+L[:,None,None]*(tt*np.array([0,0,1.])+tt**2*dr[:,None]); GR.update(P=P.astype(np.float32),L=L.astype(np.float32),x=x,y=y,s=np.where(seedh,.75,1.)); O['grass']=R.curves('grass',P,.0021,.0004,S.clay('grass',(.27,.27,.25),.9))
    rad=O['grass'].data.attributes['radius']; rr=np.repeat(np.array([[.0022,.0020,.0016,.0011,.0004]]),n,0); rr[seedh]=[.0014,.0012,.0011,.0042,.0012]; rad.data.foreach_set('value',rr.astype(np.float32).ravel())
    B_=[]
    for k in range(46):
        x,y=r.normal(0,6.),r.uniform(-15,9)
        if abs(x)<3.0: continue
        m=260; h=r.uniform(.25,.70); az=r.uniform(0,6.28,m); el=np.arccos(r.uniform(.05,1,m)); d=np.stack([np.sin(el)*np.cos(az),np.sin(el)*np.sin(az),np.cos(el)],-1); t5=np.linspace(0,1,7)[None,:,None]; B_.append(np.array([x,y,float(ground(np.array(x),np.array(y)))])+h*r.uniform(.6,1,(m,1,1))*(t5*d[:,None])+.05*h*np.cumsum(r.normal(size=(m,7,3)),1)*t5)
    R.curves('scrub',np.concatenate(B_),.0035,.0010,S.clay('scrub',(.24,.235,.22),.9))
    fc=S.clay('fleece',(.50,.485,.46),.9); sk=S.clay('sheepskin',(.35,.335,.32),.7); hf=S.clay('hoof',(.20,.19,.18),.5); ey=S.clay('ewe_eye',(.04,.036,.034),.08)
    for i in range(len(SH)):
        fl=FL[SH[i][4]][SH[i][7]]; P=sheep(i,0); o_=fl['off']; ob=S.mesh('s%d'%i,P[:o_[0]],fl['tri'],sk); [ob.data.materials.append(q) for q in (fc,hf,ey)]; ob.data.polygons.foreach_set('material_index',fl['mi'].astype(np.int32)); k=np.sqrt(20/fl['p']['per'])*(1.5 if SH[i][7] else 1.)
        O['sh%d'%i]=(ob,R.curves('w%d'%i,P[o_[0]:o_[1]].reshape(-1,8,3),.00095*k,.0004*k,fc),R.curves('c%d'%i,P[o_[1]:o_[2]].reshape(-1,8,3),.0008*k,.0003*k,fc)); O['off%d'%i]=o_
    cam=bpy.data.cameras.new('c'); cam.sensor_width=36; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.dof.use_dof=False; O['cam']=co; return O
def look(O,p,at,lens): d=mathutils.Vector(at)-mathutils.Vector(p); O['cam'].location=p; O['cam'].rotation_euler=d.to_track_quat('-Z','Y').to_euler(); O['cam'].data.lens=lens
def camera(O,f):
    u=f/(3*K.CYC); az=np.radians(30-14*u); D=6.7-.6*u; y=-K.v*f; at=np.array([.10,y-.05,.84]); p=at+D*np.array([np.sin(az),-np.cos(az),.20-.02*u]); d=mathutils.Vector(at-p); O['cam'].location=p; O['cam'].rotation_euler=d.to_track_quat('-Z','Y').to_euler(); O['cam'].data.lens=52
if __name__=='__main__':
    O=setup(); sc=bpy.context.scene; os.makedirs(OUT,exist_ok=True); a=sys.argv[1:]; fs=[int(a[1])] if a[0]=='still' else range(int(a[0]),int(a[1]),int(a[2]) if len(a)>2 else 1)
    for f in fs:
        p=f'{OUT}/{f:04d}.jpg'
        if a[0]!='still' and os.path.exists(p): continue
        t0=time.time(); o=parts(f)
        for n in o:
            if n in ('hair','beard','brow','lash','fringe','tassel'): putc(O[n],o[n])
            else: put(O[n],o[n])
        for i in range(len(SH)): P=sheep(i,f); o_=O['off%d'%i]; q=O['sh%d'%i]; put(q[0],P[:o_[0]]); putc(q[1],P[o_[0]:o_[1]]); putc(q[2],P[o_[1]:o_[2]])
        putc(O['grass'],grass(f)); camera(O,f); bt=os.environ.get('BEAT')
        if bt:
            y=-K.v*f; dof=O['cam'].data.dof; dof.use_dof=True; dof.aperture_fstop=float(os.environ.get('FST','2.2'))
            if bt=='a': b=o['band'].reshape(70,3400,3); G0=MA[f+K.PRE].reshape(nv,nx,3); e=G0[-6]; k=np.argmin(np.abs(e[:,0]+.09)+9*(e[:,1]<np.median(e[:,1]))); c=e[k]; look(O,(c[0]+.10,c[1]+1.02,c[2]+.03),(c[0]+.02,c[1],c[2]+.045),62); dof.focus_distance=1.0
            if bt=='b': look(O,(.95,y+4.7,1.05),(.02,y-.1,.86),40); dof.focus_distance=4.7; dof.aperture_fstop=5.6
            if bt=='solo':
                cam_=os.environ.get('CAM','front'); u=f/(K.NCYC*K.CYC); dof.aperture_fstop=5.6
                if cam_=='front': az=np.radians(34-22*u); D=5.6-.5*u; look(O,(D*np.sin(az),y-D*np.cos(az),1.02),(.02,y-.05,.92),50); dof.focus_distance=D
                elif cam_=='arms': look(O,(1.25,y-3.3,1.22),(-.02,y-.10,1.10),50); dof.focus_distance=3.4; dof.aperture_fstop=8.
                else: look(O,(5.6,y-.55,.98),(0,y-.05,.90),50); dof.focus_distance=5.6
            if bt=='all': look(O,(.02,y-7.0,1.50),(.02,y-.25,.82),41); dof.use_dof=False
            if bt=='all' and os.environ.get('CAM')=='john': look(O,(1.25,y-3.9,1.12),(.34,y-.05,1.06),50); dof.use_dof=True; dof.focus_distance=3.95; dof.aperture_fstop=4.
            if bt=='all' and os.environ.get('CAM')=='peter': look(O,(-1.38,y-4.7,.82),(-.40,y-1.45,.98),43); dof.use_dof=True; dof.focus_distance=2.95; dof.aperture_fstop=4.
            if bt=='c': g0=float(ground(np.array(.98),np.array(y-.72))); look(O,(1.62,y-2.75,g0+.62),(.86,y-.95,g0+.60),46); dof.focus_distance=1.62; dof.aperture_fstop=2.4
        sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=94; sc.render.filepath=os.path.abspath(p if a[0]!='still' else os.environ.get('NAME','walk_still.jpg')); t1=time.time(); bpy.ops.render.render(write_still=True); print('frame',f,'prep',round(t1-t0,1),'render',round(time.time()-t1,1),flush=True)
