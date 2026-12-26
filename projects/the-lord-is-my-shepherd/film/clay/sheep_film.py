"""Four small studies. python sheep_film.py CLIP first last [step] | CLIP still f"""
import sys,os,time,pickle; sys.path.insert(0,'.'); sys.path.append('.')
import bpy,numpy as np,mathutils,studio as S,hair as R,ewes as E,ewe_rig as K
from ewe_rig import key,blink
from nz import noise,fbm,sm,grid_faces
FPS=24; clip=sys.argv[1]; W,H=[int(q) for q in os.environ.get('RES','1280x720').split('x')]; SPP=int(os.environ.get('SPP','8'))
CAST=dict(face=[(9,.82)],wind=[(4,1.)],walk=[(0,1.),(1,.60)],eat=[(8,.97)],john=[(10,.88)],peter=[(11,1.04)]); LEN=dict(face=150,wind=84,walk=78,eat=150)
def g3(x,y): p=np.stack([np.asarray(x,float),np.asarray(y,float)],-1); near=1-sm(np.abs(p[...,1]),.35,1.6); return .05*noise(p/1.7,21)*(1-near)+.022*noise(p/.6,22)*(1-near)+sm(np.hypot(p[...,0],p[...,1]),7,40)*(4.5*fbm(p/24.,5,5)+1.5)
WD=np.array([-.45,.89,0]) if clip!='face' else np.array([-.30,.95,0])
def act(i,f):
    """what ewe i does at frame f -> rig controls, x offset"""
    t=f/FPS; C=E.FLOCK[CAST[clip][i][0]][1]
    if clip=='face':   # low and unsure -> hears him -> curious -> glad -> at peace
        lids=key(t,[(0,.50),(1.1,.46),(1.35,-.18),(2.9,-.10),(3.6,.10),(4.3,.34),(5.3,.46),(6.3,.66)]); b=blink(t,[.55,1.95,2.25,3.35,4.55]); up=key(t,[(0,-.10),(1.1,-.10),(1.4,.62),(3.0,.50),(3.9,.18),(5.2,-.06)]); fl=.35*np.sin(t*26)*np.exp(-((t-2.55)/.13)**2)
        return dict(neck=key(t,[(0,-.52),(.95,-.48),(1.95,.0),(3.4,-.02),(4.6,-.06),(6.2,-.10)]),head=key(t,[(0,.16),(.95,.16),(1.75,.16),(3.4,.14),(4.6,.20),(6.2,.20)]),turn=key(t,[(0,-.22),(.9,-.20),(1.8,-.42),(2.4,-.40),(2.9,-.34),(6,-.42)]),roll=key(t,[(0,.0),(2.35,.0),(2.85,.26),(3.7,.24),(4.4,-.02),(6.4,.06)]),lids=lids+(1-lids)*b,low=key(t,[(0,.1),(1.2,0),(3.4,.0),(4.3,.42),(6.4,.55)]),gaze=(key(t,[(0,-.10),(.7,-.12),(.85,.16),(1.4,.16),(2.6,.14)]),key(t,[(0,-.26),(1.0,-.24),(1.35,.20),(4,.10),(6,.0)])),smile=key(t,[(0,-.35),(1.4,-.05),(3.3,.05),(4.2,1.15),(6.4,1.0)]),brow=key(t,[(0,-.5),(1.1,-.4),(1.4,1.3),(3.0,1.),(4.2,.4)]),nose=max(0,np.sin(t*13))*key(t,[(1.4,0),(1.7,1.),(2.3,1.),(2.5,0)]),puff=key(t,[(3.4,0),(4.2,1.)]),ears=((up+fl,key(t,[(0,-.35),(1.1,-.35),(1.4,.30),(4,.05)])),(up*.92,key(t,[(0,-.35),(1.12,-.35),(1.45,.30),(4,.05)]))),breath=t*2.4,wind=.38),0.,0.
    if clip=='john':   # lifts his eyes to him, melts, leans in, stays there
        lids=key(t,[(0,.22),(.7,.05),(1.5,.12),(2.1,.55),(2.8,1.)]); b=blink(t,[.45,1.45]); e=key(t,[(0,.0),(.8,.22),(1.6,.12),(2.6,-.12)])
        return dict(neck=key(t,[(0,-.10),(.8,.10),(1.6,.10),(2.7,.02)]),head=key(t,[(0,.14),(.8,.30),(1.7,.26),(2.8,.20)]),turn=key(t,[(0,-.44),(.8,-.30),(1.6,-.32),(2.7,-.50)])+.02*np.sin(t*2),roll=key(t,[(0,-.10),(.9,.0),(1.6,.05),(2.6,.20)]),lids=lids+(1-lids)*b,low=key(t,[(0,.1),(1.2,.2),(2.6,.35)]),gaze=(key(t,[(0,.0),(.6,.12),(2,.10)]),key(t,[(0,-.05),(.6,.30),(1.8,.26),(2.8,.05)])),smile=key(t,[(0,.2),(1.0,.7),(2.2,1.2)]),puff=key(t,[(1.0,.2),(2.2,1.2)]),brow=key(t,[(0,.2),(.8,1.1),(2.4,.6)]),ears=((e+.4*np.sin(t*25)*np.exp(-((t-1.15)/.12)**2),-.05),(e,-.05)),breath=t*2.0,wind=.38),0.,0.
    if clip=='peter':  # plants himself, snorts, stamps, chin up, will not be moved
        b=blink(t,[.55,2.75]); lids=key(t,[(0,.06),(.9,.26),(1.5,.26),(1.9,-.08),(2.5,.14)]); st=key(t,[(1.15,0),(1.38,1.),(1.46,1.),(1.56,0.)]); hit=np.exp(-max(0,t-1.56)/.10)*(t>=1.56); sn=np.exp(-((t-.92)/.13)**2)+.7*np.exp(-((t-2.35)/.13)**2)
        return dict(neck=key(t,[(0,.04),(.7,-.04),(1.0,-.16),(1.4,.10),(1.6,-.02),(2.1,.20),(3.4,.18)])-.05*hit,head=key(t,[(0,.0),(.9,-.10),(1.4,.12),(1.6,-.04),(2.1,.16),(3.4,.14)])+.05*sn-.05*hit,turn=key(t,[(0,-.62),(.8,-.44),(1.9,-.44),(2.4,-.38),(3.4,-.40)]),roll=key(t,[(0,0),(1.8,0),(2.3,-.07),(3.4,-.06)]),lids=lids+(1-lids)*b,low=key(t,[(0,.05),(.9,.22),(1.7,.0)]),gaze=(.12,key(t,[(0,.25),(.5,.0)])),smile=key(t,[(0,-.5),(1.9,-.6),(2.5,.1),(3.4,.2)]),brow=key(t,[(0,-.6),(.9,-1.3),(1.9,-.3),(2.4,.3)]),nose=1.6*sn,puff=.6*sn,jaw=.10*sn,ears=((key(t,[(0,.2),(.8,-.10),(1.7,.35),(3,.30)]),key(t,[(0,.2),(.8,-.5),(1.8,.3)])),(key(t,[(0,.2),(.8,-.10),(1.7,.35),(3,.30)]),key(t,[(0,.2),(.8,-.5),(1.8,.3)]))),stamp=st,breath=t*3.2,wind=.38,jig=-.35*hit),0.,-.012*hit
    if clip=='wind':
        gu=.62+.38*np.sin(t*1.5-.8)+.12*np.sin(t*3.7); sq=key(t,[(0,.02),(.8,.38),(1.5,.46),(2.1,.08),(3.5,.14)]); b=blink(t,[.35,1.9,2.15,3.1]); return dict(neck=.02+.03*np.sin(t*1.1),head=.10-.05*gu,turn=key(t,[(0,-.42),(1.1,-.18),(2.0,-.22),(2.7,-.52),(3.5,-.45)]),roll=.05*gu,lids=sq+(1-sq)*b,low=sq*.5,gaze=(key(t,[(0,.1),(2.4,.1),(2.6,-.15),(4,-.1)]),0.),smile=.7+.3*np.sin(t),brow=-.2,nose=.5*max(0,np.sin(t*5)),ears=((.10*np.sin(t*11)*gu-.05,.20*gu),(.22*gu+.10*np.sin(t*12.5),-.25*gu)),breath=t*2.4,wind=1.25*gu),0.,0.
    if clip=='walk':
        cyc,h,lift=((.98,.135,.055),(.62,.105,.060))[i]; g=2*np.pi*(t/cyc+.13*i); v=2*h/(.64*cyc); v0=2*.135/(.64*.98); x=v0*t; 
        if i==1: # the little one trots, falls behind, catches up; its steps match its ground speed
            v=v0/.60; h=v*.64*cyc/2
        lids=(.10,.04)[i]; b=blink(t,((.9,2.7,2.95),(.6,1.9,3.5))[i]); up=(-.02,.18)[i]
        return dict(neck=E.FLOCK[i][1]['neck']+(-.06,.06)[i]+(.035,.05)[i]*np.sin(2*g+.6),head=.04+.03*np.sin(2*g+1.6),turn=(.05*np.sin(t*.9),key(t,[(0,.0),(.9,.0),(1.4,-.55),(2.2,-.55),(2.8,.0)]))[i],lids=lids+(1-lids)*b,gaze=(.05,0.),smile=(.4,.9)[i],brow=(0,.5)[i],jaw=0.,ears=((up+.10*np.sin(2*g+.2),.06*np.sin(g)),(up+.10*np.sin(2*g+.5),.06*np.sin(g+.5))),breath=t*3,gait=g,h=h,lift=lift,wind=.35,jig=.16*np.sin(2*g+1.9),sway=.022*np.sin(g+.6)),x,(.0,.0)[i]+.008*np.sin(2*g+.4)-(.018,.022)[i]
    # eating: nose down, three tugs, up, chewing, a glance, content
    dn=key(t,[(0,.0),(.75,1.),(2.55,1.),(3.25,0.)]); tug=sum(np.exp(-((t-a)/.09)**2) for a in(1.32,1.86,2.40)); bite=sum(np.exp(-((t-a)/.10)**2) for a in(1.02,1.14,1.58,1.70,2.12,2.24)); ch=key(t,[(2.9,0),(3.3,1.),(6.0,1.),(6.4,.2)]); c=2*np.pi*(t-3.)*1.75; lids=key(t,[(0,.12),(.8,.45),(2.5,.45),(3.2,.10),(4.6,.16),(5.4,.48),(6.4,.55)]); b=blink(t,[.35,3.35,4.35,4.62])
    return dict(stretch=1+.10*dn,neck=-.02-1.50*dn+.16*tug*dn+.012*np.sin(c)*ch,head=.06+.72*dn+.16*tug*dn+.04*bite*dn+.018*np.sin(c+1)*ch,turn=key(t,[(0,.05),(1.4,.02),(1.7,.10),(2.3,-.05),(3.4,-.30),(4.2,-.30),(4.8,-.12),(6.4,-.25)])+.05*tug,roll=.03*np.sin(c)*ch,lids=lids+(1-lids)*b,low=.15+.2*ch,gaze=(.05,key(t,[(0,0),(.8,-.2),(2.5,-.2),(3.2,.05)])),jaw=bite*.62*dn+ch*(.24+.24*np.sin(c)),side=ch*1.25*np.cos(c),puff=ch*(.8+.5*np.sin(c)),smile=.5+.4*ch,nose=.6*max(0,np.sin(t*9))*dn,ears=((.12*np.sin(c)*ch+.5*np.sin(t*25)*np.exp(-((t-2.0)/.12)**2),.1),(-.05+.10*np.sin(c+.7)*ch+.6*np.sin(t*25)*np.exp(-((t-5.0)/.13)**2),0.)),breath=t*2.4,wind=.40),0.,0.
