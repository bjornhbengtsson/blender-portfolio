"""How the flock gets up and follows him: each sheep heads for its place behind him, giving room to the others, to him, to the rocks and to the camera"""
import numpy as np, board2_sets as B2
from scipy.optimize import linear_sum_assignment
S=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
class Flock:
    def __init__(s,HX,Y0,hy,TE):
        s.HX,s.Y0,s.hy,s.TE=HX,Y0,hy,TE; R=[list(q[:4]) for q in B2.REST]; P=[(q[1],q[2]) for q in R]; r=np.random.RandomState(8); k=0
        while len(P)<58:
            k+=1; d=2.2+(5.0 if len(P)<36 else 7.5)*r.uniform()**1.1; a=r.uniform(-1.0,1.15) if len(P)<36 else r.uniform(np.pi-1.0,np.pi+1.0); x,y=-np.sin(a)*d,-np.cos(a)*d
            if len(P)>=36: y+=1.6
            if (y<0 and abs(x)<.80) or (y>0 and abs(x-.35)<.95) or min(np.hypot(x-p[0],y-p[1]) for p in P)<1.0: continue
            if x>1.9 and y<-1.2: continue
            P.append((x,y)); R.append([None,x,y,r.normal(0,1.5)])
        pool=[6,0,4,11,8,3,2,5,7,9]; s.who=[]
        for i,q in enumerate(R): s.who.append(q[0] if q[0] is not None else pool[(i*7+i//10)%10])
        s.n=len(R); s.P0=np.array([[q[1]+HX,q[2]+Y0] for q in R]); s.A0=np.array([q[3] for q in R],float)
        # places in the walk, about him: a loose river behind, widening
        W2=[(q[1]*.95,q[2]+.35) for q in B2.WALK]; T=list(W2); r=np.random.RandomState(4)
        while len(T)<s.n:
            y=r.uniform(.6,7.6); w=.9+.30*y; x=r.normal(.25*np.sin(y*.55),w*.72)
            if min(np.hypot(x-p[0],y-p[1]) for p in T+[(0,0),(0,-.8)])<.80: continue
            T.append((x,y))
        T=np.array(T); s.T=np.zeros((s.n,2)); s.T[0]=(1.0,.62); s.T[1]=(-.80,.80); E=s.P0-[HX,Y0]; ye=hy(TE)-Y0; C=np.linalg.norm(E[2:,None]-(T[None,2:]+[0,ye]),axis=2)+2.5*np.abs(E[2:,None,0]-T[None,2:,0]); i,j=linear_sum_assignment(C); s.T[2+i]=T[2+j]
        d=np.linalg.norm(E,axis=1); r=np.random.RandomState(9); s.tw=12.0+.20*d+r.uniform(0,.7,s.n); s.tw[0],s.tw[1]=11.7,12.0; s.tu=s.tw+1.1+.10*d+r.uniform(0,.8,s.n); s.tu[1]=14.2; s.tu[0]=13.6; s.tg=s.tu+2.0; s.X=None
    def simulate(s,cam,rocks):
        n=s.n; dt=1/24.; X=s.P0.copy(); V=np.zeros((n,2)); Y=s.A0.copy(); D=np.zeros(n); r=np.random.RandomState(1); D0=r.uniform(0,1,n); XX,YY,DD,SS=[],[],[],[]; rk=np.array(rocks).reshape(-1,3)
        for f,c in enumerate(cam):
            t=f*dt; h=np.array([s.HX,s.hy(t)]); hv=np.array([0,(s.hy(t+.2)-s.hy(t))/.2]); go=S((t-s.tg)/.8); tgt=h+s.T; e=tgt-X; des=hv+e*.45; des[:,1]=np.minimum(des[:,1],.0); sp=np.linalg.norm(des,axis=1)+1e-6; vm=1.12; des*=np.minimum(1,vm/sp)[:,None]
            d=X[:,None]-X[None]; q=np.linalg.norm(d*[1.25,.85],axis=2)+np.eye(n)*9; F=(d/q[...,None]*np.clip(.95-q,0,1)[...,None]*2.6).sum(1)
            dh=X-(h+[0,-.45]); q=np.linalg.norm(dh*[1.,.62],axis=1); F+=dh/q[:,None]*np.clip(.88-q,0,1)[:,None]*5
            if t>13.6: dc=X-np.array([c[0],c[1]-.75]); q=np.linalg.norm(dc*[1.,.40],axis=1); hi=np.clip((1.9-c[2]+0.)/.8,0,1); F[:,0]+=(np.sign(dc[:,0])*np.clip(.86-q,0,1)*7*hi)
            for a,b,R in rk: dr=X-[a,b]; q=np.linalg.norm(dr,axis=1); F+=dr/q[:,None]*np.clip(R+.45-q,0,1)[:,None]*5
            des=(des+F); des[:,1]=np.minimum(des[:,1],.05); des*=go[:,None]; V+=(des-V)*min(1,dt*2.4); sp=np.linalg.norm(V,axis=1); V*=np.minimum(1,1.25/np.maximum(sp,1e-6))[:,None]; X=X+V*dt; sp=np.linalg.norm(V,axis=1); D+=sp*dt
            ya=np.arctan2(V[:,0],-V[:,1]); w=np.clip(sp/.35,0,1)*dt*2.6; dy=(ya-Y+np.pi)%(2*np.pi)-np.pi; Y=Y+dy*np.clip(w,0,1); XX.append(X.copy()); YY.append(Y.copy()); DD.append(D/.52+D0); SS.append(sp)
        s.X,s.Y,s.D,s.S=map(np.array,(XX,YY,DD,SS)); return s
    def at(s,i,t):
        f=min(int(round(t*24)),10**6)
        if s.X is None: x,y,a=*s.P0[i],s.A0[i]; sp,d=0,0
        else: f=min(f,len(s.X)-1); x,y=s.X[f,i]; a=s.Y[f,i]; sp,d=s.S[f,i],s.D[f,i]
        if t<s.tw[i]: k=('wake',0.)
        elif t<s.tu[i]: k=('wake',float(S((t-s.tw[i])/.9)))
        elif t<s.tu[i]+1.: k=('up1',float(S(t-s.tu[i])))
        elif t<s.tu[i]+1.9: k=('up2',float(S((t-s.tu[i]-1.)/.9)))
        elif sp<.10: k=('stand',0.)
        else: k=('walk',d%1)
        return x,y,a,k
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
    T0=17.9; hy=lambda t:-4.2-.73*max(t-18.3,0); F=Flock(0,-4.2,hy,31.); cam=[np.array([.4,hy(t)+3.6+max(t-25,0),.7+max(t-25,0)*.45]) for t in np.arange(0,31.05,1/24)]; F.simulate(cam,[(2.6,-9.3,.7),(3.3,-7.7,1.),(-.9,-1.6,.3)]); fig,ax=p.subplots(1,6,figsize=(22,9))
    for a,t in zip(ax,(0,18,20.5,23.5,27,31)):
        f=int(t*24); a.scatter(-F.X[f][:,0],-F.X[f][:,1],c=F.S[f],s=90,vmin=0,vmax=1.2); a.quiver(-F.X[f][:,0],-F.X[f][:,1],-np.sin(F.Y[f]),np.cos(F.Y[f]),scale=22); a.plot(0,-hy(t),'r^',ms=12); a.plot(-cam[f][0],-cam[f][1],'ks'); a.set_xlim(-8,8); a.set_ylim(-4,18); a.set_title(t); a.set_aspect('equal')
    p.savefig('/tmp/flow.jpg',dpi=60)
