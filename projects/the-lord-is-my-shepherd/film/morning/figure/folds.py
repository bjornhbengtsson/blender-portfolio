"""Hand-sculpted long folds down the back of the mantle, fanning from the left shoulder down to his right, as in the painting. Then the woven letters, fringe and tzitzit."""
import numpy as np, head as H
from scipy.ndimage import map_coordinates, gaussian_filter
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
VERSE="מלך המלכים ואדני האדנים"      # King of kings and Lord of lords, Revelation 19:16
def grid(w): nx,nv=int(w["nx"]),int(w["nv"]); return w["V"].reshape(nv,nx,3).astype(float),nx,nv
def normals(G):
    a=np.gradient(G,axis=1); b=np.gradient(G,axis=0); n=np.cross(b,a); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; c=G.reshape(-1,3).mean(0); mid=n[:, n.shape[1]//2-20:n.shape[1]//2+20]; return n if mid[...,1].mean()>0 else -n
def sculpt(w,under=None):
    G,nx,nv=grid(w)
    for k_ in range(6): G[k_]=G[k_]*(k_/6)+np.stack([gaussian_filter(G[k_][:,q_],3.5) for q_ in range(3)],-1)*(1-k_/6)
    sv=np.linspace(-1.33,1.33,nx); wn=1-sm(np.abs(sv),.16,.30); R=8; base=G[R].copy(); base=np.stack([gaussian_filter(base[:,k],3) for k in range(3)],-1)      # the collar: one soft roll at the nape
    for i in range(R): t=(R-i)/R; new=base+np.array([0,-.030*t-.012*t*t,.040*t-.016*t*t]); G[i]=G[i]*(1-wn[:,None])+new*wn[:,None]
    for _ in range(3): G[1:-1,1:-1]=G[1:-1,1:-1]*.6+.1*(G[:-2,1:-1]+G[2:,1:-1]+G[1:-1,:-2]+G[1:-1,2:])
    N=normals(G); N=np.stack([gaussian_filter(N[...,k],2) for k in range(3)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); s=np.linspace(-1.33,1.33,nx)[None]; v=np.linspace(0,1,nv)[:,None]; d=np.zeros((nv,nx))
    for s0,dr,A,w0,w1,v0,v1 in ((.44,-.16,.020,.020,.036,.05,1.),(.33,-.22,.028,.022,.044,.02,1.),(.21,-.25,.024,.018,.036,.10,1.),(.12,-.27,.034,.022,.050,.03,1.),(-.02,-.24,.022,.018,.036,.16,1.),(-.12,-.24,.032,.022,.048,.02,1.),(-.25,-.20,.026,.020,.040,.08,1.),(-.37,-.16,.028,.020,.040,.03,1.)):
        c=s0+dr*v+.012*np.sin(v*5+s0*20); W=w0+(w1-w0)*v; c=c-.13*v; x=(s-c)/W; r=np.where(x>0,np.exp(-np.abs(x)**1.5*1.6),np.exp(-np.abs(x)**1.3*.75)); d+=A*(.85+.15*sm(v,.0,.55))*sm(v,v0,v0+.16)*r
    d*=1.65*sm(N[...,1],.05,.5)
    d*=1-1.0*sm(v,.60,.84)*np.exp(-((s+.02)/.34)**4)      # quieter where the title is woven
    # his right chest panel: soft folds from the shoulder down toward the forearm, and a turned edge
    for v0,A,w0,sl in ((.075,.020,.026,.10),(.165,.026,.034,.20),(.265,.022,.034,.28),(.365,.018,.034,.34)):
        for sd_ in (-1,1): t_=sd_*s; c=v0+sl*(t_-.30)+.012*np.sin(t_*11+v0*30); x=(v-c)/(w0*(.75+.8*np.clip(t_-.15,0,.6))); d+=A*(1. if sd_<0 else .7)*sm(t_,.15,.32)*(1-sm(t_,.62,.84))*np.where(x>0,np.exp(-np.abs(x)**1.4*1.5),np.exp(-np.abs(x)**1.3*.8))*(1-sm(N[...,1],.35,.70))
    for s0,A,w0 in ((-.355,.011,.022),(-.435,.016,.026),(-.520,.014,.024),(-.600,.012,.024)):      # and diagonals that break the edge of the chest panel
        c=s0-.55*v; x=(s-c)/(w0*(1+.8*v)); d+=A*(1-sm(v,.16,.40))*np.where(x>0,np.exp(-np.abs(x)**1.5*1.4),np.exp(-np.abs(x)**1.3*.8))*(1-sm(N[...,1],.35,.70))
    kk=np.arange(nv)[:,None]; d+=.0085*np.exp(-((kk-1.2)/1.5)**2)*sm(np.abs(s),.30,.40); G=G+N*gaussian_filter(d,.6)[...,None]
    # the cloth lies open where the title is woven
    from scipy.ndimage import gaussian_filter1d as g1; e_=G[-3]; bk=sm(e_[:,1],np.percentile(e_[:,1],35),np.percentile(e_[:,1],55)); ws=g1(((e_[:,0]>-.33)&(e_[:,0]<.16)).astype(float)*(bk>.3),3)[None,:,None]*sm(v,.66,.84)[...,None]
    for sg_ in (11,7): G=G*(1-ws)+np.stack([g1(G[...,k],sg_,axis=1) for k in range(3)],-1)*ws
    if under is not None:      # the collar settles onto the neck and shoulders
        from scipy.spatial import cKDTree
        U,NU=under; T=cKDTree(U); R=15; sg=(1-sm(np.abs(s),.25,.36))[0]; P=G[:R].reshape(-1,3); dd,ii=T.query(P,k=8); wt=np.exp(-(dd/.02)**2)+1e-6; wt/=wt.sum(1,keepdims=True); q=(U[ii]*wt[...,None]).sum(1); n_=(NU[ii]*wt[...,None]).sum(1); n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-9; h_=((P-q)*n_).sum(1); row=np.repeat(np.arange(R),nx); wr=(1-sm(row/(R-1.),.25,1.))*np.tile(sg,R); want=.0065+.0045*np.sin(np.tile(s[0],R)*46)**2*(row/R); P=P-n_*(np.maximum(h_-want,0)*wr)[:,None]; G[:R]=P.reshape(R,nx,3)
        for _ in range(3): G[:R,1:-1]=G[:R,1:-1]*.6+.2*(G[:R,:-2]+G[:R,2:])
    lo_=G[...,2]<.52; G[...,2]=np.where(lo_,.52-(.52-G[...,2])*.62,G[...,2])      # the low corner clears the hem of the tunic
    w=dict(w); w["V"]=G.reshape(-1,3); return w
def sample(G,N,i,j): f=lambda A:np.stack([map_coordinates(A[...,k],[i,j],order=3,mode="nearest") for k in range(3)],-1); return f(G),f(N)
def letters(w,base=.0050,band=.064,ref=None):
    """A woven band above the hem with the title once, at the centre of the back, in the scribal hand of scribe.py."""
    import scribe
    G,nx,nv=grid(w); N=normals(G); G0=G if ref is None else grid(ref)[0]; A=gaussian_filter(scribe.write(VERSE,h=60),1.0); A=A[int(.12*60):int(2.55*60)]; sc=A.shape[0]/(band*.86)
    nu,nh=3400,70; u=np.linspace(0,1,nu)[None]; h=np.linspace(0,1,nh)[:,None]; dv=np.linalg.norm(np.diff(G0,axis=0),axis=-1).mean(0); up=(.016+band*(1-h))/np.interp(u[0]*(nx-1),np.arange(nx),dv)[None]; j=np.broadcast_to((1-u)*(nx-1),(nh,nu)); i=nv-1-up; P,M=sample(G,N,i,j)
    edge=G0[-4]; Lr=np.r_[0,np.cumsum(np.linalg.norm(np.diff(edge,axis=0),axis=1))]; bk=edge[:,1]>np.percentile(edge[:,1],45); j0=np.argmin(np.where(bk,np.abs(edge[:,0]-float(__import__('os').environ.get('HEMX','-.088'))),9)); along=np.interp((1-u)*(nx-1),np.arange(nx),Lr); xx=(Lr[j0]-along)*sc+A.shape[1]/2; _e=__import__('os').environ; ys=1.02*float(_e.get('HEMH','1')); sc=sc*1.14*float(_e.get('HEMS','1')); xx=(Lr[j0]-along)*sc+A.shape[1]/2; yy=((h-.5)*ys+.5-.07)/.86*A.shape[0]; rel=map_coordinates(A,[np.broadcast_to(yy,(nh,nu)),np.broadcast_to(xx,(nh,nu))],order=1,cval=0,mode="constant"); bar=np.exp(-((h-.03)/.016)**2)+np.exp(-((h-.97)/.016)**2); H_=-.0017+.0042*float(_e.get('HEMR','1'))*np.clip(rel*1.1,0,1)+.0030*bar
    ref is None and print("phrase",round(A.shape[1]/sc,2),"m"); P=P+M*(base+H_)[...,None]; q=np.arange(nh*nu).reshape(nh,nu); return P.reshape(-1,3),np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4)
def fringe(w,seed=4,wind=(-.16,.02)):
    G,nx,nv=grid(w); rs=np.random.RandomState(seed); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[-1],axis=0),axis=1))]; pos=np.arange(.01,L[-1]-.005,.0085); out=[]; t=np.linspace(0,1,12)[:,None]
    for x in pos:
        j=np.interp(x,L,np.arange(nx)); p=np.array([np.interp(j,np.arange(nx),G[-1,:,k]) for k in range(3)]); ln=.040*rs.uniform(.8,1.15)
        for q in range(5): sp=np.array([rs.normal(0,.0016),rs.normal(0,.0016),0]); out.append(p+sp*.4+sp*t*1.6+np.array([wind[0],wind[1],-1.])*ln*rs.uniform(.85,1.05)*t+np.array([.0010*np.sin(9),0,0])*np.sin(t*6+rs.uniform(0,6)))
    return np.array(out)
def tzitzit(w,L=.105,wind=(-.10,.0)):
    """On each corner: five wrapped turns and knots, then eight loose cords."""
    G,nx,nv=grid(w); o=[]; k=48; u=np.linspace(0,1,k); rs=np.random.RandomState(9)
    for i,j in ((2,2),(2,nx-3),(nv-3,2),(nv-3,nx-3)):
        p=G[i,j]
        for c in range(8):
            a=c*np.pi/4; kn=sum(np.exp(-((u-x)/.016)**2) for x in (.06,.17,.28,.39)); r=.0021+.0026*kn+.0095*sm(u,.42,1.)*rs.uniform(.6,1.3); tw=a+u*22*(1-sm(u,.36,.46)); o.append(np.stack([p[0]+r*np.cos(tw)+wind[0]*L*u*u+.002*np.sin(u*9+c)*sm(u,.45,.9),p[1]+r*np.sin(tw)+wind[1]*L*u*u,np.maximum(p[2]+.004-L*u*(1+.05*rs.normal()*sm(u,.5,1)),.004)],-1))
    return np.array(o)