GR={}
def grass(f,xs):
    t=f/FPS; x,y=GR['x'],GR['y']; q=np.stack([x-WD[0]*1.7*t,y-WD[1]*1.7*t],-1); g=.5+.8*noise(q/1.3,41)+.35*noise(q/.45,42); pw={'wind':1.25,'face':.7}.get(clip,.75); b=(np.clip(g,.05,1.5)*.55+.13*np.sin(t*9+x*7+y*5)*np.clip(g,0,1))*pw*GR['s']; tt=np.linspace(0,1,5)[None]**1.6; o=GR['P'].copy(); d=(b*GR['L'])[:,None]*tt; o[...,0]+=WD[0]*d; o[...,1]+=WD[1]*d; o[...,2]-=.32*np.abs(b)[:,None]*d; fl=np.zeros(len(x)); pr=np.zeros((len(x),2))
    for cx,cy,sc in xs: u,v=(x-cx)/(.52*sc),(y-cy)/(.24*sc); w=.60*(1-sm(np.hypot(u,v),.7,1.45)); fl=np.maximum(fl,w); pr+=np.stack([u*.3,v],-1)/(np.hypot(u,v)[:,None]+.2)*w[:,None]
    if clip=='walk': fl=np.maximum(fl,.35*(1-sm(np.abs(y),.1,.3))*sm(xs[0][0]-x,.3,.9))
    h=o[...,2]-o[:,:1,2]; o[...,:2]+=(pr*GR['L'][:,None]*.5)[:,None]*tt[...,None]; o[...,2]=o[:,:1,2]+h*(1-fl)[:,None]; return o
