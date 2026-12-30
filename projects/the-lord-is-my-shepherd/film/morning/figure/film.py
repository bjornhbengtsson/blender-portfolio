"""A morning with him: one unbroken shot. python film2.py list order.txt | test t1 t2 ; env RES SPP OUT LIB(density)"""
import os,sys,time; ARG_=sys.argv[1:]; os.environ['SHOT']='1'; s=open('take.py').read(); s=s[:s.index("# ---- John")]; sys.argv=['x','none']
a="exec(compile(head,'take','exec'))"; assert a in s
s=s.replace(a,"head=head.replace('A_=lambda a,b:(a,b)','import board2_sets as B2; NEAR,FAR_=B2.REST,[]'); "+a).replace("import act;","import act3 as act;").replace("np.load('act_mats.npy'); PRE=54;","np.load('a3_mats.npy'); PRE=64;").replace('act_tunic','a3_tunic').replace('act_mantle','a3_mantle').replace("ez(t,2.7,4.6)","ez(t,14.6,16.6)").replace("t=s.f/24.;","t=TT[0];").replace("K.mats=lambda f:(MA[int(f)],0.)","K.mats=lambda f:(MNOW[0],0.)").replace("_bm(MA[s.f])","_bm(MNOW[0])")
bpy_=__import__('bpy'); bpy_.context.preferences.edit.use_global_undo=False; bpy_.context.preferences.edit.undo_steps=0
TS=11.0; TT=[0.]; MNOW=[None]
s=s.replace('w=1-ez(t,14.6,16.6)','w=1-ez(t,13.8,15.3)').replace('return clear_of(D*w+A*(1-w)','w=(w*(1-sm((A[:,2]-A[:,2].min())/max(np.ptp(A[:,2]),1e-6),.46,.74)))[:,None]; return clear_of(D*w+A*(1-w)'); exec(compile(s,'t','exec')); ARG=ARG_; import cv2; cv2.setNumThreads(0); import glory,board2_sets as B2; B2.REST[0]=(10,1.05,.62,-1.85,'asleep',{}); B2.REST[1]=(1,-.60,.74,1.35,'asleep',{}); B2.REST[2]=(0,-1.52,.10,.95,'asleep',{}); import flow3; from scipy.interpolate import PchipInterpolator as PI
mm=lambda n:print('MEM',n,round(sum(int(open('/proc/self/status').read().split(k+':')[1].split('kB')[0]) for k in('VmRSS','VmSwap'))/1e6,2),flush=True); mm('exec'); TE=29.; X_=lambda o:o.name.split('.')[0]
for o_ in list(sc.collection.objects):
    nm=X_(o_); L=o_.location
    if nm in('mastic','oak','mound','tussock','burnet','thistle','umbel','outcrop') and np.hypot(L.x-HX,0)<2.0 and -17<L.y<.5: bpy.data.objects.remove(o_)
for n_,(x,y) in dict(boulder5=(2.5,-15.2),boulder9=(2.5,-6.6),boulder2=(2.75,-9.6),boulder0=(3.3,-7.7)).items():
    if n_ in bpy.data.objects: o_=bpy.data.objects[n_]; o_.location.x,o_.location.y=x,y
# ---- where he is
c=bC(act.act(0.)).mean(0); wld=lambda v:np.asarray(v,float)-[c[0],c[1],0]+[HX,Y0,0]
_ts=np.arange(0,TE+.5,.25); _hy=np.array([wld(bC(act.act(t))[None].mean(1))[0,1] for t in _ts]); _hy=_hy-(0); hy=lambda t:float(np.interp(t,_ts,_hy)); G_=gd(HX,Y0); _hs=PI(_ts,np.convolve(np.pad(_hy,4,mode='edge'),np.ones(9)/9,'valid')); hz=lambda t:gd(HX,min(float(_hs(t)),Y0))-G_
def him(t):
    TT[0]=t; MNOW[0]=act.act(t); W.TU.f=W.MA.f=int(round(max(t-TS,0)*24)); o=W.parts(W.TU.f); dz=hz(t); r={}
    for n,v in o.items():
        v=wld(v)+[0,0,dz]
        if n in CUR: m_=len(O[n].data.curves); v=v if len(v)==m_ else np.concatenate([v,np.repeat(v[-1:],max(m_-len(v),0),0)])[:m_]; W.putc(O[n],v)
        else: W.put(O[n],v)
        r[n]=v
    return r
