"""The twelve, and the skeleton they move on. Everything is built once standing, then carried by bones; wool re-hangs under its own weight and lies out along the ground."""
import sys,os,pickle; sys.path.append('/home/claude/world'); import numpy as np
import sculpt as Q, coat as C
from sculpt import sm
from scipy.spatial import cKDTree
B0=dict(Q.STY[5]); W0=dict(C.WS[5],L=.165,sp=.0125,cl=.80,ce=1.55,wa=.0050,fq=.42,n=330000,r=.00025,lift=.022,cu=.10,stray=.045,un=.34,fz=.0016)
def ch(name,seed,mark,wool,tint,head=None,W=None,scale=1.,horn=0.,forelock=0,**k): return dict(name=name,seed=seed,st=dict(B0,**k),W=dict(W0,**(W or {})),mark=mark,wool=wool,tint=tint,head=head,scale=scale,horn=horn,forelock=forelock)
CHE,DRK,TAN=(.205,.088,.043),(.075,.042,.029),(.40,.255,.155)
CAST=[
 ch('Matriarch',11,CHE,dict(base='ivory',collar=.27),.25,forelock=1,bw=1.16,rn=1.0,ml=.98,es=1.10,W=dict(L=.175)),
 ch('Newborn',12,'lamb',dict(base='white',collar=.17,dust=.1),.10,hs=1.52,ml=.74,rn=.30,es=1.42,ef=.24,lf=1.10,bw=.84,nk=.86,lg=1.28,hw=1.08,ear=1.16,scale=.52,W=dict(L=.034,sp=.017,cl=.82,ce=.62,cu=1.1,wa=.0048,fq=1.3,lift=.014,r=.00036,fz=.0011)),
 ch('Ram',13,DRK,dict(base='ivory',second='choc',collar=.15,saddle=1.,streak=0.),.12,hs=1.16,rn=1.15,bw=1.24,lg=1.18,nk=1.0,es=1.08,scale=1.10,horn=1.,W=dict(L=.190)),
 ch('Sleeper',14,TAN,dict(base='cream',second='tan',collar=.05,dust=.3),.55,bw=1.12,es=1.18,W=dict(L=.160)),
 ch('Mop',15,(.175,.095,.055),dict(base='gold',second='chestnut',collar=.12),None,bw=1.10,W=dict(L=.215,wa=.0065),forelock=1),
 ch('Curious',16,'lamb4',dict(base='white',second='red',collar=.06,throat=.9,dust=.35),.40,nk=1.04,ml=.90,es=1.22,bw=.98,ear=1.10,scale=.95,W=dict(L=.150)),
 ch('Chubby',17,(.25,.125,.068),dict(base='ivory',second='chestnut',collar=.085),.20,forelock=1,bw=1.36,hs=1.04,ml=.88,lf=.88,W=dict(L=.165)),
 ch('Shy',18,(.060,.036,.027),dict(base='choc',second='dark',collar=.12,dust=.2),None,bw=1.0,es=1.20,scale=.94,W=dict(L=.150)),
 ch('Cheeky',19,'lamb3',dict(base='cream',second='red',collar=.24,rump=.95),.15,ml=.90,es=1.20,ear=1.08,W=dict(L=.150,cu=.45,wa=.0080)),
 ch('Lost one',20,(.135,.105,.090),dict(base='grey',second='dark',collar=.11,roan=.22),.30,bw=.92,hs=1.12,es=1.24,nk=1.0,lf=1.0,scale=.86,W=dict(L=.135)),
 ch('John',1,'lamb',dict(base='ivory',second='chestnut',collar=.105),None,W=dict(n=720000,r=.00015,cl=.56,un=.60,fz=.0034,stray=.10)),
 ch('Peter',21,'lamb2',dict(base='gold',second='choc',collar=.23,streak=.30),.18,hs=1.12,bw=1.20,lg=1.14,rn=1.05,scale=1.04,horn=.42,W=dict(L=.175))]
