"""Awassi ewe: native fat-tailed sheep of the land; gentle face after Bjorn's own sheep painting. +X forward, metres."""
import sys; sys.path.append('/home/claude/world')
import numpy as np, flock
from flock import smin,cap,ell
from nz import noise,sm,grid_faces
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator as PC
TH=np.radians(35); O0=np.array([.515,0,.850]); AX=np.array([np.cos(TH),0,-np.sin(TH)]); UP=np.array([np.sin(TH),0,np.cos(TH)])
A_=[-.06,-.02,.03,.075,.12,.165,.205,.235,.256]
W0,W1=np.array([.052,.064,.0705,.068,.056,.0445,.0385,.0335,.022]),np.array([.056,.070,.0775,.0755,.062,.049,.042,.036,.024])
D0=dict(cute=.5,ka=None,eye=1.,up=.85,lo=1.,slant=.80,smile=1.,snout=1.,hs=None,lat=(1.,1.),dn=(1.,1.),es=1.,n=3000,per=20,R=.23,R0=.0032,L=(.046,.064),tn=(1.2,2.),cn=700,cl=(.018,.030),cR=(.006,.009),cper=12,line=.088,legs=.74,xb=.90,yb=1.02,horn=0,roll=0.,ruff=0.,scruff=0.,sprig=0,lift=.80,lay=.62,seed=1,neck=-.12,head=.06,turn=0.,rest=0,size=1.)
def lerp(a,b): return a+(b-a)*C['cute']
def cfg(p):
    global C,KA,EY,EN,EU,EV,EC,RB_,UW,UH,LH,WI,TO,BO; C={**D0,**p}; KA=C['ka'] or lerp(1.38,1.62)
    EY=lerp(np.array([.066,.0535,.013]),np.array([.052,.0500,.010])); EN=lerp(np.array([.66,.72,.14]),np.array([.76,.62,.20])); EN=EN/np.linalg.norm(EN); EU=np.array([1.,0,C['slant']]); EU-=EU@EN*EN; EU/=np.linalg.norm(EU); EV=np.cross(EN,EU); EV*=np.sign(EV[2]); RB_=lerp(.0190,.0245)*C['eye']; EC=EY-EN*.004; UW=RB_*.87; UH=RB_*.60*C['up']; LH=RB_*.55*C['lo']
    w=lerp(W0,W1)*np.r_[1,1,1,1,1,.5+.5*C['snout'],[C['snout']]*3]; WI=PC(A_,w); TO=PC(A_,[.034,.054,.063,.0615,.052,.042,.033,.021,.004]); BO=PC(A_,[-.050,-.060,-.066,-.065,-.055,-.044,-.037,-.033,-.022])
