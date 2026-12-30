"""Wind on hair: every strand keeps its length and leans over by degrees, neighbours together, tips most."""
import numpy as np, sys, hair as R
sys.path.append("/home/claude/world"); from nz import noise
n1=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def blow(P,wind,power=1.,t=0.,own=None,seed=3,free=(.02,.20),top=.62):
    """P (n,k,3). power 0..1. All hairs of a lock lean alike, so waves and locks survive; a few stray."""
    P=np.asarray(P,np.float32); n,k,_=P.shape; D=np.diff(P,axis=1); L=np.linalg.norm(D,axis=2); s=np.cumsum(L,1); w=np.array(wind,float); w/=np.linalg.norm(w); rs=np.random.RandomState(seed)
    if own is None: own=np.arange(n)
    m=own.max()+1; cnt=np.maximum(np.bincount(own,minlength=m),1); r=np.stack([np.bincount(own,P[:,0,i],m)/cnt for i in range(3)],-1)
    q=r*22; g=noise(q*.35+[t*.55,0,0],seed+5); a=noise(q+[t*.8,0,0],seed); b=noise(q*.8+[0,t*.7,5],seed+1); lk=rs.uniform(-.30,.30,m)
    amt=np.clip(power*(.95+.55*g+.55*a+lk),.12,1.)[own]*(1+rs.normal(0,.05,n)); stray=rs.uniform(size=n)<.05; amt=np.where(stray,amt*1.35,amt); up=np.array([0,0,1.]); side=np.cross(w,up); side/=np.linalg.norm(side)
    ph=rs.uniform(0,6.28,m)[own]; W=n1(w+side*(.50*b+rs.normal(0,.12,m))[own][:,None]+up*(.05+.40*a+rs.normal(0,.12,m))[own][:,None]+stray[:,None]*rs.normal(0,.12,(n,3)))
    e=np.clip((s-free[0])/(free[1]-free[0]),0,1); e=e*e*(3-2*e); A=np.clip(amt[:,None]*e*top,0,.86); fl=np.sin(s*24-t*6.5+ph[:,None])*A*.34
    d=n1(D); dn=n1(d*(1-A)[...,None]+W[:,None]*A[...,None]+(side*.5+up*.6)*fl[...,None])
    return np.concatenate([P[:,:1],P[:,:1]+np.cumsum(dn*L[...,None],1)],1).astype(np.float32)
def clear(P,V,F,gap=.0015,reach=.05,outward=None):
    """pushes strands back outside a surface"""
    S=R.Skin(V,F); C=V.mean(0)
    if ((S.N*(V-C)).sum()<0): S.N=-S.N
    x=P.reshape(-1,3)
    for a in range(0,len(x),1500000): sd,N,far=S.dist(x[a:a+1500000]); x[a:a+1500000]+=(N*(np.maximum(gap-sd,0)*(far<reach))[:,None]).astype(np.float32)
    return x.reshape(P.shape)
