"""The poses every sheep moves through, and a library of them baked once per sheep. python ewe_poses.py [ci ...] ; env LIB density, LIBDIR"""
import sys,os,json; sys.path.insert(0,"/home/claude/flock3")
import numpy as np,bpy,show as F2,act2 as act; SC=.88
A,U=F2.POSES['awake'],F2.POSES['rising']; ASL=dict(F2.POSES['asleep']); LD=float(os.environ.get('LIB','.12'))
def mixp(a,b,w): return {k:a.get(k,0.)*(1-w)+b.get(k,0.)*w for k in('z','x','pitch','roll','neck','nyaw','head','hyaw','hroll')}
STAND=dict(neck=-.04,head=.09,nyaw=.04)
def pose(kind,u):
    if kind=='wake': 
        if u==0: return dict(ASL),1.
        q=mixp(dict(ASL,neck=-1.2),A,u); return dict(q,plant=0,legs=A['legs']),float(max(0,1-2*u))
    if kind=='up1': return dict(mixp(A,U,u),plant=0,legs=A['legs'],mix=({k:U[k] for k in('z','pitch','x','plant','legs')},u)),0.
    if kind=='up2': return dict(mixp(U,STAND,u),plant=1,legs=U['legs'],mix=(dict(plant=1),u)),0.
    if kind=='stand': return dict(STAND),0.
    q0=u; L={}; duty=.64; k0=.5 if kind=='amble' else 1.; a=duty*.58/2*k0
    for k,o in(('hL',0.),('fL',.25),('hR',.5),('fR',.75)):
        q=(q0+o+.1)%1
        if q<duty: x,l,to=a-2*a*q/duty,0.,.45*max(0,(q/duty-.75)/.25)
        else: r_=(q-duty)/(1-duty); x,l,to=-a+2*a*float(act.S5(r_)),.055*k0**.6*np.sin(np.pi*r_)**1.2,.8*np.sin(np.pi*r_)*(1-.5*r_)
        L[k]=dict(foot=(x,0,0),lift=l,toe=to)
    return dict(z=-.008+.006*np.sin(4*np.pi*q0),neck=(-.10 if k0==1 else -.07)+.05*k0*np.sin(4*np.pi*q0+.8),head=.08,roll=.02*np.sin(2*np.pi*q0),plant=1,legs=L),0.
NW=16; NA=10; NQ=9; NU=9; KEYS=[('wake',i/NQ) for i in range(NQ+1)]+[('up1',i/NU) for i in range(1,NU+1)]+[('up2',i/NU) for i in range(1,NU)]+[('stand',0)]+[('walk',i/NW) for i in range(NW)]+[('amble',i/NA) for i in range(NA)]
I1=NQ; I2=NQ+NU; IS=I2+NU; IW=IS+1; IA=IW+NW
def index(k,u,sp): return int(round(u*NQ)) if k=='wake' else I1+int(round(u*NU)) if k=='up1' else I2+int(round(u*NU)) if k=='up2' else IS if k=='stand' else IA+int(u*NA+.5)%NA if sp<.34 else IW+int(u*NW+.5)%NW

DIR=os.environ.get('LIBDIR','ewelib')
if __name__=='__main__':
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True); os.makedirs(DIR,exist_ok=True); ci=int(sys.argv[1]); cols=set(); hd=None
    for j in range(len(KEYS)):
        p,l=pose(*KEYS[j]); hero=ci in(1,10); e=F2.Ewe(ci,(0,0,0),0.,colour=1,ground=None,scale=SC,look=(.05,.05),close=hero and j<=NQ,lids=l,dens=LD*(3. if hero and j<=NQ else 1.6 if hero or ci in(0,4) else 1.),**p); co=bpy.data.collections.new('L%d_%d'%(ci,j)); cols.add(co)
        if j==0: hd=[float(x) for x in e.head()]
        for o in e.obs:                          # the far ones do not need every wrinkle
            if o.type=='MESH' and len(o.data.vertices)>9000:
                m=o.modifiers.new('d','DECIMATE'); m.ratio=.45 if hero and j<=NQ else .14; me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me; bpy.data.meshes.remove(old); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        for o in e.obs: [q.objects.unlink(o) for q in list(o.users_collection)]; co.objects.link(o)
    bpy.data.libraries.write('%s/%d.blend'%(DIR,ci),cols,compress=False); json.dump(hd,open('%s/%d.json'%(DIR,ci),'w')); print('saved',ci,flush=True)