def loc(p): q=p-O0; return np.stack([(q@AX)*KA,q[...,1],q@UP],-1)
def wor(l): return O0+l[...,0:1]/KA*AX+l[...,1:2]*np.array([0,1.,0])+l[...,2:3]*UP
A_=[-.06,-.02,.03,.075,.12,.165,.205,.235,.256]
WI=PC(A_,[.052,.064,.0705,.068,.056,.0445,.0385,.0335,.022]); TO=PC(A_,[.034,.054,.063,.0615,.052,.042,.033,.021,.004]); BO=PC(A_,[-.050,-.060,-.066,-.065,-.055,-.044,-.037,-.033,-.022])
EY=np.array([.066,.0535,.013]); EN=np.array([.66,.72,.14]); EN/=np.linalg.norm(EN); EU=np.array([1.,0,.80]); EU-=EU@EN*EN; EU/=np.linalg.norm(EU); EV=np.cross(EN,EU); EV*=np.sign(EV[2]); RB_=.0190; EC=EY-EN*.004
def wor1(l): return O0+l[...,0:1]*AX+l[...,1:2]*np.array([0,1.,0])+l[...,2:3]*UP
def headf(p):
    l=loc(p); a,y,b=l[...,0],np.abs(l[...,1]),l[...,2]; ac=np.clip(a,A_[0],A_[-1]); w,t,o=WI(ac),TO(ac),BO(ac); c=(t+o)/2; h=(t-o)/2
    w=w*(1-.20*sm((b-c)/h,.15,1.)-.30*sm(-(b-c)/h,.25,1.)*(1-sm(ac,.17,.23)))      # narrower bridge, lean jaw
    d=((np.abs(y/w)**2.05+np.abs((b-c)/h)**2.05)**(1/2.05)-1)*np.minimum(w,h)*.85; d=np.sqrt(np.maximum(d,0)**2+np.maximum(np.maximum(a-A_[-1],A_[0]-a),0)**2)+np.minimum(d,0)
    s=np.stack([a,y,b],-1)
    d=smin(d,ell(s,(.058,.030,.030),(.050,.034,.030)),.030)                      # brow
    d=smin(d,ell(s,(.105,.043,-.004),(.050,.012,.014)),.016)                      # cheekbone
    d=smin(d,ell(s,(.055,.043,-.030),(.045,.020,.032)),.022)                      # jaw muscle
    d=smin(d,ell(s,(.214,.018,.010),(.030,.0150,.017)),.014)                      # nostril wings
    d=smin(d,ell(s,(.222,.020,-.018),(.030,.0155,.015)),.010)                     # upper lip
    d=smin(d,ell(s,(.212,.0,-.039),(.030,.0185,.010)),.008)                       # chin
    q=s*np.array([1/KA,1,1])-EC; r=np.linalg.norm(q,axis=-1); lid=r-RB_-.0034; d=smin(d,lid,.007)
    u,v=q@EU,q@EV; n_=q@EN; half=np.where(v>.0,UH,LH)*np.sqrt(np.clip(1-(u/UW)**2,0,1)); hole=np.maximum(np.abs(v+.0012)-half,-n_+.002); d=np.maximum(d,-np.where(np.abs(u)<UW,np.maximum(hole,r-RB_*1.7),.01))   # heavy, half-closed lids
    fold=np.abs(np.hypot(u*.8,v-.001)-RB_*1.08); d=d+.0011*np.exp(-(fold/.0014)**2)*(n_>0)*(v>.002)*(r<RB_*1.6)
    d=d+.0012*np.exp(-((a-.125-.8*(-b+.016))/.006)**2-((b-.010)/.012)**2)*(y>.03)       # tear groove
    nq=s-np.array([.241,.0135,.009]); cu=nq[...,0]*.45+nq[...,2]*.9; cv=nq[...,1]-.55*np.abs(cu)-.003; d=np.maximum(d,-(np.sqrt((cu/.0060)**2+(cv/.0028)**2+(nq[...,0]/.02)**2)-1)*.0036)   # comma nostrils
    d=d+.0034*np.exp(-(y/.0016)**2)*sm(a,.225,.245)*(b<.004)*(b>-.028)             # split lip
    ml=-.0285+.0075*sm(y,.004,.030)+.013*C['smile']*sm(.225-a,0,.055); d=d+.0066*np.exp(-((b-ml)/.0021)**2)*sm(a,.163,.180)     # soft smile
    return d
def ear(sd):
    """15 cm long, 9 cm broad, hanging, cupped open to the front"""
    k_=0 if sd<0 else 1; la_,dn_=C['lat'][k_],C['dn'][k_]
    n,m=26,15; t=np.linspace(0,1,n); b0=wor(np.array([[.004,.054,.022]]))[0]; c=b0+np.stack([.004*t-.020*t**2,C['es']*la_*(.122*t-.026*t**2.2),.012*np.sin(t*2.6)-C['es']*dn_*.080*t**1.7],-1); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); X=np.array([.72,.55,.35])-(T@np.array([.72,.55,.35]))[:,None]*T; X/=np.linalg.norm(X,axis=1,keepdims=True); N=np.cross(T,X); N*=-np.sign(N[:,:1]); W=C['es']*.0425*np.sin(np.pi*np.clip(t*.86+.13,0,1))**.75*(1-.25*t); W[-1]=.004
    s=np.linspace(-1,1,m); cup=(.95*(1-t)**1.2+.32)[:,None]; ang=s[None]*cup*1.15; k=W[:,None]/np.maximum(cup*1.15,.2); off=X[:,None]*(k*np.sin(ang))[...,None]+N[:,None]*(k*(np.cos(ang)-1)*1.0)[...,None]; th=.0022*(1-s**2)**.5+.0004; mid=c[:,None]+off; ou=mid+N[:,None]*th[None,:,None]; inn=(mid-N[:,None]*th[None,:,None])[:,::-1]; V=np.concatenate([ou,inn],1).reshape(-1,3); F=grid_faces(n,2*m,True); V=V.copy(); V[:,1]*=sd; return V,(F if sd>0 else F[:,::-1])
