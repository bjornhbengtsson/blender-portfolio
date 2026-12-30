"""Colour and light: cloth that is woven, edges the sun comes through, and the lens's own glow."""
import bpy,numpy as np,cv2
def cloth(name,c,c2,glow,tr,scale=1.,bump=.0011):
    """hand-woven wool or linen: threads both ways, uneven dye, light through the thin parts"""
    m=bpy.data.materials[name]; t=m.node_tree; l=t.links; b=t.nodes['Principled BSDF']; N=lambda k,**i:[n:=t.nodes.new('ShaderNode'+k),[setattr(n,a,v) for a,v in i.items()]][0]
    co=N('TexCoord').outputs['Object']
    def no(s,d=6,sc=(1,1,1)): mp=N('Mapping'); mp.inputs['Scale'].default_value=sc; l.new(co,mp.inputs[0]); n=N('TexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=.62; l.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def mix(f,a,b_,mode='MIX'):
        n=N('MixRGB',blend_type=mode)
        for i,v in enumerate((f,a,b_)): (l.new(v,n.inputs[i]) if hasattr(v,'node') else setattr(n.inputs[i],'default_value',v))
        return n.outputs[0]
    def ramp(x,p0,p1,a=(0,0,0,1),b_=(1,1,1,1)): r=N('ValToRGB'); e=r.color_ramp.elements; e[0].position,e[1].position=p0,p1; e[0].color,e[1].color=a,b_; l.new(x,r.inputs[0]); return r.outputs[0]
    k=mix(ramp(no(3.2*scale,5,(1,1,.35)),.36,.66),(*c,1),(*c2,1)); k=mix(1.,k,ramp(no(95*scale,3,(1,1,.10)),.30,.70,(.78,.78,.78,1),(1.16,1.16,1.16,1)),'MULTIPLY'); k=mix(1.,k,ramp(no(120*scale,3,(.12,.12,1)),.30,.70,(.86,.86,.86,1),(1.10,1.10,1.10,1)),'MULTIPLY')
    sx=N('SeparateXYZ'); l.new(co,sx.inputs[0]); k=mix(1.,k,ramp(sx.outputs['Z'],.05,.55,(.70,.60,.50,1),(1,1,1,1)),'MULTIPLY')      # dust of the road at the hem
    l.new(k,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.88; b.inputs['Sheen Weight'].default_value=.35; b.inputs['Sheen Roughness'].default_value=.45; b.inputs['Sheen Tint'].default_value=(1,.80,.55,1)
    h=N('Math',operation='ADD'); l.new(no(260*scale,2,(1,1,.12)),h.inputs[0]); l.new(no(260*scale,2,(.12,.12,1)),h.inputs[1]); bp=N('Bump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=bump; l.new(h.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    tl=N('BsdfTranslucent'); tl.inputs[0].default_value=(*glow,1); mx=N('MixShader'); mx.inputs[0].default_value=tr; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; l.new(b.outputs[0],mx.inputs[1]); l.new(tl.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface'])
def materials():
    cloth('mantle',(.30,.315,.225),(.40,.375,.255),(.85,.52,.17),.16); cloth('tunic',(.66,.52,.36),(.74,.60,.44),(1.,.56,.20),.24,1.2,.0008)
    P=lambda n:bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs
    q=P('clay'); q['Base Color'].default_value=(.35,.215,.14,1); q['Subsurface Weight'].default_value=.25; q['Subsurface Radius'].default_value=(.012,.004,.002); q['Subsurface Scale'].default_value=1.; q['Roughness'].default_value=.5
    q=P('hair'); q['Base Color'].default_value=(.055,.024,.011,1); q['Roughness'].default_value=.38; t=bpy.data.materials['hair'].node_tree; tl=t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.55,.22,.06,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.22; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; t.links.new(t.nodes['Principled BSDF'].outputs[0],mx.inputs[1]); t.links.new(tl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs['Surface'])
    # grass: honey, straw and a little living green, blade by blade
    t=bpy.data.materials['grass2'].node_tree; r=[n for n in t.nodes if n.type=='VALTORGB'][0].color_ramp.elements; r[0].color=(.085,.062,.012,1); r[1].color=(.56,.36,.050,1); hs=[n for n in t.nodes if n.type=='HUE_SAT'][0]
    for l_ in list(t.links):
        if l_.to_node==hs and l_.to_socket.name in('Value','Hue'): mr=l_.from_node; a,b=((.45,1.30) if l_.to_socket.name=='Value' else (.480,.530)); mr.inputs['To Min'].default_value=a; mr.inputs['To Max'].default_value=b
    for l in bpy.data.lights:
        if l.type=='SUN' and l.energy>5: l.color=(1,.66,.27); l.energy*=1.08
def finish(src,dst):
    """lens glow round the sun and the bright edges, warm lights, cooler shadows, a breath of vignette. No filter, no painting over"""
    a=cv2.imread(src,-1).astype(np.float32)/65535.; h,w=a.shape[:2]; lin=a[...,:3]**2.2; s=cv2.resize(lin,(w//4,h//4),interpolation=cv2.INTER_AREA); br=s*np.clip((s.max(-1,keepdims=True)-.55)/.35,0,1); g=sum(k*cv2.GaussianBlur(br,(0,0),sg*w/1920/4) for k,sg in((.16,10),(.12,40),(.13,150))); lin=lin+cv2.resize(g,(w,h))*np.array([.55,.82,1.],np.float32)
    L=lin@np.array([.07,.72,.21],np.float32); sh=np.clip(1-L*5,0,1)[...,None]; lin=lin*(1+sh*np.array([.05,-.01,-.03],np.float32)); y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; lin*=(1-.20*np.clip((x*x*.7+y*y*.6)-.25,0,1))[...,None]; o=np.clip(lin,0,None); o=np.where(o>.8,.8+.2*np.tanh((o-.8)/.2),o)**(1/2.2); m=o.mean(-1,keepdims=True); o=np.clip(m+(o-m)*1.26,0,1); o=o+.16*(o*o*(3-2*o)-o)-.012*(1-o)**6; o=np.clip(o,0,1); o=o+(np.random.RandomState(1).normal(0,.004,(h,w,1))); cv2.imwrite(dst,np.clip(o*255+.5,0,255).astype(np.uint8),[1,96])
