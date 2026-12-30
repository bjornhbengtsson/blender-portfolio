"""A morning with him: he sits among them through the night, rises with the sun, and walks. act(t) -> bone matrices, t in seconds. Feet stay where they are planted: the walk is driven by distance, and slows by slowing its phase."""
import numpy as np, walk as K, rest as RS
from walk import *
from scipy.spatial.transform import Rotation as Ro
FPS_=24; T_END=31.; T0=17.9; TR,DR=13.9,3.5; CY=9; F0_=11.; UP,DN=1.1,1.5; FULL=99.; RATE=24.
S5=lambda x:(lambda u:u*u*u*(u*(6*u-15)+10))(np.clip(x,0,1))
_tt=np.linspace(-1,40,41*240+1); _r=S5((_tt-T0)/UP)*(1-S5((_tt-T0-UP-FULL)/DN)); _ph=np.r_[0,np.cumsum((_r[1:]+_r[:-1])/2*np.diff(_tt))]; _ph*=24.
phase=lambda t:F0_+np.interp(t,_tt,_ph); STOPT=T0+UP+FULL+DN
def loc(T): return {k:(T[k][:3,:3] if RG.par[k] is None else T[RG.par[k]][:3,:3].T@T[k][:3,:3]) for k in ORDER}
def sl(A,B,w): return A if w<=0 else B if w>=1 else slerp(A,B,w)
_w=np.r_[0,1]
def env(t,a,b): return float(S5((t-a)/(b-a)))
ARM_L=('clavicle.L','shoulder01.L','upperarm','lowerarm','wrist','metacarpal','finger'); isL=lambda k:k.endswith('.L') and k.startswith(ARM_L); isH=lambda k:k.startswith(('neck','head','jaw','eye'))
_c={}
def rs(name,**kw):
    if name not in _c: _c[name]=RS.rest(raw=1,**kw)
    return _c[name]
G0=gait(F0_)[0]; G1=G0
def yR(T): return (T['foot.R']@np.r_[F0['R'],1])[1]
ST_=dict(base=(-.405,-.215)); IDLE=dict(base=(-.405,-.300),grip=(-.365,-.260),hy=.03,hp=.02,hl=.0,cy=.02,py=-.02,cl=-.02,pl=.030,dx=-.030)
oy0=yR(G0)-yR(rs('idle',**IDLE)); print('rest offset',oy0)
LOOKUP=dict(hy=-.14,hp=-.10,hl=.0,cy=.02,cl=-.045)
def shift(T,y): D={k:M.copy() for k,M in T.items()}; [D[k].__setitem__((1,3),D[k][1,3]+y) for k in D]; return D
def reik(T,a,ka,kb,ke,tgt,Rend,pole):
    H,M,W=J(T,ka),J(T,kb),J(T,ke); l1,l2=np.linalg.norm(M-H),np.linalg.norm(W-M); m=M-(H+W)/2; M2,W2=two(H,tgt,l1,l2,m+pole); n0=np.cross(M-H,W-M); n1_=np.cross(M2-H,W2-M2); n1_=n1_ if n1_@n0>0 else n1_
    Ra=frame(M2-H,n1_)@frame(M-H,n0).T@T[ka][:3,:3]; Rb=frame(W2-M2,n1_)@frame(W-M,n0).T@T[kb][:3,:3]; a[ka]=(T[RG.par[ka]][:3,:3].T if RG.par[ka] else np.eye(3))@Ra; La=T[ka][:3,:3].T@T[RG.par[kb]][:3,:3]; a[kb]=(Ra@La).T@Rb; Lb=T[kb][:3,:3].T@T[RG.par[ke]][:3,:3]; a[ke]=(Rb@Lb).T@Rend; return np.linalg.norm(W2-tgt)
SIT=dict(dy=.40,dz=-.475,dx=-.02,pp=.10,cp=.16,py=-.06,cy=.04,pl=.0,cl=.0,hy=-.10,hp=.14,hl=.03,base=(-.405,-.300),grip=(-.345,-.10),shL=0.,shR=.05,wr=(.185,.055,.640),fd=(-.10,-1.,-.25),pn=(0.,-.2,-1.),foL=(.135,-.10,.22),foR=(-.10,.02,-.16))
SA=dict(RS.P,dy=0.,**IDLE); SB=dict(RS.P,**SIT)
def breathe(t): return .008*np.sin(2*np.pi*t/4.1)
def sitrise(t):
    """weight comes forward over the feet, then up; the staff takes some of it"""
    e=S5((t-TR)/DR); ey=S5((t-TR)/(.60*DR)); ez_=S5((t-TR-.22*DR)/(.74*DR)); p={}
    for k in SB:
        a,b=np.asarray(SB[k],float),np.asarray(SA.get(k,SB[k]),float); w=ey if k=='dy' else ez_ if k=='dz' else e; v=a*(1-w)+b*w; p[k]=float(v) if v.ndim==0 else tuple(v)
    p['pp']+=.38*np.sin(np.pi*np.clip((t-TR)/(.86*DR),0,1))**1.4; p['cp']+=.12*np.sin(np.pi*np.clip((t-TR)/(.86*DR),0,1))**1.4; p['hp']-=.30*np.sin(np.pi*np.clip((t-TR)/(.9*DR),0,1))**1.4
    q=1-e; p['hy']+=q*(.10*np.sin(t*.42)-.16*float(S5((t-8.5)/2.5))); p['hp']+=q*(.03*np.sin(t*.6+1)-.10*float(S5((t-9.)/2.5))); return p,float(e)