def neckf(p): return smin(cap(p,(.20,0,.565),(.32,0,.655),.136,.112),cap(p,(.30,0,.635),(.497,0,.828),.112,.072),.05)
def bodyf(p,part='all'):
    s=np.stack([p[...,0],np.abs(p[...,1]),p[...,2]],-1)
    b=cap(p,(-.30,0,.535),(.21,0,.530),.186,.178); b=smin(b,ell(p,(-.03,0,.475),(.32,.212,.190)),.08); b=smin(b,ell(p,(-.35,0,.535),(.15,.165,.175)),.07); b=smin(b,ell(p,(.27,0,.49),(.14,.13,.18)),.07); b=b if part=='torso' else (neckf(p) if part=='neck' else smin(b,neckf(p),.08))
    tail=smin(cap(s,(-.475,.040,.555),(-.530,.058,.385),.062,.058),cap(p,(-.44,0,.60),(-.50,0,.54),.07,.07),.03); b=smin(b,tail,.035)
    leg=np.minimum(np.minimum(cap(s,(.225,.09,.46),(.240,.098,.285),.060,.031),smin(cap(s,(.240,.098,.285),(.236,.098,.085),.0215,.0165),ell(s,(.243,.098,.280),(.026,.024,.034)),.015)),np.minimum(np.minimum(cap(s,(-.33,.095,.47),(-.255,.110,.325),.090,.040),cap(s,(-.255,.110,.325),(-.375,.108,.245),.037,.022)),smin(cap(s,(-.375,.108,.245),(-.352,.108,.085),.0225,.0170),ell(s,(-.385,.108,.250),(.020,.018,.026)),.012)))
    for x in (.236,-.352): leg=smin(leg,ell(s,(x-.004,.103,.082),(.021,.020,.018)),.012); leg=smin(leg,cap(s,(x,.103,.080),(x+.022,.103,.040),.0165,.0175),.010)
    hoof=np.minimum(*[np.minimum(*[np.maximum(cap(s,(x+.020,.103+k,.040),(x+.040,.103+1.35*k,.010),.0135,.0155),-s[...,2]+.001) for k in (-.0115,.0115)]) for x in (.236,-.352)]); return b,leg,hoof
def mc(f,lo,hi,res):
    ax=[np.arange(l,h,res) for l,h in zip(lo,hi)]; v,t,_,_=marching_cubes(f(np.stack(np.meshgrid(*ax,indexing='ij'),-1)),0,spacing=(res,)*3); v=v+np.array([a[0] for a in ax]); t=t[:,::-1]
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (fn*v[t].mean(1)).sum()<0: t=t[:,::-1]; fn=-fn
    n=np.zeros_like(v); [np.add.at(n,t[:,i],fn) for i in range(3)]; return v,t,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def tube(c,rad,m=14):
    T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); u=np.cross(T,[0,.3,1.]); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(T,u); q=np.arange(m)*2*np.pi/m; V=(c[:,None]+rad[:,None,None]*(np.cos(q)[None,:,None]*u[:,None]+np.sin(q)[None,:,None]*v[:,None])).reshape(-1,3); return V,grid_faces(len(c),m,True)
