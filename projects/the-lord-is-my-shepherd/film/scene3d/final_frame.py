"""The painting's frame, traced: figure, rock and every sheep fitted to its own shape on the canvas. env COLOR RES SPP. Run from film/clay; args: last john"""
import os,sys; os.environ['FINAL']='1'; CAMS=sys.argv[1:] or ['last']; sys.argv=['x']; HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+'/board.py').read(); src=src[:src.index("# John, on the full face rig")]
sys.path[:0]=[HERE,'.']
def rp(a,b): global src; assert a in src,a[:50]; src=src.replace(a,b,1)
rp("W.SH,FARP=layout.flock()\n","W.SH=[(-9.,4.,0.,'graze',9,.8,.1,1)]; FARP=[]\nimport flockfit; FIT=flockfit.solve()\n")
rp("N.build(np.array([(q[0],q[1]) for q in pts]+[(q[0],q[1]) for q in far]))","N.build(np.array([(q['x'],q['y']) for q in FIT]))"); src=src.replace("src=[i for i in range(len(W.SH))","src=[i for i in range(0)")
rp("sun((.25,-.9,-.42),.38,.9,(.75,.85,1)","sun((-.75,-.62,-.90),float(os.environ.get('FILL','.75')),1.0,(.86,.92,1)")
exec(compile(src,'board','exec')); import drape,finalfig,flockfit
gone=['body','head','eyes','staff','sandal','belt','rod','tunic','mantle','band','hair','beard','brow','lash','fringe','tassel']
[bpy.data.objects.remove(o) for o in O['sh0']]
cam=drape.Cam(float(ground(0,STOP)),STOP); st=stand(STOP,-.36); [bpy.data.objects.remove(O[n]) for n in gone]; finalfig.dress(cam,st)
for n in('grey','moss'): bpy.data.objects.remove(bpy.data.objects[n])
finalfig.rock(cam,None)
for m_ in [bpy.data.materials['hair']]:
    for n_ in m_.node_tree.nodes:
        if n_.type=='MIX_SHADER': n_.inputs[0].default_value=.07
kill=0
for o in list(sc.collection.objects):
    if o.name.split('.')[0] in('burnet','placed','thistle','umbel') and o.location.length>0:
        a_=cam.px(np.array(o.location)[None])[0]
        if 0<a_[2]<6.5 and ((430<a_[0]<1010 and a_[1]>560) or (320<a_[0]<560 and a_[1]>400)): bpy.data.objects.remove(o); kill+=1
print('cleared',kill)
W.putc(O['grass'],W.grass(137)); gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); mem('world')
sys.path.insert(0,HERE+'/../sheep'); import show as F2
if N.COL: import glory
r=np.random.RandomState(3); EW={}; col=int(N.COL); quick=float(os.environ.get('WOOL','1'))
for q in FIT:
    if not q['pose']: continue
    pk=dict(q['k']); look=pk.pop('look',(0.,0.)); ci=q['ewe']; e=F2.Ewe(ci,(q['x'],q['y'],float(ground(q['x'],q['y']))),q['yaw']-np.pi/2,colour=col,ground=ground,scale=q['s']/F2.rig.CAST[ci]['scale'],look=look,close=ci==10,dens=q['dens']*quick,**dict(F2.POSES[q['pose']],**pk)); EW[ci]=e; gc.collect(); print('sheep',ci,flush=True)
pool=[9,6,3,0,11,4]; last=-1
for q in FIT:
    if q['pose']: continue
    c=pool[r.randint(len(pool))]; c=pool[(pool.index(c)+3)%len(pool)] if c==last else c; last=c; e=EW[c]; k0=np.linalg.norm(e.M[:3,0]); m=mathutils.Matrix.Translation((q['x'],q['y'],float(ground(q['x'],q['y']))))@mathutils.Matrix.Rotation(q['yaw']-np.pi/2,4,'Z')@mathutils.Matrix.Scale(q['s'],4)
    for o in e.obs:
        if o.name.startswith(('eye','dab','lash','lid')): continue
        n_=bpy.data.objects.new('far',o.data); n_.matrix_world=m; sc.collection.objects.link(n_)
gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); mem('flock in')
im=sc.render.image_settings; im.file_format='PNG'; im.color_mode='RGB'; im.color_depth='16'
def cam_(p,at,lens,fst,foc): W.look(O,p,at,lens); d=O['cam'].data.dof; d.use_dof=True; d.aperture_fstop=fst; d.focus_distance=foc
def shot(name):
    import cv2; sc.render.filepath='/tmp/raw_%s.png'%name; bpy.ops.render.render(write_still=True)
    if N.COL: glory.finish('/tmp/raw_%s.png'%name,'/tmp/%s.jpg'%name)
    else: cv2.imwrite('/tmp/%s.jpg'%name,(cv2.imread('/tmp/raw_%s.png'%name,-1)/257).astype(np.uint8),[1,95])
    print('done',name,flush=True)
kl=bpy.data.lights.new('face','AREA'); kl.size=.6; kl.color=(1,.86,.68) if N.COL else (1,1,1); KL=bpy.data.objects.new('face',kl); sc.collection.objects.link(KL); h=EW[10].head(); KL.location=h+np.array([.35,1.2,.35]); KL.rotation_euler=(mathutils.Vector(h)-KL.location).to_track_quat('-Z','Y').to_euler(); kl.energy=float(os.environ.get('FACE','4.5'))
if 'last' in CAMS: cam_(tuple(cam.C),tuple(cam.C+cam.f),33,11.,4.6); shot('last')
if 'john' in CAMS: cam_(tuple(h+np.array([.12,1.22,.17])),tuple(h+np.array([-.08,0,-.05])),50,3.2,1.24); shot('lastjohn')
