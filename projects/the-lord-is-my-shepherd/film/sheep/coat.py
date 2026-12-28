"""Wool in locks that hang, short hair where wool stops, and the colours of a native ewe"""
import numpy as np
from scipy.spatial import cKDTree
from sculpt import *
import sys; sys.path.append(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../clay')); from nz import noise,fbm
WS=[dict(L=.082,sp=.0145,cl=.74,wa=.0030,fq=1.05,n=300000,r=.00030,lift=.017,cu=0.,stray=.05,un=.36),
    dict(L=.096,sp=.019,cl=.82,wa=.0042,fq=.80,n=290000,r=.00036,lift=.020,cu=.2,stray=.035,un=.32),
    dict(L=.088,sp=.027,cl=.89,wa=.0062,fq=.62,n=270000,r=.00042,lift=.024,cu=.5,stray=.02,un=.28),
    dict(L=.084,sp=.038,cl=.95,wa=.0095,fq=.46,n=250000,r=.00055,lift=.028,cu=1.0,stray=.006,un=.22),
    dict(L=.088,sp=.040,cl=1.,wa=.0075,fq=.34,n=0,r=0,lift=.022,cu=1.6,stray=0.,un=0.)]
WS.append(dict(WS[1]))
def pts(V,F,n,r,w=None):
    A=V[F]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1); ar=ar*(w if w is not None else 1); i=r.choice(len(F),n,p=ar/ar.sum()); b=r.dirichlet((1,1,1),n); N=np.cross(A[i,1]-A[i,0],A[i,2]-A[i,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; return (A[i]*b[...,None]).sum(1),N
def grad(S,p,e=.004):
    I=np.eye(3)*e; g=np.stack([S.full(p+I[k])-S.full(p-I[k]) for k in range(3)],-1); return g/(np.linalg.norm(g,axis=1)[:,None]+1e-9)
def where(S,p,N):
    """how much wool grows here, and how long"""
    lf=S.lf; dz=S.drop; z=np.where(p[:,2]<.42*lf,p[:,2]/lf,p[:,2]+dz); x,y=p[:,0],np.abs(p[:,1]); h=S.w2h(p); bw=S.st['bw']
    front=(x>.12)&(z<.46); w=np.ones(len(p)); w*=np.where(front,sm(z,.395,.45),1); w*=np.where((x<-.15)&(z<.46),sm(z,.335,.40),1); bel=sm(-N[:,2],.55,.85)*(z<.50); w*=1-.75*bel
    edge=.004+.010*noise(p*38.,5); fc=sm(h[:,0],edge-.020,edge+.004)*(1-sm(S.head(h,False)/S.HS,.006,.020)); 
    if 2<=S.i<=4: top=sm(h[:,2],.022,.036)*(1-sm(h[:,0],.030+.008*S.i,.048+.008*S.i))*(1-sm(np.abs(h[:,1]),.026*S.st['hw'],.036*S.st['hw'])); fc=fc*(1-top)
    w*=1-fc; und=(x<-.43*XW)&(N[:,0]>.1)&(z<.55); w[und]*=.1
    throat=sm(N[:,0],.3,.8)*(1-sm(h[:,0],-.25,-.02)*0)*sm(z,.56,.62)*(x>.2); L=np.ones(len(p))*(1-.45*throat)*(1-.55*bel); nk=1-sm(np.linalg.norm(p-S.H0,axis=1),.05,.30); L*=1-.52*nk; L*=1-.35*np.where(x<-.15,1-sm(z,.38,.52),0)*1; return w,L
def grow(S,B,H,seed=1):
    r=np.random.RandomState(seed); c=WS[S.i]; V=np.concatenate([B[0],H[0]]); F=np.concatenate([B[1],H[1]+len(B[0])]); f=V[F].mean(1); A=V[F]; N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; k_=np.random.RandomState(0).choice(len(f),400); sg=np.sign((grad(S,f[k_])*N[k_]).sum(1).mean()); N=N*sg; w,_=where(S,f,N); w=np.where(w>.04,w,0)
    # lock centres, spread like staples: no two too near, spacing uneven
    P,Np=pts(V,F,60000,r,w); Np=Np*sg; keep=[]; sp=c['sp']*(1+.35*noise(P*9.,3)); T=cKDTree(P); dead=np.zeros(len(P),bool)
    for i in range(len(P)):
        if not dead[i]: keep.append(i); dead[T.query_ball_point(P[i],sp[i])]=True
    C,Nc=P[keep],Np[keep]; _,Lc=where(S,C,Nc); m=len(C); var=.72+.56*r.uniform(size=m)*1.; Lc=c['L']*Lc*var*(1+.25*noise(C*4.,8)); nt=14; G=np.zeros((m,nt,3)); G[:,0]=C-Nc*.002; side=np.sign(C[:,1])+(np.abs(C[:,1])<.012+.012*noise(C*7.,2))*0; ridge=np.exp(-(C[:,1]/.05)**2)*sm(Nc[:,2],.5,.9); back=np.array([-1.,0,0]); hN=1-sm(np.linalg.norm(C-S.H0,axis=1),.10,.34)
    jit=r.normal(0,.22,(m,3)); d=Nc*.9+jit; d[:,1]+=ridge*side*.9; d+=back*(.10+.55*hN)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]; st=Lc/(nt-1)
    for k in range(1,nt):
        t=k/(nt-1); d=d+np.array([0,0,-1.])*(.10+.42*t)+jit*.10; d[:,1]+=ridge*side*.10; d/=np.linalg.norm(d,axis=1)[:,None]; q=G[:,k-1]+d*st[:,None]; sd=S.full(q); tg=c['lift']*np.sin(np.pi*min(t*.62+.10,1))*(Lc/c['L']).clip(.4,1.2); bad=sd<tg
        if bad.any(): g=grad(S,q[bad]); q[bad]+=g*(tg[bad]-sd[bad])[:,None]
        d2=q-G[:,k-1]; d=d2/(np.linalg.norm(d2,axis=1)[:,None]+1e-9); G[:,k]=q; G[:,k,2]=np.maximum(G[:,k,2],.02)
    # each lock waves, and the more storied ones curl at the tip
    t=np.linspace(0,1,nt); T_=np.gradient(G,axis=1); T_/=np.linalg.norm(T_,axis=-1,keepdims=True)+1e-9; Ng=np.repeat(Nc[:,None],nt,1); U=np.cross(T_,Ng); U/=np.linalg.norm(U,axis=-1,keepdims=True)+1e-9; W_=np.cross(U,T_); ph=r.uniform(0,6.28,m)[:,None]; cm=(t[None]*Lc[:,None])*100; tw=2*np.pi*c['fq']*cm*.5*(1+.25*r.normal(size=(m,1)))+ph; am=c['wa']*t**.8*(1+.8*c['cu']*t**2)*(.7+.6*r.uniform(size=(m,1))); G=G+(np.sin(tw)*am)[...,None]*U+(np.cos(tw)*am*(.35+.65*min(c['cu'],1)))[...,None]*W_
    up_=G[...,2].max(1)-C[:,2]; bad=up_>.034; G[bad]=G[bad][:,:1]+(G[bad]-G[bad][:,:1])*(.030/up_[bad])[:,None,None]*[1,1,.6]
    G[:,0]=C-Nc*.002; return dict(sg=sg,G=G,C=C,N=Nc,L=Lc,U=U,W=W_,V=V,F=F,w=w,r=r)
def strands(S,g,n=None):
    c=WS[S.i]; r=g['r']; n=n or c['n']; P,N=pts(g['V'],g['F'],n,r,g['w']); N=N*g['sg']; T=cKDTree(g['C']); dd,ii=T.query(P,k=3); pick=(r.uniform(size=n)<.10); i=np.where(pick,ii[:,1],ii[:,0]); G=g['G'][i]; m=G.shape[1]; t=np.linspace(0,1,m); D=G-G[:,:1]; off=P-g['C'][i]; stray=r.uniform(size=n)<c['stray']; un=r.uniform(size=n)<c['un']; cl=c['cl']*np.where(stray,.45,1)*np.where(un,.42,1)*r.uniform(.90,1.,n); s=(cl[:,None]*(t[None]**c.get('ce',.62))); Ls=r.uniform(.60,1.,n)**.7*np.where(stray,1.12,1.)*np.where(un,.72,1.); X=G[:,:1]*0+g['C'][i][:,None]+D*Ls[:,None,None]+off[:,None]*(1-s)[...,None]
    X=X+(N*0)[:,None]; am=c.get('fz',.0011)*t[None]*(1+stray[:,None]*3); a=r.uniform(0,6.28,n)[:,None]+t[None]*(9+4*r.uniform(size=(n,1))); X+=np.sin(a)[...,None]*am[...,None]*g['U'][i]+np.cos(a)[...,None]*am[...,None]*g['W'][i]; X[:,0]=P-N*.001; g['Ns']=N; return X,i,Ls
PAL=dict(ivory=(.80,.725,.590),white=(.86,.80,.69),cream=(.76,.640,.460),gold=(.72,.545,.320),chestnut=(.225,.082,.033),dark=(.080,.040,.024),tan=(.40,.225,.110),choc=(.130,.062,.034),grey=(.42,.385,.345),red=(.36,.170,.070))
def wcol(S,X,i,g,colour,pat=None):
    """native patterns, lock by lock so borders are ragged: collar, saddle, rump, streaks; dust below, sun-pale tips"""
    pat=dict(dict(base='ivory',second='chestnut',collar=.10,saddle=0.,rump=0.,streak=0.,throat=0.,dust=.45,roan=0.),**(pat or {})); r=np.random.RandomState(4); L=g['C']; m=len(L); k=np.clip(1+.12*r.normal(size=m),.74,1.20); z=L[:,2]+S.drop; x=L[:,0]; n1=noise(L*7.,6); n2=noise(L*19.,8); d=np.linalg.norm(L-S.H0-S.HS*.02*S.A,axis=1); front=sm(x,.16,.32)
    a=np.zeros(m); a=np.maximum(a,1-sm(d+.030*n1+.018*n2-.05*front*(pat['collar']>.15)*(1-sm(z,.45,.60)),pat['collar'],pat['collar']+.045))
    if pat['throat']: a=np.maximum(a,pat['throat']*np.exp(-((np.abs(L[:,1])-.045)/.030)**2)*(1-sm(d,.16,.26)))
    if pat['saddle']: sd=np.minimum(np.sqrt(((x+.02)/.17)**2+((z-.62-.10*x)/.135)**2),np.sqrt(((x+.30)/.06)**2+((z-.55)/.07)**2)); a=np.maximum(a,pat['saddle']*(1-sm(sd+.42*n1+.20*n2,.84,1.10)))
    if pat['rump']: a=np.maximum(a,pat['rump']*(1-sm(np.abs(x+.26+.03*n1),.055,.095))*sm(z+.04*n1,.50,.60))
    if pat['streak']: a=np.maximum(a,pat['streak']*sm(noise(L*np.array([17.,17.,5.]),33),.12,.42))
    p=X[:,-1]; low=1-sm(p[:,2]+S.drop,.20,.46); A,B=np.array(PAL[pat['base']]),np.array(PAL[pat['second']]); aa=np.clip(a[i]+.16*r.normal(size=len(i))*(a[i]>.04)*(a[i]<.96),0,1)[:,None]; q=r.uniform(size=len(i))
    if pat['roan']: aa=np.maximum(aa,(q<pat['roan'])[:,None]*.85)
    c=(A*(1-aa)+B*aa)*(k[i]*(1+.10*n2[i])*(1+.10*r.normal(size=len(i))))[:,None]; c=c*(1-pat['dust']*low[:,None])+np.array([.36,.235,.130])*c.mean(1,keepdims=True)/.5*pat['dust']*low[:,None]
    if not colour: v=c.mean(1)*.72; return np.stack([v,v*.985,v*.95],1)
    return np.clip(c,.01,.92)
def skin(S,V,colour,mark=None,legs=None):
    """brown face and legs, darker round eye and nostril, pale muzzle dust, cream under the wool"""
    h=S.w2h(V); z=np.where(V[:,2]<.42*S.lf,V[:,2]/S.lf,V[:,2]+S.drop); near=np.linalg.norm(h,axis=1)<.33; f=near*sm(h[:,0],-.07,.0); hs_=np.ones(len(h))*9.; hs_[near]=S.head(h[near],False)/S.HS; f=f*(1-sm(hs_,.014,.050)); leg=1-sm(z+.03*noise(V*24.,2),.30,.42); e=np.minimum(*[np.linalg.norm(h-S.ec*[1,m,1],axis=1) for m in(-1,1)]); q=S.squash(h); ne=np.exp(-((q[:,0]-.232)/.012)**2)*np.exp(-((q[:,2]+.012)/.013)**2); lip=np.exp(-((q[:,2]+.041)/.006)**2)*sm(q[:,0],.150,.18); m=np.maximum(f,leg); n=1+.22*fbm(V*30.,3,4)-.30*sm(h[:,2]+.004*noise(V*60.,7),.012,.034)*f*(1-sm(h[:,0],.19,.23))
    if not colour: v=.40*n*(1-.22*m); v=v*(1-.45*np.exp(-(e/(S.er*1.35))**6)*f)*(1-.40*np.clip(ne+lip,0,1)*f); return np.stack([v,v*.985,v*.95],1)
    br=np.array([.165,.108,.076]); cr=np.array([.62,.42,.33])
    if isinstance(mark,str) and mark.startswith('lamb'):
        yy=np.abs(h[:,1])/S.st['hw']; wob=.004*noise(V*55.,8); kw=dict(lamb=1.,lamb2=.45,lamb3=1.7,lamb4=.0)[mark]; bl=(kw>0)*(1-sm((yy+wob)/max(kw,.1),.0125+.006*sm(h[:,0],.02,.0),.0235))*sm(h[:,2]+wob,-.012,.004)*(1-sm(q[:,0],.196,.214)); low=sm(-h[:,2]+wob*1.5,.026,.050)*sm(q[:,0],.055,.10); pale=np.clip(bl+.80*low+.75*sm(q[:,0],.150,.185)*(1-sm(q[:,0],.205,.219)),0,1)[:,None]; oc=np.array(dict(lamb=(.42,.225,.085),lamb2=(.23,.125,.065),lamb3=(.34,.20,.095),lamb4=(.40,.24,.12))[mark]); pale=pale if mark!='lamb4' else np.clip(.9*sm(q[:,0],.150,.185)*(1-sm(q[:,0],.205,.219))+.8*np.exp(-(((h[:,0]-.07)/.016)**2+(yy/.011)**2))*(h[:,2]>0),0,1)[:,None]; face=oc*(1-pale)+np.array([.74,.62,.45])*pale; br=br*(1-f[:,None])+face*f[:,None]
    elif mark is not None: br=np.array(mark)
    if legs is not None:                 # pale legs, brown at knee and hock and in splashes
        lg=leg*(1-f); jn=np.exp(-((z-.25)/.040)**2)+.8*np.exp(-((z-.06)/.030)**2); sp=np.clip(sm(noise(V*13.,41)+.55*jn-legs,.02,.20),0,1)[:,None]; lc=np.array([.64,.52,.39])*(1-sp)+np.array([.150,.066,.034])*sp; br=np.where((lg>.02)[:,None],lc,br)
    c=(cr*(1-m[:,None])+br*m[:,None])*n[:,None]; mz=sm(q[:,0],.17,.225)*f; c=c*(1-.35*mz[:,None])+np.array([.30,.21,.155])*.35*mz[:,None]; dk=np.clip(np.exp(-(e/(S.er*1.30))**6)+.8*ne+.7*lip,0,1)*f; 
    if S.st.get('soul'):
        em=S.ec; o=0
        for sd in(-1,1):
            e_=h-em*[1,sd,1]; n=S.en*[1,sd,1]; uu=np.array([1.,0,.36 if S.st.get('soul') else -.09]); uu=uu-(uu@n)*n; uu/=np.linalg.norm(uu); vv=np.cross(n,uu); vv=vv if vv[2]>0 else -vv; U,Vv,Nn=e_@uu/S.er,e_@vv/S.er,e_@n; on=(Nn>0)*f; ring=np.exp(-((np.hypot(U*.80,Vv-.06)-.72)/.40)**2)*on; tail=np.exp(-((Vv+.10)/.30)**2)*np.exp(-((np.abs(U)-1.35)/.50)**2)*on; rim=np.exp(-((Vv+.80-.22*U**2)/.085)**2)*np.exp(-(U/.80)**4)*on; dark=np.clip(ring+.65*tail,0,1)[:,None]; c=c*(1-.86*dark)+np.array([.030,.015,.010])*dark*.86; c=c*(1-.55*rim[:,None])+np.array([.62,.42,.25])*.55*rim[:,None]
        dk=np.clip(.9*ne+.75*lip,0,1)*f
    return c*(1-.75*dk[:,None])*(1-.38*leg*(1-f))[:,None]
def fur(S,H,B,ears,seed=2,n=(150000,60000,26000)):
    """a few millimetres of stiff hair: back from the nose, down the legs, out along the ears"""
    r=np.random.RandomState(seed); out=[]; sc=S.HS**.4
    f=H[0][H[1]]; k_=r.choice(len(f),300); nn=np.cross(f[k_,1]-f[k_,0],f[k_,2]-f[k_,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]; sg=np.sign((grad(S,f[k_].mean(1))*nn).sum(1).mean())
    P,N=pts(*H,n[0],r); N=N*sg; h=S.w2h(P); k=(h[:,0]>-.030); P,N,h=P[k],N[k],h[k]; e=np.minimum(*[np.linalg.norm(h-S.ec*[1,m,1],axis=1) for m in(-1,1)]); q=S.squash(h); L=(.0032+.0045*(1-sm(q[:,0],.10,.20))+.004*sm(-h[:,2],.03,.07)*(1-sm(q[:,0],.12,.18)))*sc; L*=np.clip((e-S.er*1.03)/(S.er*.55),0,1)*np.clip((.243-q[:,0])/.02,.15,1); fl=-S.A-.35*S.B+.45*np.sign(h[:,1:2])*S.Y; out.append((P,N,np.broadcast_to(fl,P.shape),L))
    P,N=pts(*B,n[1]*3,r); N=N*sg; z=np.where(P[:,2]<.42*S.lf,P[:,2]/S.lf,P[:,2]+S.drop); k=(z<.44)&(z>.045); P,N=P[k][:n[1]],N[k][:n[1]]; out.append((P,N,np.broadcast_to([-.15,0,-1.],P.shape),.0062*sc*np.ones(len(P))))
    for v,f,_ in ears: f3=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); P,N=pts(v,f3,n[2],r); tip=v[np.argmin(v[:,2])]; bs=S.H0; out.append((P,N,np.broadcast_to(tip-bs,P.shape),.0050*sc*np.ones(len(P))))
    X=[]
    for P,N,fl,L in out: d=fl/np.linalg.norm(fl,axis=1)[:,None]; d=d-N*(d*N).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; d=d*.97+N*.24+r.normal(0,.13,P.shape); t=np.linspace(0,1,4)[None,:,None]; X.append(P[:,None]+(d[:,None]*t-N[:,None]*.26*t**2)*(L*r.uniform(.6,1.15,len(L)))[:,None,None])
    return np.concatenate(X)
def lashes(S,m):
    a=np.linspace(-.8,.8,26); n=S.en*[1,m,1]; u=np.array([1.,0,.36 if S.st.get('soul') else -.09]); u=u-(u@n)*n; u/=np.linalg.norm(u); v=np.cross(n,u); v=v if v[2]>0 else -v; er=S.er; hu=er*.50*S.st['op']; U=a*er; Vv=hu*(1-np.abs(a)**2.1) if not S.st.get('soul') else er*.66*np.clip(1-np.abs(a+.06)**2.3,0,1)**.80+.03*er*a; p=S.ec*[1,m,1]+U[:,None]*u+Vv[:,None]*v+np.sqrt(np.maximum((er*1.13)**2-U**2-Vv**2,1e-8))[:,None]*n; t=np.linspace(0,1,6)[None,:,None]; L=er*(.80 if S.st.get('soul') else .62); return S.h2w(p[:,None]+L*(t*(n-(.12 if S.st.get('soul') else -.10)*v)+t**2*(.30 if S.st.get('soul') else .45)*v+t*(a*.4)[:,None,None]*u))
def carved(S,g):
    """style five: each lock one solid, thumbed curl of clay"""
    G=g['G']; m,nt,_=G.shape; u=np.linspace(0,1,nt); from scipy.interpolate import CubicSpline; tt=np.linspace(0,1,30); G=CubicSpline(u,G,axis=1)(tt); T=np.gradient(G,axis=1); T/=np.linalg.norm(T,axis=-1,keepdims=True)+1e-9; N=np.repeat(g['N'][:,None],30,1); U=np.cross(T,N); U/=np.linalg.norm(U,axis=-1,keepdims=True)+1e-9; W=np.cross(U,T); k=20; th=np.arange(k)*2*np.pi/k; rad=.0250*(g['L']/WS[4]['L'])[:,None]**.5*np.sin(np.pi*np.clip(.20+.795*tt[None],0,1))**.55*(1-.22*tt[None]); groove=1+.13*np.cos(3*th+1.)+.05*np.cos(7*th); V=G[:,:,None]+(rad[...,None]*groove[None,None])[...,None]*(U[:,:,None]*np.cos(th)[None,None,:,None]*1.15+W[:,:,None]*np.sin(th)[None,None,:,None]*.72); from nz import grid_faces; q=np.array(grid_faces(30,k,True)); F=(q[None]+(np.arange(m)*30*k)[:,None,None]).reshape(-1,4); return V.reshape(-1,3),F,np.repeat(np.arange(m),30*k)