def horn(sd):
    """a ram's horn: back, down and round, ridged"""
    n=110; t=np.linspace(0,1,n); tl=t*C['horn']; a=-1.75+tl*5.7; rr=.070*(1-.38*tl); b0=wor(np.array([[.012,.040,.052]]))[0]; c=np.stack([-rr*np.sin(a+1.2)*1.05,.095*tl**.62,rr*np.cos(a+1.2)],-1); c=c-c[0]+b0; rad=(.0235*(1-t)**.75+.0025)*(1+.055*np.sin(tl*150)); V,F=tube(c,rad); V[:,1]*=sd; return V,(F if sd>0 else F[:,::-1])
def sprig(sd):
    V=[];F=[];n0=0; rs=np.random.RandomState(4+sd)
    for k in range(4): t=np.linspace(0,1,12); d=np.array([.35+.3*rs.uniform(),sd*rs.uniform(.5,1.),.25*rs.uniform(-1,1)]); L=rs.uniform(.05,.10); c=wor(np.array([[.232,sd*.014,-.034]]))[0]+L*(t[:,None]*d+t[:,None]**2*np.array([.0,0,-.5])); v,f=tube(c,.0016*(1-.8*t)+.0002,6); V.append(v); F.append(f+n0); n0+=len(v)
    return np.concatenate(V),np.concatenate(F)
