"""9:16 Blender shots for the Short. Reuses the film's scene, new cameras + timing.
 python short.py FRAMES [--pc 66.667]   FRAMES: a-b or a,b,c"""
import sys, os, math, importlib.util, bpy, numpy as np, pandas as pd
from mathutils import Matrix, Vector, Quaternion
import tl
REPO=os.environ["REPO"]; HERE=os.path.dirname(os.path.abspath(__file__))
s=importlib.util.spec_from_file_location("ot",REPO+"/blender/05_one_take.py"); ot=importlib.util.module_from_spec(s); s.loader.exec_module(ot)
S,Keys,BAY,R=ot.S,ot.Keys,ot.BAY,ot.R; lerp,ease=ot.lerp,ot.ease
AMB=S.ACCENT; c01=lambda x:min(max(x,0),1)
out3=lambda x:1-(1-c01(x))**3
in3=lambda x:c01(x)**3
S.setup("look"); sc=bpy.context.scene; sc.render.use_persistent_data=True
sc.cycles.samples=10; sc.cycles.max_bounces=4; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.05
sc.render.resolution_percentage=100; sc.render.image_settings.file_format="PNG"; sc.render.image_settings.compression=15
F=ot.Film("look"); b=F.board; M,L=F.M,F._light; cam=sc.camera
C=b.centre; ALLB=[r for r,_ in ot.BEATS]; Z=Vector((0,0,1)); FLAT=F.D((0,0,1)); BY=F.D((0,1,0))
for n in ("stripR","rim"): F.L[n].data.color=(1,.55,.22)
F.L["fill"].data.color=(.75,.85,1)
def look(p,q,up,lens,stop=None,shy=0,shx=0,roll=0):
    p,q=Vector(p),Vector(q); f=(q-p).normalized(); r=f.cross(Vector(up)).normalized(); u=r.cross(f)
    cam.matrix_world=Matrix.Translation(p)@Matrix((r,u,-f)).transposed().to_4x4()@Matrix.Rotation(roll,4,"Z")
    d=cam.data; d.lens=lens; d.shift_y=shy; d.shift_x=shx; d.clip_start,d.clip_end=.05,3000; d.dof.use_dof=stop is not None
    if stop: d.dof.focus_distance=(q-p).length; d.dof.aperture_fstop=stop
def lights(board=0,dim=1,air=0,sun=0):
    L("sweep",(0,0,0),(0,0,1),0,1); L("logo",(0,0,0),(0,0,1),0,1)
    L("key",M((-5,7,10)),M((0,0,1)),1100*board*dim,7); L("rim",M((7,6,3)),M((0,0,1)),700*board*dim,1.2)
    L("fill",M((-3,-12,6)),M((0,0,1)),300*board*dim,9)
    L("stripL",(-90,-40,75),(0,0,70),120000*air,10); L("stripR",(75,45,75),(0,0,70),150000*air,8)
    L("top",(-30,60,240),(0,0,90),60000*air,30); L("sun",(-25,120,190),(0,4,30),260000*sun,60)
def parts(off):
    for n,items in F.objs.items():
        for o,m in items:
            o.hide_render=off.get(n) is None
            if off.get(n) is not None: o.matrix_world=Matrix.Translation((0,0,off[n]))@m
def board(amount=0):
    b.root.matrix_world=b.home; bpy.context.view_layer.update(); b.explode(amount); bpy.context.view_layer.update(); b.root.matrix_world=F.home@b.home
def slam(l):                            # parts fly in from the camera side and hit in a wave up the board
    board(0); b.root.matrix_world=b.home; bpy.context.view_layer.update(); hx=b.size.x/2
    for i,(n,o) in enumerate(b.parts.items()):
        u=(C[n].x+hx)/(2*hx); land=9+33*c01(u)+((i*37)%11-5)*.45; lay={"R":4,"C":5,"L":5,"D":6,"Q":6,"Y":6}.get(n[0],8)
        o.matrix_world=Matrix.Translation((0,0,lay*(1-in3((l-land+15)/15))))@b.rest[n]
    bpy.context.view_layer.update(); b.root.matrix_world=F.home@b.home
def pulse(ref,t):                       # t = seconds since the cut; one flash per beat
    for r in ALLB: F.edge[r][0].hide_render=True
    if ref is None: F.copper.hide_render=True; F.chip.hide_render=True; return
    ot.BEATS=[(ref,0.)]; ot.HOLD=99; F._pulse(max(t,0)*1.15/.4-.45+(.12))
    F.chip.data.energy*=1.6
