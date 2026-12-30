"""The last frame, grown out of the walking shot: he comes to rest among them. Real simulated cloth, no tracing. env COLOR RES SPP WOOL F"""
import os,sys; sys.argv=['x']; src=open('board.py').read(); src=src[:src.index("# John, on the full face rig")]
import numpy as np
F=int(os.environ.get('F','137')); Y0=-4.2; HX=0.
# who, dx (+ is picture left), dy (+ is toward us), yaw (0 looks away, + turns to picture left), pose, extras
NEAR=[(10,1.25,.0,-1.42,'adore',dict(neck=.0,head=.12,nyaw=.0,hyaw=.10,look=(.08,.20))),
 (9,-.80,-.62,1.15,'adore',dict(neck=.10,nyaw=.05,hyaw=.05)),
 (0,-1.62,.70,.50,'stand',dict(neck=-.12,nyaw=.25,hyaw=.1)),
 (1,-.98,.55,.50,'adore',{}),
 (4,2.45,.62,-1.05,'stand',dict(neck=-.12,nyaw=-.1)),
 (2,-2.45,-.75,.95,'graze',dict(nyaw=.1)),
 (6,1.75,-1.05,-.95,'graze',{}),
 (5,-1.55,-2.0,2.35,'stand',dict(neck=-.05,head=.05)),
 (7,.95,-2.35,-2.75,'awake',{}),
 (8,-2.62,.80,.62,'walk',dict(nyaw=.2)),
 (11,-.55,-3.6,-.25,'stand',dict(neck=.12)),
 (3,3.1,.15,-1.2,'asleep',{})]
r=np.random.RandomState(8); FAR_=[]; P0=[(q[1],q[2]) for q in NEAR]+[(0,0)]
while len(FAR_)<52:
    d=2.1+11.*r.uniform()**1.5; a=r.uniform(-.75,.95); x,y=-np.sin(a)*d*1.05,-np.cos(a)*d*.95-.4
    if min(np.hypot((x-p[0]),(y-p[1])) for p in P0)<.80 or abs(x+.10*y)<.45 and d<5: continue
    P0.append((x,y)); FAR_.append((x,y,r.normal(.10,.50)))
A_=lambda a,b:(a,b)
def rp(a,b): global src; assert a in src,a[:50]; src=src.replace(a,b,1)
rp("W.SH,FARP=layout.flock()\n","W.SH=[(-9.,4.,0.,'graze',9,.8,.1,1)]; FARP=[]\n")
rp("N.build(np.array([(q[0],q[1]) for q in pts]+[(q[0],q[1]) for q in far]))","N.build(np.array([(q[1]+HX,q[2]+Y0) for q in NEAR]+[(q[0]+HX,q[1]+Y0) for q in FAR_]))"); src=src.replace("src=[i for i in range(len(W.SH))","src=[i for i in range(0)")
rp(".38,.9,(.75,.85,1)",os.environ.get('FILL','.55')+",.9,(.80,.88,1)")
exec(compile(src,'board','exec'))
[bpy.data.objects.remove(o) for o in O['sh0']]
for n in('grey','moss'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
kill=0
for o in list(sc.collection.objects):
    if o.name.split('.')[0] in('umbel','thistle','burnet','placed') and .3<o.location.x<3.2 and -5.2<o.location.y<-.5: bpy.data.objects.remove(o); kill+=1
print('cleared',kill)
bush=[o for o in sc.collection.objects if o.name.startswith('mastic')]; r_=np.random.RandomState(5)
for x,y,k in((1.35,-11.1,.55),(1.75,-10.9,.7),(2.15,-11.0,.62),(2.55,-10.9,.75),(1.95,-11.7,.8),(2.95,-11.3,.8),(1.15,-11.9,.6)):
    b=bush[r_.randint(len(bush))]; o=bpy.data.objects.new('mound',b.data); z=k/max(b.dimensions.z/ b.scale.z,1e-3)*1.0; o.scale=(z*1.25,z*1.25,z); o.rotation_euler=(0,0,r_.uniform(0,6.28)); o.location=(x,y,float(ground(x,y))-.05); sc.collection.objects.link(o)
import rest; MR_=rest.rest(); K.mats=lambda f:(MR_,0.)
class Pick:                                  # the settled moment of the new drape
    def __init__(s,p): s.a=np.load(p,mmap_mode='r')[int(os.environ.get('RF','122'))]
    def __getitem__(s,i): return s.a
W.TU,W.MA=Pick('rest_tunic.npy'),Pick('rest_mantle.npy'); pt=W.parts(F); c=pt['body'].mean(0); print('he stands',c); th_=float(os.environ.get('TURN','.12')); RZ=np.array([[np.cos(th_),np.sin(th_),0],[-np.sin(th_),np.cos(th_),0],[0,0,1.]])
for n,v in pt.items(): (W.putc if n in('hair','beard','brow','lash','fringe','tassel') else W.put)(O[n],(np.asarray(v,float)-[c[0],c[1],0])@RZ+[HX,Y0,0])
W.putc(O['grass'],W.grass(F)); gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); mem('world')
HAND=((K.J if hasattr(K,'J') else None),); HW=(np.array([.512,-.205,0.])-[c[0],c[1],0])@RZ+[HX,Y0,.885+float(ground(HX,Y0))]; MUZ=(.185,0,-.060)
q3=bpy.data.materials['clay'].node_tree.nodes['Principled BSDF'].inputs; q3['Base Color'].default_value=(.27,.165,.105,1); q3['Subsurface Weight'].default_value=.06
sys.path.insert(0,'/home/claude/flock2'); import show as F2
if N.COL: import glory
SC=.88; EW={}; col=int(N.COL); q_=float(os.environ.get('WOOL','1'))
def fit(ci,x,y,yaw,pose,k):
    lo,hi=-.75,.72
    for _ in range(7):
        md=(lo+hi)/2; k2=dict(k,neck=md); lk=k2.pop('look'); e=F2.Ewe(ci,(x+HX,y+Y0,float(ground(x+HX,y+Y0))),yaw-np.pi/2,colour=col,ground=ground,scale=SC*(1.14 if ci==10 else 1.),look=lk,close=False,dens=.002,**dict(F2.POSES[pose],**k2)); z_=e.head(MUZ)[2]; [bpy.data.objects.remove(o) for o in e.obs]; lo,hi=(md,hi) if z_<HW[2] else (lo,md)
    print('line neck',md,z_); return md