def recolour(D,colour=1):
    """colours live apart from shape, so a coat can change without regrowing it"""
    c=CAST[D['ci']]; S=Q.Sheep.__new__(Q.Sheep); S.__dict__.update(st=D['st'],H0=D['H0'],A=D['A'],Y=D['Y'],B=D['B'],HS=D['HS'],er=D['er'],ec=D['ec'],en=D['en'],drop=D['drop'],lf=D['lf'],i=5); mk,lg=c['mark'],c['tint']; r=np.random.RandomState(c['seed']); M=D['mesh']
    for k in('head','body'): M[k]=(M[k][0],M[k][1],C.skin(S,M[k][0],colour,mk,lg))
    base=np.array(dict(lamb=(.40,.215,.085),lamb2=(.21,.115,.060),lamb3=(.32,.185,.09),lamb4=(.38,.225,.115))[mk] if isinstance(mk,str) else mk)*.95
    er=[]
    for m in'LR':
        v=M['ear'+m][0]; k=len(v)//2; col=np.repeat((base if colour else np.array([.33,.325,.31]))[None],len(v),0)
        if colour: col[k:]=np.array([.40,.20,.14])*.40+base*.60
        if colour:
            t=np.repeat(np.linspace(0,1,46),23); u=np.tile(np.linspace(-1,1,23),46); sh=(.62+.50*sm(t,.0,.45))*(1-.34*np.abs(u)**4)*(1-.30*sm(t,.80,1.))*(1+.16*C.noise(v[:k]*60.,9)); col[:k]*=sh[:,None]; col[k:]*=(.55+.5*sm(t,.0,.5))[:,None]
        M['ear'+m]=(v,M['ear'+m][1],col); er.append(col)
    X=D['fur'][0]; f=C.skin(S,X[:,0].astype(float),colour,mk,lg); f[-48000:]=np.concatenate([cc[C.cKDTree(M['ear'+m][0]).query(X[a:b,0])[1]] for m,cc,a,b in(('L',er[0],-48000,-24000),('R',er[1],-24000,None))]); D['fur']=(X,(f*(1.22 if colour else 1.)*np.clip(r.normal(1,.20,(len(X),1)),.5,1.6)).astype(np.float32))
    X,_,N,rr=D['wool']; ii,L=D['lock']; D['wool']=(X,C.wcol(S,X.astype(float),ii,dict(C=L),colour,c['wool']).astype(np.float32),N,rr); return D
def horn(S,k):
    """ridged, sweeping back, down and out, the tip turned away"""
    T=np.linspace(0,1,120); out=[]
    for m in(-1,1):
        R=.066*k**.45; a=(T*(1.55 if k>.7 else .62)-.05)*2*np.pi*(.55+.45*k**.3); r=R*(1-.40*T); c=np.array([.012,.027*S.st['hw'],.030]); P=np.stack([c[0]-r*np.sin(a),c[1]+.004+.092*k**.55*T**.85+.052*k*T**2.6,c[2]+r*np.cos(a)-r[0]*1.0-.004],-1); P[:,1]*=m
        t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; u=np.cross(t,[0,m,.0]); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; v=np.cross(t,u); w=(.0235*k**.45)*(1-T)**.55*(1+.075*np.sin(T*2*np.pi*(20*k+6)))*sm(T,-.004,.035)+.0012*sm(T,.0,.03); th=np.arange(22)*2*np.pi/22; tri=1+.10*np.cos(3*th+.6)
        V=P[:,None]+(w[:,None]*tri)[...,None]*(u[:,None]*np.cos(th)[None,:,None]+v[:,None]*np.sin(th)[None,:,None]*.82); from nz import grid_faces; out.append((S.h2w(V.reshape(-1,3)),np.array(grid_faces(120,22,True))))
    return np.concatenate([o[0] for o in out]),np.concatenate([out[0][1],out[1][1]+len(out[0][0])])
