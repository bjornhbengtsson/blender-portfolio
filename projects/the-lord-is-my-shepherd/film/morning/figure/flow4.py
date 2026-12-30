"""How the flock gets up and follows him. Every sheep has a body (four discs, nose to rump), he has the outline of his robe and a staff, bushes and rocks have their girth; nothing may stand in anything else."""
import numpy as np, board2_sets as B2
from scipy.optimize import linear_sum_assignment
S=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
LX=np.array([-.29,.0,.29,.57]); LR=np.array([.245,.25,.24,.155]); M=.035      # discs along the body, their radii, and the air between
def discs(X,Y,z=None):
    z=np.ones(len(X)) if z is None else z; d=np.stack([np.sin(Y),-np.cos(Y)],-1); return X[:,None]+d[:,None]*(LX[None]*z[:,None])[...,None], LR[None]*z[:,None]
class Hull:                                                    # his outline: support distances round a circle -> polygon
    def __init__(s,h):
        k=len(h); a=np.arange(k)*2*np.pi/k; s.N=np.stack([np.cos(a),np.sin(a)],-1); s.h=h; n2=np.roll(s.N,-1,0); h2=np.roll(h,-1); det=s.N[:,0]*n2[:,1]-s.N[:,1]*n2[:,0]; s.V=np.stack([(h*n2[:,1]-h2*s.N[:,1])/det,(s.N[:,0]*h2-n2[:,0]*h)/det],-1)
    def dist(s,P):                                             # signed distance and outward normal
        q=P@s.N.T-s.h; i=q.argmax(-1); ins=q.max(-1); A=s.V; B=np.roll(s.V,-1,0); ab=B-A; w=P[...,None,:]-A; u=np.clip((w*ab).sum(-1)/np.maximum((ab**2).sum(-1),1e-9),0,1); c=A+u[...,None]*ab; d=P[...,None,:]-c; L=np.linalg.norm(d,axis=-1); j=L.argmin(-1); do=np.take_along_axis(L,j[...,None],-1)[...,0]; no=np.take_along_axis(d,j[...,None,None].repeat(2,-1),-2)[...,0,:]/np.maximum(do,1e-6)[...,None]; neg=ins<0
        return np.where(neg,ins,do),np.where(neg[...,None],s.N[i],no)