o0=him(0.); b0=o0['band'].reshape(-1,3).mean(0); mm('scene'); print('band',b0,'ends',_hy[-1],flush=True)
# ---- the flock: a small set of poses for each, shared
from ewe_poses import KEYS,NW,DIR,index; import json; LIBC={}; t0=time.time()
BASE=('skinH1','skinB1','hoof2','horn2','eye2','ear2','furm','woolm','dab2','lid2','lid3','lashm'); MB={}
def lib(ci,j):
    k=(ci,j)
    if k not in LIBC:
        m0=set(bpy.data.materials)
        with bpy.data.libraries.load('%s/%d.blend'%(DIR,ci)) as (a_,b_): b_.collections=['L%d_%d'%k]
        LIBC[k]=[b_.collections[0],0]
        for o in b_.collections[0].objects:          # one coat of paint for them all
            for q_ in range(len(o.data.materials)): m=o.data.materials[q_]; n_=m.name.rsplit('.',1)[0] if m.name[-3:].isdigit() else m.name; o.data.materials[q_]=MB.setdefault(n_,m)
        [bpy.data.materials.remove(m) for m in set(bpy.data.materials)-m0-set(MB.values())]
    LIBC[k][1]=NF[0]; return LIBC[k][0]
NF=[0]
def forget():
    NF[0]+=1
    for k in [k for k,v in LIBC.items() if v[1]<NF[0]-1 and k!=(1,0)]:
        co=LIBC.pop(k)[0]
        for o in list(co.objects): d=o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.hair_curves).remove(d)
        bpy.data.collections.remove(co)
for ci in(1,0): lib(ci,0)
print('library',round(time.time()-t0),flush=True)
import flowv; FL=flowv.make(); print('sheep',FL.n,flush=True); SH_=[]
for i in range(FL.n): e=bpy.data.objects.new('ewe%d'%i,None); e.instance_type='COLLECTION'; e.empty_display_size=.01; sc.collection.objects.link(e); SH_.append(e)
szs=np.random.RandomState(5).uniform(.92,1.05,FL.n); szs[:12]=1.
def flock(t):
    forget()
    for i,e in enumerate(SH_):
        x,y,yaw,(k,u)=FL.at(i,t); ci=FL.who[i]
        fx=min(int(round(t*24)),FL.F-1); j=index(k,u,FL.S[fx,i])
        co=lib(ci,j)
        if e.instance_collection is not co: e.instance_collection=co
        b=1+.010*np.sin(2*np.pi*t/3.1+i); s_=szs[i]; e.matrix_world=mathutils.Matrix.Translation((x,y,gd(x,y)))@mathutils.Matrix.Rotation(yaw-np.pi/2,4,'Z')@mathutils.Matrix.Diagonal((s_,s_*b,s_*b,1))
# ---- camera: one travelling move
def headw(i,t): x,y,yaw,_=FL.at(i,t); h=np.array(json.load(open('%s/%d.json'%(DIR,FL.who[i])))); c_,s_=np.cos(yaw-np.pi/2),np.sin(yaw-np.pi/2); return np.array([x+c_*h[0]-s_*h[1],y+s_*h[0]+c_*h[1],h[2]+gd(x,y)])
hN=headw(1,0.); q=np.array([HX-.35,Y0+2.38]); p0=np.array([q[0],q[1],gd(*q)]); H=lambda t,x,y,z:np.array([HX+x,float(_hs(t))+y,gd(HX+x,float(_hs(t))+y)*.5+(G_+hz(t))*.5+z])
K_=lambda t,x,y,z,a,b,c_,l,f,q_:(t,H(t,x,y,z),H(t,a,b,c_),l,f,q_)
KY=[(0.,p0+[.10,.30,.185],p0+[.044,0,.176],49,.315,4.0),(4.2,p0+[.10,.29,.222],p0+[.040,-.01,.212],48,.31,4.0),(8.2,hN+[.26,.80,.14],hN+[-.09,-.12,.03],37,.80,3.2),(9.8,hN+[.26,.74,.15],hN+[-.05,-.14,.05],36,.75,3.4),
 (12.9,b0+[.10,1.22,.08],b0+[-.03,0,.0],34,1.22,4.5),(14.1,b0+[.15,1.30,.10],b0+[-.05,0,.03],33,1.30,4.5),(16.6,*K_(0,.48,2.75,.58,-.30,0,1.06,27,2.75,6.)[1:]),K_(18.6,.42,3.25,.62,-.34,0,1.0,28,3.25,6.),K_(21.6,.38,3.75,.76,-.36,0,.96,30,3.75,6.),K_(24.3,.42,5.1,1.30,-.55,-.2,1.06,30,5.1,7.),K_(26.8,.5,7.9,2.5,-1.0,-.7,1.45,30,7.7,8.),K_(29.,.5,9.8,3.35,-1.3,-1.,1.75,30,9.4,9.)]
