"""Second Short, cold monochrome cut. python cold.py a-b|a,b,c outdir"""
import sys, os, math, json, time, bpy, numpy as np
import short as sh, tl2
from mathutils import Matrix, Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view as w2c
F,S,b,M,L,look,parts,board,pulse,sc,cam,Z,FLAT,C=sh.F,sh.S,sh.b,sh.M,sh.L,sh.look,sh.parts,sh.board,sh.pulse,sh.sc,sh.cam,sh.Z,sh.FLAT,sh.C
lerp,ease,c01,out3=sh.lerp,sh.ease,sh.c01,sh.out3
for l in F.L.values(): l.data.color=(1,1,1)
sc.cycles.transparent_max_bounces=24
def off(): 
    for n in F.L: L(n,(0,0,0),(0,0,1),0,1)
def emat(name,strength,fade=None):       # unlit line material; fade = distance falloff from an origin
    m=bpy.data.materials.new(name); m.use_nodes=True; N,K=m.node_tree.nodes,m.node_tree.links; N.clear(); e=N.new("ShaderNodeEmission"); e.inputs[1].default_value=strength; o=N.new("ShaderNodeOutputMaterial"); K.new(e.outputs[0],o.inputs[0])
    if fade:
        g=N.new("ShaderNodeNewGeometry"); d=N.new("ShaderNodeVectorMath"); d.operation="LENGTH"; K.new(g.outputs["Position"],d.inputs[0]); r=N.new("ShaderNodeMapRange"); r.inputs[1].default_value=fade*.1; r.inputs[2].default_value=fade; r.inputs[3].default_value=strength; r.inputs[4].default_value=0; K.new(d.outputs["Value"],r.inputs[0]); K.new(r.outputs[0],e.inputs[1])
    return m,e
def poly(name,lines,rad,mat,cyc=False):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=rad; cu.bevel_resolution=1
    for p in lines: s=cu.splines.new("POLY"); s.points.add(len(p)-1); s.use_cyclic_u=cyc; s.points.foreach_set("co",np.c_[np.asarray(p,float),np.ones(len(p))].ravel())
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); return o
# ---- x-ray shell: only grazing angles glow
gm=bpy.data.materials.new("ghost"); gm.use_nodes=True; N,K=gm.node_tree.nodes,gm.node_tree.links; N.clear()
lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; pw=N.new("ShaderNodeMath"); pw.operation="POWER"; pw.inputs[1].default_value=3.2; K.new(lw.outputs["Facing"],pw.inputs[0]); ml=N.new("ShaderNodeMath"); ml.operation="MULTIPLY"; ml.inputs[1].default_value=.42; K.new(pw.outputs[0],ml.inputs[0]); GAIN=ml.inputs[1]
em=N.new("ShaderNodeEmission"); K.new(ml.outputs[0],em.inputs[1]); tr=N.new("ShaderNodeBsdfTransparent"); ad=N.new("ShaderNodeAddShader"); K.new(em.outputs[0],ad.inputs[0]); K.new(tr.outputs[0],ad.inputs[1]); ou=N.new("ShaderNodeOutputMaterial"); K.new(ad.outputs[0],ou.inputs[0])
SHELL=[o for n in("booster","payload","nose","coupler") for o,_ in F.objs[n]]; REAL={o:list(o.data.materials) for o in SHELL}
def ghost(on):
    for o in SHELL: o.data.materials[0]=gm if on else REAL[o][0]; o.visible_shadow=o.visible_diffuse=o.visible_glossy=not on
