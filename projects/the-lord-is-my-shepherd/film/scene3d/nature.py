"""The hillside: Galilee in the dry season, laid out like the painting. Real distances, real plants.
COLOR=1 gives the colour preview; otherwise the same materials in clay greys."""
import os, numpy as np, bpy, mathutils
from scipy.spatial import cKDTree
from nz import noise, fbm, ridge, sm, grid_faces
import hair as R
COL=os.environ.get('COLOR')=='1'
sp_=lambda t,k=3.: np.logaddexp(0,k*t)/k
CX,CY=-1.3,0.                                             # where the last frame looks from
def ground(x,y):
    """near: his slope, bank on the left, falling right. far: a valley and overlapping ridges out to 4 km"""
    x=np.asarray(x,float); y=np.asarray(y,float); p=np.stack([x,y],-1); d=np.hypot(x-CX,y-CY); n=sm(d,90,40)*0+1-sm(d,45,110)
    off=sm(np.abs(x+.05),.25,1.3); h=off*(.085*noise(p/1.7,21)+.035*noise(p/.6,22)+.30*noise(p/7.,23)*sm(d,5,14))
    h=h-.21*sp_(-x-.95)+.27*sp_(x-1.5)*(1-.55*sm(x,6,20))-.070*sp_(-y-5.5)-.025*sp_(-y-13)
    h=h+.62*np.exp(-((x-1.2)/1.9)**2-((y+13.6)/2.3)**2)
    if os.environ.get('FINAL'):      # the painting's hillside: gold slope behind him, bank climbing to the rocks at the left
        h=h+.85*np.exp(-((x-1.7)/2.0)**2-((y+13.4)/2.6)**2)+1.55*np.exp(-((x-4.5)/2.1)**2-((y+9.4)/2.9)**2)+.9*np.exp(-((x-5.5)/2.6)**2-((y+13.)/3.)**2)
    # ledges: the limestone steps out of the bank
    b=h+.10*noise(p/2.6,24); st=.42; k=b/st; led=(np.floor(k)+sm(k-np.floor(k),.30,.70))*st-b; h=h+led*.8*sm(x,1.6,3.2)*n
    if d.max()<40: return h+sm(y,6,40)*1.5
    a=np.arctan2(-(x-CX),-(y-CY)); q=np.stack([a*2.2,np.log(np.maximum(d,1))],-1); fall=h*n+(1-n)*np.maximum(-5.-.21*(d-45),-150.)+(1-n)*6*fbm(p/60.,4,31)
    out=fall
    # a = angle across the frame (+ is image right). each ridge: distance, half width, crest height at eye level angles, its own shape
    for i,(dist,w,c0,c1,amp,s) in enumerate(((330,120,.012,-.175,.022,5),(800,260,-.045,-.035,.026,9),(1700,480,-.022,.004,.022,12),(3300,760,.012,.017,.017,18))):
        crest=c0+(c1-c0)*sm(a,-.5,.55)+amp*fbm(np.stack([a*(3.2+i),0*a+i*7.],-1),5,s); H=crest*dist+1.1+150; dd=dist*(1+.10*noise(np.stack([a*2.5,0*a+i],-1),s+3)); u=(d-dd)/w
        prof=np.exp(-np.abs(u)**1.7*(np.where(u<0,1.15,2.)))
        gul=ridge(np.stack([a*dist/w*1.7+.35*fbm(p/w,3,s),u*.55],-1),4,s+40); m=-150+H*prof*(1-(.30*(1-np.clip(gul,-1,1))*.5)*sm(-u,.04,.9)*np.exp(-np.maximum(-u-1.3,0)))+w*.030*fbm(p/(w*.16),5,s+60)*sm(np.abs(u),0,.3)
        out=np.logaddexp(out/3.,m/3.)*3. if i==0 else np.maximum(out,m)
    return np.where(d<60,h*n+(1-n)*out,out)+sm(y,6,40)*1.5
# ------------------------------------------------------------ materials
def nd(t,k,**i):
    n=t.nodes.new('ShaderNode'+k)
    for a,b in i.items(): setattr(n,a,b)
    return n
