"""Clay storyboard of the opening shot. python board.py 1 2 3 4 5 6"""
import os,sys,time; os.environ['BEAT']='board'; os.environ['TRAIL']='0'; os.environ.setdefault('RES','1280x720'); os.environ.setdefault('SPP','12')
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'.'] if '__file__' in globals() else []
import numpy as np,bpy,mathutils,pickle,walk_film as W,walk as K,studio as S,hair as R,folds,wind,ewes as E,ewe_rig as G
from nz import noise,fbm,sm,grid_faces
STOP=-4.2
import nature as N
ground=N.ground; W.ground=ground
import layout
W.SH,FARP=layout.flock()
if sys.argv[1:]==['2']: W.SH[0]=(-1.9,-1.8,-.10,'look',4,1.,.5,0)     # Mop, before she follows him in
JX,JY,JT,JS=-1.40,-2.75,1.62,.88               # where he sleeps
UP=(-1.33,-6.22,2.02)                          # where he stands at the end, turned back to his Shepherd
def stand(y0,yaw=0.):
    M=np.stack([np.eye(4)]*(len(K.ORD)+1)); o={k:z_.astype(float) for k,z_ in ((n,W.z[n+'_v']) for n in ('body','head','eyes','staff','sandal','belt','rod','tunic','mantle'))}; w=dict(V=o['mantle'],F=W.z['mantle_f'],nx=W.nx,nv=W.nv); o['band']=folds.letters(w,ref=W.ref)[0]; fr=folds.fringe(w)[:,np.linspace(0,11,10).round().astype(int)]; e=W.z['fringe'][W.HR:]; o['fringe']=np.concatenate([fr[:W.HR],e]) if len(fr)>=W.HR else np.concatenate([fr,e]); o['tassel']=folds.tzitzit(w)
    h=wind.blow(W.hair.astype(float),(-.62,.78,.05),.30,t=1.,own=W.own); lz=h[...,2].min(1)<1.62; q=h[lz]
    for V,F in ((o['tunic'],W.z['tunic_f']),(o['mantle'],W.z['mantle_f'])): k=(V[F][:,:,2]>1.33).all(1); q=wind.clear(q,V,F[k],.004,.05)
    h[lz]=q; o['hair'],o['beard'],o['brow'],o['lash']=h,W.z['beard'],W.z['brow'],W.z['lash']; c,s=np.cos(yaw),np.sin(yaw); Rz=np.array([[c,s,0],[-s,c,0],[0,0,1.]]); return {k:np.asarray(v,float)@Rz+[0,y0,0] for k,v in o.items()}
_sheep=W.sheep
def shaggy(i,f):
    """the painting's wool: long, heavy, parted down the spine and hanging; backs broad and level, not round"""
    P=_sheep(i,f); q=W.SH[i]; S0=W.FL[q[4]][q[7]] if W.FL else None
    if S0 is None: return P
    x0,y0,yaw,s=q[0],q[1],q[2],q[5]; g=float(ground(np.array(x0),np.array(y0))); hx,hy=np.sin(yaw),-np.cos(yaw); D=P-[x0,y0,g]; al=D[:,0]*hx+D[:,1]*hy; la=-D[:,0]*hy+D[:,1]*hx; z=D[:,2]/s; k=sm(z,.22,.42)*(1-sm(al/s,.30,.45)); wide=1+k*(.10*(1-sm(z,.40,.62))-.03); la2=la*wide; top=.60*S0['p'].get('hs',1.)if False else np.percentile(z[al<.2*s],99); z2=z-k*.30*np.clip(z-(top-.10),0,1)+0*z; P=np.stack([x0+al*hx-la2*hy,y0+al*hy+la2*hx,g+z2*s],-1)
    o=S0['off']; Q=P[o[0]:o[1]].reshape(-1,8,3); r0=Q[:,:1].copy(); tt=np.linspace(0,1,8)[None,:]; up=np.clip((r0[:,0,2]-g)/s/top,0,1); Q=r0+(Q-r0)*.85; L=(.036+.045*sm(up,.35,.85)*(1.3 if q[4] in(4,0,7) else .8))*s; rs=np.random.RandomState(i); cl=np.round(r0[:,0]/.03).astype(int); rn=np.abs(np.sin(cl@np.array([12.9,78.2,37.7]))*43758.5)%1; L=L*(.65+.7*rn)*(1-.80*sm(up,.80,.97)); sd=np.tanh(((r0[:,0,0]-x0)*(-hy)+(r0[:,0,1]-y0)*hx)/(.075*s)); fl=(sm(up,.80,.97)*.030*s)[:,None]*tt; Q[...,0]+=sd[:,None]*(-hy)*fl-hx*fl*.8; Q[...,1]+=sd[:,None]*hx*fl-hy*fl*.8; Q[...,2]-=L[:,None]*tt**1.35; Q[...,0]+=(sd*(-hy)*L*.38)[:,None]*tt**.8; Q[...,1]+=(sd*hx*L*.38)[:,None]*tt**.8; P[o[0]:o[1]]=Q.reshape(-1,3); return P
