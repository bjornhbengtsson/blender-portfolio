import numpy as np, man, pose
from scipy.spatial import ConvexHull
def table(V,d=None):
    import flesh; q,_=flesh.apply(V,0*flesh.fine(V)[0][:,0] if d is None else d); r=pose.Rig(V); h=r.head; o={}
    def g(a,b,u,rad): ax=b-a; L=np.linalg.norm(ax); ax=ax/L; d=q-a; s=d@ax; rr=d-s[:,None]*ax; m=(np.abs(s-u*L)<.006)&(np.linalg.norm(rr,axis=1)<rad); e1=np.cross(ax,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); p=np.c_[rr[m]@e1,rr[m]@e2]; return ConvexHull(p).area*100
    e,w=h['lowerarm01.L'],h['wrist.L']; s=h['upperarm01.L']; k,a=h['lowerleg01.L'],h['foot.L']; hip=h['upperleg01.L']
    o['upper arm']=g(s,e,.55,.09); o['forearm']=max(g(e,w,u,.08) for u in (.1,.15,.2,.25,.3,.35)); o['wrist']=min(g(e,w,u,.06) for u in (.85,.9,.95)); up=np.array([0,0,1.]); 
    def ring(z,x): m=(np.abs(q[:,2]-z)<.008)&(np.abs(q[:,0])<x); return ConvexHull(q[m][:,:2]).area*100
    o['chest']=ring(1.31,.19); o['waist']=min(ring(z,.22) for z in np.arange(1.05,1.21,.02)); o['belt@1.01']=ring(1.052,.25); o['neck']=min(ring(z,.09) for z in np.arange(1.53,1.60,.01)); o['thigh']=g(hip,k,.22,.13); o['calf']=max(g(k,a,u,.09) for u in (.2,.25,.3,.35)); o['ankle']=min(g(k,a,u,.07) for u in (.75,.8,.85,.9)); return {k:round(float(v),1) for k,v in o.items()}
