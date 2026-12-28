"""Awassi ewe: native fat-tailed sheep of the land; gentle face after Bjorn's own sheep painting. +X forward, metres."""
import sys; sys.path.append('.')
import numpy as np, flock
from flock import smin,cap,ell
from nz import noise,sm,grid_faces
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator as PC
KA=1.62; TH=np.radians(35); O0=np.array([.515,0,.850]); AX=np.array([np.cos(TH),0,-np.sin(TH)]); UP=np.array([np.sin(TH),0,np.cos(TH)])
def loc(p): q=p-O0; return np.stack([(q@AX)*KA,q[...,1],q@UP],-1)
def wor(l): return O0+l[...,0:1]/KA*AX+l[...,1:2]*np.array([0,1.,0])+l[...,2:3]*UP
A_=[-.06,-.02,.03,.075,.12,.165,.205,.235,.256]
WI=PC(A_,[.056,.070,.0775,.0755,.062,.049,.042,.036,.024]); TO=PC(A_,[.034,.054,.063,.0615,.052,.042,.033,.021,.004]); BO=PC(A_,[-.050,-.060,-.066,-.065,-.055,-.044,-.037,-.033,-.022])
EY=np.array([.052,.0500,.010]); EN=np.array([.76,.62,.20]); EN/=np.linalg.norm(EN); EU=np.array([1.,0,.80]); EU-=EU@EN*EN; EU/=np.linalg.norm(EU); EV=np.cross(EN,EU); EV*=np.sign(EV[2]); RB_=.0245; EC=EY-EN*.004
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
    u,v=q@EU,q@EV; n_=q@EN; half=np.where(v>.0,.0150,.0140)*np.sqrt(np.clip(1-(u/.0205)**2,0,1)); hole=np.maximum(np.abs(v+.0012)-half,-n_+.002); d=np.maximum(d,-np.where(np.abs(u)<.0205,np.maximum(hole,r-.040),.01))   # heavy, half-closed lids
    fold=np.abs(np.hypot(u*.8,v-.001)-.0265); d=d+.0011*np.exp(-(fold/.0014)**2)*(n_>0)*(v>.002)*(r<.038)
    d=d+.0012*np.exp(-((a-.125-.8*(-b+.016))/.006)**2-((b-.010)/.012)**2)*(y>.03)       # tear groove
    nq=s-np.array([.241,.0135,.009]); cu=nq[...,0]*.45+nq[...,2]*.9; cv=nq[...,1]-.55*np.abs(cu)-.003; d=np.maximum(d,-(np.sqrt((cu/.0050)**2+(cv/.0026)**2+(nq[...,0]/.02)**2)-1)*.0036)   # comma nostrils
    d=d+.0034*np.exp(-(y/.0016)**2)*sm(a,.225,.245)*(b<.004)*(b>-.028)             # split lip
    ml=-.0285+.0075*sm(y,.004,.030)+.013*sm(.225-a,0,.055); d=d+.0066*np.exp(-((b-ml)/.0021)**2)*sm(a,.163,.180)     # soft smile
    return d
def ear(sd):
    """15 cm long, 9 cm broad, hanging, cupped open to the front"""
    n,m=26,15; t=np.linspace(0,1,n); b0=wor(np.array([[.004,.054,.022]]))[0]; c=b0+np.stack([.004*t-.020*t**2,.122*t-.026*t**2.2,.012*np.sin(t*2.6)-.080*t**1.7],-1); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); X=np.array([.72,.55,.35])-(T@np.array([.72,.55,.35]))[:,None]*T; X/=np.linalg.norm(X,axis=1,keepdims=True); N=np.cross(T,X); N*=-np.sign(N[:,:1]); W=.0425*np.sin(np.pi*np.clip(t*.86+.13,0,1))**.75*(1-.25*t); W[-1]=.004
    s=np.linspace(-1,1,m); cup=(.95*(1-t)**1.2+.32)[:,None]; ang=s[None]*cup*1.15; k=W[:,None]/np.maximum(cup*1.15,.2); off=X[:,None]*(k*np.sin(ang))[...,None]+N[:,None]*(k*(np.cos(ang)-1)*1.0)[...,None]; th=.0022*(1-s**2)**.5+.0004; mid=c[:,None]+off; ou=mid+N[:,None]*th[None,:,None]; inn=(mid-N[:,None]*th[None,:,None])[:,::-1]; V=np.concatenate([ou,inn],1).reshape(-1,3); F=grid_faces(n,2*m,True); V=V.copy(); V[:,1]*=sd; return V,(F if sd>0 else F[:,::-1])