def build(ci,colour=1,n=330000,hi=True):
    c=CAST[ci]; fn='/home/claude/flock3/cache/%s_%d_%d.pkl'%(c['name'].replace(' ','_'),colour,n)
    if os.path.exists(fn): return recolour(pickle.load(open(fn,'rb')),colour)
    n=max(n,c['W']['n']); os.makedirs(os.path.dirname(fn),exist_ok=True); Q.STY[5].update(c['st']); C.WS[5].clear(); C.WS[5].update(c['W']); st=Q.STY[5]; S=Q.Sheep(st,.50,0.); S.i=3 if c['forelock'] else 5; C.WS[3]=C.WS[5]
    H,Bo,Fo=S.meshes(.0015 if hi else .0022,.0050); ears=[S.ear(m) for m in(1,-1)]; mk=c['mark']; r=np.random.RandomState(c['seed']); D=dict(ci=ci,name=c['name'],scale=c['scale'],lf=S.lf,drop=S.drop,bw=st['bw'],H0=S.H0,A=S.A,Y=S.Y,B=S.B,HS=S.HS,er=S.er,ec=S.ec,en=S.en,st=dict(st)); M={}
    M['head']=(H[0],H[1],C.skin(S,H[0],colour,mk)); M['body']=(Bo[0],Bo[1],C.skin(S,Bo[0],colour,mk)); M['hoof']=(Fo[0],Fo[1],None)
    base=np.array(dict(lamb=(.40,.215,.085),lamb2=(.21,.115,.060),lamb3=(.32,.185,.09),lamb4=(.38,.225,.115)).get(mk,None) if isinstance(mk,str) else mk)*.95
    for m,(v,f,k) in zip('LR',ears):
        col=np.repeat((base if colour else np.array([.33,.325,.31]))[None],len(v),0); 
        if colour: col[k:]=np.array([.40,.20,.14])*.55+base*.45
        M['ear'+m]=(v,f,col)
    for m,sg in(('L',1),('R',-1)): v,f,Dd=S.eye(sg); M['eye'+m]=(v,f,Dd)
    if c['horn']: v,f=horn(S,c['horn']); M['horn']=(v,f,None)
    D['mesh']=M
    X=C.fur(S,H,Bo,ears,seed=c['seed'],n=(130000,60000,24000)); fc=C.skin(S,X[:,0],colour,mk)*(1.22 if colour else 1.)*np.clip(r.normal(1,.20,(len(X),1)),.5,1.6); D['fur']=(X.astype(np.float32),fc.astype(np.float32))
    g=C.grow(S,Bo,H,c['seed']); X,ii,_=C.strands(S,g,n); wc=np.ones((len(X),3)); D['lock']=(ii.astype(np.int32),g['C']); D['wool']=(X[:,[0,1,3,5,7,9,11,12,13]].astype(np.float32),wc.astype(np.float32),g['Ns'].astype(np.float32),C.WS[5]['r'])
    D['bind']={k:bind(D,v[0]) for k,v in M.items()}; D['bind']['fur']=bind(D,D['fur'][0][:,0]); D['bind']['wool']=bind(D,D['wool'][0][:,0]); earfix(D); D['gt']=int((X[:,:,2]<0).sum()); pickle.dump(D,open(fn,'wb'),4); return recolour(D,colour)
def earfix(D):
    for k in('earL','earR','horn'):
        if k in D['bind']: b=D['bind'][k]; b['t'][:]=1; b['W'][:]=0
    b=D['bind']['fur']; b['t'][-48000:]=1; b['W'][-48000:]=0
# ---------------------------------------------------------------- bones
def joints(D):
    lf,dz,bw=D['lf'],D['drop'],D['bw']; Z=lambda z:z*lf if z<.42 else z-dz; yy=.080*bw**.6; hy=.076*bw**.6; xw=Q.XW
    f=[(.278,.078*bw,Z(.515)),(.205,.084*bw**.8,Z(.428)),(.235,yy,Z(.246)),(.230,yy,Z(.095)),(.262,yy,.012)]; h=[(-.315*xw,.056*bw,Z(.610)),(-.240*xw,.083*bw**.9,Z(.455)),(-.404*xw,hy,Z(.268)),(-.386*xw,hy,Z(.095)),(-.352*xw,hy,.012)]
    J={}
    for s,m in(('L',1),('R',-1)): J['f'+s]=np.array(f)*[1,m,1]; J['h'+s]=np.array(h)*[1,m,1]
    return J
