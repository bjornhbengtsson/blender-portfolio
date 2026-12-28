import numpy as np,bpy,drape,studio as S,hair as R,os
from nz import noise,sm
COL=os.environ.get('COLOR')=='1'
def wool(name,c,c2,glowc,bump=.0010,gl=1.):
    """hand-woven cloth; 'thin' lets the sun through, 'glow' is where the painter let it burn"""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; l=t.links; t.nodes.clear(); N=lambda k,**i:[n:=t.nodes.new('ShaderNode'+k),[setattr(n,a,v) for a,v in i.items()]][0]; b=N('BsdfPrincipled'); out=N('OutputMaterial'); co=N('TexCoord').outputs['Object']
    def no(s,d=4,sc=(1,1,1)): mp=N('Mapping'); mp.inputs['Scale'].default_value=sc; l.new(co,mp.inputs[0]); n=N('TexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; l.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def ramp(x,p0,p1,a,b_): r=N('ValToRGB'); e=r.color_ramp.elements; e[0].position,e[1].position=p0,p1; e[0].color,e[1].color=(*a,1),(*b_,1); l.new(x,r.inputs[0]); return r.outputs[0]
    def mul(a,b_): n=N('MixRGB',blend_type='MULTIPLY'); n.inputs[0].default_value=1; l.new(a,n.inputs[1]); l.new(b_,n.inputs[2]); return n.outputs[0]
    at=N('Attribute',attribute_name='tone'); k=mul(mul(ramp(no(4.,5,(1,1,.35)),.34,.68,c,c2),ramp(no(150,3,(.12,.12,1)),.3,.7,(.88,)*3,(1.1,)*3)),ramp(no(120,3,(1,1,.1)),.3,.7,(.84,)*3,(1.12,)*3)); k=mul(k,at.outputs['Color']); l.new(k,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; b.inputs['Sheen Weight'].default_value=.3; b.inputs['Sheen Roughness'].default_value=.5; b.inputs['Specular IOR Level'].default_value=.15
    h=N('Math',operation='ADD'); l.new(no(300,2,(1,1,.12)),h.inputs[0]); l.new(no(300,2,(.12,.12,1)),h.inputs[1]); bp=N('Bump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=bump; l.new(h.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    th=N('Attribute',attribute_name='thin'); g=N('Attribute',attribute_name='glow'); tl=N('BsdfTranslucent'); tl.inputs[0].default_value=(*glowc,1); mx=N('MixShader'); l.new(th.outputs['Fac'],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(tl.outputs[0],mx.inputs[2]); em=N('Emission'); em.inputs[0].default_value=(1.,.34,.0,1) if COL else (.8,.8,.8,1); ml=N('Math',operation='MULTIPLY'); ml.inputs[1].default_value=gl; l.new(g.outputs['Fac'],ml.inputs[0]); l.new(ml.outputs[0],em.inputs[1]); ad=N('AddShader'); l.new(mx.outputs[0],ad.inputs[0]); l.new(em.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],out.inputs[0]); return m
_P=[None]
def paint(px,blur,ref=None,k=.8,lo=.30,hi=2.2):
    """the painter's own values and colour, soft enough that no brush mark comes along"""
    import cv2
    if _P[0] is None: _P[0]=(cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),'painting-1200.jpg'))[...,::-1].astype(np.float32)/255)**2.2
    k_=_P[0].shape[1]/1200; a=cv2.GaussianBlur(_P[0],(0,0),blur*k_); c=a[np.clip(px[:,1]*k_,0,a.shape[0]-1).astype(int),np.clip(px[:,0]*k_,0,a.shape[1]-1).astype(int)]; m=np.median(c,0) if ref is None else np.array(ref); return np.clip(c/m,lo,hi)**k