def bodyf(p):
    s=np.stack([p[...,0],np.abs(p[...,1]),p[...,2]],-1)
    b=cap(p,(-.30,0,.535),(.21,0,.530),.186,.178); b=smin(b,ell(p,(-.03,0,.475),(.32,.212,.190)),.08); b=smin(b,ell(p,(-.35,0,.535),(.15,.165,.175)),.07); b=smin(b,ell(p,(.27,0,.49),(.14,.13,.18)),.07); b=smin(b,cap(p,(.27,0,.595),(.485,0,.815),.122,.070),.08)
    tail=smin(cap(s,(-.475,.040,.555),(-.530,.058,.385),.062,.058),cap(p,(-.44,0,.60),(-.50,0,.54),.07,.07),.03); b=smin(b,tail,.035)
    leg=np.minimum(np.minimum(cap(s,(.225,.09,.46),(.240,.098,.285),.060,.031),smin(cap(s,(.240,.098,.285),(.236,.098,.085),.0215,.0165),ell(s,(.243,.098,.280),(.026,.024,.034)),.015)),np.minimum(np.minimum(cap(s,(-.33,.095,.47),(-.255,.110,.325),.090,.040),cap(s,(-.255,.110,.325),(-.375,.108,.245),.037,.022)),smin(cap(s,(-.375,.108,.245),(-.352,.108,.085),.0225,.0170),ell(s,(-.385,.108,.250),(.020,.018,.026)),.012)))
    for x in (.236,-.352): leg=smin(leg,ell(s,(x-.004,.103,.082),(.021,.020,.018)),.012); leg=smin(leg,cap(s,(x,.103,.080),(x+.022,.103,.040),.0165,.0175),.010)
    hoof=np.minimum(*[np.minimum(*[np.maximum(cap(s,(x+.020,.103+k,.040),(x+.040,.103+1.35*k,.010),.0135,.0155),-s[...,2]+.001) for k in (-.0115,.0115)]) for x in (.236,-.352)]); return b,leg,hoof
