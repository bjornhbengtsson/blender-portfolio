"""Cloth for the walk, starting from the finished standing drape, which is also its rest shape. python walk_sim.py"""
import sys, struct, time; sys.path.insert(0,'.')
import bpy, numpy as np, man, walk as K, studio as S, os
N,PRE=K.N,K.PRE; z=np.load('figure_w4.npz'); C=K.C0+K.OFF; B=K.B; sm=K.sm
bb=K.Bind(C,k=3); tv,tf=z['tunic_v'].astype(float),z['tunic_f']; mv,mf=z['mantle_v'].astype(float),z['mantle_f']; t0=time.time()
Ms=[K.mats(f-PRE)[0] for f in range(N)]; I=np.stack([np.eye(4)]*len(Ms[0]))
def anim(bind):
    """first seconds: from the stand into the stride, unseen"""
    P0=bind(I); out=np.zeros((N,)+P0.shape,np.float32); w0=np.array([0,-K.v,0])
    for f in range(N):
        P=bind(Ms[f]); 
        if f<PRE: k=float(sm(f/(BL-2.))); y=-K.v*(f-PRE); y0=-K.v*(f-PRE)*k+(1-k)*(-K.v*(-PRE)*.5)      # ease the ground speed in
        if f<PRE: Q=P-[0,y,0]; P=P0*(1-k)+Q*k+[0,yy[f],0]
        out[f]=P
    return out
BL=36; sp=K.v*sm(np.arange(PRE+1)/(BL*.8)); yy=np.r_[0,np.cumsum(-sp[1:])]; yy=yy-yy[PRE]; 
def pc2(path,A):
    with open(path,'wb') as h: h.write(b'POINTCACHE2\0'+struct.pack('<iiffi',1,A.shape[1],1.,1.,len(A))); h.write(A.astype('<f4').tobytes())
def cache(o,path): m=o.modifiers.new('mc','MESH_CACHE'); m.cache_format='PC2'; m.filepath=path; m.frame_start=1
def col(n,V,F,path,t,fr=8): o=S.mesh(n,V,F); cache(o,path); o.modifiers.new('c','COLLISION'); c=o.collision; c.thickness_outer=t; c.thickness_inner=.03; c.cloth_friction=fr; c.damping=.5; return o
def gust(f):
    """soft wind that swells and eases; settles to the standing drape's own breeze before the walk"""
    t=(f-PRE)/24.; e=float(sm(np.array((f-6)/36.))); return 1+e*(.55*np.sin(1.05*t-.4)+.28*np.sin(2.3*t+1.)+.10*np.sin(5.1*t))
def form(body,TU):
    """a smooth shoulder form for the mantle to lie on: chest and upper arms wrapped as one, so cloth cannot be pinched where the arm meets the body"""
    from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter
    W=K.RG.W; ix=lambda *p:[i for i,k in enumerate(K.ORD) if k.startswith(p)]; ub=np.unique(B); arm=W[:,ix('upperarm')].sum(1); fore=W[:,ix('lowerarm','wrist','meta','finger')].sum(1); oth=W[:,ix('neck02','neck03','head','eye','jaw','tongue','oris','upperleg','lowerleg')].sum(1); tor=ub[(arm[ub]<.35)&(fore[ub]<.05)&(oth[ub]<.5)]; ful=ub[(fore[ub]<.25)&(oth[ub]<.5)]
    from scipy.spatial import cKDTree; fw=fore[ub][cKDTree(C[ub]).query(tv)[1]]; aw=np.maximum(arm,fore)[ub][cKDTree(C[ub]).query(tv)[1]]; tq=np.flatnonzero((tv[:,2]>.70)&(fw<=1)); sk=np.flatnonzero((tv[:,2]>.70)&(aw<.3))        # the tunic's sleeves are inside the form too
    nz,na=40,96; H=np.linspace(.80,1.50,nz); th=np.arange(na)*2*np.pi/na; D=np.stack([np.cos(th),np.sin(th)],-1); Rr=np.zeros((2,N,nz,na)); CX=np.zeros((N,2))
    for f in range(N):
        P=body[f]; TT=TU[f][tq]; TS=TU[f][sk]; CX[f]=P[tor,:2].mean(0)
        for j,s_ in enumerate((tor,ful)):
            Q=P[s_]
            for i,h in enumerate(H):
                q=Q[np.abs(Q[:,2]-h)<.028][:,:2]-CX[f]; t_=TT if j else TS; q=np.concatenate([q,t_[np.abs(t_[:,2]-h)<.02][:,:2]-CX[f]]); e=ConvexHull(q).equations; dn=D@e[:,:2].T; Rr[j,f,i]=np.where(dn>1e-6,-e[:,2]/np.maximum(dn,1e-6),9).min(1)
    k=sm((H-.93)/.12)[None,:,None]*sm((np.arange(N)-4)/28.)[:,None,None]; Rm=Rr[0]*.985*(1-k)+Rr[1]*k; Rm=gaussian_filter(Rm,(1.2,1.0,1.2),mode=('nearest','nearest','wrap'))+.004; CX=gaussian_filter(CX,(1.2,0),mode='nearest')
    V=np.zeros((N,nz,na,3),np.float32); V[...,:2]=CX[:,None,None]+Rm[...,None]*D; V[...,2]=H[None,:,None]; i,j=np.meshgrid(np.arange(nz-1),np.arange(na),indexing='ij'); j1=(j+1)%na; F=np.stack([i*na+j,i*na+j1,(i+1)*na+j1,(i+1)*na+j],-1).reshape(-1,4); return V.reshape(N,-1,3),F
