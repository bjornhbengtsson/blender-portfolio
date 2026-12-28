"""Clay storyboard of the opening shot. python board.py 1 2 3 4 5 6"""
import os,sys,time; os.environ['BEAT']='board'; os.environ['TRAIL']='0'; os.environ.setdefault('RES','1280x720'); os.environ.setdefault('SPP','12')
import numpy as np,bpy,mathutils,pickle,walk_film as W,walk as K,studio as S,hair as R,folds,wind,ewes as E,ewe_rig as G
from nz import noise,fbm,sm,grid_faces
STOP=-4.2
import nature as N
ground=N.ground; W.ground=ground
W.SH=[(-1.72,-4.92,-.10,'peter',11,1.04,.15,1),(-2.60,-3.12,-1.00,'graze',6,1.,.7,0),(-2.32,-4.45,-.22,'look',0,1.,.1,1),(-2.02,-5.85,-.25,'look',2,1.10,.3,1),(-1.18,-4.50,2.65,'look',1,.60,.2,0),(-.76,-4.62,-.10,'look',9,.82,.95,1),(-3.42,-4.30,2.45,'look',5,.92,.6,1),(-1.15,-6.25,-.10,'graze',7,.92,.8,1),(-2.85,-5.55,-.45,'graze',8,.97,.9,1),(-3.75,-5.15,-.70,'rest',3,1.,.4,1),(-1.90,-1.80,-.10,'look',4,1.,.5,0)]
JX,JY,JT,JS=-1.40,-3.62,2.25,.88
def stand(y0):
    M=np.stack([np.eye(4)]*(len(K.ORD)+1)); o={k:z_.astype(float) for k,z_ in ((n,W.z[n+'_v']) for n in ('body','head','eyes','staff','sandal','belt','rod','tunic','mantle'))}; w=dict(V=o['mantle'],F=W.z['mantle_f'],nx=W.nx,nv=W.nv); o['band']=folds.letters(w,ref=W.ref)[0]; fr=folds.fringe(w)[:,np.linspace(0,11,10).round().astype(int)]; e=W.z['fringe'][W.HR:]; o['fringe']=np.concatenate([fr[:W.HR],e]) if len(fr)>=W.HR else np.concatenate([fr,e]); o['tassel']=folds.tzitzit(w)
    h=wind.blow(W.hair.astype(float),(-.62,.78,.05),.30,t=1.,own=W.own); lz=h[...,2].min(1)<1.62; q=h[lz]
    for V,F in ((o['tunic'],W.z['tunic_f']),(o['mantle'],W.z['mantle_f'])): k=(V[F][:,:,2]>1.33).all(1); q=wind.clear(q,V,F[k],.004,.05)
    h[lz]=q; o['hair'],o['beard'],o['brow'],o['lash']=h,W.z['beard'],W.z['brow'],W.z['lash']; return {k:np.asarray(v,float)+[0,y0,0] for k,v in o.items()}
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
def tint(obs,k,head=None):
    for ob in obs: c=np.array(WOOL[k%8]); ob.color=(*(c*(head or 1) if ('cr' in ob.name or 'head' in ob.name) else c),1)
near_w={11:2,6:3,0:0,2:4,1:3,9:5,5:1,7:6,8:7,3:0,4:7}
for i_,q in enumerate(W.SH): tint(O['sh%d'%i_],near_w[q[4]],.7 if q[4] in(0,8,6) else None)
print('line parts',[o_.name for o_ in O['sh0']])
# the rest of the flock, shoulder to shoulder, spilling down the hill to the right
r=np.random.RandomState(12); src=[i for i in range(len(W.SH)) if W.SH[i][3] in('graze','look','peter') and W.SH[i][4]!=1 and W.SH[i][7]]; pts=[(q[0],q[1],q[2],q[5]) for q in W.SH]+[(JX,JY,JT,JS)]; far=[]
def ends(x,y,a,s): d=np.array([np.sin(a),-np.cos(a)])*.33*s; c=np.array([x,y]); return np.stack([c-d,c-d*.33,c+d*.33,c+d])
E_=[ends(*q) for q in pts]
for k in range(16000):
    if len(far)>=64: break
    t=r.uniform(0,1)**1.25; y=-5.2-19*t; x=-1.55-10.5*t**.9+r.normal(0,.85+1.0*t); a=r.normal(-.35,.55) if r.uniform()>.16 else r.uniform(1.6,3.2); s=r.uniform(.9,1.05); e_=ends(x,y,a,s)
    if x>-.55 or min(np.linalg.norm(e_[:,None]-q[None],axis=-1).min() for q in E_)<.50+.10*t: continue
    E_.append(e_); far.append((x,y,a,s))