KY[6]=(16.6,)+tuple(K_(16.6,.48,2.75,.58,-.30,0,1.06,27,2.75,6.)[1:])
kt=np.array([k[0] for k in KY]); kP,kA,kL,kF,kS=[PI(kt,np.array([k[i] for k in KY],float)) for i in range(1,6)]
smo=lambda I,t,w:sum(I(np.clip(t+d*w,0,TE))*g for d,g in((-1,.15),(-.5,.22),(0,.26),(.5,.22),(1,.15)))
def cam(t): w=.35 if t<14 else .55; hh=np.array([.0030*np.sin(t*.9)+.0016*np.sin(t*2.1),0,.0025*np.sin(t*1.2+1)]); return smo(kP,t,w)+hh,smo(kA,t,w)+hh*.5,float(smo(kL,t,w)),float(smo(kF,t,w)),float(smo(kS,t,w))
_w=FL.check()[0].min(0).round(3); print('smallest gaps: sheep, him, staff, rock',_w,flush=True)
# ---- grass
gr=N.GR; Pg=np.asarray(W.grass(137),float).copy(); x,y=gr['x'],gr['y']
def low(cx,cy,rx,ry,k): d=np.hypot((x-cx)/rx,(y-cy)/ry); w=k*np.clip(1.5-d,0,1); Pg[:]=Pg[:,:1]+(Pg-Pg[:,:1])*(1-np.clip(w,0,.93))[:,None,None]
low(HX,Y0+.02,.42,.36,.80); low(HX,Y0+.75,.9,.8,.45); RST=[FL.P0[i] for i in range(FL.n)]; [low(a_,b_,.42,.55,.62) for a_,b_ in RST]
def sow(cx0,cx1,cy0,cy1,per_m2,hgt,avoid,seed=1):
    r=np.random.RandomState(seed); m=np.flatnonzero((gr['y']>-9)&(gr['y']<.5)&(np.abs(gr['x'])>1.2)&(np.abs(gr['x'])<4)); k=int((cx1-cx0)*(cy1-cy0)*per_m2); i=r.choice(m,k); X=np.stack([r.uniform(cx0,cx1,k),r.uniform(cy0,cy1,k)],-1); w=np.ones(k)
    for ax_,ay_,rx,ry in avoid: w=np.minimum(w,np.clip(np.hypot((X[:,0]-ax_)/rx,(X[:,1]-ay_)/ry)*2-1.4,0,1))
    ok=w>.05; X,i,w=X[ok],i[ok],w[ok]; Q=np.asarray(gr['P'],float)[i]; Q=(Q-Q[:,:1])*(hgt*w*(.6+.7*(.5+.5*noise(X*1.6,5))))[:,None,None]; Q[...,0]+=X[:,0,None]; Q[...,1]+=X[:,1,None]; Q[...,2]+=ground(X[:,0],X[:,1])[:,None]; return Q