NEAR[0][5]['neck']=fit(*NEAR[0])
for ci,x,y,yaw,pose,k in NEAR:
    k=dict(k); look=k.pop('look',(0.,0.)); x+=HX; y+=Y0; EW[ci]=F2.Ewe(ci,(x,y,float(ground(x,y))),yaw-np.pi/2,colour=col,ground=ground,scale=SC*(1.14 if ci==10 else 1.),look=look,close=ci in(10,1),lids=1. if pose=='asleep' else 0.,dens=q_*(1. if ci==10 else .5 if ci in(0,4,1) else .32),**dict(F2.POSES[pose],**k)); gc.collect(); print('sheep',ci,flush=True)
    if ci==10:                               # John brings his muzzle to the open hand
        e=EW[10]; h_=e.head(MUZ); d_=HW-h_; print('line muzzle',h_,'hand',HW,'gap',d_); e.M[:2,3]+=d_[:2]
        for o in e.obs: o.matrix_world=mathutils.Matrix(e.M.tolist())
pool=[6,2,0,4,11,8,6,0]; last=-1; r=np.random.RandomState(3)
for x,y,a in FAR_:
    x+=HX; y+=Y0; c=pool[r.randint(len(pool))]; c=pool[(pool.index(c)+3)%len(pool)] if c==last else c; last=c; e=EW[c]; k=e.D['scale']*SC*r.uniform(.92,1.05); m=mathutils.Matrix.Translation((x,y,float(ground(x,y))))@mathutils.Matrix.Rotation(a-np.pi/2,4,'Z')@mathutils.Matrix.Scale(k,4)
    for o in e.obs:
        if o.name.startswith(('eye','dab','lash','lid')): continue
        n_=bpy.data.objects.new('far',o.data); n_.matrix_world=m; sc.collection.objects.link(n_)
gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); mem('flock in')
im=sc.render.image_settings; im.file_format='PNG'; im.color_mode='RGB'; im.color_depth='16'; import cv2
g=float(ground(HX,Y0)); D=float(os.environ.get('DIST','4.85')); AX=float(os.environ.get('AX','-.60')); CZ=float(os.environ.get('CZ','1.22')); CX=float(os.environ.get('CX','.0'))
W.look(O,(CX,Y0+D,g+CZ),(CX+AX,Y0,g+float(os.environ.get('AZ','1.02'))),35); d=O['cam'].data.dof; d.use_dof=True; d.aperture_fstop=7.; d.focus_distance=D
bpy.context.view_layer.update(); M_=O['cam'].matrix_world; dg=bpy.context.evaluated_depsgraph_get()
for px,py in((320,350),(270,340),(380,340)):
    v=M_.to_3x3()@mathutils.Vector(((px/1280-.5)*36/35,(.5-py/720)*36/35*9/16,-1)).normalized(); h_=sc.ray_cast(dg,M_.translation,v); print('line hit',px,py,h_[4].name if h_[0] else None,h_[1],flush=True)
sc.render.filepath='/tmp/raw_l3.png'; bpy.ops.render.render(write_still=True)
if N.COL: glory.finish('/tmp/raw_l3.png','/tmp/l3.jpg')
else: cv2.imwrite('/tmp/l3.jpg',(cv2.imread('/tmp/raw_l3.png',-1)/257).astype(np.uint8))
if os.environ.get('CLOSE'):
    W.look(O,(HX+.75,Y0+2.7,g+1.25),(HX+.45,Y0,g+1.0),30); d.focus_distance=2.6; sc.render.filepath='/tmp/raw_c3.png'; bpy.ops.render.render(write_still=True); glory.finish('/tmp/raw_c3.png','/tmp/c3.jpg')
print('done',flush=True)