def join(*g): n=np.cumsum([0]+[len(a) for a,_ in g]); return np.concatenate([a for a,_ in g]),np.concatenate([b+k for (_,b),k in zip(g,n)])
def make(p,res=.0085,hres=.0026):
    cfg(p); staples,per=C['n'],C['per']; rs=np.random.RandomState(C['seed']); tv,tt_,tn=mc(lambda p:smin(bodyf(p,'torso')[0],bodyf(p,'torso')[1],.045),(-.66,-.30,.0),(.62,.301,1.0),res); kv,kt,kn=mc(neckf,(.0,-.20,.36),(.64,.201,.96),res); nt=len(tv); bv=np.concatenate([tv,kv]); bt=np.concatenate([tt_,kt+nt]); bn=np.concatenate([tn,kn]); hv,ht,hn=mc(headf,(.42,-.115,.62),(.80,.1155,.96),hres); fv,ft,_=mc(lambda p:bodyf(p)[2],(-.38,-.17,-.012),(.34,.1701,.075),.0036)
    b,l,_=bodyf(bv); td=bodyf(bv,'torso')[0]; isn=np.arange(len(bv))>=nt; wool=np.flatnonzero(~(isn&(td<-.075))&(bv[:,2]>.335-.045*(bv[:,0]<-.1)+.022*noise(bv*14,8))&~((l<b-.006)&(bv[:,2]<.38))); bare=(bv[:,2]<.335)
    # roots, evenly spread
    c=wool[rs.permutation(len(wool))]; 
    from scipy.spatial import cKDTree
    def spread(P,n,r):
        k=[]; T=cKDTree(P); dead=np.zeros(len(P),bool)
        for i in range(len(P)):
            if dead[i]: continue
            k.append(i); dead[T.query_ball_point(P[i],r)]=True
            if len(k)>=n: break
        return np.array(k)
    rr_=.0118*np.sqrt(3900/staples)*.99; ct,cn=c[~isn[c]],c[isn[c]]; c=np.concatenate([ct[spread(bv[ct],staples,rr_)],cn[spread(bv[cn],staples,rr_)]]); p,n=bv[c],bn[c]
    # cap of curls on the crown, forehead and round the cheeks
    lh=loc(hv); fc=np.flatnonzero((lh[:,0]<C['line']-14*lh[:,1]**2+.012*noise(hv*30,3))&(lh[:,2]>.022)|((lh[:,0]<.030+.010*noise(hv*40,4))&(lh[:,2]<=.018))); fc=fc[rs.permutation(len(fc))]; fc=fc[spread(hv[fc],C['cn'],.0072*np.sqrt(1000/C['cn']))]; pc,nc=hv[fc],hn[fc]
    def staple(p,n,L,R,per,crown):
        li,ly=(C['lift'],C['lay']) if crown else (.80,.62)
        N=len(p); seg=8; t=np.linspace(0,1,seg); fl=np.array([-.30,0,-1.])+.75*np.stack([noise(p*9,3),noise(p*9,4),.4*noise(p*9,5)],-1)
        if crown: fl=np.stack([.55+0*p[:,0],2.5*p[:,1]*0+.7*np.sign(p[:,1])*sm(np.abs(p[:,1]),.01,.05),-.5+0*p[:,0]],-1)+.6*rs.normal(size=(N,3))
        fl=fl+C['scruff']*rs.normal(size=(N,3))
        T=fl-(fl*n).sum(1,keepdims=True)*n; T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; S=np.cross(n,T); ph=rs.uniform(0,6.28,N); hand=rs.choice([-1,1],N); turns=rs.uniform(*C['tn'],N)
        a=ph[:,None]+hand[:,None]*turns[:,None]*2*np.pi*t; cr=(R*.62)[:,None]*sm(t,0,.35)
        cen=p[:,None]+n[:,None]*(L[:,None]*(li*np.sin(t*1.75))+cr*np.sin(a))[...,None]*1.+T[:,None]*(L[:,None]*ly*t**(1.6 if li>.5 else 1.05)+cr*np.cos(a)*.5)[...,None]+S[:,None]*(cr*np.cos(a))[...,None]
        q=rs.uniform(0,6.28,(N,per)); rr=np.sqrt(rs.uniform(0,1,(N,per)))*R[:,None]; prof=(1.05-.62*t**1.4)
        o=(np.cos(q)*rr)[...,None,None]*prof[None,None,:,None]*S[:,None,None]+(np.sin(q)*rr)[...,None,None]*prof[None,None,:,None]*T[:,None,None]; cw=.0011*np.sin(t[None,None]*26+q[...,None]*3)
        return (cen[:,None]+o+n[:,None,None]*cw[...,None]+S[:,None,None]*np.roll(cw,1,-1)[...,None]).reshape(-1,seg,3)
    LL=rs.uniform(*C['L'],len(p))*(1+C['scruff']*rs.normal(0,.5,len(p))).clip(.35,2.)*(1+C['ruff']*sm(p[:,0],.26,.36)*sm(.74-p[:,2],0,.12))*(1-.50*sm(p[:,0]+.4*(p[:,2]-.6),.38,.55))*(1-.45*sm(-p[:,2],-.44,-.34)); s1=staple(p,n,LL,np.minimum(LL,.075)*C['R']+C['R0'],per,False); s2=staple(pc,nc,rs.uniform(*C['cl'],len(pc))*(1-.35*sm(loc(pc)[:,0],0,.05)),rs.uniform(*C['cR'],len(pc)),C['cper'],True)
    # lash fringe and eyes
    u,w_=np.meshgrid(np.linspace(0,np.pi,17),np.arange(24)*2*np.pi/24,indexing='ij'); sp=np.stack([np.sin(u)*np.cos(w_),np.sin(u)*np.sin(w_),np.cos(u)],-1).reshape(-1,3); ef=grid_faces(17,24,True); ev=[];la=[]
    for sd in (-1,1):
        m=np.array([1,sd,1.]); ev.append(wor1((EC+sp*RB_)*m)); uu=np.linspace(-UW*.95,UW*.95,26)+rs.normal(0,.0003,26); vv=UH*.95*np.sqrt(np.clip(1-(uu/UW)**2,0,1)); r0=EC+uu[:,None]*EU+vv[:,None]*EV+np.sqrt(np.maximum((RB_+.003)**2-uu**2-vv**2,1e-6))[:,None]*EN; t=np.linspace(0,1,8)[None,:,None]; ln=rs.uniform(.005,.009,26)[:,None,None]; la.append(wor1((r0[:,None]+ln*(t*(EN+.15*EV)+t**2*(-.35*EV)+t*(uu/.02)[:,None,None]*EU))*m))
    er=[join(*([ear(k)]+([horn(k)] if C['horn'] else [])+([sprig(k)] if C['sprig'] and k>0 else []))) for k in (-1,1)]; ne=26*30
    # crown fleece shell keeps the skin from showing between staples
    sh=bv+bn*np.where(np.isin(np.arange(len(bv)),wool),.010,0)[:,None]
    P=[sh,hv,er[0][0],er[1][0],fv,ev[0],ev[1],s1.reshape(-1,3),s2.reshape(-1,3),np.concatenate(la).reshape(-1,3)]; off=np.r_[0,np.cumsum([len(q) for q in P])]
    Rt=[bv,hv,er[0][0],er[1][0],fv,ev[0],ev[1],np.repeat(p,per*8,0),np.repeat(pc,C['cper']*8,0),np.concatenate(la).reshape(-1,3)]; R=np.concatenate(Rt); hd=np.zeros(len(R),bool)
    for i in (1,2,3,5,6,8,9): hd[off[i]:off[i+1]]=True
    neck=np.where(hd,1.,sm(R[:,0]+.55*(R[:,2]-.60),.24,.52)); head=np.where(hd,1.,sm(R[:,0]-.35*(.85-R[:,2]),.42,.52)); w=dict(neck=neck,head=head)
    for nm,cx,s in (('fl',.24,-1),('fr',.24,1),('bl',-.33,-1),('br',-.33,1)): w[nm]=sm(-R[:,2],-.48,-.31)*(np.abs(R[:,0]-cx)<.19)*(np.sign(R[:,1])==s)*~hd
    V=np.concatenate(P); hs=C['hs'] or lerp(1.20,1.42); c0=np.array([.47,0,.80]); q=(V[hd]-c0)*hs; ro=C['roll']; a_=q@AX; b_=q[:,1]; u_=q@UP; b_,u_=np.cos(ro)*b_-np.sin(ro)*u_,np.sin(ro)*b_+np.cos(ro)*u_; V[hd]=c0+a_[:,None]*AX+b_[:,None]*np.array([0,1.,0])+u_[:,None]*UP; nb=~hd; lg=nb&(R[:,2]<.33); th_=1+.6*np.clip(.80-C['legs'],0,.3)/.14*.58; V[lg,1]=np.sign(R[lg,1])*.103+(V[lg,1]-np.sign(R[lg,1])*.103)*th_; V[nb,0]=.24+(V[nb,0]-.24)*np.where(V[nb,0]<.24,C['xb'],1.); V[nb,1]*=C['yb']; lf=C['legs']; z_=V[:,2]; V[:,2]=np.where(z_<.34,z_*lf,z_-.34*(1-lf))
    return dict(V=V.astype(np.float32),off=off,w=w,F=dict(body=bt,head=ht,earL=er[0][1],earR=er[1][1],hoof=fv*0 if 0 else ft,eyeL=ef,eyeR=ef),bare=bare,nt=nt,neckstrand=isn[c].repeat(per),p=C,drop=.34*C['legs']-.057)