def dress(cam,z):
    s=drape.surf(cam); O={}
    mm=wool('mantleF',(.120,.146,.148),(.195,.228,.218),(1.,.36,.02)) if COL else wool('mantleF',(.36,.35,.34),(.42,.41,.40),(.9,.88,.85)); tm=wool('tunicF',(.33,.305,.27),(.45,.42,.375),(1.,.33,.0)) if COL else wool('tunicF',(.52,.51,.50),(.60,.59,.57),(.9,.88,.85)); wm=S.clay('stF',(.16,.065,.026) if COL else (.28,.27,.26),.7); k=S.clay('coreF',(.05,.04,.03),1.)
    for n,m in(('mantle',mm),('wrap',mm),('tunic',tm),('core',k),('core2',k),('core3',k),('staff',wm)):
        P,F,th,gl=s[n]; o=S.mesh(n+'F',P.reshape(-1,3),F,m); me=o.data
        for a,v in(('thin',th),('glow',gl)): q=me.attributes.new(a,'FLOAT','POINT'); q.data.foreach_set('value',np.ravel(v).astype(np.float32))
        q=me.attributes.new('tone','FLOAT_COLOR','POINT'); t=np.ones((P.reshape(-1,3).shape[0],4)); px=cam.px(P.reshape(-1,3))
        if COL and n in('mantle','wrap','tunic'):
            q_=px[:,:2].copy(); X_=q_[:,0].reshape(P.shape[:2]); a_,b_=X_[:,:1],X_[:,-1:]; q_[:,0]=(X_+(a_+b_-2*X_)*.035).ravel() if n!='wrap' else q_[:,0]; tt=paint(q_,2.2,None if n!='wrap' else (.19,.165,.105),.72); lm=tt@np.array([.25,.6,.15]); tt=lm[:,None]+(tt-lm[:,None])*(.45 if n!='tunic' else .6); gg=np.clip(np.ravel(gl)*1.5,0,1)[:,None]; t[:,:3]=tt*(1-gg)+np.array([.45,.14,.0])*gg
        q.data.foreach_set('color',t.astype(np.float32).ravel()); O[n]=o
    H=drape.hairwarp(cam,z['hair']); O['hair']=R.curves('hairF',H.astype(np.float32),.00014,.00005,bpy.data.materials['hair'] if COL and 'hair' in bpy.data.materials else S.clay('hairF',(.050,.022,.011) if COL else (.22,.21,.20),.45)); print('dressed',flush=True); return O
def rock(cam,mat):
    """the blue rock in front, its outline from the canvas"""
    from scipy.interpolate import PchipInterpolator as PI; from nz import fbm,ridge,grid_faces; import nature as N
    x=np.linspace(148,548,520)[None]; T=PI([148,175,215,250,280,310,335,365,400,420,450,466,473,500,525,548],[724,700,660,622,588,563,555,566,588,599,609,619,625,648,684,724])(x); v=np.linspace(0,1,420)[:,None]; X=x+0*v; Y=T+(790-T)*v**1.15; q=np.stack([X,Y],-1).reshape(-1,2); f=lambda a,b,s_,o=4: fbm(q@np.array([[.80/a,-.60/b],[.60/a,.80/b]]),o,s_).reshape(X.shape)
    dn=np.maximum(Y-T,0); round_=np.sqrt(1-(1-np.clip(dn/95.,0,1))**2); big=.55*f(120.,38.,25,3); rd=ridge(q@np.array([[.75/90,-.66/30],[.66/90,.75/30]]),3,9).reshape(X.shape); d=1.62+.34*round_+.10*big*round_+.045*rd*round_+.022*f(30.,16.,7)+.006*f(8.,6.,8)
    mat=wool('stoneF',(.060,.088,.135),(.145,.185,.245),(0,0,0),.004); mat.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=0; P=cam.at(X,Y,d).reshape(-1,3); o=N.fast('rockF',P,grid_faces(420,520),mat); t=np.ones((len(P),4))
    if COL: t[:,:3]=paint(np.stack([X.ravel(),np.minimum(Y+3,716).ravel()],-1),4.,None,.95,.30,2.6)
    o.data.attributes.new('tone','FLOAT_COLOR','POINT').data.foreach_set('color',t.astype(np.float32).ravel()); return o
