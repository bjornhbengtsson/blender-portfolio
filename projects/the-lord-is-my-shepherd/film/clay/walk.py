"""The walk. Everything is bound to the standing figure and re-posed: gait with planted feet, the staff planted once a stride, arms and legs solved to reach. Writes walk_body.npz (bone matrices per frame)."""
import sys; sys.path.insert(0,'.')
import numpy as np, man, pose
import gaitdata as GD; from gaitdata import sig
FPS=24; CYC=36; STRIDE=1.10; PRE=72; NCYC=5; N=PRE+NCYC*CYC; LEG=.87; LIFT=.011; RAISE=.010
n1=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12); sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1)); rx,ry,rz=pose.rx,pose.ry,pose.rz
V0=np.load('body0.npy'); B=man.base()[1]['body']; ub=np.unique(B); RG=pose.Rig(V0); A0,c0,ax0=pose.figure(RG); C0,T0=RG(A0); zf=C0[ub][:,2].min(); OFF=np.array([0,0,-zf+LIFT])      # rig space -> figure space
def fk(a,root=(0,0,0)):
    T={}
    for k in RG.order:
        p=RG.par[k]; M=np.eye(4) if p is None else T[p].copy()
        if p is None: M[:3,3]=root
        if k in a: L=np.eye(4); L[:3,:3]=a[k]; h=RG.head[k]; L[:3,3]=h-a[k]@h; M=M@L
        T[k]=M
    return T
J=lambda T,k,e='head':(T[k]@np.r_[getattr(RG,e)[k],1])[:3]
def frame(d,n): d=n1(d); n=n1(n-d*(n@d)); return np.stack([d,n,np.cross(d,n)],-1)
def two(H,W,l1,l2,pole):
    """middle joint of a two-bone chain"""
    d=W-H; L=np.linalg.norm(d); Lc=min(L,(l1+l2)*.9985); u=d/L; x=(l1*l1-l2*l2+Lc*Lc)/(2*Lc); y=np.sqrt(max(l1*l1-x*x,0)); p=pole-u*(pole@u); return H+u*x+n1(p)*y, H+u*Lc
def limb(T,a,ka,kb,H,M,W,H0,M0,W0):
    """world rotations of both bones so the chain passes through H, M, W; twist carried over from the stand"""
    n0=np.cross(M0-H0,W0-M0); n=np.cross(M-H,W-M); Ra=frame(M-H,n)@frame(M0-H0,n0).T@T0[ka][:3,:3]; Rb=frame(W-M,n)@frame(W0-M0,n0).T@T0[kb][:3,:3]; a[ka]=T[RG.par[ka]][:3,:3].T@Ra; a[kb]=Ra.T@Rb; return Ra,Rb
v=STRIDE/CYC; STANCE=.655; PZ=0.; REACH=[]
_fp=np.degrees(GD.MEAN['fpR'])+16.3; _fp=np.where(_fp<0,_fp*.70,_fp*.62); _fp=np.sign(_fp)*np.maximum(np.abs(_fp)-2.5,0); _fp[int(.13*GD.NP):int(.33*GD.NP)]=0; _u=GD.g_; _k=(_u>.32)&(_u<.72); _fp=np.where(_k,np.interp(_u,[.32,.40,.50,.58,.655,.72],[0,-4,-14,-26,-41,np.interp(.72,_u,_fp)]),_fp); _fp=np.interp(_u,_u,np.convolve(np.r_[_fp[-4:-1],_fp,_fp[1:4]],np.ones(7)/7,'valid'))
_fw=np.mean([(q['fwR']-q['fwR'][0])/(q['fwR'][-1]-q['fwR'][0]) for q in GD.ST],0); _a=int(round(STANCE*GD.NP)); _e=(_fw[_a:]-_fw[_a])/(_fw[-1]-_fw[_a]); _e=np.maximum.accumulate(_e)
def foot(ph):
    """pitch (deg, + = toes up), lift, and how far the swing has carried, all from the recorded walk"""
    p=np.interp(ph,GD.g_,_fp); sw=np.clip((ph-STANCE)/(1-STANCE),0,1); return p,.092*np.sin(np.pi*sw**.85)*(sw>0),np.interp(sw,np.linspace(0,1,len(_e)),_e)