def segd(p,a,b): ab=b-a; t=np.clip((p-a)@ab/(ab@ab),0,1); return np.linalg.norm(p-a-t[:,None]*ab,axis=1),t
def bind(D,p):
    p=np.asarray(p,float); J=joints(D); n=len(p); HS=D['HS']; q=(p-D['H0'])/HS; h=np.stack([q@D['A'],q@D['Y'],q@D['B']],-1); N0=np.array([.215,0,.575-D['drop']]); H0=D['H0']; ax=H0-N0; L=np.linalg.norm(ax); ax=ax/L; t=np.clip((p-N0)@ax/L,0,1); rad=np.linalg.norm(p-N0-((p-N0)@ax)[:,None]*ax,axis=1); t=t*(1-sm(rad,.155,.235))*sm(p[:,0],.10,.24)
    fake=type('o',(),{})(); S=Q.Sheep.__new__(Q.Sheep); S.st=D['st']; S.HS=HS; S.er,S.ec,S.en=D['er'],D['ec'],D['en']; near=np.linalg.norm(h,axis=1)<.40; hn=np.zeros(n)
    if near.any(): sd=np.where(near,0,9.); sd[near]=S.head(h[near],False)/HS; hn=sm(h[:,0],-.050,.012)*(1-sm(sd,.012,.050))
    t=t*(1-hn)+hn; W=np.zeros((n,4)); K=np.zeros((n,4,4)); lf=D['lf']
    for i,k in enumerate(('fL','fR','hL','hR')):
        J_=J[k]; m=1 if k[1]=='L' else -1; ds=[]; 
        for a in range(4): d,_=segd(p,J_[a],J_[a+1]); ds.append(d)
        ds=np.stack(ds,1); side=sm(p[:,1]*m,.004,.050)
        if k[0]=='f': w=(1-sm(p[:,2],.345*lf,.475*lf))*side*(1-sm(ds.min(1),.050,.088))*(p[:,0]>.0); w=np.where((p[:,2]<.30*lf)&(p[:,0]>0)&(p[:,1]*m>0),1.,w)
        else: w=(1-sm(p[:,2],.37*lf,.60))*side*(1-sm(ds.min(1),.080,.150))*(p[:,0]<.0)*(1-sm(-p[:,0],.385,.44)*sm(p[:,2],.30,.36)); w=np.where((p[:,2]<.27*lf)&(p[:,0]<0)&(p[:,1]*m>0),1.,w)
        W[:,i]=w; s_=np.array([.030,.018,.010,.010]); e=np.exp(-(ds/s_[None])**1.0*1.0); e=np.exp(-(ds-ds.min(1)[:,None])/np.array([.016,.010,.0055,.0055])); K[:,i]=e/e.sum(1)[:,None]
    return dict(t=t.astype(np.float32),W=W.astype(np.float32),K=K.astype(np.float32))
