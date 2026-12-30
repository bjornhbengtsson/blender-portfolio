"""One old bare tree on the far ridge. A trunk and two boughs: from here, for a moment, something else."""
import numpy as np, bpy
def crest(ground,cam,az,lo=130.,hi=900.):
    P=cam[0]; d=np.geomspace(20,2500,900); X=P[0]-d*np.sin(az); Y=P[1]-d*np.cos(az); e=(ground(X,Y)-P[2])/d; m=(d>lo)&(d<hi); vis=e>=np.maximum.accumulate(e)-1e-9; pk=[i for i in range(2,len(d)-2) if m[i] and vis[i] and e[i]>=e[i-1] and e[i]>=e[i+1]]; return [(d[i],np.degrees(e[i]),X[i],Y[i],float(ground(X[i],Y[i]))) for i in pk]
def limb(P,R,k=9):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; a=np.cross(T,[0.,1.,.1]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(T,a); th=np.arange(k)*2*np.pi/k; V=P[:,None]+np.asarray(R)[:,None,None]*(np.cos(th)[None,:,None]*a[:,None]+np.sin(th)[None,:,None]*b[:,None]); n=len(P); i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing='ij'); j1=(j+1)%k; return V.reshape(-1,3),np.stack([i*k+j,i*k+j1,(i+1)*k+j1,(i+1)*k+j],-1).reshape(-1,4)
def build(h,mat):
    r=np.random.RandomState(11); L=[]; t=np.linspace(0,1,24)
    def wob(a): k=r.normal(0,1,5); return a*np.interp(t,np.linspace(0,1,5),k-k[0])*t**.5
    tr=np.stack([.050*np.sin(t*3.1)-.018*np.sin(t*7.5)+.015*t,0*t,t*.93],-1); L.append((tr,.052*(1-t*.80)+.050*np.exp(-t/.05)))
    def bough(q,ang,ln,cv,r0,depth):
        a=ang+cv*t; st=np.stack([np.cos(a),0*t,np.sin(a)],-1)*ln/24; P=q+np.cumsum(st,0)-st[0]; P[:,0]+=wob(.03*ln); P[:,2]+=wob(.05*ln); L.append((P,r0*(1-t*.72)))
        if depth:
            n=4 if depth==2 else 2
            for u in np.linspace(.42,.98,n)+r.normal(0,.04,n): u=min(u,1); m=int(u*23); sg=r.choice([-1,1],p=[.3,.7]); bough(P[m],a[m]+(sg if np.cos(a[m])>0 else -sg)*r.uniform(.45,.95),ln*r.uniform(.24,.42),r.uniform(-.2,.6)*(1 if np.cos(a[m])>0 else -1),r0*(1-u*.7)*.62,depth-1)
    c=lambda u:tr[int(u*23)]
    bough(c(.64),.02,.36,.42,.034,2); bough(c(.70),np.pi-.10,.31,-.34,.030,2)              # the two that matter, not quite level, not quite opposite
    bough(c(.88),1.05,.17,.3,.018,1); bough(c(.93),2.15,.15,-.2,.016,1); bough(c(.99),1.5,.12,.2,.014,1); bough(c(.42),2.5,.10,-.3,.012,0)
    V,F,k=[],[],0
    for P,R in L: v,f=limb(P,R); V.append(v); F.append(f+k); k+=len(v)
    V=np.concatenate(V)*h; me=bpy.data.meshes.new('lone'); me.from_pydata(V.tolist(),[],np.concatenate(F).tolist()); me.materials.append(mat); o=bpy.data.objects.new('lone',me); bpy.context.scene.collection.objects.link(o); return o
def plant(ground,camE,cam2,N,sc,da=.092,size=.031):
    """on the skyline, between him and the sun"""
    P,A=camE[0],camE[1]; a=np.arctan2(-(A[0]-P[0]),-(A[1]-P[1]))+da; d=np.geomspace(300,6000,1500); X=P[0]-d*np.sin(a); Y=P[1]-d*np.cos(a); e=(ground(X,Y)-P[2])/d; i=int(np.argmax(e)); h=d[i]*size
    m=bpy.data.materials.new('lone'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); q=t.nodes.new('ShaderNodeEmission'); q.inputs[0].default_value=(.34,.115,.026,1); o_=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(q.outputs[0],o_.inputs[0])
    o=build(h,m); o.location=(X[i],Y[i],float(ground(X[i],Y[i]))-.03*h); o.rotation_euler=(0,0,-a+.30); print('lone tree at %.0f m, el %.2f'%(d[i],np.degrees(e[i])),flush=True); return o