_j=np.random.RandomState(11).normal(0,1,(400,3)).clip(-1.6,1.6)
def jit(n,s_): return _j[(int(n)*2+(s_=='L'))%400]*[.010,.016,0]        # no two steps land quite alike
def slerp(A,B,t):
    from scipy.spatial.transform import Rotation as Ro; q=Ro.from_matrix(A.T@B).as_rotvec(); return A@Ro.from_rotvec(q*t).as_matrix()
def ease(t,k):
    T=[a for a,_ in k]; V=[b for _,b in k]
    if t<=T[0]: return V[0]
    for i in range(len(T)-1):
        if t<T[i+1]: return V[i]+(V[i+1]-V[i])*sm((t-T[i])/(T[i+1]-T[i]))
    return V[-1]
# where he looks: ahead, down to his left into the grass, up to the far hills, back to the way
LOOK=[(0,0),(1.1,0),(2.0,.21),(3.4,.19),(4.3,-.10),(5.4,-.13),(6.5,.02),(9,.02)]; NOD=[(0,.01),(1.0,.01),(2.0,.31),(3.4,.29),(4.2,-.13),(5.4,-.12),(6.5,.0),(9,.0)]
F0={s:J(T0,'foot.'+s) for s in 'LR'}; low=C0[ub]; mid=(F0['L'][0]+F0['R'][0])/2; BALL,HEEL={}, {}
for s,sg in (('L',1),('R',-1)): q=low[(low[:,2]<zf+.05)&(np.sign(low[:,0]-mid)==sg)]; y0,y1=q[:,1].min(),q[:,1].max(); BALL[s]=np.array([np.median(q[:,0]),y0+.30*(y1-y0),zf]); HEEL[s]=np.array([np.median(q[:,0]),y1-.02,zf])
DROP={}
for s,sg in (('L',1),('R',-1)): q=low[(low[:,2]<zf+.12)&(np.sign(low[:,0]-mid)==sg)]; DROP[s]=np.percentile(q[:,2],3)-zf
print('foot drop',DROP); FA={s:F0[s]-[0,0,DROP[s]] for s in 'LR'}
hip0=(J(T0,'upperleg01.L')+J(T0,'upperleg01.R'))/2
ORDER=RG.order
def _hand():
    """a hand at rest: fingers lie together, each a little more curled than the one before, thumb loose beside them"""
    from scipy.spatial.transform import Rotation as Ro; h,t=RG.head,RG.tail; ac=n1(h['finger2-1.L']-h['finger5-1.L']); d0=n1(t['finger3-1.L']-h['finger3-1.L']); pn=n1(np.cross(d0,ac)); pn=pn if pn[2]<0 else -pn; flat=lambda v:n1(v-pn*(v@pn)); m=flat(d0)
    CU={2:(.04,.26,.15),3:(.09,.32,.18),4:(.15,.36,.20),5:(.19,.38,.22)}; TH=(.10,.16,.20)
    def at(e):
        o={}
        for f_ in (2,3,4,5):
            d1=flat(n1(t[f'finger{f_}-1.L']-h[f'finger{f_}-1.L'])); an=np.arctan2(np.cross(d1,m)@pn,d1@m)*.78
            for j_ in (1,2,3):
                k=f'finger{f_}-{j_}.L'; d=n1(t[k]-h[k]); C=Ro.from_rotvec(n1(np.cross(d,pn))*(CU[f_][j_-1]+e*(.5+.12*f_))).as_matrix(); o[k]=(Ro.from_rotvec(pn*an).as_matrix() if j_==1 else np.eye(3))@C
        for j_ in (1,2,3): k=f'finger1-{j_}.L'; d=n1(t[k]-h[k]); o[k]=Ro.from_rotvec(n1(np.cross(d,n1(pn-.35*ac)))*(TH[j_-1]+.4*e)).as_matrix()@(Ro.from_rotvec(n1(np.cross(d,m))*(.38 if j_==1 else 0)).as_matrix())
        return o
    return at