def ry(a): c,s=np.cos(a),np.sin(a); z=0*a; o=z+1; return np.stack([np.stack([c,z,-s],-1),np.stack([z,o,z],-1),np.stack([s,z,c],-1)],-2)      # + lifts the nose
def rz(a): c,s=np.cos(a),np.sin(a); z=0*a; o=z+1; return np.stack([np.stack([c,-s,z],-1),np.stack([s,c,z],-1),np.stack([z,z,o],-1)],-2)
def rx(a): c,s=np.cos(a),np.sin(a); z=0*a; o=z+1; return np.stack([np.stack([o,z,z],-1),np.stack([z,c,-s],-1),np.stack([z,s,c],-1)],-2)
STAND=dict(z=0.,x=0.,pitch=0.,roll=0.,neck=0.,nyaw=0.,head=0.,hyaw=0.,hroll=0.,tail=0.,legs={},plant=1)
class Pose:
    """pose -> where every bound point goes"""
    def __init__(s,D,**k):
        s.D=D; p=dict(STAND,**{a:b for a,b in k.items() if a!='chin'}); s.p=p; J=joints(D); s.J0=J; c=np.array([-.05,0,.50-D['drop']]); s.c=c; s.R=ry(np.array(p['pitch']))@rx(np.array(p['roll'])); s.T=c+np.array([p['x'],0,p['z']]); s.tr=lambda q:(q-c)@s.R.T+s.T
        N0=np.array([.215,0,.575-D['drop']]); H0=D['H0']; n=48; u=np.linspace(0,1,n+1); an=p['neck']*(.45*sm(u,0,.45)+.55*sm(u,.25,1.)); yw=p['nyaw']*sm(u,0,1.); ax=(H0-N0)/n; RR=rz(yw)@ry(an); X=np.zeros((n+1,3)); X[0]=N0; X[1:]=N0+np.cumsum((RR[:-1]+RR[1:])@ax/2,0); s.u,s.an,s.yw,s.X,s.N0,s.H0=u,an,yw,X,N0,H0; Rh=rz(np.array(p['nyaw']))@ry(np.array(p['neck'])); s.Rh=Rh@rz(np.array(p['hyaw']))@ry(np.array(p['head']))@rx(np.array(p['hroll'])); s.Xh=X[-1]; s.leg={}
        for k_ in J:
            j=J[k_]; w=s.tr(j); sp=0.; L=[np.linalg.norm(j[a+1]-j[a]) for a in range(4)]; an0=[np.arctan2(j[a+1][2]-j[a][2],j[a+1][0]-j[a][0]) for a in range(4)]; g=p['legs'].get(k_); m=1 if k_[1]=='L' else -1
            if g is None: g=dict(foot=(0.,0.,0.)) if p['plant'] else dict(ang=an0)
            if 'ang' in g:
                a=list(an0); 
                for q_,v in enumerate(g['ang']): a[q_]=v if v is not None else an0[q_]+p['pitch']
                sp=g.get('splay',0.); P=[w[0]]
                for q_ in range(4): d=np.array([np.cos(a[q_]),0,np.sin(a[q_])]); lat=np.array([0,np.sin(sp)*m,0]); hv=np.array([d[0]*np.cos(sp*.9)+0,d[0]*0+abs(np.cos(sp)*0)+np.sin(sp)*m*(.9 if q_ in(0,1,2) else .3),d[2]]); hv=hv/np.linalg.norm(hv); P.append(P[-1]+hv*L[q_])
                P=np.array(P); P[1:,2]=np.maximum(P[1:,2],[.045,.020,.017,.012])
            else: P=s.ik(k_,j,w,L,an0,np.array(g['foot'],float),g.get('lift',0.),g.get('toe',0.))
            s.leg[k_]=(j,P)
        if p.get('mix'):                         # legs part way to another pose, bones keeping their length
            q2,w2=p['mix']; o=Pose(D,**q2)
            for k_ in J:
                j,Pa=s.leg[k_]; Pb=o.leg[k_][1]; P=[Pa[0]*(1-w2)+Pb[0]*w2]; L=[np.linalg.norm(j[a+1]-j[a]) for a in range(4)]
                for a in range(4): d=(Pa[a+1]-Pa[a])*(1-w2)+(Pb[a+1]-Pb[a])*w2; P.append(P[-1]+d/np.linalg.norm(d)*L[a])
                P=np.array(P); P[1:,2]=np.maximum(P[1:,2],[.045,.020,.017,.012]); s.leg[k_]=(j,P)
    def ik(s,k,j,w,L,an0,off,lift,toe):
        F=j[3]+off; F=F+np.array([0,0,lift]); d0=j[3]-j[0]; d1=F-w[0]; da=np.arctan2(d1[2],d1[0])-np.arctan2(d0[2],d0[0]); f=k[0]=='f'; a0=an0[0]+da*(.35 if f else .55)+(.0 if f else .0); P0=w[0]; dy=(F[1]-w[0][1]); st=np.array([0,dy*.45,0]); P1=P0+L[0]*np.array([np.cos(a0),0,np.sin(a0)]); P1[1]=w[1][1]; v=F-P1; d=np.linalg.norm(v); a_,b_=L[1],L[2]; d=min(d,(a_+b_)*.9995); vd=v/np.linalg.norm(v); F=P1+vd*d; x=(a_**2-b_**2+d**2)/(2*d); h=np.sqrt(max(a_**2-x**2,0)); X_=np.array([1.,0,0]); pr=X_-(X_@vd)*vd; pr/=np.linalg.norm(pr); P2=P1+vd*x+pr*h*(1 if f else -1); at=an0[3]-toe; P4=F+L[3]*np.array([np.cos(at),0,np.sin(at)]); return np.array([P0,P1,P2,F,P4])
    def __call__(s,p,b):
        p=np.asarray(p,float); t=b['t'].astype(float); i=np.clip(t*48,0,47.999); a=i.astype(int); f=(i-a)[:,None]; X=s.X[a]*(1-f)+s.X[a+1]*f; an=np.interp(t,s.u,s.an); yw=np.interp(t,s.u,s.yw); R=rz(yw)@ry(an); rest=s.N0+t[:,None]*(s.H0-s.N0); q=X+np.einsum('nij,nj->ni',R,p-rest); hd=sm(t,.86,1.)
        if (hd>0).any(): m=hd>0; qh=s.Xh+(p[m]-s.H0)@s.Rh.T; q[m]=q[m]*(1-hd[m][:,None])+qh*hd[m][:,None]
        tl=s.p['tail']
        q=s.tr(q)
        for l,k in enumerate(('fL','fR','hL','hR')):
            w=b['W'][:,l].astype(float); m=w>1e-3
            if not m.any(): continue
            j,P=s.leg[k]; o=np.zeros((m.sum(),3))
            for g in range(4):
                def fr(a,b): d=b-a; d=d/np.linalg.norm(d); y=np.array([0,1.,0]); y=y-(y@d)*d; y/=np.linalg.norm(y); return np.stack([d,y,np.cross(d,y)],1)
                Rr=fr(P[g],P[g+1])@fr(j[g],j[g+1]).T; o+=b['K'][m,l,g][:,None]*(P[g]+(p[m]-j[g])@Rr.T)
            q[m]=q[m]*(1-w[m][:,None])+o*w[m][:,None]
        return q
    def frames(s,p,b,e=.002):
        o=s(p,b); A=np.stack([s(p+np.eye(3)[k]*e,b)-o for k in range(3)],-1)/e; x=A[...,0]; x/=np.linalg.norm(x,axis=1)[:,None]+1e-9; y=A[...,1]-(A[...,1]*x).sum(1)[:,None]*x; y/=np.linalg.norm(y,axis=1)[:,None]+1e-9; return o,np.stack([x,y,np.cross(x,y)],-1)
    def wool(s,X,N,b,ground=None,wind=0.,t=0.):
        """locks ride the skin but hang from it: down is always down"""
        r=X[:,0].astype(float); o,R=s.frames(r,b); D=X.astype(float)-r[:,None]; N=N.astype(float); n1=np.einsum('nij,nj->ni',R,N); z=np.array([0,0,1.]); g0=-z+N[:,2:3]*N; g1=-z+n1[:,2:3]*n1; l0,l1=np.linalg.norm(g0,axis=1),np.linalg.norm(g1,axis=1); w=sm(l0,.10,.45)*sm(l1,.10,.45); g0/=l0[:,None]+1e-9; g1/=l1[:,None]+1e-9; E0=np.stack([N,g0,np.cross(N,g0)],-1); E1=np.stack([n1,g1,np.cross(n1,g1)],-1); Rg=E1@np.swapaxes(E0,1,2); Dr=np.einsum('nij,nkj->nki',R,D); Dg=np.einsum('nij,nkj->nki',Rg,D); Y=o[:,None]+Dr*(1-w[:,None,None])+Dg*w[:,None,None]
        dn=Y-o[:,None]; al=np.einsum('nkj,nj->nk',dn,g1); Y=Y+(np.maximum(-al,0)*2*sm(l1,.12,.45)[:,None])[...,None]*g1[:,None]
        flip=sm(-n1[:,2],.1,.7)*sm(N[:,2],-.3,.2)
        Y[...,2]-=(flip*.02)[:,None]*np.linspace(0,1,X.shape[1])[None]
        wn=s.p.get('wind',0.)
        if wn:                                   # the breeze walks through the fleece
            t=s.p.get('t',0.); e=np.linspace(0,1,X.shape[1])[None]**1.5; g_=.5+.8*C.noise(o*np.array([3.,3.,3.])+[t*.9,0,0],61)+.4*C.noise(o*11.+[0,t*1.7,0],62); a_=(wn*np.clip(g_,0,1.6))[:,None]*e*np.linalg.norm(Y[:,-1]-Y[:,0],axis=1)[:,None]; wd=s.p.get('wdir',(-.6,.6)); Y[...,0]+=a_*wd[0]; Y[...,1]+=a_*wd[1]
        if ground is not None: Y=lay(Y,ground)
        return Y
def lay(Y,ground,out=.7):
    """what would sink into the ground spreads along it"""
    G=ground(Y[...,0],Y[...,1]); e=np.maximum(G+.006-Y[...,2],0); c=np.array([Y[:,0,0].mean(),0.]); d=np.sign(Y[:,:1,1]+1e-6); Y[...,1]+=d*e*out; Y[...,2]=np.maximum(Y[...,2],G+.004+.35*np.minimum(e,.02)*np.abs(np.sin(Y[:,:1,0]*431.))); return Y