R=sh.R; rho=(R*R+27*27)/(2*R); prof=lambda z:R if z<106 else max(math.sqrt(max(rho*rho-(z-106)**2,0))-(rho-R),.02)
ring=lambda z,r,n=64:[(r*math.cos(a),r*math.sin(a),z) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
rm,_=emat("rings",.16); rb,rbe=emat("scan",3.)
RINGS=poly("rings",[ring(z,prof(z)+.02) for z in np.arange(0,133,4.)],.035,rm,True); SCAN=poly("scan",[ring(0,1)],.05,rb,True)
# ---- reconstructed flight path, 1 unit = 10 m
d=sh.df; V=np.stack([d[f"Velo {k}"].values for k in "XYZ"],1); V[:,2]*=-1; lt=sh.lt; P=np.vstack([[0,0,0],np.cumsum((V[1:]+V[:-1])/2*np.diff(lt)[:,None],0)])/10
at=lambda x:Vector([float(np.interp(x,lt,P[:,i])) for i in range(3)])
gm1,_=emat("grid",.30,170); gm2,_=emat("grid2",.9,170); pm,_=emat("path",6.); cm,_=emat("curt",.35); tm,_=emat("track",.9)
G=200; GRID=poly("grid",[[(x,-G,0),(x,G,0)] for x in range(-G,G+1,10) if x%50]+[[(-G,x,0),(G,x,0)] for x in range(-G,G+1,10) if x%50],.045,gm1); GRID5=poly("grid5",[[(x,-G,0),(x,G,0)] for x in range(-G,G+1,50)]+[[(-G,x,0),(G,x,0)] for x in range(-G,G+1,50)],.10,gm2)
TS=np.arange(tl2.T0,19.25,.05); PTH=poly("path",[[tuple(at(x)) for x in TS]],.22,pm); TRK=poly("trk",[[(*at(x)[:2],.05) for x in TS]],.12,tm)
for o in(PTH,TRK): o.data.bevel_factor_mapping_end="SPLINE"
_p=np.array([at(x) for x in TS]); ARC=[np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))] for q in(_p,_p[:,:2])]
CUR=[(x,poly("c",[[tuple(at(x)),(*at(x)[:2],0)]],.05,cm)) for x in np.arange(1.655,19.2,1.)]
HOOP=[(z,poly("h",[[(at(1)[0]*0+6*math.cos(a)+float(np.interp(z,P[:,2][:470],P[:,0][:470])),6*math.sin(a)+float(np.interp(z,P[:,2][:470],P[:,1][:470])),z) for a in np.linspace(0,2*np.pi,48,endpoint=False)]],.07,cm,True)) for z in(50,100,150,200)]
WORLD=[GRID,GRID5,PTH,TRK,*[o for _,o in CUR],*[o for _,o in HOOP]]
def show(world=False,rings=False,brd=False):
    for o in WORLD: o.hide_render=not world
    RINGS.hide_render=SCAN.hide_render=not rings
    for o in [b.root,*b.root.children_recursive]: o.hide_render=not brd
    pulse(None,0)
ALL0={"booster":0,"payload":0,"nose":0}
def s_fins(l):
    show(); ghost(False); parts(ALL0); off(); u=l/40
    look((lerp(19,15,u),lerp(-31,-29,u),lerp(2,7,u)),(0,0,lerp(24,30,u)),Z,40)
    L("stripL",(-40,30,lerp(-20,60,u)),(0,0,15),60000,4); L("stripR",(lerp(60,30,u),26,20),(0,0,20),70000,3); L("key",(lerp(-45,25,u),-60,40),(0,0,16),9000,3)
def s_nose(l):
    show(); ghost(False); parts(ALL0); off(); u=l/40
    look((lerp(-13,-8,u),-30,lerp(108,112,u)),(0,0,lerp(118,120,u)),Z,46); L("stripR",(34,lerp(34,6,u),118),(0,0,118),26000,3); L("stripL",(-42,30,120),(0,0,118),16000,3)
def s_xray(l):
    show(rings=True,brd=True); board(); pulse(None,0); ghost(True); parts({**ALL0,"coupler":0,"sled":0}); off(); u=ease(l/112)*.97+.03*l/120
    D=225*(22/225)**u; a=math.radians(lerp(62,4,u)); tz=lerp(66,70,ease(l/70)); look((D*math.sin(a),-D*math.cos(a),tz+D*lerp(.10,.02,u)),(0,0,tz),Z,46)
    for n,p,q,e,s in(("key",(-5,7,10),(0,0,1),420,3),("rim",(7,6,3),(0,0,1),520,1.2),("fill",(-3,-12,6),(0,0,1),90,9)): L(n,M(p),M(q),e*(.35+.65*u)*lerp(6,1,u),s)
    GAIN.default_value=lerp(.95,.17,u); z=(l*2.6)%140-4; r=prof(max(z,0))+.12; SCAN.matrix_world=Matrix.Translation((0,0,max(z,0)))@Matrix.Diagonal((r,r,1,1)); SCAN.data.bevel_depth=lerp(.09,.03,u)
    RINGS.data.bevel_depth=lerp(.07,.012,u)
def s_board(l):
    show(brd=True); board(); ghost(False); parts({}); off(); u=l/40
    look((lerp(-1.6,-1.0,u),-.6-lerp(29.5,28.3,u),70.4),(0,-.6,70.4),Z,78); x=lerp(-7,8,u)
    L("rim",M((x,3,1.6)),M((x*.6,0,0)),520,.7); L("key",M((-7,8,9)),M((0,0,0)),900,1.5); L("fill",M((4,-9,8)),M((0,0,0)),190,6)