def put(o,V): o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); o.data.update()
def putc(o,P): o.data.attributes['position'].data.foreach_set('vector',np.asarray(P,np.float32).ravel()); o.data.update_tag()
LAY=dict(face=[(0,0)],wind=[(0,0)],walk=[(0,0),(-1.14,-.12)],eat=[(0,0)],john=[(0,0)],peter=[(0,0)])[clip]
def pose(i,f):
    k,x,dz=act(i,f); k['t']=f/FPS; r=EW[i].frame(wdir=WD,**k); sc=CAST[clip][i][1]; o=np.array([x+LAY[i][0],LAY[i][1],0]); o[2]=float(g3(o[0],o[1]))+dz*sc; return {a:b*sc+o for a,b in r.items()},o
def setup():
    global EW; EW=[K.Ewe(pickle.load(open('ewes/%d.pkl'%c,'rb'))) for c,_ in CAST[clip]]; S.reset(W,H,SPP); sc=bpy.context.scene; sc.cycles.max_bounces=3; [bpy.data.objects.remove(l) for l in list(bpy.data.objects) if l.type=='LIGHT']; bg=sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.30,.325,.36,1); bg.inputs[1].default_value=.75
    def sun(rot,e,a,c): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=a; l.color=c; ob=bpy.data.objects.new('s',l); ob.rotation_euler=rot; sc.collection.objects.link(ob)
    # the camera looks along +y, so the key comes from over its left shoulder
    sun((np.radians(54),0,np.radians(-42)),4.2,.05,(1,.97,.92)); sun((np.radians(60),0,np.radians(150)),1.5,.2,(.88,.93,1)); O={}
    sk=S.clay('sheepskin',(.36,.345,.33),.65); fc=S.clay('fleece',(.50,.485,.46),.9); hf=S.clay('hoof',(.20,.19,.18),.5); ey=[S.clay('pup',(.012,.011,.010),.06),S.clay('iris',(.15,.128,.108),.10),S.clay('white',(.32,.31,.30),.18)]; [m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].__setattr__('default_value',.75) for m in ey]
    for i,e in enumerate(EW):
        r,_=pose(i,0); s=e.S; o=s['off']; Fs=[];M=[]
        for j,n in enumerate(E.PARTS[:5]):
            q=s['F'][n]; q=q if q.shape[1]==3 else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); m=np.zeros(len(q),int)+(2 if n=='hoof' else 0)
            if n=='body': m[~s['bare'][q].any(1)]=1
            if n in('earL','earR'): m[q.min(1)>=780]=2
            Fs.append(q+o[j]); M.append(m)
        ob=S.mesh('b%d'%i,r['body'],np.concatenate(Fs),sk); [ob.data.materials.append(q) for q in(fc,hf)]; ob.data.polygons.foreach_set('material_index',np.concatenate(M).astype(np.int32)); O[i,'body']=ob; per=e.C['per']; k=np.sqrt(20/per)
        O[i,'fleece']=R.curves('f%d'%i,r['fleece'],.00100*k*CAST[clip][i][1],.0004*k,fc); O[i,'crown']=R.curves('c%d'%i,r['crown'],.0008,.0003,fc)
        for m in 'LR':
            ob=S.mesh('e%d%s'%(i,m),r['ball'+m],e.eF,ey[0]); [ob.data.materials.append(q) for q in ey[1:]]; ob.data.polygons.foreach_set('material_index',e.eM.astype(np.int32)); O[i,'ball'+m]=ob
            O[i,'up'+m]=S.mesh('u%d%s'%(i,m),r['up'+m],e.lF,sk); O[i,'lo'+m]=S.mesh('l%d%s'%(i,m),r['lo'+m],e.lF,sk); O[i,'lash'+m]=R.curves('la%d%s'%(i,m),r['lash'+m].reshape(-1,8,3),.00028,.00008,hf)
    sc.cycles_curves.shape='RIBBONS'; g=np.r_[-np.geomspace(140,.08,150),np.geomspace(.08,140,150)]; X,Y=np.meshgrid(g+1.,g,indexing='ij'); S.mesh('land',np.stack([X,Y,g3(X,Y)],-1).reshape(-1,3),grid_faces(300,300),S.clay('land',(.30,.295,.28),.95))
    r=np.random.RandomState(7); n=(110000 if clip=='peter' else 170000) if clip!='walk' else 260000; lo,hi=(-3.5,5.) if clip!='walk' else (-3.5,6.5); x=r.uniform(lo,hi,n); y=-1.3+np.abs(r.normal(0,1,n))*4.2; 
    if clip in('face','wind','john','peter'): x,y=1.2-np.abs(r.normal(0,1,n))*4.5,r.normal(0,2.6,n)
    if clip in('walk','eat'): k_=r.uniform(size=n)<.52; y[k_]=r.uniform(-3.8 if clip=='walk' else -1.75,.3,k_.sum())
    xy=np.stack([x,y],-1); tuft=noise(xy/.42,31); big=noise(xy/2.3,33); keep=tuft*.8+big*.35+r.normal(0,.42,n)>-.18; x,y,tuft,big=x[keep],y[keep],tuft[keep],big[keep]; n=len(x); tall=np.clip(.55+.7*tuft+.5*big,.15,1.5); sh=r.uniform(size=n)<.04; near=(.40+.60*sm(y,.25,.75)) if clip in('walk','eat') else (.45+.55*sm(-x,-.05,.5) if clip=='peter' else 1.); L=r.uniform(.07,.19,n)*(.6+.85*tall)*near; L=np.where(sh,r.uniform(.22,.40,n)*near,L); a=r.uniform(0,6.28,n); lean=r.uniform(.15,.7,n)*np.where(sh,.45,1); tt=np.linspace(0,1,5)[None,:,None]; dr=np.stack([lean*np.cos(a)+.2*WD[0],lean*np.sin(a)+.2*WD[1],-.35*lean**2],-1); P=np.stack([x,y,g3(x,y)-.006],-1)[:,None]+L[:,None,None]*(tt*np.array([0,0,1.])+tt**2*dr[:,None]); GR.update(P=P.astype(np.float32),L=L.astype(np.float32),x=x,y=y,s=np.where(sh,.75,1.)); O['grass']=R.curves('grass',P,.0021,.0004,S.clay('grass',(.27,.27,.25),.9)); rr=np.repeat(np.array([[.0021,.0019,.0015,.0010,.0004]]),n,0); rr[sh]=[.0014,.0012,.0011,.0042,.0012]; O['grass'].data.attributes['radius'].data.foreach_set('value',rr.astype(np.float32).ravel())
    cam=bpy.data.cameras.new('c'); cam.sensor_width=36; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; O['cam']=co; cam.dof.use_dof=True; return O