HAND=_hand()
def rot(u,g):
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_rotvec(n1(np.asarray(u,float))*g).as_matrix()
def _hx(s_):
    """forearm axis, palm normal, thumb direction at rest"""
    h,t_=RG.head,RG.tail; ac=n1(h['finger2-1.'+s_]-h['finger5-1.'+s_]); d0=n1(h['finger3-1.'+s_]-h['wrist.'+s_]); pn=n1(np.cross(d0,ac)); pn=pn if pn[2]<0 else -pn; u=n1(h['wrist.'+s_]-h['lowerarm01.'+s_]); pn=n1(pn-u*(pn@u)); c=np.cross(pn,u); return u,pn,c*np.sign(c@ac)
UL,PNL,ACL=_hx('L'); UR,PNR,ACR=_hx('R'); SW0=(GD.MEAN['swL'].max()+GD.MEAN['swL'].min())/2; SWA=np.ptp(GD.MEAN['swL'])/2
FRE=dict(el0=.68,el=1.62,ro0=-.25,ro=.12,ex0=.12,ex=.115,dv0=.02,dv=.080,tw0=-.12)
def twist(R,u):
    from scipy.spatial.transform import Rotation as Ro; q_=Ro.from_matrix(R).as_quat(); g=2*np.arctan2(q_[:3]@u,q_[3]); return (g+np.pi)%(2*np.pi)-np.pi