VIEW={"U3":((-.35,-2.3,2.9),-.42),"U12":((.5,-2.2,2.7),-.38),"U5":((-.5,-2.3,2.7),-.40),"U4":((.7,-4.0,5.0),-.8),"U1":((-.7,-6.4,7.6),-1.0)}
SENS=["U3","U12","U5","U4"]
def chipcam(ref,push,roll):
    o,dy=VIEW[ref]; a=Vector(C[ref])+Vector((0,dy*push,0)); return M(a+Vector(o)*push),M(a),roll
def sh_board(l):                        # 72 fr: parts slam on, then the camera falls into the IMU
    slam(l); pulse(None,0); parts({})
    e=out3(l/50); p=Vector((lerp(12,3.0,e),lerp(-11.5,-16.5,e),70+lerp(5.5,.8,e))); q=Vector((0,lerp(-1.6,-.6,e),70)); w=in3((l-50)/22)
    p2,q2,_=chipcam("U3",1.0,0); up=Z.lerp(FLAT,ease((l-50)/22)).normalized()
    look(p.lerp(p2,w),q.lerp(q2,w),up,lerp(48,70,w),lerp(2.4,1.2,w)); hit=math.exp(-max(l-47,0)/5) if l>=47 else 0
    lights(1,1+.9*hit-.75*w)
def sh_sensor(l,i):
    ref=SENS[i]; board(); parts({}); pulse(ref,l/30); s=1 if i%2 else -1
    push=lerp(1.12,.80,out3(l/16))-.03*l/24; p,q,r=chipcam(ref,push,math.radians(s*lerp(14,3,out3(l/14)))); look(p,q,FLAT,70,1.0 if ref!="U4" else 1.6,roll=r); lights(1,.13 if ref=="U4" else .24)
def sh_mcu(l):
    board(); parts({}); pulse("U1",l/30); push=lerp(1.25,.90,out3(l/20))-.06*l/48; p,q,r=chipcam("U1",push,math.radians(lerp(-16,-2,out3(l/20)))); look(p,q,FLAT,70,2.2,roll=r); lights(1,.24)
D0,D1=17.,205.
RP=lambda e:Vector((lerp(.12,.42,e),-1,lerp(.06,.05,e))).normalized()*(D0*(D1/D0)**e)
pe=RP(1)+Vector((0,0,66))
dp=Keys([(34,pe),(46,(16,-78,176)),(54,(1,-1.5,152)),(62,(0,R+2.4,112)),(71,(0,R+ot.SEAT,67)),(80,(0,R+ot.SEAT,67))])
dq=Keys([(34,(0,0,66)),(46,(0,0,118)),(54,(0,1.5,100)),(62,(0,R+2.4,20)),(71,(0,R+ot.SEAT,0)),(80,(0,R+ot.SEAT,0))])
du=Keys([(44,Z),(55,(0,1,.02)),(80,(0,1,.02))])
dl=Keys([(34,(45,0,0)),(54,(30,0,0)),(71,(33.8,0,0))])
def sh_rocket(l):                       # 72 fr: bay, booster, payload, nose slam shut on 12/24/30/36, then dive
    board(); pulse(None,0); drop=lambda d,at,n=11:d*(1-in3((l-(at-n))/n))
    parts({"sled":0,"coupler":drop(26,12),"booster":drop(-120,24),"payload":drop(120,30),"nose":drop(150,36)} if l>=1 else {"sled":0})
    air=c01((l-6)/14); hit=sum(math.exp(-(l-a)/3.5) for a in (12,24,30,36) if l>=a)
    lights(1-air,1,air*(1+.8*hit),ease((l-54)/16)*1.0)
    if l<34:
        e=ease(l/36)*.9+.1*l/36; look(RP(e)+Vector((0,-.6*(1-e),lerp(70,66,e))),(0,0,lerp(70,66,e)),Z,lerp(46,45,e),None)
    else: look(dp(l),dq(l),du(l),dl(l)[0],None,shy=-.0285*ease((l-60)/11))
def sh_end(l):
    board(); pulse(None,0); parts({}); a=math.radians(lerp(34,14,out3(l/72))); d=lerp(19.5,18,l/72)
    look((d*math.sin(a),-.6-d*math.cos(a),71.5),(0,-.6,68.6),Z,48,2.6); lights(1,1+1.2*math.exp(-l/6))
# ---- attitude replay: the logged quaternion turns the rocket
df=pd.read_csv(REPO+"/data/joseph_squared_flight_data.csv"); lt=df["Time"].values
Q=np.stack([df[f"Unit Quaternion {k}"].values for k in "WXYZ"],1)
for i in range(1,len(Q)):
    if Q[i]@Q[i-1]<0: Q[i]*=-1