last=-1
for x,y,a,s in far:
    i=src[r.randint(len(src))]; i=src[(src.index(i)+1)%len(src)] if i==last else i; last=i; kw=int(r.choice(8,p=[.2,.14,.12,.16,.08,.12,.05,.13])); q=W.SH[i]; m=mathutils.Matrix.Translation((x,y,float(ground(x,y))))@mathutils.Matrix.Rotation(a-q[2],4,'Z')@mathutils.Matrix.Scale(s,4)@mathutils.Matrix.Translation((-q[0],-q[1],-float(ground(q[0],q[1]))))
    for ob in O['sh%d'%i]: c=bpy.data.objects.new('far',ob.data); c.matrix_world=m; sc.collection.objects.link(c); tint([c],kw,.65 if kw%3==0 else None)
print('flock',len(far)+12,flush=True)
W.FL=None; import gc,resource; gc.collect(); sc.cycles.debug_use_hair_bvh=False; mem=lambda t:print(t,open('/proc/self/status').read().split('VmRSS:')[1].split('kB')[0].strip(),flush=True); mem('before')
N.build(np.array([(q[0],q[1]) for q in pts]+[(q[0],q[1]) for q in far])); O['grass']=bpy.data.objects['grass']; W.GR.clear(); W.GR.update(N.GR); O['cam'].data.clip_end=20000
if N.COL:
    for n,c in dict(clay=(.42,.24,.14),tunic=(.62,.50,.36),mantle=(.33,.34,.25),hair=(.030,.014,.008),strap=(.12,.06,.03),st=(.19,.085,.035),belt=(.22,.12,.06),rod=(.16,.08,.04),sheepskin=(.20,.12,.075),hoof=(.05,.035,.025)).items(): bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
import ctypes; ctypes.CDLL('libc.so.6').malloc_trim(0); sc.cycles.use_auto_tile=True; sc.cycles.tile_size=512; mem('built'); sc.view_settings.exposure=float(os.environ.get('EXP','.40'))
# John, on the full face rig
J=G.Ewe(pickle.load(open('ewes/10.pkl','rb'))); fc,sk,hf=[bpy.data.materials[n] for n in('fleece','sheepskin','hoof')]; ey=[S.clay('pup',(.018,.015,.013),.04),S.clay('iris',(.34,.30,.26),.10),S.clay('white',(.62,.61,.59),.18)]
def john(**k):
    r_=J.frame(**k); c,s=np.cos(JT-np.pi/2),np.sin(JT-np.pi/2); g0=float(ground(JX,JY)); o={}
    for n,V in r_.items():
        sh=V.shape; P=V.reshape(-1,3); head=n not in('body','fleece'); P=W.lying(P,J.S['drop']) if not head else P-[0,0,J.S['drop']]; P=P*JS; o[n]=np.stack([P[:,0]*c-P[:,1]*s+JX,P[:,0]*s+P[:,1]*c+JY,P[:,2]+g0],-1).reshape(sh)
    return o
ASLEEP=dict(neck=-.50,head=.02,turn=-.12,roll=.06,lids=1.,low=.25,smile=.5,ears=((-.12,-.1),(-.10,-.1)),wind=.35,t=1.,wdir=(-.3,.9,0)); AWAKE=dict(ASLEEP,lids=.10,low=.16,gaze=(.02,.06,-.16),brow=.5,smile=.8,ears=((.25,-.30),(.25,-.30)))
r0=john(**ASLEEP); s_=J.S; o_=s_['off']; Fs=[];M=[]
for j,n in enumerate(E.PARTS[:5]):
    q=s_['F'][n]; q=q if q.shape[1]==3 else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); m=np.zeros(len(q),int)+(2 if n=='hoof' else 0)
    if n=='body': m[~s_['bare'][q].any(1)]=1
    Fs.append(q+o_[j]); M.append(m)