AV=[(a_,b_,.20,.30) for a_,b_ in RST]; EX=np.concatenate([sow(-1.1,.5,Y0-1.3,Y0+.5,3500,.40,[(HX,Y0+.02,.22,.26)],9),sow(-2.6,2.4,Y0-.1,Y0+3.2,4200,.38,AV),sow(-3.6,2.6,-13.5,Y0-.1,1900,.55,AV,2),sow(-8.,4.,-21.,-13.5,900,.9,AV,3),sow(-9.,-3.6,-13.5,-5,700,.9,AV,4),sow(-17.,-4.,-32.,-13.,420,1.1,AV,5)]); mm('grass'); print('sown',len(EX),flush=True)
for t in np.r_[np.arange(0,14,.2),np.arange(14,29,.15)]:
    P,A_,_,FD,_=cam(t); ax=(A_-P)/np.linalg.norm(A_-P); lim=min(FD*.7,.62) if t<14 else 1.7; wd=.16 if t<14 else .42
    for Q in(Pg,EX):
        nr=np.flatnonzero(np.hypot(Q[:,0,0]-P[0],Q[:,0,1]-P[1])<2.); dl=Q[nr]-P; al=dl@ax; rad=np.linalg.norm(dl-al[...,None]*ax,axis=-1); hit=nr[((al>-.10)&(al<lim)&(rad<.035+wd*np.clip(al,0,1.5))).any(1)]; Q[hit]=Q[hit][:,:1]+(Q[hit]-Q[hit][:,:1])*.28
import hair as HR_; HR_.curves('grassX',EX.astype(np.float32),.0013,.0003,O['grass'].data.materials[0]); HL=sow(-26.,-3.,-46.,-14.,230,1.2,AV,6); HR_.curves('grassH',HL.astype(np.float32),.0030,.0008,O['grass'].data.materials[0])
GS=[]
for ob_,Q in((O['grass'],Pg),(bpy.data.objects['grassX'],EX)):
    Q=Q.astype(np.float32); tt_=(np.linspace(0,1,Q.shape[1])**1.7).astype(np.float32); hgt=np.linalg.norm(Q[:,-1]-Q[:,0],axis=1); GS.append((ob_,Q,tt_,hgt,Q[:,0,0].copy(),Q[:,0,1].copy(),np.random.RandomState(3).uniform(0,6.28,len(Q)).astype(np.float32)))
def wind(t):
    for ob_,Q,tt_,h_,x_,y_,r_ in GS:
        g=.55*np.sin(1.15*x_-.95*y_+1.75*t+.6*np.sin(.7*y_+.4*t))+.30*np.sin(2.6*x_+1.9*y_+2.9*t+r_*.25)+.13*np.sin(6.2*t+r_); d=(g*h_*(.10+.12*min(1,t/12)))[:,None]*tt_; P_=Q.copy(); P_[...,0]-=.75*d; P_[...,1]+=.60*d; P_[...,2]-=.25*np.abs(d); W.putc(ob_,P_)
import life; life.grow(sc,ground)
for nm_ in flowv.MOVED:
    if nm_ in bpy.data.objects: o_=bpy.data.objects[nm_]; z0_=gd(o_.location.x,o_.location.y); o_.location.x+=1.5; o_.location.z+=gd(o_.location.x,o_.location.y)-z0_

for o_ in bpy.data.objects:
    if o_.name.startswith(('butterfly','bbody')): o_.location.y-=3.6; o_.location.x+=.9
# ---- the caterpillar climbs
r=np.random.RandomState(6); N.caterpillar(p0,N.M_['stalk'],N.M_['cat'],r,at=.175,k=.95); import crawl; CC_=crawl.Cat(p0,.155); CB,CH=[bpy.data.objects[n_] for n_ in('caterpillar','cathair')]
# ---- the stone he sat on, and the lone tree on the far hill

import tree; tree.plant(ground,cam(TE),cam(22.),N,sc)
for m in O['mantle'].data.materials:              # sun through the cloak: a warmth, not a patch
    for q_ in m.node_tree.nodes:
        if q_.type=='BSDF_TRANSLUCENT':
            print('sheer',m.name,[round(v_,2) for v_ in q_.inputs[0].default_value],[ (l_.to_node.type,l_.to_node.inputs[0].is_linked,round(l_.to_node.inputs[0].default_value,2)) for l_ in q_.outputs[0].links],flush=True)
            for l_ in list(q_.inputs[0].links): m.node_tree.links.remove(l_)
            q_.inputs[0].default_value=(.20,.150,.085,1)