W.sheep=shaggy
O=W.setup(); sc=bpy.context.scene
for n in ('land','stones','scrub','grass'): bpy.data.objects.remove(bpy.data.objects[n])
[bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.type=='LIGHT']
def sun(d,e,a,c): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=a; l.color=c; ob=bpy.data.objects.new('s',l); ob.rotation_euler=mathutils.Vector(d).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(ob)
sun((.62,1.,-.30),17.,.014,(1,.60,.25) if N.COL else (1,.985,.96))
sun((.25,-.9,-.42),.38,.9,(.75,.85,1) if N.COL else (.93,.96,1))
# wool glows where the sun comes through it
fm=bpy.data.materials['fleece']; t=fm.node_tree; tl=t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.95,.62,.28,1) if N.COL else (.80,.78,.74,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.36; t.links.new(t.nodes['Principled BSDF'].outputs[0],mx.inputs[1]); t.links.new(tl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs['Surface'])
# every fleece its own: ObjectInfo colour, dark at the skin, brighter where the lock ends
WOOL=[(.60,.50,.36),(.52,.41,.27),(.40,.30,.20),(.66,.58,.45),(.33,.235,.155),(.47,.40,.31),(.24,.165,.11),(.56,.46,.32)] if N.COL else [(v,v*.985,v*.95) for v in(.47,.38,.29,.55,.23,.42,.17,.50)]
oi=t.nodes.new('ShaderNodeObjectInfo'); hi=t.nodes.new('ShaderNodeHairInfo'); cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.30,.27,.25,1); cr.color_ramp.elements[1].color=(1.35,1.32,1.26,1); cr.color_ramp.elements[1].position=.95; mu=t.nodes.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1.; t.links.new(hi.outputs['Intercept'],cr.inputs[0]); t.links.new(oi.outputs['Color'],mu.inputs[1]); t.links.new(cr.outputs[0],mu.inputs[2]); t.links.new(mu.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); t.links.new(mu.outputs[0],tl.inputs[0])
st_=bpy.data.materials['sheepskin'].node_tree; so=st_.nodes.new('ShaderNodeObjectInfo'); st_.links.new(so.outputs['Color'],st_.nodes['Principled BSDF'].inputs['Base Color'])
SKIN=[(.22,.13,.08),(.13,.075,.048),(.30,.20,.13),(.06,.036,.026),(.40,.29,.20)] if N.COL else [(v,v*.97,v*.93) for v in(.33,.20,.42,.075,.52)]
def tint(obs,k,head=None,skin=None):
    for ob in obs:
        if ob.type=='MESH': ob.color=(*SKIN[k%5 if skin is None else skin],1); continue
        c=np.array(WOOL[k%8]); ob.color=(*(c*(head or 1) if ('cr' in ob.name or 'head' in ob.name) else c),1)