def start(): bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True); sc=bpy.context.scene; sc.render.fps=24; sc.frame_end=N; return sc
def run(sc,o,path,drv,pin,**kw):
    pc2('/tmp/drv.pc2',drv); cache(o,'/tmp/drv.pc2'); g=o.vertex_groups.new(name='pin'); [g.add([int(i)],float(pin[i]),'REPLACE') for i in np.flatnonzero(pin>0)]
    k0=o.shape_key_add(name='Basis'); k=o.shape_key_add(name='rest'); m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.rest_shape_key=k; s.vertex_group_mass='pin'; s.pin_stiffness=1.; s.quality=kw['q']; s.mass=kw['mass']; s.tension_stiffness=s.compression_stiffness=kw['st']; s.shear_stiffness=kw['st']*.35; s.bending_stiffness=kw['bend']; s.tension_damping=s.compression_damping=8; s.shear_damping=6; s.bending_damping=kw['bd']; s.air_damping=kw['air']
    c=m.collision_settings; c.collision_quality=3; c.distance_min=.005; c.use_self_collision=kw['self']; c.self_distance_min=.0025; c.self_friction=2; m.point_cache.frame_end=N; G_=kw['g']; sc.gravity=G_(0); a=np.zeros(drv.shape[1]*3,np.float32); out=np.zeros(drv.shape,np.float32)
    for f in range(1,N+1):
        sc.gravity=G_(f); sc.frame_set(f); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',a); out[f-1]=a.reshape(-1,3)
        if f%60==0: np.save(path.replace('.npy','_part.npy'),out[:f])
        if f%16==0: print(f,round(time.time()-t0),(out[f-1]-out[f-1].mean(0)).min(0).round(2),(out[f-1]-out[f-1].mean(0)).max(0).round(2),flush=True)
    np.save(path,out)
if __name__=='__main__':
    body=anim(bb); np.save('walk_body.npy',body); fing=K.RG.W[:,[i for i,k in enumerate(K.ORD) if k.startswith(('finger','toe','tongue','eye','oris','levator','orbic','oculi'))]].sum(1); bf=B[(fing[B]<.3).all(1)]; pc2('/tmp/wb.pc2',body)
    if 'mantle' not in sys.argv:
        sc=start(); col('body',body[0],bf,'/tmp/wb.pc2',.006); bt=K.Bind(tv); d=anim(bt); br=K.Bind(tv,bone=K.BONE['root']); dr=anim(br); bl=np.load('tunic.npz')['belt']; top=(tv[:,2]>1.46)&(np.abs(tv[:,0])<.17); pin=bl*1.+top*.55; d[:,bl]=dr[:,bl]
        run(sc,S.mesh('tunic',d[0],tf),'walk_tunic.npy',d,pin,q=7,mass=.16,st=18,bend=1.1,bd=1.2,air=1.2,self=False,g=lambda f:(-.35*gust(f),.25*gust(f),-9.8))
    T=np.load('walk_tunic.npy'); pc2('/tmp/wt.pc2',T); sc=start(); _fo=K.RG.W[:,[i for i,k in enumerate(K.ORD) if k.startswith(('lowerarm','wrist','meta','finger'))]].sum(1); lowf=bf[((_fo[bf]>.4)|(C[bf][:,:,2]<1.02)).all(1)]; tl=tf[(tv[tf][:,:,2]<1.10).all(1)]
    # one seamless form above the waist: nothing for the cloak to slip between
    col('arms',body[0],lowf,'/tmp/wb.pc2',.009,1.5); col('skirt',T[0],tl,'/tmp/wt.pc2',.006,5); fv,ff=form(body,T); pc2('/tmp/wf.pc2',fv); np.save('walk_form.npy',fv[::12]); col('form',fv[0],ff,'/tmp/wf.pc2',.007,5)
    w=np.load('mantle.npz'); nx,nv=int(w['nx']),int(w['nv']); s=np.linspace(-1.33,1.33,nx); bm=K.Bind(mv,k=6); d=anim(bm); pin=np.zeros((nv,nx)); L=mv.reshape(nv,nx,3)[0]
    for i in range(nx):
        a=abs(s[i]); top=1. if a<.36 else np.interp(a,[.36,.62],[1.,.45]) if s[i]<0 else np.interp(a,[.36,.80],[1.,.55]); lim=.66 if s[i]<0 else .82
        if a<lim: pin[0:3,i]=[top,top*.8,top*.5]
    print('mantle pins',(pin>0).sum(),flush=True); run(sc,S.mesh('mantle',d[0],mf),'walk_mantle.npy',d,pin.ravel(),q=9,mass=.40,st=26,bend=5.0,bd=3.0,air=1.6,self=True,g=lambda f:(-.78*gust(f),.62*gust(f),-9.75))