# the staff: where the hand rides, where it plants, how the grip turns about the wood
SF=dict(dn=.12,gx=.085,g0=-.480,g1=-.300,b0=-.655,px=-.45,py=.35,pz=-1.,r0=0.,rc=0.,rs=0.,k0=0.,kc=0.,ks=0.,lx=-.015)
if __import__('os').path.exists('staff_fit.json'): SF.update(__import__('json').load(open('staff_fit.json')))
def gait(f):
    """bone matrices at frame f (f may be fractional); body travels toward -Y"""
    t=f/CYC; ph={'R':t%1.,'L':(t+.5)%1.}; yb=-v*f; w=2*np.pi*t; a={k:x.copy() for k,x in A0.items()}
    # pelvis: bob, sway over the standing foot, yaw and list; chest answers the other way
    q=lambda k:sig(k,t); m=lambda k:q(k)-GD.MEAN[k].mean(); K_=.88; sec=f/FPS
    sway=m('x'); py,pl,pp=m('pel_yaw')*.38,m('pel_list')*.20,m('pel_pit')*.7+.062; cy,cl,cp=m('chest_yaw')*.80+.26*ease(sec-.20,LOOK),m('chest_list')*.3+.95*sway,m('chest_pit')*.8
    a['root']=rz(py)@ry(pl)@rx(pp); dy,dl,dp=cy-py,cl-pl,cp-m('pel_pit')*.7
    for k,u,b in (('spine05',.20,-.01),('spine04',.22,0.),('spine03',.24,-.03),('spine02',.22,-.045),('spine01',.12,-.03)): a[k]=rz(dy*u)@ry(dl*u)@rx(dp*u+b)
    hy=m('head_yaw')*.55+ease(sec,LOOK)*1.05-cy; hl=m('head_list')*.6-cl; hp_=m('head_pit')*.6+ease(sec,NOD)-cp
    a['neck01']=rx(.03+hp_*.25)@rz(hy*.28)@ry(hl*.3); a['neck02']=rz(.03+hy*.30)@ry(hl*.3)@rx(hp_*.25); a['head']=rz(.05+hy*.42)@rx(.140+hp_*.50)@ry(.015+hl*.4)
    # the free arm: hangs, swings against the left leg, elbow and wrist follow late; palm falls in toward the thigh
    # shoulder leads; elbow, forearm, wrist and fingers each follow a little later. Ranges from adults walking: elbow 23 deg, forearm roll 14, wrist 12 up and down and 9 side to side
    sL=lambda d:(sig('swL',t-d)-SW0)/SWA; sw_=(q('swL')+.03)*.78-.20; el=(sig('elL',t-.02)-GD.MEAN['elL'].mean())*FRE['el']
    a['clavicle.L']=rz(-.10*sw_)@A0['clavicle.L']; a['upperarm01.L']=rx(-sw_)@ry(-.195)@A0['upperarm01.L']; a['lowerarm01.L']=rx(FRE['el0']-el)@A0['lowerarm01.L']
    a['lowerarm02.L']=rot(UL,FRE['ro0']+FRE['ro']*sL(.07)); a['wrist.L']=rot(np.cross(UL,ACL),FRE['dv0']+FRE['dv']*sL(.10))@rot(np.cross(UL,-PNL),FRE['ex0']+FRE['ex']*sL(.13))@rot(UL,FRE['tw0']); a.update(HAND(.09*sL(.18)))
    r=RG.head['root']; root=np.array([sway*LEG*.36,yb-q('fwd')*LEG*.8,PZ+m('z')*LEG*.80]); T=fk(a,root)
    FM={}; TP={}
    hp=(J(T,'upperleg01.L')+J(T,'upperleg01.R'))/2
    for s_ in 'LR':
        p,lift,sw=foot(ph[s_]); n=np.floor(t+(0 if s_=='R' else .5)); tc=(n-(0 if s_=='R' else .5))*CYC; Y=lambda k:-v*(tc+k*CYC)-SF.get('yo',.252); e=sw; j0,j1=jit(n,s_),jit(n+1,s_); y=(Y(0)+j0[1])*(1-e)+(Y(1)+j1[1])*e; jx=j0[0]*(1-e)+j1[0]*e; th=np.radians(p); piv=HEEL[s_] if p>0 else BALL[s_]; Rp=rx(-th); base=np.array([(-.084 if s_=='R' else .084)+jx-F0[s_][0],y-F0[s_][1]+hip0[1],lift]); Mf=np.eye(4); Mf[:3,:3]=Rp; Mf[:3,3]=piv-Rp@piv+base; W=(Mf@np.r_[FA[s_],1])[:3]; FM[s_]=(Mf,Rp,rx)
        k1,k2='upperleg01.'+s_,'lowerleg01.'+s_; H=J(T,k1); H0,M0,W0=J(T0,k1),J(T0,k2),F0[s_]; l1,l2=np.linalg.norm(M0-H0),np.linalg.norm(W0-M0); REACH.append(np.linalg.norm(W-H)/(l1+l2)); M,W2=two(H,W,l1,l2,np.array([.10*(1 if s_=='L' else -1),-1.,.25])); n0=np.cross(M0-H0,W0-M0)
        # bend plane of the stand can be thin; use a sideways axis instead
        X0=np.array([1.,0,0]); Xt=n1(np.cross(np.array([0,0,1.]),n1(np.r_[(M-(H+W2)/2)[:2],0]+[0,-1e-3,0]))); Xt=Xt if Xt[0]>0 else -Xt
        Ra=frame(M-H,Xt)@frame(M0-H0,X0).T@T0[k1][:3,:3]; Rb=frame(W2-M,Xt)@frame(W0-M0,X0).T@T0[k2][:3,:3]; a[k1]=T[RG.par[k1]][:3,:3].T@Ra; a[k2]=Ra.T@Rb; Rf=Rp@T0['foot.'+s_][:3,:3]; a['foot.'+s_]=Rb.T@Rf
        tp=max(p,0)+min(p,0)*(.12 if ph[s_]<=STANCE else .12+.6*sm((ph[s_]-STANCE)/.12)); 
        TP[s_]=tp
        for q in range(1,6): k=f'toe{q}-1.{s_}'; a[k]=Rf.T@(rx(-np.radians(tp))@T0[k][:3,:3])
    T=fk(a,root)
    # staff: planted with the left foot, leaning as he passes, then swung forward
    ps=ph['L']; PL=.62; Lg=(c0[2]-zf)/ax0[2]-SF['dn']; gx=c0[0]+SF['gx']; g0_,g1_,b_=SF['g0'],SF['g1'],SF['b0']; bx=gx+SF['lx']
    if ps<=PL: base=np.array([bx,yb+v*ps*CYC+b_,zf]); u_=ps/PL; gy=yb+g0_+(g1_-g0_)*(.55*sm(u_)+.45*u_)
    else:
        q_=(ps-PL)/(1-PL); e=sm(q_); base=np.array([bx,yb+(v*PL*CYC+b_)*(1-e)+b_*e,zf+.075*np.sin(np.pi*q_)]); gy=yb+g1_*(1-e)+g0_*e
    g=np.array([gx,gy,0.]); g[2]=base[2]+np.sqrt(max(Lg**2-(g[0]-base[0])**2-(g[1]-base[1])**2,.5)); axs=n1(g-base); w2=2*np.pi*ps; psi=SF['r0']+SF['rc']*np.cos(w2)+SF['rs']*np.sin(w2); slk=np.clip(SF['k0']+SF['kc']*np.cos(w2)+SF['ks']*np.sin(w2),-.14,.14)
    Rs=pose.turn(ax0,axs).as_matrix(); Rh=rot(axs,psi)@Rs; pn_=n1(Rh@T0['wrist.R'][:3,:3]@PNR); Rh=rot(pn_-axs*(pn_@axs),slk)@Rh                  # the hand may turn about the staff, and the staff may lean a little in the grip
    ks,ke,kf,kw='upperarm01.R','lowerarm01.R','lowerarm02.R','wrist.R'; W0=J(T0,kw); W=g+Rh@(W0-c0); H=J(T,ks); H0,M0=J(T0,ks),J(T0,ke); l1,l2=np.linalg.norm(M0-H0),np.linalg.norm(W0-M0); M,W2=two(H,W,l1,l2,np.array([SF['px'],SF['py'],SF['pz']])); Ra,Rb=limb(T,a,ks,ke,H,M,W2,H0,M0,W0); d_=W2-W; g=g+d_
    Rw=Rh@T0[kw][:3,:3]; tw=twist(Rb.T@Rw,UR); a[kf]=rot(UR,tw*.88); a[kw]=(Rb@a[kf]).T@Rw; T=fk(a,root)      # the forearm bones do the turning, the wrist stays quiet
    for s_ in 'LR':                                         # feet go exactly where the ground says
        Mf=FM[s_][0]; T['foot.'+s_]=Mf@T0['foot.'+s_]
        for k in ORDER:
            if k.startswith('toe') and k.endswith(s_):
                b1=k if k.split('-')[1][0]=='1' else k.split('-')[0]+'-1.'+s_; p=(Mf@np.r_[J(T0,b1),1])[:3]; Rt=rx(-np.radians(TP[s_])); X=np.eye(4); X[:3,:3]=Rt; X[:3,3]=p-Rt@J(T0,b1); T[k]=X@T0[k]
    top=base+d_+axs*(Lg+SF['dn']); Ms=np.eye(4); Ms[:3,:3]=Rs; Ms[:3,3]=top-Rs@c0; T['staff']=Ms
    return T,np.linalg.norm(W2-W)