near_w={11:2,6:3,0:0,2:5,1:3,9:5,5:6,7:6,8:7,3:0,4:7}
for i_,q in enumerate(W.SH): tint(O['sh%d'%i_],near_w[q[4]],.7 if q[4] in(0,8,6) else .35 if q[4]==2 else None,3 if q[4]==2 else None)
print('line parts',[o_.name for o_ in O['sh0']])
# the rest of the flock, shoulder to shoulder, spilling down the hill to the right
r=np.random.RandomState(12); src=[i for i in range(len(W.SH)) if W.SH[i][4] not in(1,2,4,0) and W.SH[i][7]]; pts=[(q[0],q[1],q[2],q[5]) for q in W.SH]; far=[]
def ends(x,y,a,s): d=np.array([np.sin(a),-np.cos(a)])*.33*s; c=np.array([x,y]); return np.stack([c-d,c-d*.33,c+d*.33,c+d])
far=[(x,y,a+r.normal(0,.12),None) for x,y,a in FARP]
last=-1
for x,y,a,s in far:
    i=src[r.randint(len(src))]; i=src[(src.index(i)+1)%len(src)] if i==last else i; last=i; kw=int(r.choice(8,p=[.2,.14,.12,.16,.08,.12,.05,.13])); q=W.SH[i]; s=layout.place(600,600,100,0,q[4])[2]/q[5]*r.uniform(.93,1.07); m=mathutils.Matrix.Translation((x,y,float(ground(x,y))))@mathutils.Matrix.Rotation(a-q[2],4,'Z')@mathutils.Matrix.Scale(s,4)@mathutils.Matrix.Translation((-q[0],-q[1],-float(ground(q[0],q[1]))))
    for ob in O['sh%d'%i]: c=bpy.data.objects.new('far',ob.data); c.matrix_world=m; sc.collection.objects.link(c); tint([c],kw,.65 if kw%3==0 else None)
print('flock',len(far)+12,flush=True)
W.FL=None; import gc,resource; gc.collect(); sc.cycles.debug_use_hair_bvh=False; mem=lambda t:print(t,open('/proc/self/status').read().split('VmRSS:')[1].split('kB')[0].strip(),flush=True); mem('before')
N.build(np.array([(q[0],q[1]) for q in pts]+[(q[0],q[1]) for q in far])); O['grass']=bpy.data.objects['grass']; W.GR.clear(); W.GR.update(N.GR); O['cam'].data.clip_end=20000
if N.COL:
    for n,c in dict(clay=(.42,.24,.14),tunic=(.62,.50,.36),mantle=(.33,.34,.25),hair=(.030,.014,.008),strap=(.12,.06,.03),st=(.19,.085,.035),belt=(.22,.12,.06),rod=(.16,.08,.04),hoof=(.05,.035,.025)).items(): bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)

if N.COL: import glory; glory.materials()
import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0); sc.cycles.use_auto_tile=True; sc.cycles.tile_size=512; mem('built'); sc.view_settings.exposure=float(os.environ.get('EXP','.40'))
# John, on the full face rig
J=G.Ewe(pickle.load(open('ewes/10.pkl','rb'))); fc,sk,hf=[bpy.data.materials[n] for n in('fleece','sheepskin','hoof')]; ey=[S.clay('pup',(.018,.015,.013),.04),S.clay('iris',(.34,.30,.26),.10),S.clay('white',(.62,.61,.59),.18)]
def sweep(P,Rr,k=14):
    u=np.linspace(0,1,len(P)); v=np.linspace(0,1,40); from scipy.interpolate import PchipInterpolator as I_; C=np.stack([I_(u,np.array(P)[:,a])(v) for a in range(3)],-1); rr=I_(u,Rr)(v); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; A=np.cross(T,[0,1,0]); A/=np.linalg.norm(A,axis=1)[:,None]; B=np.cross(T,A); th=np.arange(k)*2*np.pi/k; return (C[:,None]+rr[:,None,None]*(A[:,None]*np.cos(th)[None,:,None]+B[:,None]*np.sin(th)[None,:,None])).reshape(-1,3)