class Flock:
    def __init__(s,HX,Y0,hy,TE,hull,staff,cam,ob,size,log=print):
        s.HX,s.Y0,s.hy,s.TE,s.size=HX,Y0,hy,TE,size; s.H=[Hull(h) for h in hull]; s.st=staff; s.cam=cam; s.ob=np.array([o[1:4] for o in ob]).reshape(-1,3); s.F=len(hull)
        R=[list(q[:4]) for q in B2.REST[:3]]; R=[[q[0],q[1]+HX,q[2]+Y0,q[3]] for q in R]; r=np.random.RandomState(8); k=0; path=np.array([hull[f] for f in range(0,s.F,6)])
        def free(x,y,a,R,gap=.12):
            D,rad=discs(np.array([[x,y]]),np.array([a])); D=D[0]; rad=rad[0]*1.05
            if len(s.ob) and (np.linalg.norm(D[:,None]-s.ob[None,:,:2],axis=-1)-rad[:,None]-s.ob[None,:,2]).min()<gap: return False
            if (np.abs(D[:,0]-HX)[D[:,1]<Y0+.6]-rad[D[:,1]<Y0+.6]<.72).any(): return False      # the way he will go stays open
            for q in R:
                D2,r2=discs(np.array([q[1:3]]),np.array([q[3]]))
                if (np.linalg.norm(D[:,None]-D2[0][None],axis=-1)-rad[:,None]-r2[0][None]*1.05).min()<gap: return False
            return True
        while len(R)<58 and k<90000:
            k+=1; ahead=len(R)<30 and k<30000; d=1.9+(6.6 if ahead else 8.)*r.uniform()**(1.05 if ahead else .8); a=r.uniform(-1.05,1.25) if ahead else r.uniform(np.pi-1.05,np.pi+1.05); x,y=HX-np.sin(a)*d,Y0-np.cos(a)*d+(0 if ahead else 1.6); w=r.normal(0,1.5 if ahead else .9)
            if not ahead and abs(x-HX-.30)<1.15: continue
            if ahead and y<Y0-.2 and abs(x-HX)<1.3: w=np.sign(x-HX)*0+r.normal(0,.35)+(np.pi if r.uniform()<.2 else 0)
            if free(x,y,w,R): R.append([None,x,y,w])
        pool=[6,0,4,11,8,3,2,5,7,9]; s.who=[q[0] if q[0] is not None else pool[(i*7+i//10)%10] for i,q in enumerate(R)]; s.n=n=len(R); s.P0=np.array([[q[1],q[2]] for q in R]); s.A0=np.array([q[3] for q in R],float); s.size=size[:n]
        # places in the walk: beside and behind him, all facing his way, an open lane behind his heels
        T=[(1.02,.75),(-.92,.95)]; r=np.random.RandomState(4); k=0; ye=hy(TE)
        while len(T)<n and k<200000:
            k+=1; y=r.uniform(.2,8.6+min(k/20000.,5.)); w=.95+.27*y; x=r.normal(-.15+.25*np.sin(y*.55),w*.75)
            if abs(x)<(.80 if y<1.3 else .42 if y<3.2 else .0): continue
            if any(abs(x-p[0])<.62 and abs(y-p[1])<1.36 for p in T): continue
            if len(s.ob) and (np.hypot(s.ob[:,0]-HX-x,s.ob[:,1]-ye-y)-s.ob[:,2]).min()<.62: continue
            T.append((x,y))
        T=np.array(T); s.T=np.zeros((n,2)); s.T[:2]=T[:2]; E=s.P0-[HX,Y0]; cross=(np.sign(E[2:,None,0])!=np.sign(T[None,2:,0]))*np.abs(T[None,2:,0]); C=np.linalg.norm(E[2:,None]-(T[None,2:]+[0,ye-Y0]),axis=2)+2.*np.abs(E[2:,None,0]-T[None,2:,0])+6*cross; i,j=linear_sum_assignment(C); s.T[2+i]=T[2+j]
        d=np.linalg.norm(E,axis=1); r=np.random.RandomState(9); s.tw=12.0+.20*d+r.uniform(0,.7,n); s.tw[0],s.tw[1]=11.7,12.0; s.tu=s.tw+1.1+.10*d+r.uniform(0,.8,n); s.tu[1]=14.2; s.tu[0]=13.6; s.tg=s.tu+2.0; log('sheep',n,'places',len(T)); s.X=None; s.run()
    def run(s):
        n=s.n; dt=1/24.; X=s.P0.copy(); V=np.zeros((n,2)); Y=s.A0.copy(); D=np.zeros(n); r=np.random.RandomState(1); D0=r.uniform(0,1,n); XX,YY,DD,SS=[],[],[],[]; I=np.arange(n)
        for f in range(s.F):
            t=f*dt; c=s.cam[f]; h=np.array([s.HX,s.hy(t)]); hv=np.array([0,(s.hy(t+.3)-s.hy(t))/.3]); go=S((t-s.tg)/.8); fut=s.H[min(f+16,s.F-1)]; H=s.H[f]
            e=h+s.T-X; des=hv+e*np.array([.38,.5]); des[:,1]=np.minimum(des[:,1],0); sp=np.linalg.norm(des,axis=1)+1e-6; des*=np.minimum(1,1.10/sp)[:,None]
            P,R=discs(X,Y,s.size); F=np.zeros((n,2))
            d=P[:,:,None,None]-P[None,None]; L=np.linalg.norm(d,axis=-1); gap=L-R[:,:,None,None]-R[None,None]; gap[I,:,I,:]=9; w=np.clip(.30-gap,0,.4); F+=(d/np.maximum(L,1e-6)[...,None]*(w**1.0)[...,None]).sum((1,2,3))*np.array([1.7,1.1])
            for Hh,k_ in((H,3.),(fut,3.)): q,nn=Hh.dist(P); w=np.clip(.42-(q-R),0,.8); F+=(nn*w[...,None]).sum(1)*k_
            if len(s.ob): d=P[:,:,None]-s.ob[None,None,:,:2]; L=np.linalg.norm(d,axis=-1); w=np.clip(.40-(L-R[...,None]-s.ob[None,None,:,2]),0,.8); F+=(d/L[...,None]*w[...,None]).sum((1,2))*2.5
            lane=S((t-13.6)/1.)*(1-S((t-22.)/2.5)); cl=np.zeros(n)
            if lane>0:                                         # between the lens and his heels
                u=np.clip((P[...,1]-h[1])/(c[1]-h[1]),-.2,1.15); on=(u>.02)&(u<1.12); mid=h[0]+(c[0]-h[0])*u; o_=P[...,0]-mid; side=np.where(np.abs(s.T[:,0:1])>.1,np.sign(s.T[:,0:1]),1.); side=np.where(np.abs(o_.mean(1,keepdims=True))>.35,np.sign(o_.mean(1,keepdims=True)),side); want=.44+.30*np.clip(u,0,1); F[:,0]+=(side*np.clip(want+R-o_*side,0,.9)*on*lane).sum(1)*2.6
            des=des+F; des[:,1]=np.minimum(des[:,1],.06); des*=go[:,None]; V+=(des-V)*min(1,dt*2.6); sp=np.linalg.norm(V,axis=1); V*=np.minimum(1,1.30/np.maximum(sp,1e-6))[:,None]; Xo=X.copy(); X=X+V*dt
            sp=np.linalg.norm(V,axis=1); ya=np.arctan2(V[:,0],-V[:,1]); dy=(ya-Y+np.pi)%(2*np.pi)-np.pi; Y=Y+np.clip(dy*np.clip(sp/.35,0,1)*dt*2.6,-.055,.055)
            mob=np.clip(go,0,1)                                # whoever is still lying stays where it is
            for it in range(14):                               # and now nobody inside anybody
                P,R=discs(X,Y,s.size); d=P[:,:,None,None]-P[None,None]; L=np.linalg.norm(d,axis=-1); pen=R[:,:,None,None]+R[None,None]+M-L; pen[I,:,I,:]=0; pen=np.maximum(pen,0); wt=mob[:,None]/np.maximum(mob[:,None]+mob[None],1e-3); u=d/np.maximum(L,1e-6)[...,None]*(pen*wt[:,None,:,None])[...,None]; dX=u.sum((1,2,3))/np.maximum((pen>0).sum((1,2,3)),1)[:,None]*1.2; fc=u.sum((2,3)); ax=np.stack([np.cos(Y),np.sin(Y)],-1); dY=((fc*ax[:,None]).sum(-1)*LX).sum(1)*1.3
                q,nn=H.dist(P); p_=np.maximum(R+M+.02-q,0); g=nn*p_[...,None]; dX+=g.sum(1)*.8; dY+=((g*ax[:,None]).sum(-1)*LX).sum(1)*1.3
                q=np.linalg.norm(P-s.st[f],axis=-1); p_=np.maximum(R+.06-q,0); g=(P-s.st[f])/np.maximum(q,1e-6)[...,None]*p_[...,None]; dX+=g.sum(1)*.8
                if len(s.ob): d=P[:,:,None]-s.ob[None,None,:,:2]; L=np.linalg.norm(d,axis=-1); p_=np.maximum(R[...,None]+s.ob[None,None,:,2]-L,0); g=(d/L[...,None]*p_[...,None]).sum(2); dX+=g.sum(1)*.8; dY+=((g*ax[:,None]).sum(-1)*LX).sum(1)
                if c[2]<1.5 and t>13: q=np.linalg.norm(P-c[:2],axis=-1); p_=np.maximum(R+.30-q,0)*S((t-13)/2); dX+=((P-c[:2])/np.maximum(q,1e-6)[...,None]*p_[...,None]).sum(1)*.7
                X+=dX*mob[:,None]; Y+=np.clip(dY,-.05,.05)*mob
                if max(np.abs(dX*mob[:,None]).max(),0)<.0008: break
            st=X-Xo; L=np.linalg.norm(st,axis=1); X=Xo+st*np.minimum(1,.075/np.maximum(L,1e-9))[:,None]; V=.55*V+.45*(X-Xo)/dt; sp=np.linalg.norm(X-Xo,axis=1)/dt; D+=sp*dt; XX.append(X.copy()); YY.append(Y.copy()); DD.append(D/.52+D0); SS.append(sp)
        from scipy.ndimage import gaussian_filter1d as G
        s.X,s.Y,s.D,s.S=G(np.array(XX),2.2,axis=0),G(np.array(YY),3.,axis=0),np.array(DD),G(np.array(SS),4.,axis=0)
    def check(s,every=2):
        w=[]; I=np.arange(s.n); B=[]
        for f in range(0,s.F,every):
            P,R=discs(s.X[f],s.Y[f],s.size); g=np.linalg.norm(P[:,:,None,None]-P[None,None],axis=-1)-R[:,:,None,None]-R[None,None]; g[I,:,I,:]=9; gg=g.min((1,3)); q=(s.H[f].dist(P)[0]-R).min(1); st=(np.linalg.norm(P-s.st[f],axis=-1)-R).min(1); o=(np.linalg.norm(P[:,:,None]-s.ob[None,None,:,:2],axis=-1)-R[...,None]-s.ob[None,None,:,2]).min((1,2)) if len(s.ob) else np.array([9.]); w.append((gg.min(),q.min(),st.min(),o.min())); B+=[(f,int(a),int(b),round(float(gg[a,b]),3)) for a,b in zip(*np.where(gg<-.02)) if a<b]
        w=np.array(w); return w,B
    def at(s,i,t):
        f=min(int(round(t*24)),s.F-1); x,y=s.X[f,i]; a=s.Y[f,i]; sp,d=s.S[f,i],s.D[f,i]
        if t<s.tw[i]: k=('wake',0.)
        elif t<s.tu[i]: k=('wake',float(S((t-s.tw[i])/.9)))
        elif t<s.tu[i]+1.: k=('up1',float(S(t-s.tu[i])))
        elif t<s.tu[i]+1.9: k=('up2',float(S((t-s.tu[i]-1.)/.9)))
        elif sp<.10: k=('stand',0.)
        else: k=('walk',d%1)
        return x,y,a,k