FL=Matrix.Diagonal((1,-1,-1)); R2B=Matrix(((0,0,1),(1,0,0),(0,1,0)))   # rocket z=long axis -> body x
rig=[]
def build_rig():
    em=S.material("em",AMB,.5,0,5); wh=S.material("emw",(.8,.85,1),.5,0,.9); dm=S.material("emd",(.35,.4,.5),.5,0,.35)
    fin=F.objs["booster"][1][0]; fin.data.materials.clear(); fin.data.materials.append(S.material("fin0",AMB,.4,0,1.6))
    for i in range(48):                 # roll dial, fixed to the body
        a=2*math.pi*i/48; big=i%12==0; h=(7 if big else 3.4)
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.data.materials.append(em if i==6 else wh if big else dm)
        r=31+h/2; o.matrix_world=Matrix.Translation((r*math.cos(a),r*math.sin(a),8))@Matrix.Rotation(a,4,"Z")@Matrix.Diagonal((h*(1.6 if i==6 else 1),1.5 if i==6 else .7,.7,1)); rig.append((o,o.matrix_world.copy()))
def sh_att(f):
    global rig
    if not rig: build_rig()
    for o in [b.root,*b.root.children_recursive]: o.hide_render=True
    pulse(None,0); parts({"booster":0,"payload":0,"nose":0}); x=tl.clip(f)-tl.OFFSET; q=np.array([np.interp(x,lt,Q[:,i]) for i in range(4)]); q/=np.linalg.norm(q)
    A=FL@Quaternion(q).to_matrix()@R2B; A=A.to_4x4()@Matrix.Translation((0,0,-64))
    for n in ("booster","payload","nose"):
        for o,m in F.objs[n]: o.matrix_world=A@m
    for o,m in rig: o.matrix_world=A@m; o.hide_render=False
    az,el,d=math.radians(-60),math.radians(24),300; look((d*math.cos(az)*math.cos(el),d*math.sin(az)*math.cos(el),d*math.sin(el)),(0,0,0),Z,56,None,shx=.235)
    lights(0); L("stripL",(-110,-90,60),(0,0,0),240000,30); L("stripR",(120,30,60),(0,0,0),190000,14); L("top",(0,-20,170),(0,0,0),70000,40)
def pose(f,shot): 
    if shot=="board": sh_board(f-48)
    elif shot=="sens": sh_sensor(f-120-24*pose.i,pose.i)
    elif shot=="mcu": sh_mcu(f-216)
    elif shot=="rocket": sh_rocket(f-264)
    elif shot=="att": sh_att(f)
    else: sh_end(f-672)
def shot(f):
    return "board" if f<120 else "sens" if f<216 else "mcu" if f<264 else "rocket" if f<336 else "att" if 384<=f<576 else "end"
def render(f,path):
    k=shot(f); pose.i=min(max((f-120)//24,0),3); r=sc.render
    r.resolution_x,r.resolution_y=(720,560) if k=="att" else (720,1280)
    sc.cycles.samples,sc.cycles.adaptive_threshold=(7,.08) if k in("sens","mcu") else (10,.05)
    mb=k in("board","rocket"); r.use_motion_blur=mb; r.motion_blur_shutter=.5
    mv=[cam]
    if k=="board": mv+=list(b.parts.values())
    if k=="rocket": mv+=[o for v in F.objs.values() for o,_ in v]
    if mb:
        for o in mv: o.rotation_mode="QUATERNION"
        for d in (-1,1,0):
            pose(f+d,k); bpy.context.view_layer.update()
            for o in mv:
                for p in("location","rotation_quaternion","scale"): o.keyframe_insert(p,frame=f+d)
        sc.frame_set(f)
    else: pose(f,k); bpy.context.view_layer.update()
    r.filepath=path; bpy.ops.render.render(write_still=True)
    if mb:
        for o in mv: o.animation_data_clear()
if __name__=="__main__":
    a=sys.argv[1]; fs=[int(x) for x in a.split(",")] if "," in a or "-" not in a else range(int(a.split("-")[0]),int(a.split("-")[1])); od=sys.argv[2]; os.makedirs(od,exist_ok=True)
    import time
    for f in fs:
        p=os.path.join(od,f"{f:05d}.png")
        if os.path.exists(p): continue
        t=time.time(); render(f,p); print("FR",f,shot(f),round(time.time()-t,1),flush=True)