LEGS=np.concatenate([sweep([(.20,m*.10,.14),(.33,m*.115,.085),(.455,m*.105,.060),(.500,m*.095,.048),(.455,m*.080,.026),(.36,m*.065,.022),(.27,m*.055,.022),(.235,m*.052,.024)],[.055,.042,.034,.030,.024,.019,.021,.017]) for m in(-1,1)])
FUR={}
def john(at=None,**k):
    r_=J.frame(**k); lie=at is None; X0,Y0,T0=(JX,JY,JT) if lie else at; c,s=np.cos(T0-np.pi/2),np.sin(T0-np.pi/2); g0=float(ground(X0,Y0))-(.035 if lie else .0); o={}; r_['legs']=LEGS+[0,0,J.S['drop'] if lie else -5.]
    for n,V in r_.items():
        sh=V.shape; P=V.reshape(-1,3); body=n in('body','fleece'); P=W.lying(P,J.S['drop']) if body and lie else P-[0,0,J.S['drop'] if lie or n=='legs' else 0.]; P=P*JS; o[n]=np.stack([P[:,0]*c-P[:,1]*s+X0,P[:,0]*s+P[:,1]*c+Y0,P[:,2]+g0],-1).reshape(sh)
    if not lie: Q=o['fleece']; tt=np.linspace(0,1,8)[None,:]; Q[...,2]-=.042*tt**1.35*np.clip((Q[:,:1,2]-g0)/.30,0,1)
    if FUR:
        B=o['body']; tr=FUR['tri']; A=B[tr]; n=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; p=(A*FUR['b'][...,None]).sum(1); cr=o['crown'].reshape(-1,3).mean(0); H=B[FUR['h0']:FUR['h1']]; mz=H[np.argmax(np.linalg.norm(H-cr,axis=1))]; hd=FUR['part']==1; fl=np.where(hd[:,None],cr-mz,p-cr); fl=np.where((FUR['part']==0)[:,None],[0,0,-1.],fl); fl=fl/np.linalg.norm(fl,axis=1)[:,None]; fl=fl-n*(fl*n).sum(1)[:,None]; fl/=np.linalg.norm(fl,axis=1)[:,None]+1e-9; d=fl*.92+n*.34+FUR['j']*.16; L=FUR['L'][:,None,None]*JS
        ec=[o['ball'+m].mean(0) for m in'LR']; de=np.min([np.linalg.norm(p-e,axis=1) for e in ec],0); dm=np.linalg.norm(p-mz,axis=1); L=L*np.clip((de-.0150)/.010,0,1)[:,None,None]*np.clip((dm-.012)/.05,.25,1)[:,None,None]; t=np.linspace(0,1,4)[None,:,None]; o['fur']=p[:,None]+(d[:,None]*t-n[:,None]*.30*t**2)*L-n[:,None]*.0002
    return o
ASLEEP=dict(neck=-.44,head=.10,turn=.34,roll=.05,lids=1.,low=.25,smile=.9,ears=((-.12,-.1),(-.10,-.1)),wind=.35,t=1.,wdir=(-.3,.9,0)); AWAKE=dict(ASLEEP,neck=-.24,head=.13,lids=.0,low=.13,gaze=(.04,.10,-.10),brow=1.,smile=1.35,ears=((.14,-.25),(.14,-.25)))
# after he has passed: head up, resting, turned to him
REST=dict(at=UP,neck=.34,head=-.16,turn=.14,roll=.03,lids=.02,low=.08,gaze=(.34,.12,0.),brow=.9,smile=1.,ears=((.10,-.10),(.10,-.10)),wind=.35,t=1.,wdir=(-.3,.9,0))
r0=john(**ASLEEP); s_=J.S; o_=s_['off']; Fs=[];M=[]
for j,n in enumerate(E.PARTS[:5]):
    q=s_['F'][n]; q=q if q.shape[1]==3 else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); m=np.zeros(len(q),int)+(2 if n=='hoof' else 0)
    if n=='body': m[~s_['bare'][q].any(1)]=1
    Fs.append(q+o_[j]); M.append(m)
