from stage import *; sys.path.append('/home/claude/figure'); import hair as HR; from rig import *; import rig
def cmat(name,rough,trans,tone):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.22; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; hi=t.nodes.new('ShaderNodeHairInfo'); cr=t.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(tone[0],tone[0]*.93,tone[0]*.88,1); e[1].color=(tone[1],tone[1]*.98,tone[1]*.95,1); e[1].position=.75; mu=t.nodes.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1.; t.links.new(hi.outputs['Intercept'],cr.inputs[0]); t.links.new(a.outputs['Color'],mu.inputs[1]); t.links.new(cr.outputs[0],mu.inputs[2]); t.links.new(mu.outputs[0],b.inputs['Base Color']); tl=t.nodes.new('ShaderNodeBsdfTranslucent'); t.links.new(mu.outputs[0],tl.inputs[0]); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; t.links.new(b.outputs[0],mx.inputs[1]); t.links.new(tl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs['Surface']); return m
def smat(name,*a,**k): return bpy.data.materials[name] if name in bpy.data.materials else mat(name,*a,**k)
def curves(name,X,r0,r1,col,m):
    ob=HR.curves(name,X.astype(np.float32),r0,r1,m); at=ob.data.attributes.new('Col','FLOAT_COLOR','CURVE'); at.data.foreach_set('color',np.concatenate([col,np.ones((len(col),1))],1).astype(np.float32).ravel()); return ob
