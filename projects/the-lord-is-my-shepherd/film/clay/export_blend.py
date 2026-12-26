"""Saves the clay Shepherd and the twelve sheep as .blend files to open in Blender. python export_blend.py shepherd|flock OUT.blend"""
import sys,pickle; sys.path.insert(0,'.'); sys.path.append('.')
import bpy,numpy as np,studio as S,hair as R
what,out=sys.argv[1:3]; S.reset(1600,1000,64); sc=bpy.context.scene; sc.cycles_curves.shape='RIBBONS'
clay=S.clay('Clay'); cloth=S.clay('Clay tunic',(.47,.45,.42),.85); wool=S.clay('Clay mantle',(.36,.345,.33),.9); dark=S.clay('Clay dark',(.26,.25,.235),.7); hair=S.clay('Clay hair',(.27,.258,.245),.6)
if what=='shepherd':
    import folds
    z=np.load('figure_w4.npz'); w0=np.load('mantle.npz'); ref=dict(V=z['mantle_v'],F=z['mantle_f'],nx=int(w0['nx']),nv=int(w0['nv'])); print(z.files)
    for n,q in (('body',clay),('head',clay),('eyes',S.clay('Clay eye',(.55,.54,.52),.12)),('staff',dark),('sandal',dark),('belt',dark),('rod',dark),('tunic',cloth),('mantle',wool)): S.mesh(n.title(),z[n+'_v'],z[n+'_f'],q)
    S.mesh('Hem lettering',folds.letters(ref,ref=ref)[0],z['band_f'],wool)
    for n,t in (('Tunic',.0015),('Mantle',.0035)): m=bpy.data.objects[n].modifiers.new('Thickness','SOLIDIFY'); m.thickness=t; m.offset=1
    k=np.random.RandomState(1).permutation(len(z['hair']))[:26000]
    for n,P,a,b,q in (('Hair',z['hair'][k][:,::5],.00015,.00005,hair),('Beard',z['beard'][:,::2],.0001,.00003,hair),('Brows',z['brow'],.00008,.00002,hair),('Lashes',z['lash'],.00006,.00001,hair),('Fringe',folds.fringe(ref),.0007,.0004,wool),('Tassels',folds.tzitzit(ref),.0013,.001,wool)): print(n,P.shape); R.curves(n,P,a,b,q)
    S.rig((0,0,.95),1.05); at=(0,0,.92); d=5.2; az=.42
else:
    import ewes as E
    fc=S.clay('Fleece',(.50,.485,.46),.9)
    for i,(nm,_) in enumerate(E.FLOCK):
        s=pickle.load(open('ewes/%d.pkl'%i,'rb')); p=s['p']; o=E.split(s,s['V']*p['size']); par=bpy.data.objects.new(nm,None); par.empty_display_size=.3; sc.collection.objects.link(par); par.location=((i%4-1.5)*1.15,(i//4)*1.75,0); par.rotation_euler=(0,0,-np.pi/2)
        ob=[S.mesh(nm+' '+n,o[n],s['F'][n],dark if n in('hoof','eyeL','eyeR') else clay) for n in E.PARTS[:7]]; ob[0].data.materials.append(fc); wf=~s['bare'][s['F']['body']].any(1); ob[0].data.polygons.foreach_set('material_index',wf.astype(np.int32))
        F=o['fleece'].reshape(-1,8,3); kf=np.arange(len(F))%p['per']<max(5,int(p['per']*.20)); k=np.sqrt(20/p['per'])*2.0; ob+=[R.curves(nm+' fleece',F[kf][:,[0,2,4,6,7]],.00095*k,.0004*k,fc),R.curves(nm+' crown',o['crown'].reshape(-1,8,3)[::2,[0,2,4,6,7]],.0012,.0004,fc)]
        for q in ob: q.parent=par
    S.rig((0,1.7,.4),2.4); at=(0,1.6,.40); d=8.5; az=.30
c=bpy.data.cameras.new('Camera'); c.lens=52 if what=='shepherd' else 55; co=bpy.data.objects.new('Camera',c); sc.collection.objects.link(co); from mathutils import Vector; co.location=(at[0]+d*np.sin(az),at[1]-d*np.cos(az),at[2]+.5*(1 if what=='shepherd' else 4.5)); co.rotation_euler=(Vector(at)-co.location).to_track_quat('-Z','Y').to_euler(); sc.camera=co
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
if len(sys.argv)>3: sc.render.resolution_x,sc.render.resolution_y=800,500; sc.cycles.samples=8; sc.render.filepath=sys.argv[3]; bpy.ops.render.render(write_still=True)