def mc(f,lo,hi,res):
    ax=[np.arange(l,h,res) for l,h in zip(lo,hi)]; v,t,_,_=marching_cubes(f(np.stack(np.meshgrid(*ax,indexing='ij'),-1)),0,spacing=(res,)*3); v=v+np.array([a[0] for a in ax]); t=t[:,::-1]
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (fn*v[t].mean(1)).sum()<0: t=t[:,::-1]; fn=-fn
    n=np.zeros_like(v); [np.add.at(n,t[:,i],fn) for i in range(3)]; return v,t,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def make(seed=0,staples=1900,per=34,res=.0085,hres=.0026,lamb=False):
    rs=np.random.RandomState(seed); bv,bt,bn=mc(lambda p:smin(bodyf(p)[0],bodyf(p)[1],.045),(-.66,-.30,.0),(.62,.301,1.0),res); hv,ht,hn=mc(headf,(.42,-.115,.62),(.80,.1155,.96),hres); fv,ft,_=mc(lambda p:bodyf(p)[2],(-.38,-.17,-.012),(.34,.1701,.075),.0036)
    b,l,_=bodyf(bv); wool=np.flatnonzero((bv[:,2]>.335-.045*(bv[:,0]<-.1)+.022*noise(bv*14,8))&~((l<b-.006)&(bv[:,2]<.38))); bare=(bv[:,2]<.335)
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
    k=spread(bv[c],staples,.0172); c=c[k]; p,n=bv[c],bn[c]
    # cap of curls on the crown, forehead and round the cheeks
    lh=loc(hv); fc=np.flatnonzero((lh[:,0]<.080-13*lh[:,1]**2+.012*noise(hv*30,3))&(lh[:,2]>.022)|((lh[:,0]<.030+.010*noise(hv*40,4))&(lh[:,2]<=.018))); fc=fc[rs.permutation(len(fc))]; fc=fc[spread(hv[fc],420,.0118)]; pc,nc=hv[fc],hn[fc]
    def staple(p,n,L,R,per,crown):
        N=len(p); seg=8; t=np.linspace(0,1,seg); fl=np.array([-.30,0,-1.])+.75*np.stack([noise(p*9,3),noise(p*9,4),.4*noise(p*9,5)],-1)
        if crown: fl=np.stack([.55+0*p[:,0],2.5*p[:,1]*0+.7*np.sign(p[:,1])*sm(np.abs(p[:,1]),.01,.05),-.5+0*p[:,0]],-1)+.6*rs.normal(size=(N,3))
        T=fl-(fl*n).sum(1,keepdims=True)*n; T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; S=np.cross(n,T); ph=rs.uniform(0,6.28,N); hand=rs.choice([-1,1],N); turns=rs.uniform(1.5,2.2,N)
        a=ph[:,None]+hand[:,None]*turns[:,None]*2*np.pi*t; cr=(R*.62)[:,None]*sm(t,0,.35)
        cen=p[:,None]+n[:,None]*(L[:,None]*(.80*np.sin(t*1.75))+cr*np.sin(a))[...,None]*1.+T[:,None]*(L[:,None]*.62*t**1.6+cr*np.cos(a)*.5)[...,None]+S[:,None]*(cr*np.cos(a))[...,None]
        q=rs.uniform(0,6.28,(N,per)); rr=np.sqrt(rs.uniform(0,1,(N,per)))*R[:,None]; prof=(1.05-.62*t**1.4)
        o=(np.cos(q)*rr)[...,None,None]*prof[None,None,:,None]*S[:,None,None]+(np.sin(q)*rr)[...,None,None]*prof[None,None,:,None]*T[:,None,None]; cw=.0011*np.sin(t[None,None]*26+q[...,None]*3)
        return (cen[:,None]+o+n[:,None,None]*cw[...,None]+S[:,None,None]*np.roll(cw,1,-1)[...,None]).reshape(-1,seg,3)
    LL=rs.uniform(.050,.066,len(p))*(1-.50*sm(p[:,0]+.4*(p[:,2]-.6),.38,.55))*(1-.45*sm(-p[:,2],-.44,-.34)); s1=staple(p,n,LL,LL*.27+.0040,per,False); s2=staple(pc,nc,rs.uniform(.024,.036,len(pc))*(1-.35*sm(loc(pc)[:,0],0,.05)),rs.uniform(.0085,.0115,len(pc)),20,True)
    # lash fringe and eyes
    u,w_=np.meshgrid(np.linspace(0,np.pi,17),np.arange(24)*2*np.pi/24,indexing='ij'); sp=np.stack([np.sin(u)*np.cos(w_),np.sin(u)*np.sin(w_),np.cos(u)],-1).reshape(-1,3); ef=grid_faces(17,24,True); ev=[];la=[]
    for sd in (-1,1):
        m=np.array([1,sd,1.]); ev.append(wor1((EC+sp*RB_)*m)); uu=np.linspace(-.0195,.0195,26)+rs.normal(0,.0003,26); vv=.0145*np.sqrt(np.clip(1-(uu/.0205)**2,0,1)); r0=EC+uu[:,None]*EU+vv[:,None]*EV+np.sqrt(np.maximum((RB_+.003)**2-uu**2-vv**2,1e-6))[:,None]*EN; t=np.linspace(0,1,8)[None,:,None]; ln=rs.uniform(.005,.009,26)[:,None,None]; la.append(wor1((r0[:,None]+ln*(t*(EN+.15*EV)+t**2*(-.35*EV)+t*(uu/.02)[:,None,None]*EU))*m))
    er=[ear(-1),ear(1)]
    # crown fleece shell keeps the skin from showing between staples
    sh=bv+bn*np.where(np.isin(np.arange(len(bv)),wool),.010,0)[:,None]
    P=[sh,hv,er[0][0],er[1][0],fv,ev[0],ev[1],s1.reshape(-1,3),s2.reshape(-1,3),np.concatenate(la).reshape(-1,3)]; off=np.r_[0,np.cumsum([len(q) for q in P])]
    Rt=[bv,hv,er[0][0],er[1][0],fv,ev[0],ev[1],np.repeat(p,per*8,0),np.repeat(pc,20*8,0),np.concatenate(la).reshape(-1,3)]; R=np.concatenate(Rt); hd=np.zeros(len(R),bool)
    for i in (1,2,3,5,6,8,9): hd[off[i]:off[i+1]]=True
    neck=np.where(hd,1.,sm(R[:,0]+.55*(R[:,2]-.60),.24,.52)); head=np.where(hd,1.,sm(R[:,0]-.35*(.85-R[:,2]),.42,.52)); w=dict(neck=neck,head=head)
    for nm,cx,s in (('fl',.24,-1),('fr',.24,1),('bl',-.33,-1),('br',-.33,1)): w[nm]=sm(-R[:,2],-.48,-.31)*(np.abs(R[:,0]-cx)<.19)*(np.sign(R[:,1])==s)*~hd
    V=np.concatenate(P); V[hd]=np.array([.47,0,.80])+(V[hd]-[.47,0,.80])*1.42; nb=~hd; lg=nb&(R[:,2]<.33); V[lg,1]=np.sign(R[lg,1])*.103+(V[lg,1]-np.sign(R[lg,1])*.103)*1.35; V[nb,0]=.24+(V[nb,0]-.24)*np.where(V[nb,0]<.24,.80,1.); V[nb,1]*=1.05; z_=V[:,2]; V[:,2]=np.where(z_<.34,z_*.66,z_-.1156)
    return dict(V=V.astype(np.float32),off=off,w=w,F=dict(body=bt,head=ht,earL=er[0][1],earR=er[1][1],hoof=fv*0 if 0 else ft,eyeL=ef,eyeR=ef),bare=bare)
PARTS=['body','head','earL','earR','hoof','eyeL','eyeR','fleece','crown','lash']
def split(S,P): return {n:P[S['off'][i]:S['off'][i+1]] for i,n in enumerate(PARTS)}