PARTS=['body','head','earL','earR','hoof','eyeL','eyeR','fleece','crown','lash']
def split(S,P): return {n:P[S['off'][i]:S['off'][i+1]] for i,n in enumerate(PARTS)}

# ten of them, each its own
FLOCK=[
 ('Matriarch',dict(cute=.0,up=.62,lo=.9,es=1.08,lat=(.85,.85),dn=(1.45,1.45),L=(.052,.072),n=3600,per=17,R=.20,R0=.0026,legs=.80,xb=1.,line=.080,snout=1.06,neck=-.10,head=.05,turn=.10,seed=1)),
 ('Newborn',dict(cute=.70,ka=1.62,eye=.98,up=.95,slant=.95,smile=1.4,hs=1.42,snout=.90,es=1.05,lat=(1.,1.),dn=(.9,.9),L=(.022,.032),n=4600,per=13,R=.26,R0=.0030,cl=(.011,.018),cn=900,cR=(.004,.006),cper=8,tn=(1.5,2.4),legs=.92,xb=.72,yb=.78,line=.084,neck=-.06,head=.10,turn=-.15,seed=2,size=.60)),
 ('Ram',dict(cute=.10,ka=1.28,up=.68,slant=.62,snout=1.12,hs=1.26,es=.85,lat=(1.05,1.05),dn=(1.5,1.5),horn=1,ruff=.9,L=(.050,.068),legs=.82,xb=1.04,yb=1.08,line=.066,neck=-.02,head=.0,turn=.12,seed=3,size=1.12)),
 ('Sleeper',dict(cute=.55,up=.10,lo=.42,slant=.95,smile=1.5,dn=(1.25,1.25),L=(.052,.066),legs=.72,line=.086,neck=-.30,head=-.02,turn=.10,seed=4,rest=1)),
 ('Mop',dict(cute=.75,up=.9,dn=(1.2,1.2),cl=(.075,.112),cn=560,cR=(.007,.011),cper=22,line=.090,lift=.20,lay=.95,L=(.066,.088),n=2100,per=28,R=.22,R0=.004,legs=.70,neck=-.08,head=.10,turn=-.08,seed=5)),
 ('Curious',dict(cute=.85,eye=1.02,up=1.08,lo=1.1,roll=.30,lat=(1.12,1.12),dn=(.25,.25),es=1.,L=(.036,.050),legs=.78,xb=.86,yb=.96,line=.074,neck=.12,head=.08,turn=.12,seed=6,size=.92)),
 ('Chubby',dict(cute=.80,up=.88,smile=1.7,snout=1.08,n=1900,per=32,R=.27,R0=.0040,L=(.056,.074),tn=(1.5,2.2),cn=420,cl=(.026,.038),cR=(.0085,.0115),cper=20,legs=.62,xb=.86,yb=1.24,line=.078,neck=-.08,head=.08,turn=.0,seed=7)),
 ('Shy',dict(cute=.60,up=.80,slant=1.10,smile=.5,snout=.86,lat=(.72,.72),dn=(1.7,1.7),L=(.034,.046),n=3600,per=16,R=.20,R0=.0026,legs=.84,yb=.86,line=.086,neck=-.42,head=-.14,turn=-.30,seed=8,size=.90)),
 ('Cheeky',dict(cute=.65,up=.78,smile=2.1,lat=(1.15,.95),dn=(.05,1.5),sprig=1,roll=-.12,L=(.044,.060),cl=(.030,.046),cn=460,line=.070,legs=.74,neck=.02,head=.10,turn=.14,seed=9,size=.97)),
 ('Lost one',dict(cute=.70,eye=.98,up=.92,slant=1.15,smile=.7,snout=.92,scruff=.85,lat=(.95,1.05),dn=(1.5,.8),L=(.034,.060),n=2500,per=18,R=.18,cl=(.020,.044),cn=480,legs=.86,xb=.88,yb=.80,line=.072,neck=.04,head=.12,turn=-.12,roll=.08,seed=10,size=.82)),
 ('John',dict(cute=.95,eye=1.0,up=.74,lo=.80,slant=.95,smile=1.35,snout=.94,lat=(.92,.92),dn=(1.55,1.55),es=1.10,n=2300,per=26,R=.25,R0=.0036,L=(.046,.062),tn=(1.6,2.4),cn=520,cl=(.024,.038),cR=(.007,.010),cper=18,line=.082,legs=.72,xb=.84,yb=.98,roll=.14,neck=-.02,head=.14,turn=-.10,seed=11,size=.88)),
 ('Peter',dict(cute=.28,ka=1.36,eye=1.06,up=.60,lo=.95,slant=.32,smile=.55,snout=1.20,hs=1.36,lat=(1.12,1.12),dn=(.70,.70),es=.88,horn=.36,ruff=.75,scruff=.22,n=2600,per=24,R=.22,L=(.044,.066),cn=420,cl=(.030,.052),cR=(.007,.011),cper=20,line=.064,legs=.74,xb=.92,yb=1.20,neck=.16,head=.0,turn=.0,seed=12,size=1.04)),
]