tri=np.concatenate(Fs); mt=np.concatenate(M); ok=(mt==0)&(tri.max(1)<len(r0['body'])); T_=tri[ok]; A=r0['body'][T_]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); pt=np.searchsorted(o_[1:5],T_[:,0],side='right'); w_=ar*np.where(pt==0,.10,1.); rf=np.random.RandomState(9); ii=rf.choice(len(T_),90000,p=w_/w_.sum()); bc=rf.dirichlet((1,1,1),90000); FUR.update(tri=T_[ii],b=bc,part=pt[ii],h0=o_[1],h1=o_[2],j=rf.normal(0,1,(90000,3)),L=rf.uniform(.0055,.0105,90000)); r0=john(**ASLEEP)
for q in ey: q.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=1.
JO={}; ob=S.mesh('jb',r0['body'],np.concatenate(Fs),sk); [ob.data.materials.append(q) for q in(fc,hf)]; ob.data.polygons.foreach_set('material_index',np.concatenate(M).astype(np.int32)); JO['body']=ob; JO['fleece']=R.curves('jf',r0['fleece'],.00088,.00035,fc); JO['crown']=R.curves('jc',r0['crown'],.0008,.0003,fc); tint([JO["body"],JO["fleece"],JO["crown"]],0,None,0)
fm_=N.mat('johnfur',.31,(.25,.155,.095),.75,.12,(.38,(.40,.265,.165)),.2); JO['fur']=R.curves('jfur',r0['fur'],.00021,.00006,fm_); JO['fur'].data.materials[0]=fm_
lg=[np.array(grid_faces(40,14,True))+k*560 for k in(0,1)]; JO['legs']=S.mesh('jlegs',r0['legs'],np.concatenate(lg),sk)
for m in 'LR':
    ob=S.mesh('je'+m,r0['ball'+m],J.eF,ey[0]); [ob.data.materials.append(q) for q in ey[1:]]; ob.data.polygons.foreach_set('material_index',J.eM.astype(np.int32)); JO['ball'+m]=ob
    for n in('up','lo'): JO[n+m]=S.mesh('j'+n+m,r0[n+m],J.lF,sk)
    JO['lash'+m]=R.curves('jl'+m,r0['lash'+m].reshape(-1,8,3),.00026,.00008,hf)
tint([JO[k] for k in JO if k[:2] in('up','lo','le')],0,None,0)
CV=('hair','beard','brow','lash','fringe','tassel')
kl=bpy.data.lights.new('catch','AREA'); kl.size=.16; kl.energy=0.; kl.color=(1,.97,.93); KL=bpy.data.objects.new('catch',kl); sc.collection.objects.link(KL)
CL=[None]
def grass(f):
    o=W.grass(f)
    if CL[0] is not None:                       # nothing crosses the lens or his face
        p,a=map(np.array,CL[0]); u=(o-p)@(a-p)/((a-p)@(a-p)); d=np.linalg.norm(o-p-np.clip(u,0,1)[...,None]*(a-p),axis=-1); hit=((u<1)&(d<.05+.15*np.clip(u,0,1))).any(1); o[hit]=o[hit][:,:1]+(o[hit]-o[hit][:,:1])*.25
    return o
def show(o):
    for n in o: (W.putc if n in CV else W.put)(O[n],o[n])