def act(t):
    f=phase(t); G,_=gait(f); wi=1-env(t,T0-.10,T0+.75); wo=0.; wG=(1-wi)*(1-wo)
    pq,eR=sitrise(t); A=shift(RS.rest(raw=1,**pq),oy0) if t<T0+.8 else shift(rs('idle',**IDLE),oy0); w=1-wG; La,Lg=loc(A),loc(G); a={}
    hand=env(t,STOPT+3.0,STOPT+4.9)*(1-.0); head=env(t,STOPT+.2,STOPT+1.7); up=env(t,18.3,20.6)             # turns to John, then the horizon
    Ln=_c.setdefault('Lg0',loc(gait(26.)[0]))                              # a quiet hanging arm
    pass
    for k in ORDER:
        if isL(k): tgt=sl(La[k],Ln[k],env(t,TR+.9,TR+2.6))
        elif isH(k) and 0: q=_c['idleL'][k] if 'idleL' in _c else La[k]; tgt=sl(sl(q,La[k],head),Lk[k],up)
        elif 0: tgt=sl(La[k],Lk[k],up*.8)
        else: tgt=La[k]
        a[k]=sl(Lg[k],tgt,w)
    for k in('spine03','spine02'): a[k]=a[k]@rx(-breathe(t)*(.4+.6*w))
    root=G['root'][:3,3]*(1-w)+A['root'][:3,3]*w if 0 else None
    pr=J(G,'spine05')*(1-w)+J(A,'spine05')*w; T=fk(a,(0,0,0)); root=pr-J(T,'spine05'); root[0]+=.006*np.sin(2*np.pi*t/6.3)*w; T=fk(a,root)
    for s_ in 'LR':
        fg,fa=J(G,'foot.'+s_),J(A,'foot.'+s_); lift=(.030 if s_=='L' else .0)*np.sin(np.pi*w)*(0<w<1); tg=fg*(1-w)+fa*w+[0,0,lift]; Rf=sl(G['foot.'+s_][:3,:3],A['foot.'+s_][:3,:3],w); reik(T,a,'upperleg01.'+s_,'lowerleg01.'+s_,'foot.'+s_,tg,Rf,np.array([0,-.02,0]))
    T=fk(a,root)
    # staff, and the right hand on it
    Sg,Sa=G['staff'],A['staff']; low=np.r_[c0-ax0*((c0[2]-zf)/ax0[2]),1]; bg,ba=(Sg@low)[:3],(Sa@low)[:3]; b=bg*(1-w)+ba*w; Rs=sl(Sg[:3,:3],Sa[:3,:3],w); Ms=np.eye(4); Ms[:3,:3]=Rs; Ms[:3,3]=b-Rs@low[:3]
    rel=lambda X:np.linalg.inv(X['staff'])@X['wrist.R']; h=lambda X:(np.linalg.inv(X['staff'])@np.r_[J(X,'wrist.R'),1])[:3]; tg=(Ms@np.r_[h(G)*(1-w)+h(A)*w,1])[:3]; Rw=Rs@sl(rel(G)[:3,:3],rel(A)[:3,:3],w); er=reik(T,a,'upperarm01.R','lowerarm01.R','wrist.R',tg,Rw,np.array([-.05,.03,-.08])); T=fk(a,root)
    if er>.002: d=J(T,'wrist.R')-tg; Ms[:3,3]+=d
    # some roll of the wrist belongs to the forearm
    return np.concatenate([np.stack([T[k] for k in ORD])@I0,Ms[None]])
def centre(t):
    M=act(t); return M
if __name__=='__main__':
    import studio as S,cv2,bpy,sys; z=np.load('figure_w4.npz'); C=C0+OFF; ts=eval(sys.argv[1]); b=K.Bind(C,k=3); sb=K.Bind(z['staff_v'],bone=K.BONE['staff']); P=[]; prev=None
    ub_=np.unique(B)
    for t in ts:
        M=act(t); S.reset(300,430,6); bpy.context.scene.view_settings.exposure=3.; V=b(M); print(t,'phase',round(phase(t),1),'min z',V[ub_][:,2].min().round(3),'y',V[ub_][:,1].mean().round(2)); y=V[ub_][:,1].mean(); V=V-[0,y,0]; S.mesh('b',V,B,S.clay('c',(.5,.45,.4),.8)); S.mesh('s',sb(M)-[0,y,0],z['staff_f'],S.clay('w',(.25,.15,.08),.8)); R_=[]
        for i,az in enumerate((205,90)): S.shot('/tmp/ac%d.jpg'%i,(0,0,.92),az,3,4.4,85); q=cv2.imread('/tmp/ac%d.jpg'%i); cv2.putText(q,'%.1f'%t,(8,24),0,.7,(0,0,200),2); R_.append(q)
        P.append(np.vstack(R_))
    n=8; P+= [P[0]*0]*(-len(P)%n); cv2.imwrite('/tmp/act.jpg',np.vstack([np.hstack(P[i:i+n]) for i in range(0,len(P),n)]))