for _ in range(12):                                          # stand as tall as the longest reach allows
    REACH.clear(); [gait(f) for f in range(0,2*CYC,3)]; m_=max(REACH); PZ+=(.9925-m_)*.75
print('pelvis',round(PZ,4),'longest reach',round(max(REACH),4)); ORD=RG.order; I0=np.stack([np.linalg.inv(T0[k]) for k in ORD])
def mats(f):
    T,e=gait(f); M=np.stack([T[k] for k in ORD])@I0; return np.concatenate([M,T['staff'][None]]),e
class Bind:
    """skins any set of points of the standing figure"""
    def __init__(s,P,k=4,bone=None):
        s.P=np.asarray(P,float).reshape(-1,3)-OFF; s.sh=np.shape(P); s.bone=bone
        if bone is None:
            from scipy.spatial import cKDTree; C=C0[ub]; d,i=cKDTree(C).query(s.P,k=k,workers=-1); w=1/(d+.004)**2; w/=w.sum(1,keepdims=True); W=np.zeros((len(s.P),RG.W.shape[1]),np.float32); wb=RG.W[ub].astype(np.float32)
            for j in range(k): W+=wb[i[:,j]]*w[:,j:j+1].astype(np.float32)
            s.ix=np.argsort(-W,1)[:,:6]; s.w=np.take_along_axis(W,s.ix,1); s.w/=s.w.sum(1,keepdims=True)
    def __call__(s,M):
        X=np.c_[s.P,np.ones(len(s.P))]
        if s.bone is not None: return ((X@M[s.bone].T)[:,:3]+OFF).reshape(s.sh)
        out=np.zeros_like(s.P)
        for j in range(6): out+=s.w[:,j:j+1]*np.einsum('nij,nj->ni',M[s.ix[:,j],:3],X)
        return (out+OFF).reshape(s.sh)
BONE={k:i for i,k in enumerate(ORD)}; BONE['staff']=len(ORD)
if __name__=='__main__':
    E=[mats(f)[1] for f in range(0,3*CYC,4)]; print('arm reach error mm',np.round(np.array(E)*1000,1))