def pose_john(k):
    for n,V in john(**k).items(): (W.putc if (n[:4] in('flee','crow','lash') or n=='fur') else W.put)(JO[n],V)
def cam(p,at,lens,fst,foc=None): W.look(O,p,at,lens); d=O['cam'].data.dof; d.use_dof=True; d.aperture_fstop=fst; d.focus_distance=float(np.linalg.norm(np.array(p)-at)) if foc is None else foc
def board(n):
    y=lambda f:-K.v*f; CL[0]=None; kl.energy=0.
    if n==1: o=stand(0.); show(o); g=o['mantle'].reshape(W.nv,W.nx,3)[-6]; b=o['band']; c=b.mean(0); KL.location=(c[0]-.85,c[1]+.42,c[2]+.30); KL.rotation_euler=(mathutils.Vector(c)-KL.location).to_track_quat('-Z','Y').to_euler(); kl.energy=7.; cam((c[0]+.10,c[1]+1.05,c[2]+.06),(c[0]+.01,c[1],c[2]+.03),58,3.2); f=0
    if n==2: bpy.data.objects['insects'].hide_render=N.COL; f=44; show(W.parts(f)); cam((.42,y(f)+2.9,.80),(-.10,y(f)-.35,1.03),34,4.)
    if n in(3,4):
        f=(86,112)[n-3]; show(W.parts(f)); k=(ASLEEP,AWAKE)[n-3]; pose_john(k); h=john(**k)['ballL']; h=np.concatenate([h,john(**k)['ballR']]).mean(0); hd=h; print('line john',h); CL[0]=((h[0]+.34,h[1]+.80,h[2]+.10),tuple(h)); cp=h+[.34,.80,.10]; fw=np.array([-.21,-.85,-.08]); fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); q=cp+fw*.84-rt*.17; print('line cat',q); N.caterpillar(np.array([q[0],q[1],float(ground(q[0],q[1]))]),N.M_['stalk'],N.M_['cat'],np.random.RandomState(2)); q=cp+fw*1.15-rt*.10+[0,0,.17]; N.butterfly(q,1.1,.85,.030,N.M_['fly'],N.M_['bb']); KL.location=(h[0]+.30,h[1]+.85,h[2]+.42); KL.rotation_euler=(mathutils.Vector(h)-KL.location).to_track_quat('-Z','Y').to_euler(); kl.energy=3.2; cam((h[0]+.34,h[1]+.80,h[2]+.10),(h[0]+.13,h[1]-.05,h[2]+.02),35,3.2,float(np.linalg.norm([.34,.80,.10])))
    if n in(5,6): f=137; show(stand(STOP,-.36)); pose_john(REST); h=john(**REST)['ballR'].mean(0); KL.location=(h[0]+.05,h[1]+1.0,h[2]+.35); KL.rotation_euler=(mathutils.Vector(h)-KL.location).to_track_quat('-Z','Y').to_euler(); kl.size=.5; kl.energy=1.3 if n==6 else 0.
    if n==5: mx_,my_=W.SH[0][:2]; gm=float(ground(mx_,my_)); cam((mx_+.24,my_+.74,.90+gm),(mx_+.05,my_-.22,.50+gm),38,3.2)
    if n==6: gz=float(ground(0,STOP)); cam((-1.36,STOP+3.75,gz+1.12),(-1.36,STOP,gz+.85),33,11.,3.9)
    W.putc(O['grass'],grass(f)); out=os.path.abspath('board_%d.jpg'%n); im=sc.render.image_settings; t0=time.time()
    if N.COL: im.file_format='PNG'; im.color_mode='RGB'; im.color_depth='16'; sc.render.filepath='/tmp/raw%d.png'%n; bpy.ops.render.render(write_still=True); glory.finish('/tmp/raw%d.png'%n,out)
    else: im.file_format='JPEG'; im.quality=94; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
    mem('rendered'); print('board',n,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: board(int(n))