me_=bpy.data.objects['boulder8'].data.copy(); v_=np.zeros(len(me_.vertices)*3,np.float32); me_.vertices.foreach_get('co',v_); v_=v_.reshape(-1,3); c_=(v_.min(0)+v_.max(0))/2; q_=v_-[c_[0],c_[1],float(ground(c_[0],c_[1]))]; a_=2.4; q_=np.stack([q_[:,0]*np.cos(a_)-q_[:,1]*np.sin(a_),q_[:,0]*np.sin(a_)+q_[:,1]*np.cos(a_),q_[:,2]*.80],-1)*[1.,1.,1.]
me_.vertices.foreach_set('co',(q_+[3.62,-10.0,gd(3.62,-10.)-.05]).astype(np.float32).ravel()); me_.update(); sc.collection.objects.link(bpy.data.objects.new('boulder4b',me_)); bpy.data.objects.remove(bpy.data.objects['boulder4'])
# ---- light, from the blue hour to gold
DW=PI([0,8,10.4,12.4,14,16.4,18.5,31.1],[0,.10,.26,.50,.70,.93,1.,1.]); EXPO=PI([0,9.6,12.,14.,17,31.1],[1.35,1.25,.72,.36,0,0])
LT=[(q_,q_.data.energy,np.array(q_.data.color)) for q_ in bpy.data.objects if q_.type=='LIGHT' and q_.data.type=='SUN']; big=max(LT,key=lambda q_:q_[1])[0]
wt=sc.world.node_tree; bg=[q_ for q_ in wt.nodes if q_.type=='BACKGROUND'][0]; fs=bg.inputs[0].links[0].from_socket; wt.links.remove(bg.inputs[0].links[0]); bw=wt.nodes.new('ShaderNodeRGBToBW'); wt.links.new(fs,bw.inputs[0]); cv=wt.nodes.new('ShaderNodeVectorMath'); cv.operation='SCALE'; cv.inputs[0].default_value=(.40,.56,.98); wt.links.new(bw.outputs[0],cv.inputs['Scale']); mu=wt.nodes.new('ShaderNodeMixRGB'); wt.links.new(fs,mu.inputs[1]); wt.links.new(cv.outputs[0],mu.inputs[2]); wt.links.new(mu.outputs[0],bg.inputs[0]); BG0=bg.inputs[1].default_value
GL=[(q_,np.array(q_.inputs[0].default_value)) for q_ in wt.nodes if q_.type=='VECT_MATH' and q_.operation=='SCALE' and abs(q_.inputs[0].default_value[0]-1.5)<1e-4]
EM=[(q_,np.array(q_.inputs[0].default_value),q_.inputs[1].default_value) for m in bpy.data.materials if m.use_nodes and m.name not in('dab2',) for q_ in m.node_tree.nodes if q_.type=='EMISSION']; EX0=sc.view_settings.exposure; print('lights',len(LT),'glow',len(GL),'emit',len(EM),flush=True)
def light(t):
    D=float(DW(t)); dim=.42*(1-D)+D; mv=lambda a,b:np.array(a)*(1-D)+np.array(b)*D
    for q_,e,c_ in LT:
        if q_ is big: q_.data.energy=e*D**1.6
        else: q_.data.energy=e*(1.5-.5*D); q_.data.color=tuple(mv((.45,.62,1.),c_))
    mu.inputs[0].default_value=.80*max(1-D,0)**.8; bg.inputs[1].default_value=BG0*dim*(1+1.0*(1-D))
    for q_,v in GL: q_.inputs[0].default_value=tuple(v*D**2)
    for q_,c_,e in EM:
        if q_.inputs[0].is_linked: 
            if not q_.inputs[1].is_linked: q_.inputs[1].default_value=e*dim
        else: k_=.8*(1-D); g_=np.mean(c_[:3]); q_.inputs[0].default_value=(*[float((k_*g_*w_+(1-k_)*v_)*dim) for v_,w_ in zip(c_[:3],(.45,.62,1.05))],1)
    sc.view_settings.exposure=EX0+float(EXPO(t))
im=sc.render.image_settings; im.file_format='PNG'; im.color_mode='RGB'; im.color_depth='16'; OUT=os.environ.get('OUT','final'); os.makedirs(OUT,exist_ok=True); sc.render.use_persistent_data=bool(int(os.environ.get('PERS','0')))
rss=lambda:sum(int(open('/proc/self/status').read().split(k+':')[1].split('kB')[0]) for k in('VmRSS','VmSwap'))/1e6
def frame(t,name):
    t0=time.time(); him(t); t1=time.time(); flock(t); light(t); wind(t); v_,h_=CC_.at(min(t,8.)); W.put(CB,v_); W.putc(CH,h_)
    P,A_,ln_,fd,fs_=cam(t); W.look(O,tuple(P),tuple(A_),ln_); d=O['cam'].data.dof; d.use_dof=True; d.focus_distance=fd; d.aperture_fstop=fs_; sc.cycles.seed=int(t*24); gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); mm('pre'); t2=time.time(); p='/tmp/f2_%s.png'%name; sc.render.filepath=p; bpy.ops.render.render(write_still=True); glory.finish(p,OUT+'/%s.jpg'%name); os.remove(p); print('frame',name,'him %.1f set %.1f render %.1f rss %.1f lib %d'%(t1-t0,t2-t1,time.time()-t2,rss(),len(LIBC)),flush=True)