def look(O,p,at,lens,fst): p,at=np.array(p,float),np.array(at,float); O['cam'].location=p; O['cam'].rotation_euler=mathutils.Vector(at-p).to_track_quat('-Z','Y').to_euler(); O['cam'].data.lens=lens; O['cam'].data.dof.focus_distance=float(np.linalg.norm(at-p)); O['cam'].data.dof.aperture_fstop=fst
if __name__=='__main__':
    O=setup(); sc=bpy.context.scene; a=sys.argv[2:]; out='sf_'+clip; os.makedirs(out,exist_ok=True); fs=[int(a[1])] if a[0]=='still' else range(int(a[0]),int(a[1]),int(a[2]) if len(a)>2 else 1)
    for f in fs:
        p='%s/%04d.jpg'%(out,f)
        if a[0]!='still' and os.path.exists(p): continue
        t0=time.time(); xs=[]
        for i in range(len(EW)):
            r,o_=pose(i,f); xs.append((o_[0],o_[1],CAST[clip][i][1]))
            for n,V in r.items(): (putc if n[:4] in('flee','crow','lash') else put)(O[i,n],V)
        putc(O['grass'],grass(f,xs)); t=f/FPS
        if clip=='face': look(O,(2.12,-.82-.02*t,.64),(.47,.0,.555),74,4.)
        if clip=='john': look(O,(2.12,-.90,.66),(.44,.0,.575),66,4.)
        if clip=='peter': look(O,(2.35,-1.60,.56),(.26,.0,.53),46,5.6)
        if clip=='wind': look(O,(2.35,-1.15,.76),(.46,.03,.62),72,4.)
        if clip=='walk': x=xs[0][0]; look(O,(x+.62,-4.1,.60),(x-.20,-.05,.37),53,8.)
        if clip=='eat': look(O,(1.95,-2.10,.52),(.30,.02,.415),47,5.6)
        sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=94; sc.render.filepath=os.path.abspath(p if a[0]!='still' else 'sf_%s_%d.jpg'%(clip,f)); t1=time.time(); bpy.ops.render.render(write_still=True); print('frame',f,'prep',round(t1-t0,1),'render',round(time.time()-t1,1),flush=True)