class Ewe:
    """one of the twelve, placed and posed. close: every hair; otherwise lighter and no face hair"""
    def __init__(s,ci,at=(0,0,0),yaw=0.,close=True,dens=1.,colour=1,ground=None,n=330000,scale=1.,lids=0.,look=(0.,0.),**pose):
        D=build(ci,colour,n); s.D=D; chin=pose.pop('chin',0)
        if chin:            # let the head down until the jaw rests
            hv=D['mesh']['head'][0]; ii=np.random.RandomState(0).choice(len(hv),2500); bb={a:v[ii] for a,v in D['bind']['head'].items()}; lo_,hi_=pose['neck']-.7,pose['neck']+.3
            for _ in range(14): md=(lo_+hi_)/2; z_=np.percentile(Pose(D,**dict(pose,neck=md))(hv[ii],bb)[:,2],.3); lo_,hi_=(md,hi_) if z_<.006 else (lo_,md)
            pose['neck']=md
        P=Pose(D,**pose); s.P=P; k=D['scale']*scale; c,q=np.cos(yaw)*k,np.sin(yaw)*k; s.M=np.array([[c,-q,0,at[0]],[q,c,0,at[1]],[0,0,k,at[2]],[0,0,0,1]]); s.obs=[]; g=None
        if ground is not None:
            def g(x,y): return (ground(at[0]+c*x-q*y,at[1]+q*x+c*y)-at[2])/k
        else: g=lambda x,y:0*x
        s.g=g; sk=smat('skinH%d'%colour,(1,1,1),.62,.25,True,.10 if colour else 0.); sb=smat('skinB%d'%colour,(1,1,1),.70,.2,True); hf=smat('hoof2',(.05,.037,.028) if colour else (.16,.155,.15),.45); hn=smat('horn2',(.30,.225,.15) if colour else (.33,.32,.30),.55); em=smat('eye2',(1,1,1),.12,.5,True,coat=.7); es=smat('ear2',(1,1,1),.65,.2,True)
        if colour and 'tl' not in es: t=es.node_tree; tl=t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.75,.24,.10,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.24; o=[n_ for n_ in t.nodes if n_.type=='OUTPUT_MATERIAL'][0]; t.links.new(t.nodes['Principled BSDF'].outputs[0],mx.inputs[1]); t.links.new(tl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs['Surface']); es['tl']=1
        for nm,(v,f,col) in D['mesh'].items():
            if nm.startswith('eye'): s.eye(nm[-1],f,col,colour,em,look,lids); continue
            
            if nm=='head' and lids>.3 and col is not None:      # asleep: the dark rim closes into the lid
                col=np.array(col,dtype=np.float32).copy()
                for sg_ in(1,-1):
                    e_=D['ec']*[1,sg_,1]; Ew=D['H0']+D['HS']*(e_[0]*D['A']+e_[1]*D['Y']+e_[2]*D['B']); dq=np.linalg.norm(v-Ew,axis=1)/D['HS']/D['er']; lc=np.median(col[(dq>2.2)&(dq<3.4)],0); w_=(np.clip((2.5-dq)/.7,0,1)*.96*min(1,lids*1.2))[:,None]; col=(col*(1-w_)+lc*w_).astype(np.float32)
            y=P(v,D['bind'][nm]); y[:,2]=np.maximum(y[:,2],g(y[:,0],y[:,1])+.001) if nm in('body','hoof') else y[:,2]; s.add(mesh(nm,y,f,dict(head=sk,body=sb,hoof=hf,horn=hn).get(nm,es),col))
        r=np.random.RandomState(ci)
        X,col=D['fur']; b=D['bind']['fur']; sel=np.arange(len(X)) if close else r.permutation(len(X))[:26000]; kf=1. if close else 2.6; bb={a:v[sel] for a,v in b.items()}; o,R=P.frames(X[sel,0],bb); Y=o[:,None]+np.einsum('nij,nkj->nki',R,(X[sel]-X[sel,:1]).astype(float)); s.add(curves('fur',Y,.00016*kf,.00005*kf,col[sel],cmat('furm',.6,.12,(.92,1.16))))
        X,col,N,rr=D['wool']; m=int(len(X)*dens); sel=r.permutation(len(X))[:m]; b=D['bind']['wool']; bb={a:v[sel] for a,v in b.items()}; Y=P.wool(X[sel],N[sel],bb,g); kf=dens**-.5; s.add(curves('wool',Y,rr*kf,rr*.4*kf,col[sel],cmat('woolm',.78,.30,(.42,1.1))))
    def add(s,o): o.matrix_world=mathutils.Matrix(s.M.tolist()); s.obs.append(o)
    def hp(s,l):
        """head-local -> posed local"""
        D=s.D; w=D['H0']+D['HS']*(l[:,:1]*D['A']+l[:,1:2]*D['Y']+l[:,2:3]*D['B']); return s.P(w,dict(t=np.ones(len(l)),W=np.zeros((len(l),4)),K=np.zeros((len(l),4,4))))
    def head(s,l=(.10,0,-.012)): q=s.hp(np.array([l],float))[0]; return s.M[:3,:3]@q+s.M[:3,3]
    def eye(s,m,f,Dd,colour,em,look,lids):
        D=s.D; sg=1 if m=='L' else -1; S=Q.Sheep.__new__(Q.Sheep); S.__dict__.update(st=D['st'],H0=D['H0'],A=D['A'],Y=D['Y'],B=D['B'],HS=D['HS'],er=D['er'],ec=D['ec'],en=D['en']); v,f,Dd=S.eye(sg,look); l=S.w2h(v); s.add(mesh('eye',s.hp(l),f,em,soulcol(Dd,colour)))
        er=D['er']; E=D['ec']*[1,sg,1]; n=D['en']*[1,sg,1]; u=np.array([1.,0,.36]); u=u-(u@n)*n; u/=np.linalg.norm(u); w=np.cross(n,u); w=w if w[2]>0 else -w; pt=lambda U,V,r_: E+er*(U[...,None]*u+V[...,None]*w+np.sqrt(np.maximum(r_**2-U**2-V**2,1e-6))[...,None]*n)
        # the painter's dab
        hm=smat('dab2',(1,1,1),.3); hb=hm.node_tree.nodes['Principled BSDF']; hb.inputs['Emission Color'].default_value=(1,.95,.86,1); hb.inputs['Emission Strength'].default_value=1.3; a=np.arange(28)*2*np.pi/28; G=np.concatenate([pt(.22+k_*.080*np.cos(a),.36+k_*.100*np.sin(a),1.052) for k_ in(0,.5,1.)]); q_=np.arange(28); fs=np.concatenate([np.stack([q_+28*z,(q_+1)%28+28*z,(q_+1)%28+28*(z+1),q_+28*(z+1)],1) for z in(0,1)])
        up=lambda x:.66*np.clip(1-np.abs(x+.06)**2.3,0,1)**.80+.03*x-.10*sm(x,.55,1.); lo=lambda x:-.47*np.clip(1-np.abs(x)**2.2,0,1)**.85-.10*sm(x,.35,1.)
        if lids<.45: s.add(mesh('dab',s.hp(G),fs,hm))
        x=np.linspace(-1.,1.,34); eu=up(x)*(1-lids)+(lo(x)*.92)*lids
        if lids>.02:
            lm=smat('lid3',(1,1,1),.75,.2,True); hv_,_,hc_=D['mesh']['head']; Ew=D['H0']+D['HS']*(E[0]*D['A']+E[1]*D['Y']+E[2]*D['B']); dq=np.linalg.norm(hv_-Ew,axis=1)/D['HS']; qi=(dq>er*2.2)&(dq<er*3.4); lc=np.median(hc_[qi],0)*.80; t=np.linspace(0,1,14)[:,None]; V=(up(x)+.10)[None]*(1-t)+eu[None]*t; rr=1.078-.035*sm(t,.90,1.); Pp=pt(np.repeat(x[None],14,0)*.985,V,rr+0*V); i=np.arange(13)[:,None]*34; j=np.arange(33)[None]; F=np.stack([i+j,i+j+1,i+34+j+1,i+34+j],-1).reshape(-1,4); crease=np.repeat(np.interp(np.arange(14),[0,2,9,11,12,13],[1.12,1.05,.92,.75,.18,.15]),34)[:,None]; s.add(mesh('lid',s.hp(Pp.reshape(-1,3)),F,lm,np.tile(lc,(14*34,1))*crease))
        a=np.linspace(-.80,.80,24); ue=up(a)*(1-lids)+(lo(a)*.92)*lids; p0=pt(a,ue,1.10+0*a); t=np.linspace(0,1,6)[None,:,None]; dn=.12+.75*lids; LL=p0[:,None]+er*.72*(t*(n-dn*w)+t**2*(.30)*w+t*(a*.4)[:,None,None]*u); s.add(curves('lash',s.hp(LL.reshape(-1,3)).reshape(24,6,3),.00026,.00005,np.ones((24,3))*((.07,.042,.027) if colour else .12),cmat('lashm',.6,0.,(1.,1.))))
