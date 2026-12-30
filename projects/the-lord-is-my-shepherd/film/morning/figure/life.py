"""More growing on the open slope to his right: grass, thorn, thistle, lace, poppies in drifts, low bushes, an oak"""
import bpy,numpy as np,mathutils
from nz import noise
def grow(sc,ground,seed=21):
    r=np.random.RandomState(seed); M={}
    for o in bpy.data.objects:
        n=o.name.split('.')[0]
        if n in('burnet','tussock','thistle','umbel','anemone','daisy','mastic','oak','outcrop') and o.type=='MESH': M.setdefault(n,set()).add(o.data.name)
    print('life from',{k:len(v) for k,v in M.items()},flush=True); tot=0
    def put(n,x,y,s,tilt=.10,sink=.01):
        nonlocal tot; L=sorted(M[n])
        for a,b,c in zip(x,y,s):
            o=bpy.data.objects.new('hill_'+n,bpy.data.meshes[L[r.randint(len(L))]]); o.location=(a,b,float(ground(a,b))-sink*c); o.scale=(c,)*3; o.rotation_euler=(r.normal(0,tilt),r.normal(0,tilt),r.uniform(0,6.28)); sc.collection.objects.link(o); tot+=1
    def region(n,pw=1.):                         # denser near, thinning as it falls away
        k=n*6; x=r.uniform(-27,-1.8,k); y=-9-37*r.uniform(size=k)**pw; ok=((x<-3.4-.10*(y+16))|(y<-17.5))&(x>-.62*(-y)-6); return x[ok][:n*2],y[ok][:n*2]
    def drift(n,cl,sd,thr,pw=1.):
        x,y=region(n*3,pw); k=noise(np.stack([x,y],-1)/cl,sd)+r.normal(0,.12,len(x))>thr; return x[k][:n],y[k][:n]
    for n,q,cl,sd,thr,s0,s1,pw in(('burnet',300,3.,5,.05,.9,2.1,1.),('tussock',520,2.2,6,.0,.9,1.9,1.),('thistle',150,2.,7,.1,.9,1.5,1.3),('umbel',230,2.4,8,.08,1.,1.7,1.2),('anemone',900,2.6,9,.16,1.3,2.1,1.2),('daisy',700,2.2,10,.14,1.3,2.0,1.2),('outcrop',26,3.,11,.1,.25,.8,1.)):
        x,y=drift(q,cl,sd,thr,pw); put(n,x,y,r.uniform(s0,s1,len(x)))
    x,y=drift(46,4.5,12,.10,.8); k=y<-14; x,y=x[k],y[k]; put('mastic',x,y,np.clip(r.gamma(3.,.13,len(x)),.16,.75),.05,.05)
    put('oak',np.array([-13.2]),np.array([-24.5]),np.array([1.5]),.03,.05); print('life',tot,flush=True)