HZ=None
def haze_out(m,strength=1.):
    """air between us and it: thicker with distance, brighter toward the sun"""
    t=m.node_tree; l=t.links; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; src=o.inputs['Surface'].links[0].from_socket
    cd=nd(t,'CameraData'); mr=nd(t,'Math',operation='MULTIPLY'); mr.inputs[1].default_value=-1/2100.*strength; ex=nd(t,'Math',operation='EXPONENT'); iv=nd(t,'Math',operation='SUBTRACT'); iv.inputs[0].default_value=1.
    l.new(cd.outputs['View Distance'],mr.inputs[0]); l.new(mr.outputs[0],ex.inputs[0]); l.new(ex.outputs[0],iv.inputs[1]); cap=nd(t,'Math',operation='MULTIPLY'); cap.inputs[1].default_value=.90; l.new(iv.outputs[0],cap.inputs[0])
    g=nd(t,'NewGeometry'); dt=nd(t,'VectorMath',operation='DOT_PRODUCT'); s=-np.array(SUN); dt.inputs[1].default_value=tuple(-s/np.linalg.norm(s)*-1); l.new(g.outputs['Incoming'],dt.inputs[0]); rp=nd(t,'ValToRGB'); e=rp.color_ramp.elements; e[0].position=.55; e[1].position=1.
    e[0].color,e[1].color=((.23,.095,.032,1),(.80,.30,.045,1)) if COL else ((.17,.175,.185,1),(.44,.44,.437,1)); l.new(dt.outputs['Value'],rp.inputs[0]); em=nd(t,'Emission'); sn=np.array(SUN)/np.linalg.norm(SUN); rt=np.cross(sn,[0,0,1.]); rt/=np.linalg.norm(rt); up=np.cross(rt,sn)
    def dp(v): n=nd(t,'VectorMath',operation='DOT_PRODUCT'); n.inputs[1].default_value=tuple(-v); l.new(g.outputs['Incoming'],n.inputs[0]); return n.outputs['Value']
    at=nd(t,'Math',operation='ARCTAN2'); l.new(dp(rt),at.inputs[0]); ng=nd(t,'Math',operation='MULTIPLY'); ng.inputs[1].default_value=-1.; a_=nd(t,'Math',operation='ADD'); a_.inputs[1].default_value=-.05; l.new(dp(up),a_.inputs[0]); l.new(a_.outputs[0],ng.inputs[0]); l.new(ng.outputs[0],at.inputs[1]); nb=nd(t,'TexNoise',noise_dimensions='1D'); nb.inputs['Scale'].default_value=2.4; nb.inputs['Detail'].default_value=1.2; l.new(at.outputs[0],nb.inputs['W']); rb=nd(t,'MapRange',interpolation_type='SMOOTHSTEP'); rb.inputs['From Min'].default_value=.36; rb.inputs['From Max'].default_value=.74; rb.inputs['To Min'].default_value=.86; rb.inputs['To Max'].default_value=1.42; l.new(nb.outputs[0],rb.inputs[0]); em.inputs[1].default_value=1.; l.new(rb.outputs[0],em.inputs[1]); l.new(rp.outputs[0],em.inputs[0]); mx=nd(t,'MixShader'); l.new(cap.outputs[0],mx.inputs[0]); l.new(src,mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface']); m.cycles.emission_sampling='NONE' if hasattr(m,'cycles') else None
SUN=(-.36,-1.,.095)                                        # toward the sun, low and to the right
if os.environ.get('FINAL'): SUN=(-.275,-1.,.089)
def mat(name,g,c,rough=.85,var=.25,tip=None,trans=0.,scale=0,haze=False):
    """g grey value, c colour. var: each plant its own tone. tip: (grey, colour) at the end of a blade. trans: light through leaves"""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; l=t.links; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25
    A=np.array(c if COL else (g,g*.985,g*.95)); base=nd(t,'RGB'); base.outputs[0].default_value=(*A,1); last=base.outputs[0]
    if tip:
        T=np.array(tip[1] if COL else (tip[0],tip[0]*.985,tip[0]*.95)); ci=nd(t,'HairInfo'); cr=nd(t,'ValToRGB'); cr.color_ramp.elements[0].color=(*A,1); cr.color_ramp.elements[1].color=(*T,1); cr.color_ramp.elements[1].position=.75; l.new(ci.outputs['Intercept'],cr.inputs[0]); last=cr.outputs[0]
    hs=nd(t,'HueSaturation'); r=nd(t,'HairInfo').outputs['Random'] if tip else nd(t,'ObjectInfo').outputs['Random']; mr=nd(t,'MapRange'); mr.inputs['To Min'].default_value=1-var; mr.inputs['To Max'].default_value=1+var; l.new(r,mr.inputs[0]); l.new(mr.outputs[0],hs.inputs['Value']); l.new(last,hs.inputs['Color']); last=hs.outputs[0]
    if COL and var: h2=nd(t,'MapRange'); h2.inputs['To Min'].default_value=.485; h2.inputs['To Max'].default_value=.515; l.new(r,h2.inputs[0]); l.new(h2.outputs[0],hs.inputs['Hue'])
    l.new(last,b.inputs['Base Color'])
    if trans:
        tl=nd(t,'BsdfTranslucent'); l.new(last,tl.inputs[0]); mx=nd(t,'MixShader'); mx.inputs[0].default_value=trans; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; l.new(b.outputs[0],mx.inputs[1]); l.new(tl.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface'])
    if haze: haze_out(m)
    return m
def stone_mat(name,g,c,g2,c2,gm,cm,moss=.5):
    """weathered limestone: pale worn edges, dark seams and pits, lichen blotches, growth on the flat tops"""
    f=lambda a,b: (*(b if COL else (a,a*.99,a*.965)),1); m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; l=t.links; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.92; b.inputs['Specular IOR Level'].default_value=.2
    geo=nd(t,'NewGeometry'); pos=geo.outputs['Position']
    def nz_(sc,det=8,ro=.6): n=nd(t,'TexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; l.new(pos,n.inputs['Vector']); return n.outputs[0]
    def ramp(x,a,b_,ca,cb): r=nd(t,'ValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b_; e[0].color=ca; e[1].color=cb; l.new(x,r.inputs[0]); return r.outputs[0]
    def mix(fac,a,b_,mode='MIX'): x=nd(t,'MixRGB',blend_type=mode); (l.new(fac,x.inputs[0]) if not isinstance(fac,float) else setattr(x.inputs[0],'default_value',fac)); l.new(a,x.inputs[1]); (l.new(b_,x.inputs[2]) if not isinstance(b_,tuple) else setattr(x.inputs[2],'default_value',b_)); return x.outputs[0]
    k=ramp(nz_(2.6),.36,.66,f(g*.72,tuple(np.array(c)*.72)),f(g,c)); k=mix(ramp(nz_(7.,10,.7),.55,.63,(0,0,0,1),(1,1,1,1)),k,f(g2,c2)); k=mix(ramp(geo.outputs['Pointiness'],.40,.50,(1,1,1,1),(0,0,0,1)),k,f(g*.30,tuple(np.array(c)*.28))); k=mix(ramp(geo.outputs['Pointiness'],.515,.60,(0,0,0,1),(.75,.75,.75,1)),k,f(g2*1.15,tuple(np.array(c2)*1.15)))
    sx=nd(t,'SeparateXYZ'); l.new(geo.outputs['Normal'],sx.inputs[0]); up=ramp(sx.outputs['Z'],.55,.88,(0,0,0,1),(1,1,1,1)); mm=mix(1.,up,ramp(nz_(4.,6),.47,.58,(0,0,0,1),(moss*2,)*3+(1,)),'MULTIPLY'); k=mix(mm,k,f(gm,cm)); l.new(k,b.inputs['Base Color'])
    v=nd(t,'TexVoronoi'); v.inputs['Scale'].default_value=38.; l.new(pos,v.inputs['Vector']); pit=ramp(v.outputs['Distance'],.05,.35,(0,0,0,1),(1,1,1,1)); hb=mix(.35,nz_(16.,12,.72),pit); bp=nd(t,'Bump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.03; l.new(hb,bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def land_mat():
    f=lambda a,b: (*(b if COL else (a,a*.99,a*.96)),1); m=bpy.data.materials.new('land'); m.use_nodes=True; t=m.node_tree; l=t.links; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.97; b.inputs['Specular IOR Level'].default_value=.08; geo=nd(t,'NewGeometry')
    def nz_(sc,det=8,ro=.62): n=nd(t,'TexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; l.new(geo.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
    def ramp(x,a,b_,ca,cb): r=nd(t,'ValToRGB'); e=r.color_ramp.elements; e[0].position=a; e[1].position=b_; e[0].color=ca; e[1].color=cb; l.new(x,r.inputs[0]); return r.outputs[0]
    def mix(fac,a,b_): x=nd(t,'MixRGB'); l.new(fac,x.inputs[0]); l.new(a,x.inputs[1]); (l.new(b_,x.inputs[2]) if not isinstance(b_,tuple) else setattr(x.inputs[2],'default_value',b_)); return x.outputs[0]
    near=ramp(nz_(1.8),.35,.68,f(.075,(.060,.040,.020)),f(.15,(.17,.105,.045))); dry=ramp(nz_(.030),.42,.60,f(.085,(.13,.060,.017)),f(.33,(.52,.27,.065))); dry=mix(ramp(nz_(.16,6),.52,.60,(0,0,0,1),(1,1,1,1)),dry,f(.055,(.060,.042,.014))); 
    sx=nd(t,'SeparateXYZ'); l.new(geo.outputs['Normal'],sx.inputs[0]); dry=mix(ramp(sx.outputs['Z'],.80,.90,(1,1,1,1),(0,0,0,1)),dry,f(.26,(.38,.24,.10)))
    cd=nd(t,'CameraData'); mr=nd(t,'MapRange'); mr.inputs['From Min'].default_value=25; mr.inputs['From Max'].default_value=70; l.new(cd.outputs['View Distance'],mr.inputs[0]); l.new(mix(mr.outputs[0],near,dry),b.inputs['Base Color']); 
    # the far slopes: furrows, stone rows and dry terraces, seen as broken light rather than shape
    hb=nd(t,'TexNoise'); hb.inputs['Scale'].default_value=.055; hb.inputs['Detail'].default_value=12; hb.inputs['Roughness'].default_value=.72; mp=nd(t,'Mapping'); mp.inputs['Scale'].default_value=(1,1,4.5); l.new(geo.outputs['Position'],mp.inputs[0]); l.new(mp.outputs[0],hb.inputs['Vector']); bp=nd(t,'Bump'); bp.inputs['Distance'].default_value=14.; l.new(mr.outputs[0],bp.inputs['Strength']); l.new(hb.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    haze_out(m); return m
# ------------------------------------------------------------ meshes
def fast(name,V,F,mats,mi=None,link=True,smooth=True):
    """faces (n,3) or (n,4)"""
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); k=F.shape[1]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth))
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    me.update(calc_edges=True)
    if not link: return me
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
_u,_v=None,None
def rock(name,x,y,s,seed,mat,res=(300,520),yaw=0,sink=.22,blocks=2.2,strata=4.,place=True):
    """a fractured block: split by planes, stepped where pieces broke away, bedded, cracked and pitted"""
    r=np.random.RandomState(seed); u,v=np.meshgrid(np.linspace(0,np.pi,res[0]),np.arange(res[1])*2*np.pi/res[1],indexing='ij'); d=np.stack([np.sin(u)*np.cos(v),np.sin(u)*np.sin(v),np.cos(u)],-1).reshape(-1,3); s=np.array(s,float)
    N=r.normal(size=(15,3)); N[:5,2]*=.25; N[5:7]=[[.1,.1,1],[-.15,.05,-1]]; N/=np.linalg.norm(N,axis=1)[:,None]; D=r.uniform(.68,1.,15); D[5:7]=[.80,.9]; q=np.maximum(d@N.T,1e-3)/D; rad=1/((q**9).sum(1)**(1/9.)); P=d*rad[:,None]; Q=P*s
    sc=s.mean(); C=r.uniform(-1.15,1.15,(int(26*blocks),3)); w=P+.10*np.stack([noise(P*2.2,seed+i) for i in range(3)],-1); dd,ii=cKDTree(C).query(w*[1,1,1.5]*1.0,k=2); step=r.uniform(-.13,.06,len(C))[ii[:,0]]; e=dd[:,1]-dd[:,0]; P=P*(1+step*sm(e,0,.05)-.075*(1-sm(e,0,.10))*(.35+.65*(noise(P*1.7,seed+5)>0)))[:,None]
    C2=r.uniform(-1.2,1.2,(420,3)); dd,ii=cKDTree(C2).query(w,k=2); e=dd[:,1]-dd[:,0]; P=P*(1+r.uniform(-.028,.012,420)[ii[:,0]]*sm(e,0,.03)-.012*(1-sm(e,0,.022)))[:,None]
    tl=P@np.array([.14,.08,1.])+.05*noise(P*2.5,seed+9); b=tl*strata; f=b-np.floor(b); bed=-(1-sm(np.minimum(f,1-f),0,.13))*(.4+.6*(noise(np.stack([np.floor(b+.5)*3.7,0*b,0*b],-1),seed)>-.1))*sm(1.05-np.abs(d[:,2]),0,.5); P=P*(1+.028*bed*sm(noise(P*1.9,seed+6),-.1,.35))[:,None]
    n3=.17*fbm(P*1.5,3,seed+19)+.085*fbm(P*3.1,5,seed+20)+.030*ridge(P*9.,4,seed+21)-.030*np.clip(noise(P*13.,seed+22)-.45,0,1); P=P*(1+n3)[:,None]*s; c,k=np.cos(yaw),np.sin(yaw); P=np.stack([P[:,0]*c-P[:,1]*k,P[:,0]*k+P[:,1]*c,P[:,2]],-1); 
    if not place: return fast(name,P+[0,0,s[2]*(.8-sink*1.6)],grid_faces(*res,True),mat,link=False)
    z0=float(ground(x,y)); return fast(name,P+[x,y,z0+s[2]*(.8-sink*1.6)],grid_faces(*res,True),mat)
def leafs(P,D,L,W_,r,fold=.25):
    """a two-panel folded leaf at each point P, pointing D"""
    n=len(P); D=D/np.linalg.norm(D,axis=1)[:,None]; U=np.cross(D,r.normal(size=(n,3))); U/=np.linalg.norm(U,axis=1)[:,None]+1e-9; Nn=np.cross(D,U); L=np.broadcast_to(L,n)[:,None]; W_=np.broadcast_to(W_,n)[:,None]
    V=np.stack([P,P+D*L*.5+U*W_+Nn*W_*fold,P+D*L-Nn*L*.12,P+D*L*.5-U*W_+Nn*W_*fold],1).reshape(-1,3); i=np.arange(n)[:,None]*4; return V,np.concatenate([i+[0,1,2],i+[0,2,3]])
def spiny(P,D,L,W_,r):
    """long thistle leaves: lobed, toothed, channelled and arching"""
    n=len(P); D=D/np.linalg.norm(D,axis=1)[:,None]; U=np.cross(D,[0,0,1.]); U/=np.linalg.norm(U,axis=1)[:,None]+1e-9; Nn=np.cross(U,D); m=19; t=np.linspace(0,1,m); lob=np.where(np.arange(m)%3==0,1.,np.where(np.arange(m)%3==1,.38,.58)); w=np.sin(np.pi*np.clip(t*.93+.05,0,1))**.7*lob*(1-t*.35); w[-1]=0; ax=P[:,None]+(D[:,None]*t[None,:,None]-np.array([0,0,1.])*(t**2.3)[None,:,None]*r.uniform(.15,.6,(n,1,1)))*L[:,None,None]; tw=r.normal(0,.35,(n,1,1)); S=U[:,None]*np.cos(tw)+Nn[:,None]*np.sin(tw); off=(w[None,:]*np.reshape(W_*np.ones(n),(-1,1)))[...,None]; fw=D[:,None]*np.where(np.arange(m)%3==0,.012,0)[None,:,None]
    V=np.stack([ax-S*off+Nn[:,None]*off*.45+fw,ax,ax+S*off+Nn[:,None]*off*.45+fw],2).reshape(-1,3); q=grid_faces(m,3); F=(q[None]+(np.arange(n)*m*3)[:,None,None]).reshape(-1,4); return V,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def tube(L,r0,r1,k=4):
    """stems: L (n,m,3)"""
    n,m,_=L.shape; T=np.gradient(L,axis=1); T/=np.linalg.norm(T,axis=-1,keepdims=True)+1e-9; a=np.cross(T,[.31,.17,.93]); a/=np.linalg.norm(a,axis=-1,keepdims=True)+1e-9; b=np.cross(T,a); th=np.arange(k)*2*np.pi/k; rr=np.linspace(0,1,m)[None,:,None,None]; rr=np.reshape(r0,(-1,1,1,1))*(1-rr)+np.reshape(r1,(-1,1,1,1))*rr
    V=(L[:,:,None]+rr*(a[:,:,None]*np.cos(th)[None,None,:,None]+b[:,:,None]*np.sin(th)[None,None,:,None])).reshape(-1,3); q=grid_faces(m,k,True); F=(q[None]+(np.arange(n)*m*k)[:,None,None]).reshape(-1,4); return V,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def join(parts):
    V=[];F=[];M=[];n=0
    for (v,f),m in parts: V.append(v);F.append(f+n);M.append(np.full(len(f),m));n+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(M)
def arc(p,d,L,r,m=6,bend=.4,wob=.12):
    n=len(p); t=np.linspace(0,1,m); d=d/np.linalg.norm(d,axis=1)[:,None]; o=p[:,None]+d[:,None]*(L[:,None]*t)[...,None]; o[...,2]-=(bend*L[:,None]*t**2)*(1-np.abs(d[:,2:3])*.6); o+=np.cumsum(r.normal(0,1,(n,m,3)),1)*(wob*L[:,None]/m)[...,None]*(t>0)[None,:,None]; return o
def burnet(seed,mats):
    """thorny burnet, Sarcopoterium: a low cushion of zigzag twigs, tiny leaves, russet when dry"""
    r=np.random.RandomState(seed); n=80; a=r.uniform(0,6.28,n); el=np.arccos(r.uniform(.12,1,n)); d=np.stack([np.sin(el)*np.cos(a),np.sin(el)*np.sin(a),np.cos(el)],-1); L=r.uniform(.20,.34,n); S=arc(d*[.05,.05,0],d,L,r,8,.10,.22); q=S[:,3:].reshape(-1,3); q=q[r.permutation(len(q))[:330]]; dq=q/np.linalg.norm(q,axis=1)[:,None]+r.normal(0,.6,(len(q),3)); T=arc(q,dq,r.uniform(.04,.10,len(q)),r,5,0,.35); e=T[:,1:].reshape(-1,3); e[r.randint(0,len(e),7000)]
    de=e/np.linalg.norm(e,axis=1)[:,None]*.7+r.normal(0,.7,e.shape); big=r.uniform(size=len(e))<.12; return join([(tube(S,.0030,.0012),0),(tube(T,.0012,.0005,3),0),(leafs(e[~big]+r.normal(0,.004,e[~big].shape),de[~big],r.uniform(.006,.012,(~big).sum()),.0026,r),1),(leafs(e[big],de[big],.0075,.0046,r,.6),2)])
def bush(seed,mats,n=9000,H=1.,lump=.33,leaf=.055,trunk=0.):
    """mastic, kermes oak, or with a trunk an old olive: leaves massed on lobes, holes between"""
    r=np.random.RandomState(seed); k=16 if trunk==0 else 13; C=r.normal(0,1,(k,3)); C/=np.linalg.norm(C,axis=1)[:,None]; C[:,2]=np.abs(C[:,2])*.85; C=C*r.uniform(.30,.62,(k,1))*[1,1,.85]+[0,0,trunk+.16]; Rr=r.uniform(.24,.24+lump,k)*(.8 if trunk else 1); i=r.choice(k,n,p=Rr**2/(Rr**2).sum()); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; P=C[i]+d*(Rr[i]*r.uniform(.72,1.06,n)**.6)[:,None]; P+=.10*np.stack([noise(P*4.5,seed+j) for j in range(3)],-1); kp=(noise(P*3.7,seed+8)>-.42)&(P[:,2]>.02+trunk*.55); P,d=P[kp],d[kp]
    pr=[(leafs(P,d*.6+r.normal(0,.55,P.shape)+[0,0,.15],r.uniform(.6,1.25,len(P))*leaf,leaf*.27,r),1)]
    B=np.repeat(C[:,None],6,1)*np.linspace(0,1,6)[None,:,None]**np.array([1,1,.8]); B+=np.cumsum(r.normal(0,.02,B.shape),1); pr.append((tube(B,.035 if trunk else .014,.006,5),0))
    if trunk: T=np.zeros((3,7,3)); T[...,2]=np.linspace(-.05,trunk+.15,7); T[...,:2]=np.cumsum(r.normal(0,.035,(3,7,2)),1)+r.normal(0,.03,(3,1,2)); pr.append((tube(T,.085,.045,9),0))
    v,f,m=join(pr); return v*H,f,m
def head_ball(c,R0,r,n=90): d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; return leafs(c+d*R0*.35,d,R0*.85,R0*.10,r,0.)
def thistle(seed,mats):
    """globe thistle gone to seed, spiny leaves down the stalk"""
    r=np.random.RandomState(seed); S=arc(np.zeros((1,3)),np.array([[r.normal(0,.10),r.normal(0,.10),1]]),np.array([r.uniform(.50,.78)]),r,9,.0,.10); br=S[0,[5,6]]; B=arc(br,np.array([[.6,.3,.9],[-.5,.4,.9]])+r.normal(0,.2,(2,3)),r.uniform(.12,.22,2),r,6,-.1,.1); tips=[S[0,-1],B[0,-1],B[1,-1]]; pr=[(tube(S,.0036,.0022,5),0),(tube(B,.0022,.0016,4),0)]
    for t in tips: pr.append((head_ball(t,r.uniform(.022,.032),r,130),2))
    q=S[0,1:6].repeat(3,0); a=r.uniform(0,6.28,len(q)); pr.append((spiny(q,np.stack([np.cos(a),np.sin(a),.55+0*a],-1),r.uniform(.08,.17,len(q)),.017,r),1)); return join(pr)
def umbel(seed,mats):
    """wild carrot: flat lace heads on thin stalks, some curled up into nests"""
    r=np.random.RandomState(seed); pr=[]
    for _ in range(3):
        S=arc(r.normal(0,.03,(1,3))*[1,1,0],np.array([[r.normal(0,.22),r.normal(0,.22),1]]),np.array([r.uniform(.42,.75)]),r,8,.05,.10); c=S[0,-1]; n=22; a=r.uniform(0,6.28,n); el=r.uniform(0,1,n)**.5*r.uniform(.5,1.1); d=np.stack([np.sin(el)*np.cos(a),np.sin(el)*np.sin(a),np.cos(el)],-1); Y=arc(np.repeat(c[None],n,0),d,np.full(n,r.uniform(.035,.055)),r,4,-.25,.05); e=Y[:,-1].repeat(9,0)+r.normal(0,.0045,(n*9,3)); pr+=[(tube(S,.0022,.0012,4),0),(tube(Y,.0006,.0004,3),0),(leafs(e,r.normal(0,.6,e.shape)+[0,0,1],.0055,.0030,r,0.),2)]
    return join(pr)
def tussock(seed,mats):
    """squill or asphodel: broad green blades arching from one root"""
    r=np.random.RandomState(seed); n=46; a=r.uniform(0,6.28,n); d=np.stack([np.cos(a)*.65,np.sin(a)*.65,r.uniform(.7,1.7,n)],-1); S=arc(np.stack([np.cos(a),np.sin(a),0*a],-1)*r.uniform(0,.035,n)[:,None],d,r.uniform(.16,.36,n),r,9,.55,.02); T=np.gradient(S,axis=1); U=np.cross(T,[0,0,1.]); U/=np.linalg.norm(U,axis=-1,keepdims=True)+1e-9; w=.0075*np.sin(np.pi*np.linspace(.16,1,9))**.6; V=np.stack([S-U*w[None,:,None],S-[0,0,.003],S+U*w[None,:,None]],2).reshape(-1,3); q=grid_faces(9,3); F=(q[None]+(np.arange(n)*27)[:,None,None]).reshape(-1,4); return V,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]),np.ones(len(F)*2,int)
def petals(c,D,L,W_,r,cup=.35):
    n=len(D); D=D/np.linalg.norm(D,axis=1)[:,None]; U=np.cross(D,[0,0,1.]); U/=np.linalg.norm(U,axis=1)[:,None]+1e-9; Nn=np.cross(U,D); t=np.linspace(0,1,9); w=np.sin(np.pi*np.clip(t*.80+.10,0,1))**.75*np.where(t>.85,np.sqrt(np.clip(1-((t-.85)/.16)**2,0,1)),1)*(.35+.65*sm(t,0,.45)); ax=c+D[:,None]*(t[None,:,None]*L[:,None,None])+Nn[:,None]*((-.30*t**2+.22*t)[None,:]*L[:,None])[...,None]; V=np.stack([ax+(U[:,None]*k+Nn[:,None]*cup*k*k)*(w[None,:]*W_)[...,None] for k in(-1,-.5,0,.5,1)],2).reshape(-1,3); q=grid_faces(9,5); F=(q[None]+(np.arange(n)*45)[:,None,None]).reshape(-1,4); return V,np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
def flower(seed,mats,daisy=False):
    """a few late anemones and daisies, the lilies of the field"""
    r=np.random.RandomState(seed); pr=[]
    for _ in range(4):
        S=arc(r.normal(0,.06,(1,3))*[1,1,0],np.array([[r.normal(0,.2),r.normal(0,.2),1]]),np.array([r.uniform(.13,.24)]),r,7,.05,.08); c=S[0,-1]; k=14 if daisy else 7; a=np.arange(k)*2*np.pi/k+r.uniform(0,1); up=r.uniform(.05,.35) if daisy else r.uniform(.25,.9); d=np.stack([np.cos(a),np.sin(a),0*a+up],-1)+r.normal(0,.08,(k,3)); pr+=[(tube(S,.0014,.0011,4),0),(petals(c,d,r.uniform(.9,1.1,k)*(.017 if daisy else .023),.0019 if daisy else .0088,r,.15 if daisy else .5),2),(head_ball(c+[0,0,.002],.0062 if daisy else .005,r,130),1)]
    return join(pr)
NJH,NJC,NCAT=np.array([-.82,-2.66]),np.array([-.48,-1.86]),np.array([-.49,-2.72])
NEW=[None]
def _seg(q,a,b): u=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1); return np.linalg.norm(q-a-u*(b-a))
def nogo(x,y,name):
    if name=='mastic': return -8<x<1.2 and y>-40 and not(-19.5<y<-18.5)
    if name in('umbel','thistle') and x<-.75 and -9<y<-2.9: return True
    q=np.array([x,y]); m=.58 if name=='burnet' else .27; return _seg(q,NJC,NJH)<m or np.linalg.norm(q-NCAT)<.17 or np.min(np.hypot(*(NEW[0]-q).T))<(.36 if name!='outcrop' else 1.15)
def scatter(meshes,X,Y,S,r,tilt=.10,sink=.0,name='i',zoff=None):
    Z=ground(X,Y); c=bpy.context.scene.collection
    for x,y,z,s in zip(X,Y,Z,S): o=bpy.data.objects.new(name,meshes[r.randint(len(meshes))]); o.location=(x,y,z-sink*s); o.rotation_euler=(r.normal(0,tilt),r.normal(0,tilt),r.uniform(0,6.28)); o.scale=(s*r.uniform(.88,1.12),s*r.uniform(.88,1.12),s*r.uniform(.85,1.15)); (None if name in('mastic','outcrop','burnet','thistle','umbel','tussock','anemone','daisy','placed') and nogo(x,y,name) else c.objects.link(o))
def sky():
    """long evening cloud, broken and lit from below around the sun"""
    sc=bpy.context.scene; w=sc.world; t=w.node_tree; t.nodes.clear(); l=t.links; o=nd(t,'OutputWorld'); bg=nd(t,'Background'); l.new(bg.outputs[0],o.inputs[0]); g=nd(t,'NewGeometry'); neg=nd(t,'VectorMath',operation='SCALE'); neg.inputs['Scale'].default_value=-1.; l.new(g.outputs['Incoming'],neg.inputs[0]); d=neg.outputs[0]; s=np.array(SUN)/np.linalg.norm(SUN); q=nd(t,'SeparateXYZ'); l.new(d,q.inputs[0])
    def M(op,a,b=None): n=nd(t,'Math',operation=op); [(l.new(v,n.inputs[i]) if not isinstance(v,(int,float)) else setattr(n.inputs[i],'default_value',v)) for i,v in enumerate((a,b)) if v is not None]; return n.outputs[0]
    def ramp(x,*st):
        r=nd(t,'ValToRGB'); e=r.color_ramp.elements; e[0].position,e[1].position=st[0][0],st[-1][0]; e[0].color=(*st[0][1],1); e[-1].color=(*st[-1][1],1)
        for p,c in st[1:-1]: z=e.new(p); z.color=(*c,1)
        l.new(x,r.inputs[0]); return r.outputs[0]
    def mix(f,a,b): n=nd(t,'MixRGB'); l.new(f,n.inputs[0]); l.new(a,n.inputs[1]); l.new(b,n.inputs[2]); return n.outputs[0]
    G=lambda v:(v,v*1.005,v*1.01); dot=nd(t,'VectorMath',operation='DOT_PRODUCT'); l.new(d,dot.inputs[0]); dot.inputs[1].default_value=tuple(s); dt=M('MAXIMUM',dot.outputs['Value'],0.)
    import sky_tex as T,hashlib,inspect; fn='/tmp/sky_%s_%d.npy'%(hashlib.md5((inspect.getsource(T.make)+str(SUN)+os.environ.get('FINAL','')).encode()).hexdigest()[:8],COL)
    if not os.path.exists(fn): np.save(fn,T.make(SUN,COL))
    im=np.load(fn); I=bpy.data.images.new('sky',T.W_,T.H_,float_buffer=True); I.colorspace_settings.name='Non-Color'; I.pixels.foreach_set(np.concatenate([im,np.ones((*im.shape[:2],1),np.float32)],-1).ravel()); I.pack()
    az=M('MULTIPLY',M('ARCTAN2',M('MULTIPLY',q.outputs['X'],-1.),M('MULTIPLY',q.outputs['Y'],-1.)),180/np.pi/(2*T.AZ)); cb=nd(t,'CombineXYZ'); l.new(M('ADD',az,.5),cb.inputs[0]); l.new(M('SQRT',M('DIVIDE',M('MAXIMUM',q.outputs['Z'],0.),T.ZT)),cb.inputs[1]); tx=nd(t,'TexImage',image=I,extension='EXTEND'); l.new(cb.outputs[0],tx.inputs[0]); c=tx.outputs[0]
    glow=M('ADD',M('MULTIPLY',M('POWER',dt,1500.),3.2),M('ADD',M('MULTIPLY',M('POWER',dt,70.),.34),M('MULTIPLY',M('POWER',dt,8.),.05))); a=nd(t,'MixRGB',blend_type='ADD'); a.inputs[0].default_value=1.; l.new(c,a.inputs[1]); gc=nd(t,'VectorMath',operation='SCALE'); gc.inputs[0].default_value=(1.5,.95,.30) if COL else (1,.99,.97); l.new(glow,gc.inputs['Scale']); l.new(gc.outputs[0],a.inputs[2]); l.new(a.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.95; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512
def birds(n=9,seed=4,mat_=None):
    """white storks on passage, turning on the warm air off to one side"""
    r=np.random.RandomState(seed); V=[];F=[];k=0
    for i in range(n):
        s=1.0; fl=r.uniform(-.25,.55); a=r.uniform(-.5,.5)+2.3; w=np.array([[0,-.42,0],[0,.38,0],[-.45,.10,.10+fl*.3],[-.42,-.14,.10+fl*.3],[-1.0,.02,.05+fl*.55],[-.95,-.12,.05+fl*.55],[.45,.10,.10+fl*.3],[.42,-.14,.10+fl*.3],[1.0,.02,.05+fl*.55],[.95,-.12,.05+fl*.55],[.04,-.75,-.02],[-.04,-.75,-.02],[.03,.75,.03],[-.03,.75,.03],[.05,.1,-.05],[-.05,.1,-.05]])*s; ro=r.normal(0,.35); c,q=np.cos(ro),np.sin(ro); w=np.stack([w[:,0]*c-w[:,2]*q,w[:,1],w[:,0]*q+w[:,2]*c],-1); c,q=np.cos(a),np.sin(a); w=np.stack([w[:,0]*c-w[:,1]*q,w[:,0]*q+w[:,1]*c,w[:,2]],-1); D=r.uniform(105,150); az=r.uniform(.02,.17); el=r.uniform(.155,.235); V.append(w*1.05+[CX-D*np.tan(az),-D,1+D*el]); F.append(np.array([[0,2,1],[0,3,2],[3,4,2],[3,5,4],[0,1,6],[0,6,7],[7,6,8],[7,8,9],[0,10,11],[1,13,12],[0,14,15],[1,15,14]])+k); k+=16
    return fast('storks',np.concatenate(V),np.concatenate(F),mat_,smooth=False)

GR={}
M_={}
def caterpillar(p,mat_,mat2,r,at=.185,k=1.6):
    """a finger-long caterpillar working up a bent grass stalk, ringed and bristled"""
    t=np.linspace(0,1,90); S=np.stack([.035*t**2+.004*np.sin(t*7),0*t,t*.40-.05*t**4],-1)+p; a,b=tube(np.stack([S,S+[1e-4,0,0]]),.0024,.0012,7); fast('stalk',a,b,mat_)
    q=S[62:].repeat(9,0)+r.normal(0,.0025,(28*9,3)); a,b=leafs(q,r.normal(0,.35,q.shape)+[.25,0,1],.013,.0022,r,.4); fast('ear',a,b,mat_)
    h=p[2]+at; i=np.argmin(np.abs(S[:,2]-h)); u=np.linspace(0,1,120); L=.042*k; z=S[i,2]+(u-.5)*L*.88; base=np.stack([np.interp(z,S[:,2],S[:,0]),0*z+p[1],z],-1); ax=base+np.array([1,0,0])*(.0050+.010*np.exp(-((u-.60)/.14)**2))[:,None]*k; R0=.0043*k*np.sin(np.pi*np.clip(u*.92+.04,0,1))**.33*(1+.15*np.abs(np.sin(u*np.pi*12)))
    T=np.gradient(ax,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; B=np.array([0,1.,0]); N_=np.cross(T,B); th=np.arange(20)*2*np.pi/20; V=(ax[:,None]+R0[:,None,None]*(N_[:,None]*np.cos(th)[None,:,None]+B*np.sin(th)[None,:,None])).reshape(-1,3); F=grid_faces(120,20,True); ring=((u[:-1]*12)%1>.72).repeat(20); fast('caterpillar',V,F,[mat2,bpy.data.materials['bug']],ring.astype(int))
    i=r.randint(8,114,900); a=r.uniform(0,6.28,900); d=N_[i]*np.cos(a)[:,None]+B*np.sin(a)[:,None]+r.normal(0,.25,(900,3)); H=(ax[i]+d*R0[i][:,None]*.9)[:,None]+d[:,None]*np.linspace(0,1,4)[None,:,None]*(r.uniform(.003,.007,900)*k)[:,None,None]; R.curves('cathair',H,.00016,.00004,bpy.data.materials['bug'])
def insects(r,wing,body,n=70):
    """midges and small bees hanging in the light"""
    X=r.uniform(-3.4,1.6,n); Y=r.uniform(-7.5,-2.6,n); X=np.where(X>-1.5,X-2.4,X); Z=ground(X,Y)+.35+r.gamma(2.,.32,n); V=[];F=[];M=[];k=0; u=np.linspace(0,np.pi,6); w=np.arange(8)*np.pi/4
    for i in range(n):
        s=r.uniform(.0035,.0065); a=r.uniform(0,6.28); B=np.stack([np.outer(np.sin(u),np.cos(w))*.45,np.outer(np.cos(u),0*w+1),np.outer(np.sin(u),np.sin(w))*.45],-1).reshape(-1,3)*s; f=r.uniform(.2,.9); W_=np.array([[0,.2,.35],[1.9,.7,.35+f],[1.7,-.7,.35+f],[0,.2,.35],[-1.9,.7,.35+f],[-1.7,-.7,.35+f]])*s; v=np.concatenate([B,W_]); c,q=np.cos(a),np.sin(a); v=np.stack([v[:,0]*c-v[:,1]*q,v[:,0]*q+v[:,1]*c,v[:,2]],-1)+[X[i],Y[i],Z[i]]; g=grid_faces(6,8,True); g=np.concatenate([g[:,[0,1,2]],g[:,[0,2,3]],[[48,49,50],[51,52,53]]]); V.append(v);F.append(g+k);M+=[0]*(len(g)-2)+[1]*2;k+=54
    fast('insects',np.concatenate(V),np.concatenate(F),[body,wing],M)
def butterfly(p,yaw,flap,s,mat_,mb):
    t=np.linspace(0,np.pi*2,40,endpoint=False); fw=np.stack([.55+.55*np.cos(t)*(1+.2*np.cos(t-.8)),.38+.42*np.sin(t+.5)],-1); hw=np.stack([.42+.40*np.cos(t),-.32+.36*np.sin(t)*(1+.1*np.cos(3*t))],-1); V=[];F=[];k=0
    for q in (fw,hw):
        for sg in(1,-1): v=np.concatenate([[[.02,.05]],q]); V.append(np.stack([sg*v[:,0]*np.cos(flap),v[:,1],np.abs(v[:,0])*np.sin(flap)],-1)); F.append(np.array([[0,1+i,1+(i+1)%40] for i in range(40)])+k); k+=41
    v=np.concatenate(V)*s; c,q=np.cos(yaw),np.sin(yaw); fast('butterfly',np.stack([v[:,0]*c-v[:,1]*q,v[:,0]*q+v[:,1]*c,v[:,2]],-1)+p,np.concatenate(F),mat_); u=np.linspace(-.55,.5,10); b=np.stack([0*u,u*np.cos(yaw),0*u],-1)*s; b[:,0]=-u*np.sin(yaw)*s; tv,tf=tube(np.stack([b,b+1e-5])+p,.05*s,.03*s,6); fast('bbody',tv,tf,mb)
def build(sheep_xy,full=True):
    NEW[0]=np.concatenate([sheep_xy,[[-1.40,-2.75],[-1.30,-5.98]]]); sheep_xy=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'old_sheep.npy'))
    """everything that grows, lies or flies on the hill"""
    r=np.random.RandomState(5); sc=bpy.context.scene; sky(); fn='land_cache.npy'; import hashlib,inspect; key=hashlib.md5(inspect.getsource(ground).encode()).hexdigest()[:8]; fn='/tmp/landb_%s.npy'%key
    if not os.path.exists(fn): a=np.linspace(-1.3,1.3,1100); d=np.geomspace(.3,6500,820); A,D=np.meshgrid(a,d); X=CX-D*np.sin(A); Y=2.5-D*np.cos(A); np.save(fn,np.stack([X,Y,ground(X,Y)],-1).reshape(-1,3).astype(np.float32))
    fast('land2',np.load(fn),grid_faces(820,1100),land_mat())
    st=stone_mat('limestone',.27,(.42,.36,.28),.40,(.60,.55,.46),.10,(.085,.085,.025)); gy=stone_mat('greystone',.19,(.17,.20,.25),.30,(.33,.38,.44),.13,(.20,.15,.035),.8)
    big=[(2.75,-7.6,(1.05,1.,1.45),3,.4),(4.1,-7.2,(1.5,1.3,2.55),4,1.3),(1.75,-9.3,(.80,.75,.80),5,.2),(5.6,-8.8,(1.7,1.5,3.1),6,2.),(3.3,-9.6,(1.3,1.1,2.0),8,2.6),(.25,-13.4,(1.05,.75,.56),11,.3),(-1.2,-18.8,(1.0,.7,.55),12,1.),(2.1,-5.6,(.50,.45,.36),13,2.2),(3.1,-14.,(1.,.9,.9),14,.7),(1.55,-6.9,(.36,.32,.24),15,.7)]; foot=[]
    if os.environ.get('FINAL'): big[0]=(3.45,-8.9,(.95,.9,1.25),3,.4); big[1]=(4.9,-8.6,(1.4,1.2,2.0),4,1.3); big[2]=(4.2,-10.2,(.9,.8,.9),5,.2)
    for i,(x,y,s,sd,yw) in enumerate(big): rock('boulder%d'%i,x,y,s,sd,gy if os.environ.get('FINAL') and i in(0,1,2,3,4,8) else st,(230,400) if i<3 else (130,230),yw); foot.append((x,y,.95*max(s[0],s[1])))
    G=rock('grey',-1.08,-1.62,(.36,.27,.655),21,gy,(240,420),2.0,.18,1.7,5.); foot.append((-.86,-1.58,.31))
    small=[rock('sr%d'%i,0,0,(.5,.42,.30),40+i,st,(90,150),0,.25,1.6,5.,place=False) for i in range(7)]
    def free(x,y,m=0.): o=np.ones(len(x),bool); [o.__iand__(np.hypot(x-a,y-b)>c+m) for a,b,c in foot]; return o
    n=420; x=r.uniform(-16,16,n); y=-3.-r.gamma(2.2,8.,n); row=np.sin((ground(x,y)*7.))>.2; k=(np.abs(x)>1.1)&row&free(x,y)&(np.min(np.hypot(x[:,None]-sheep_xy[:,0],y[:,None]-sheep_xy[:,1]),1)>(1.6 if os.environ.get('FINAL') else .7)); x,y=x[k],y[k]; s=np.clip(r.gamma(1.6,.35,len(x)),.12,1.9); scatter(small,x,y,s,r,.22,.05,'outcrop'); [foot.append((a,b,.42*c)) for a,b,c in zip(x,y,s)]
    # moss and little grasses rooted on the grey rock
    V=np.empty(len(G.data.vertices)*3,np.float32); G.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); Nn=np.empty(len(V)*3,np.float32); G.data.vertices.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3); w=(Nn[:,2]>.45)*np.clip(noise(V*5.,71)*1.4+.15+(V[:,2]-V[:,2].max()+.16)*3,0,1); i=r.choice(len(V),16000,p=w/w.sum()); L=r.uniform(.006,.022,16000)*(1+1.6*(r.uniform(size=16000)<.05)); d=Nn[i]*.5+[0,0,.8]+r.normal(0,.45,(16000,3)); t=np.linspace(0,1,4)[None,:,None]
    leafy=dict(trans=.35); golden=mat('grass2',.105,(.105,.070,.016),.8,.30,(.34,(.62,.36,.085)),.35); R.curves('moss',V[i][:,None]+d[:,None]*L[:,None,None]*t,.0008,.0003,mat('moss',.08,(.06,.065,.012),.9,.3,(.22,(.33,.27,.05)),.3))
    # ---- grass: tufts of long wild grass, dense where the camera goes
    n=1250000 if full else 300000; x=CX+.2+r.normal(0,1,n)*(np.where(np.arange(n)%10<4,6.5,2.7) if os.environ.get('FINAL') else 2.7); y=1.2-r.gamma(2.5,2.3,n); k=(y>-22); x,y=x[k],y[k]; p=np.stack([x,y],-1); tu=noise(p/.33,31); bg=noise(p/2.1,33); m=noise(p/5.,34); dist=np.hypot(x-CX,y+.4); k=(tu*.95+bg*.45+r.normal(0,.38,len(x))>-.10)&free(x,y,-.03); x,y,tu,bg,m,dist,p=[q[k] for q in (x,y,tu,bg,m,dist,p)]; n=len(x)
    tall=np.clip(.62+.75*tu+.55*bg+.3*m,.22,1.7); L=r.uniform(.09,.22,n)*(.6+.95*tall); sd=r.uniform(size=n)<.055; L=np.where(sd,r.uniform(.28,.52,n)*(.7+.35*tall),L); path=1-.35*(1-sm(np.abs(x),.15,.5)); dsh=cKDTree(NEW[0]).query(p)[0]; L=L*np.where(np.hypot((p[:,0]+1.08)/.36,(p[:,1]+1.62)/.27)<.9,.05,1); L=L*path*(1-.30*(1-sm(dist,.8,2.2)))*((1-.80*(1-sm(dsh,.6,2.0))) if os.environ.get('FINAL') else (1-.66*(1-sm(dsh,.45,1.6))))
    # the grass he and the flock have trodden and grazed: open between the low lens, John and the Shepherd passing
    tri=np.array([[-.37,-1.95],[-.97,-2.25],[-1.27,-3.5],[-.67,-4.2],[.33,-4.8],[.53,-3.1]]); c0=tri.mean(0); q_=p-c0; e=np.roll(tri,-1,0)-tri; dd=np.min([((p[:,0]-a[0])*(-b[1])+(p[:,1]-a[1])*b[0])/np.hypot(*b) for a,b in zip(tri,e)],0); L=L; t2=tri+[.09,.58]; d2=np.min([((p[:,0]-a[0])*(-b[1])+(p[:,1]-a[1])*b[0])/np.hypot(*b) for a,b in zip(t2,e)],0); L=L*(1-.62*sm(d2,-.12,.26)); L=L*(1-.62*(1-sm(np.hypot((p[:,0]+1.55)/1.25,p[:,1]+2.45),.25,.75))); a=r.uniform(0,6.28,n)+1.2*noise(p/.3,35); le=r.uniform(.15,.95,n)*np.where(sd,.40,1); t=np.linspace(0,1,7)[None,:,None]; dr=np.stack([le*np.cos(a)-.20,le*np.sin(a)+.18,-.35*le**2],-1)
    az=a+r.normal(0,.6,n); dp=(r.uniform(.05,.55,n)+.45*(r.uniform(size=n)<.10))*np.where(sd,.45,1); dr3=np.stack([dp*np.cos(az),dp*np.sin(az),-.80*dp],-1); P=np.stack([x,y,ground(x,y)-.006],-1)[:,None]+L[:,None,None]*(t*np.array([0,0,1.])+t**2*dr[:,None]+t**2.8*dr3[:,None]); GR.update(P=P.astype(np.float32),L=L.astype(np.float32),x=x,y=y,s=np.where(sd,.75,1.)); ob=R.curves('grass',P,.0021,.0004,golden); w=np.clip(dist/3.2,1,3.6); rr=np.repeat(np.array([[.0007,.0008,.0008,.0007,.0005,.0003,.0001]]),n,0); rr[sd]=[.0009,.0008,.0007,.0007,.0017,.0030,.0007]; ob.data.attributes['radius'].data.foreach_set('value',(rr*w[:,None]).astype(np.float32).ravel()); print('blades',n,flush=True)
    # ---- plants
    wood=mat('twig',.14,(.13,.085,.05),.9,.2); dry=mat('drystalk',.26,(.46,.31,.12),.8,.25); rus=mat('russet',.21,(.50,.150,.028),.75,.30,**leafy); rus2=mat('bract',.33,(.66,.27,.06),.7,.2,trans=.4); grn=mat('oakleaf',.085,(.055,.062,.017),.55,.30,trans=.25,haze=True); woodh=mat('woodh',.10,(.10,.07,.045),.9,.2,haze=True); far=mat('farleaf',.062,(.045,.045,.015),.8,.35,haze=True); lace=mat('lace',.46,(.66,.50,.27),.8,.15,trans=.35); tus=mat('tussock',.15,(.10,.125,.028),.5,.25,trans=.35); red=mat('petal',.40,(.75,.075,.030),.5,.2,trans=.45); wht=mat('daisy',.60,(.80,.72,.55),.5,.1,trans=.4); globe=mat('globe',.24,(.34,.27,.21),.7,.2,trans=.2)
    def mk(fn,ms,k,*a,**kw):
        o=[]
        for i in range(k): v,f,m=fn(100+i*7,ms,*a,**kw); o.append(fast(fn.__name__+str(i),v,f,ms,m,link=False,smooth=False))
        return o
    bur=mk(burnet,[wood,rus,rus2],4); mas=mk(bush,[woodh,grn],4,9000); oak=mk(bush,[woodh,grn],2,14000,1.,.30,.052,.55); lo=mk(bush,[woodh,far],3,700,1.,.33,.20); thi=mk(thistle,[dry,dry,globe],5); umb=mk(umbel,[dry,dry,lace],5); tu_=mk(tussock,[tus,tus],4); an=mk(flower,[tus,globe,red],3); da=mk(flower,[tus,rus2,wht],3,daisy=True)
    clear=lambda x,y,m: free(x,y,.05)&(np.abs(x+.0)>.46+0*x)&(np.min(np.hypot(x[:,None]-sheep_xy[:,0],y[:,None]-sheep_xy[:,1]),1)>m)&(np.hypot(x+.58,y+2.45)>.75)&(np.hypot(x+1.36,y+.45)>1.2)&(np.hypot(x+1.6,y+1.1)>.7)
    JH,JC=np.array([-.91,-3.24]),np.array([-.55,-2.42])
    def lens(x,y,m=.30): q=np.stack([x,y],-1); u=np.clip((q-JC)@(JH-JC)/((JH-JC)@(JH-JC)),0,1); LC=np.array([-1.36,-.45]); w=np.clip((q-LC)@(JH-LC)/((JH-LC)@(JH-LC)),0,1); return (np.linalg.norm(q-JC-u[:,None]*(JH-JC),axis=1)>m)&((np.linalg.norm(q-LC-w[:,None]*(JH-LC),axis=1)>m)|(y>-1.9))
    intri=lambda x,y: np.min([((x-a[0])*(-b[1])+(y-a[1])*b[0])/np.hypot(*b) for a,b in zip(tri,e)],0)>-.05
    def sow(ms,n,sx,g,s0,s1,m,nm,cl=1.2,near=2.6,tilt=.12):
        x=CX+r.normal(0,sx,n); y=-near-r.gamma(1.7,g,n); k=clear(x,y,m)&lens(x,y,.62 if ms is bur else .30)&(~intri(x,y)|(r.uniform(size=n)<(.22 if ms in(thi,umb) else .5)))&(noise(np.stack([x,y],-1)/cl,len(nm)*13)>.02); x,y=x[k],y[k]; scatter(ms,x,y,r.uniform(s0,s1,len(x)),r,tilt,.01,nm); return len(x)
    c=[sow(bur,700,6.5,5.5,.8,1.9,.55,'burnet',1.6),sow(thi,420,4.2,3.5,.75,1.15,.42,'thistle',1.0),sow(umb,520,4.2,3.5,.75,1.15,.42,'umbel',1.3),sow(tu_,900,4.2,3.2,.7,1.3,.40,'tussock',.9),sow(an,420,3.2,2.2,.9,1.3,.40,'anemone',.8),sow(da,520,3.4,2.4,.9,1.3,.40,'daisy',.7)]
    # placed by eye from the painting: russet at his feet and by the grazing ewe, stalks and tufts at the left, green in front
    for ms,x,y,s in ((bur,.78,-3.05,1.15),(bur,.62,-3.75,.95),(bur,-2.55,-2.35,.95),(bur,-2.95,-2.55,1.1),(bur,1.05,-4.6,1.3),*(((tu_,-1.05,-3.42,.62),(tu_,-1.32,-3.55,.7),(tu_,-1.95,-3.55,.62),(tu_,-2.35,-3.62,.7),(tu_,-.80,-3.7,.6),(tu_,-1.15,-3.75,.7),(tu_,-1.55,-3.45,.5),(bur,-.55,-3.75,.55),(bur,.15,-3.95,.8),(bur,-.05,-4.15,.7)) if os.environ.get('FINAL') else ()),(tu_,.62,-2.85,1.3),(tu_,.95,-3.4,1.4),(tu_,-2.25,-2.30,1.2),(umb,.95,-3.65,1.1),(umb,.72,-4.1,1.0),(thi,1.15,-3.9,1.15),(thi,.70,-3.5,.95),(an,-2.35,-2.5,1.2),(an,.55,-3.1,1.2),(da,-1.45,-2.2,1.1)): 
        if not os.environ.get('FINAL') and not lens(np.array([x]),np.array([y]),.26)[0]: continue
        scatter(ms,np.array([x]),np.array([y]),np.array([s]),r,.08,.01,'placed')
    r9=np.random.RandomState(8); scatter(an,np.array([-.43,-.60,-.72,-.36]),np.array([-2.98,-3.12,-2.93,-3.30]),np.array([1.15,1.25,1.0,1.2]),r9,.06,.0,'johnflowers'); scatter(tu_,np.array([-.58]),np.array([-3.42]),np.array([1.15]),r9,.06,.0,'johnflowers')
    x,y,s=np.array([[1.75,-14.,1.5],[.55,-19.,1.7],[2.9,-17.,2.4],[7.,-13.,2.3],[4.6,-21.,2.6]]).T; (x,y,s)=(np.r_[x,-9.8,-12.5,-15.,-11.,-17.5,-13.5],np.r_[y,-21.,-22.,-22.5,-26.,-25.,-28.],np.r_[s,2.6,3.2,3.4,3.,4.,3.6]) if os.environ.get('FINAL') else (x,y,s); s=s*(.42 if os.environ.get('FINAL') else .62); scatter(mas,x,y,s,r,.05,.05,'mastic'); scatter(oak,np.array([.4,7.5]),np.array([-42.,-29.]),np.array([1.3 if os.environ.get('FINAL') else 3.2,3.6]),r,.04,.05,'oak')
    n=900; d=r.uniform(17,95,n)**1.; a=r.uniform(-.85,.75,n); x=CX-d*np.sin(a); y=-d*np.cos(a); k=(noise(np.stack([x,y],-1)/9.,77)>.12)&((x>1.2)|(y<-34))&~((y>-60)&(np.abs(x-CX-.40*y)<9)); scatter(mas,x[k],y[k],r.gamma(3.,.36,k.sum())+.4,r,.06,.08,'mastic')
    n=15000; d=np.exp(r.uniform(np.log(95),np.log(1900),n)); a=r.uniform(-.75,.75,n); x=CX-d*np.sin(a); y=-d*np.cos(a); k=noise(np.stack([x,y],-1)/70.,78)+.6*noise(np.stack([x,y],-1)/22.,79)>.16; x,y,d=x[k],y[k],d[k]; scatter(lo,x,y,(r.gamma(3.,.36,len(x))+.45)*(1+d/1100.),r,.05,.1,'farbush'); c.append(len(x))
    birds(mat_=mat('stork',.10,(.12,.08,.06),.8,.0)); insects(r,mat('wing',.8,(1.,.85,.55),.3,0,trans=.6),mat('bug',.05,(.05,.035,.02),.5,0)); butterfly(np.array([.52,-3.12,.70]),.6,.75,.036,mat('bfly',.55,(.85,.42,.08),.6,0,trans=.45),mat('bb',.06,(.05,.04,.03),.6,0))
    M_.update(fly=bpy.data.materials['bfly'],bb=bpy.data.materials['bb'],stalk=dry,cat=mat('caterpillar',.50,(.34,.42,.06),.6,0),r=r)
    print('plants',c,flush=True)