mm('ready'); [setattr(o_,'hide_render',True) for o_ in bpy.data.objects if o_.name.startswith(('stork','bird','insects'))]; print('ready',round(time.time()-t0),rss(),flush=True)
if ARG[0]=='pick':
    him(12.4); flock(12.4); P,A_,ln_,fd,fs_=cam(12.4); W.look(O,tuple(P),tuple(A_),ln_); bpy.context.view_layer.update(); cm=O['cam']; fr=cm.data.view_frame(scene=sc)
    for u,v in((.10,.27),(.085,.33),(.10,.6),(.14,.68),(.2,.5),(.07,.2)):
        x_=fr[2].x+(fr[1].x-fr[2].x)*u; x_=min(f.x for f in fr)+(max(f.x for f in fr)-min(f.x for f in fr))*u; y_=max(f.y for f in fr)-(max(f.y for f in fr)-min(f.y for f in fr))*v; dr=(cm.matrix_world.to_3x3()@mathutils.Vector((x_,y_,fr[0].z))).normalized(); h=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),cm.matrix_world.translation,dr); print('pick',u,v,h[4].name if h[0] else None,tuple(round(q_,2) for q_ in h[1]),flush=True)
def child(t,name):
    """each frame in a process of its own; one that stops working is stopped and tried again"""
    import signal
    for k_ in range(6):
        time.sleep(.3); pid=os.fork()
        if pid==0:
            try: frame(t,name); sys.stdout.flush()
            finally: os._exit(0)
        last=-1; still=0
        while True:
            p_,_=os.waitpid(pid,os.WNOHANG)
            if p_: break
            time.sleep(1); f_=open('/proc/%d/stat'%pid).read().split(')')[1].split(); c_=int(f_[11])+int(f_[12]); still=still+1 if c_-last<4 else 0; last=c_
            if still>12: os.kill(pid,signal.SIGKILL); os.waitpid(pid,0); print('stuck, again',name,flush=True); break
        if os.path.exists(OUT+'/%s.jpg'%name): return
if ARG[0]=='dump':
    bpy.context.view_layer.update()
    from scipy.spatial import ConvexHull; HU=[]; CP=[]; ST=[]
    for f in range(int(TE*24)+1 if len(ARG)<2 else 0):
        t=f/24.; CP.append(cam(t)[0])
        if not(f in(0,150,290) or (f>=330 and f%6==0)): continue
        r_=him(t); P=[]
        for n_,v in r_.items():
            v=np.asarray(v).reshape(-1,3); z0=G_+hz(t); v=v[(v[:,2]-z0<1.02)&(v[:,2]-z0>.02)]
            if len(v): (P.append(v[::3,:2]) if n_!='staff' else ST.append((f,v[:,:2].mean(0))))
        P=np.concatenate(P); a=np.arange(28)*2*np.pi/28; D=np.stack([np.cos(a),np.sin(a)],-1); HU.append((f,(P@D.T).max(0)))
    ob=[]
    for o in sc.collection.objects:
        n_=X_(o)
        if o.type=='MESH' and (n_.startswith(('boulder','grey','stone')) or n_ in('mastic','oak','outcrop','hill_mastic','hill_oak','hill_outcrop','mound')) and 1:
            m=np.array(o.matrix_world); k=len(o.data.vertices); v=np.zeros(k*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]; q=v[np.abs(v[:,2]-ground(v[:,0],v[:,1])-.45)<.45]
            if len(q)<4 or abs(v[:,0].mean()-HX)>9 or not -26<v[:,1].mean()<5: continue
            c_=(q[:,:2].min(0)+q[:,:2].max(0))/2; ob.append((o.name,*[float(z) for z in c_],float(np.percentile(np.linalg.norm(q[:,:2]-c_,axis=1),97)),o.location.x,o.location.y))
    import pickle
    if len(ARG)>1: pickle.dump(ob,open('ob.pkl','wb')); print('obs',len(ob)); os._exit(0)
    pickle.dump(dict(hull=HU,cam=np.array(CP),ob=ob,HX=HX,Y0=Y0,hy=_hy,ts=_ts,TE=TE,staff=ST,parts=list(r_)),open('dump.pkl','wb')); print('dumped',len(ob)); os._exit(0)