for q in ey: q.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=1.
JO={}; ob=S.mesh('jb',r0['body'],np.concatenate(Fs),sk); [ob.data.materials.append(q) for q in(fc,hf)]; ob.data.polygons.foreach_set('material_index',np.concatenate(M).astype(np.int32)); JO['body']=ob; JO['fleece']=R.curves('jf',r0['fleece'],.00088,.00035,fc); JO['crown']=R.curves('jc',r0['crown'],.0008,.0003,fc); tint([JO['body'],JO['fleece'],JO['crown']],3)
for m in 'LR':
    ob=S.mesh('je'+m,r0['ball'+m],J.eF,ey[0]); [ob.data.materials.append(q) for q in ey[1:]]; ob.data.polygons.foreach_set('material_index',J.eM.astype(np.int32)); JO['ball'+m]=ob
    for n in('up','lo'): JO[n+m]=S.mesh('j'+n+m,r0[n+m],J.lF,sk)
    JO['lash'+m]=R.curves('jl'+m,r0['lash'+m].reshape(-1,8,3),.00026,.00008,hf)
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
    for n,V in john(**k).items(): (W.putc if n[:4] in('flee','crow','lash') else W.put)(JO[n],V)
def cam(p,at,lens,fst,foc=None): W.look(O,p,at,lens); d=O['cam'].data.dof; d.use_dof=True; d.aperture_fstop=fst; d.focus_distance=float(np.linalg.norm(np.array(p)-at)) if foc is None else foc
def board(n):
    y=lambda f:-K.v*f; CL[0]=None; kl.energy=0.
    if n==1: o=stand(0.); show(o); g=o['mantle'].reshape(W.nv,W.nx,3)[-6]; b=o['band']; c=b.mean(0); KL.location=(c[0]-.85,c[1]+.42,c[2]+.30); KL.rotation_euler=(mathutils.Vector(c)-KL.location).to_track_quat('-Z','Y').to_euler(); kl.energy=7.; cam((c[0]+.10,c[1]+1.05,c[2]+.06),(c[0]+.01,c[1],c[2]+.03),58,3.2); f=0
    if n==2: f=44; show(W.parts(f)); cam((.42,y(f)+2.9,.80),(-.10,y(f)-.35,1.03),34,4.)
    if n in(3,4):
        f=(114,138)[n-3]; show(W.parts(f)); k=(ASLEEP,AWAKE)[n-3]; pose_john(k); h=john(**k)['ballL']; h=np.concatenate([h,john(**k)['ballR']]).mean(0); hd=h; print('line john',h); CL[0]=((h[0]+.34,h[1]+.80,h[2]+.10),tuple(h)); cp=h+[.34,.80,.10]; fw=np.array([-.21,-.85,-.08]); fw/=np.linalg.norm(fw); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); q=cp+fw*.84-rt*.16; N.caterpillar(np.array([q[0],q[1],float(ground(q[0],q[1]))]),N.M_['stalk'],N.M_['cat'],np.random.RandomState(2)); q=cp+fw*1.15-rt*.10+[0,0,.17]; N.butterfly(q,1.1,.85,.030,N.M_['fly'],N.M_['bb']); KL.location=(h[0]+.30,h[1]+.85,h[2]+.42); KL.rotation_euler=(mathutils.Vector(h)-KL.location).to_track_quat('-Z','Y').to_euler(); kl.energy=3.2; cam((h[0]+.34,h[1]+.80,h[2]+.10),(h[0]+.13,h[1]-.05,h[2]+.02),35,3.2,float(np.linalg.norm([.34,.80,.10])))
    if n in(5,6): f=137; show(stand(STOP)); pose_john(AWAKE)
    if n==5: gm=float(ground(-1.9,-1.8)); cam((-1.62,-1.10,1.02+gm),(-1.83,-2.03,.62+gm),38,3.2)
    if n==6: gz=float(ground(0,STOP)); cam((-1.36,STOP+3.75,gz+1.12),(-1.36,STOP,gz+.85),33,11.,3.9)
    W.putc(O['grass'],grass(f)); sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=94; sc.render.filepath=os.path.abspath('board_%d.jpg'%n); t0=time.time(); bpy.ops.render.render(write_still=True); mem('rendered'); print('board',n,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: board(int(n))