def s_mcu(l):
    show(brd=True); board(); ghost(False); parts({}); pulse("U1",.25+l/30); off(); u=l/40; p,q,r=sh.chipcam("U1",lerp(1.02,.90,u),math.radians(lerp(3,-1,u))); look(p,q,FLAT,70,2.2)
    L("key",M((-5,7,10)),M((0,0,1)),200,4); L("rim",M((lerp(6,2,u),6,3)),M((1,0,0)),260,1.0)
def s_path(f):
    show(world=True); ghost(False); parts(ALL0); off(); x=tl2.clip(f)-tl2.OFFSET; p=at(x); n=(x-tl2.T0)/.05
    for o,a_ in zip((PTH,TRK),ARC): o.data.bevel_factor_end=c01(float(np.interp(x,TS,a_/a_[-1])))
    for t0,o in CUR: o.hide_render=bool(t0>x)
    q=np.array([np.interp(x,lt,sh.Q[:,i]) for i in range(4)]); q/=np.linalg.norm(q); near=f<560; k=.13 if near else .15
    A=Matrix.Translation(p)@Matrix.Scale(k,4)@(sh.FL@Quaternion(q).to_matrix()@sh.R2B).to_4x4()@Matrix.Translation((0,0,-66))
    for m in ALL0:
        for o,mm in F.objs[m]: o.matrix_world=A@mm
    if near:
        u=(f-400)/80; a=math.radians(lerp(-62,-28,u)); D=lerp(27,37,ease(u)); look(p+Vector((D*math.cos(a),D*math.sin(a),lerp(7,30,ease(u)))),p+Vector((0,0,lerp(-1,-6,u))),Z,34); PTH.data.bevel_depth=.13
    else:
        u=(f-560)/80; a=math.radians(lerp(-75,-38,ease(u*.9+.05))); D=lerp(285,375,ease(u)); look((11+D*math.cos(a),4+D*math.sin(a),lerp(110,85,u)),(11,4,lerp(116,114,u)),Z,42); PTH.data.bevel_depth=.38
    c=p; L("stripL",c+Vector((-40,-50,30)),c,42000,14); L("stripR",c+Vector((45,30,20)),c,52000,8)
def s_end(l):
    show(); ghost(False); parts(ALL0); off(); u=l/80; a=math.radians(lerp(20,8,u)); D=300; look((D*math.sin(a),-D*math.cos(a),50),(0,0,37),Z,46); L("stripL",(-95,45,80),(0,0,70),95000*(1-.5*u),6); L("stripR",(95,55,70),(0,0,70),120000*(1-.4*u),6)
SH=((40,"fins",s_fins,0),(80,"nose",s_nose,40),(200,"xray",s_xray,80),(240,"board",s_board,200),(280,"mcu",s_mcu,240),(480,"path",s_path,0),(640,"path",s_path,0),(801,"end",s_end,720))
def render(f,od):
    _,n,fn,o=next(s for s in SH if f<s[0]); r=sc.render; r.resolution_x,r.resolution_y=720,1280; sc.cycles.samples=8 if n in("mcu","board","xray") else 12; sc.cycles.adaptive_threshold=.06
    mb=n=="xray"; r.use_motion_blur=mb; cam.rotation_mode="QUATERNION"
    if mb:
        for d_ in(-1,1,0):
            fn(f+d_-o)
            for p in("location","rotation_quaternion"): cam.keyframe_insert(p,frame=f+d_)
        sc.frame_set(f)
    else: fn(f-o)
    bpy.context.view_layer.update(); pj=lambda v:[round(w2c(sc,cam,Vector(v)).x,5),round(1-w2c(sc,cam,Vector(v)).y,5)]; J={k:pj(M(C[k])) for k in sh.ALLB} if n in("board","mcu","xray") else {}
    if n=="path": J={"R":pj(at(tl2.clip(f)-tl2.OFFSET)),**{f"h{z*10}":pj((float(np.interp(z,P[:,2][:470],P[:,0][:470]))+6,float(np.interp(z,P[:,2][:470],P[:,1][:470])),z)) for z in(50,100,150,200)}}
    json.dump(J,open(f"{od}/{f:05d}.json","w")); r.filepath=f"{od}/{f:05d}.png"; bpy.ops.render.render(write_still=True)
    if mb: cam.animation_data_clear()
if __name__=="__main__":
    a=sys.argv[1]; fs=[int(x) for x in a.split(",")] if "-" not in a else range(*map(int,a.split("-"))); od=os.path.abspath(sys.argv[2]); os.makedirs(od,exist_ok=True)
    for f in fs:
        if os.path.exists(f"{od}/{f:05d}.png"): continue
        t=time.time(); render(f,od); print("FR",f,round(time.time()-t,1),flush=True)