if ARG[0]=='verify':
    from scipy.spatial import cKDTree
    for t in [0.,8.,12.]+list(np.arange(13.5,29.01,.5)):
        r_=him(t); flock(t); C=np.concatenate([np.asarray(r_[n_]).reshape(-1,3) for n_ in('body','tunic','mantle','fringe','tassel','staff','sandal')]); T_=cKDTree(C); m_=9; W_=[]
        for i,e in enumerate(SH_):
            M_=np.array(e.matrix_world); near=np.hypot(M_[0,3]-HX,M_[1,3]-hy(t))<2.0
            if not near: continue
            P_=[]
            for o in e.instance_collection.objects:
                d=o.data; q_=d.vertices if o.type=='MESH' else d.points; v=np.zeros(len(q_)*3,np.float32); q_.foreach_get('co' if o.type=='MESH' else 'position',v); P_.append(v.reshape(-1,3)[::3])
            P_=np.concatenate(P_)@M_[:3,:3].T+M_[:3,3]; W_.append((round(float(T_.query(P_)[0].min()),3),i))
        print('VERIFY %.1f nearest sheep to him'%t,sorted(W_)[:3],flush=True)
    os._exit(0)
if ARG[0]=='pick':
    for t in(15.,):
        P,A_,ln_,fd,fs_=cam(t); W.look(O,tuple(P),tuple(A_),ln_); bpy.context.view_layer.update(); cm=O['cam']; vf=[np.array(v_) for v_ in cm.data.view_frame(scene=sc)]; x0,x1=min(v_[0] for v_ in vf),max(v_[0] for v_ in vf); y0,y1=min(v_[1] for v_ in vf),max(v_[1] for v_ in vf); print('x',x0,x1,y0,y1,'cam',P)
        for u,v in((.922,.803),(.905,.812),(.935,.812),(.95,.815)):
            dr=(cm.matrix_world.to_3x3()@mathutils.Vector((x0+(x1-x0)*u,y1-(y1-y0)*v,vf[0][2]))).normalized(); h=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),cm.matrix_world.translation,dr); print('pick',t,u,v,h[4].name if h[0] else None,tuple(round(q_,2) for q_ in h[1]),flush=True)
    os._exit(0)
if ARG[0]=='cams':
    CM={}
    for f in range(50,697):
        P,A_,ln_,fd,fs_=cam(f/24.); W.look(O,tuple(P),tuple(A_),ln_); bpy.context.view_layer.update(); c_=O['cam']; CM[f]=(np.array(c_.matrix_world),float(c_.data.lens),float(c_.data.sensor_width),fd,fs_)
    G_o={}
    for o in bpy.data.objects:
        if o.name.startswith(('stork','bird','insects')) and o.type=='MESH': v=np.zeros(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); m=np.array(o.matrix_world); G_o[o.name]=(v.reshape(-1,3)@m[:3,:3].T+m[:3,3],[list(p.vertices) for p in o.data.polygons])
    import pickle; pickle.dump(dict(cam=CM,ob=G_o,him=[(HX,hy(f/24.)) for f in range(50,697)]),open('cams.pkl','wb')); print('cams',len(CM),{k:len(v[0]) for k,v in G_o.items()},flush=True); os._exit(0)
if ARG[0]=='test':
    for a in ARG[1:]: frame(float(a),'t%05.2f'%float(a))
elif ARG[0]=='list':
    k_=0; lim=int(os.environ.get('PER','4'))
    for f in [int(q_) for q_ in open(ARG[1]).read().split()]:
        if os.path.exists(OUT+'/%04d.jpg'%f): continue
        frame(f/24.,'%04d'%f); k_+=1 if f<320 else 3
        if k_>=lim or rss()>float(os.environ.get('MAXM','11')): print('restart',flush=True); os._exit(3)
print('done',flush=True)