A_=lambda *d:[None if x is None else x for x in d]
fold=dict(ang=[-2.15,-.24,-3.05,-3.0],splay=.10)
POSES=dict(
 stand=dict(),
 asleep=dict(chin=1,z=-.372,roll=.12,plant=0,neck=-1.36,nyaw=.36,head=.92,hyaw=.22,hroll=.10,legs=dict(fL=fold,fR=fold,hL=dict(ang=[-.55,-2.62,-.06,-.02],splay=.42),hR=dict(ang=[-.40,-2.72,-.05,-.02],splay=.20))),
 awake=dict(z=-.372,roll=.12,plant=0,neck=-.06,nyaw=.34,head=.12,hyaw=.12,legs=dict(fL=fold,fR=fold,hL=dict(ang=[-.55,-2.62,-.06,-.02],splay=.42),hR=dict(ang=[-.40,-2.72,-.05,-.02],splay=.20))),
 rising=dict(z=-.115,pitch=-.34,x=.03,plant=1,neck=-.15,head=.10,legs=dict(fL=dict(ang=[-2.05,-1.02,-2.95,-3.0],splay=.03),fR=dict(ang=[-2.05,-1.02,-2.95,-3.0],splay=.03))),
 walk=dict(z=-.008,neck=-.22,head=.06,legs=dict(fL=dict(foot=(.115,0,0)),hR=dict(foot=(.09,0,0)),fR=dict(foot=(-.02,0,0),lift=.055,toe=.9),hL=dict(foot=(-.125,0,0),lift=.012,toe=.45))),
 graze=dict(z=-.004,pitch=-.050,neck=-1.74,head=.96,nyaw=.12,legs=dict(fL=dict(foot=(.095,0,0)),fR=dict(foot=(-.035,0,0)))),
 adore=dict(neck=.06,head=.13,nyaw=.30,hyaw=.16))
