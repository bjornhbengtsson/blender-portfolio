import sys,os; sys.path.append(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../clay')); import numpy as np,bpy,mathutils,cv2
from sculpt import *
def mesh(name,V,F,m,col=None,sm_=True):
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); k=F.shape[1]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(F),sm_)); me.materials.append(m); me.update(calc_edges=True)
    if col is not None: a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([col,np.ones((len(V),1))],1).astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def mat(name,c,rough=.6,spec=.3,attr=False,sss=0.,coat=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.010,.004,.002); b.inputs['Subsurface Scale'].default_value=1.
    if attr: a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; t.links.new(a.outputs['Color'],b.inputs['Base Color'])
    return m
def reset(w,h,spp,bg=(.10,.105,.115),e=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.max_bounces=4; sc.render.resolution_x=w; sc.render.resolution_y=h; wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; b=[n for n in wd.node_tree.nodes if n.type=='BACKGROUND'][0]; b.inputs[0].default_value=(*bg,1); b.inputs[1].default_value=e; c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; return sc
def sun(d,e,a,c=(1,1,1)): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=a; l.color=c; q=bpy.data.objects.new('s',l); q.rotation_euler=mathutils.Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(q); return q
def shoot(p,at,lens,name='v',png=True):
    sc=bpy.context.scene; co=sc.camera; co.data.lens=lens; co.location=p; co.rotation_euler=(mathutils.Vector(at)-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.image_settings.file_format='PNG'; sc.render.filepath='/tmp/%s.png'%name; bpy.ops.render.render(write_still=True); return cv2.imread('/tmp/%s.png'%name)
def eyecol(D,colour,pw=.50,ph=.20):
    r=np.arccos(np.clip(D[:,2],-1,1)); u,v=D[:,0],D[:,1]; iris=1-sm(r,1.04,1.12); pu=1-sm((np.abs(u/pw)**4+np.abs(v/ph)**3)**.25*1.,.88,1.02); ri=.75+.25*np.sin(np.arctan2(v,u)*46+3*np.sin(np.arctan2(v,u)*7)); lim=sm(r,.84,1.08)
    if colour: ir=np.array([.27,.135,.040]); wh=np.array([.11,.066,.048]); pc=np.array([.006,.005,.006])
    else: ir=np.array([.36,.35,.33]); wh=np.array([.28,.27,.26]); pc=np.array([.010,.010,.010])
    c=ir*ri[:,None]*(1-.75*lim[:,None])*(1.25-.5*sm(v,-.3,.5)[:,None]); return (wh*(1-iris[:,None])+c*iris[:,None])*(1-pu[:,None])+pc*pu[:,None]

def soulcol(D,colour,side=1):
    """round, dark and wet: a big soft pupil, deep brown iris, light pooling low in it, one small highlight"""
    r=np.arccos(np.clip(D[:,2],-1,1)); u,v=D[:,0],D[:,1]; a=np.arctan2(v,u); iris=1-sm(r,1.00,1.14); pu=1-sm(r,.46,.58); fi=.80+.20*np.sin(a*38+4*np.sin(a*5))*np.sin(a*61+1.); lim=sm(r,.74,1.02); pool=np.exp(-((v+.52)/.30)**2)*np.exp(-(u/.62)**2)*sm(r,.42,.60)*(1-sm(r,.88,1.04))
    ir,gl,wh,pc=(np.array([.080,.036,.014]),np.array([.40,.235,.080]),np.array([.060,.034,.026]),np.array([.004,.003,.003])) if colour else (np.array([.085,.083,.080]),np.array([.36,.35,.33]),np.array([.10,.098,.094]),np.array([.006,.006,.006]))
    c=ir*fi[:,None]*(1-.80*lim[:,None])+gl*(pool*fi)[:,None]*.75; c=c*(1-pu[:,None])+pc*pu[:,None]; c=wh*(1-iris[:,None])+c*iris[:,None]
    return c
def highlight(D,F,P):
    """the painter's dab of white, on the wet surface"""
    n=np.array([.0,.40,.92]); return n
