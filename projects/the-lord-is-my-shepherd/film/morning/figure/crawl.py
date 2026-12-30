"""The caterpillar on its stalk: the tail grips and the body reaches up; the head grips and the back humps as the tail is drawn in after it"""
import numpy as np
S5=lambda x:(lambda u:u*u*u*(u*(6*u-15)+10))(np.clip(x,0,1))
class Cat:
    PER=1.55; LB=.0430; D0,D1=.0270,.0422       # seconds a stride, body length, feet drawn together, stretched out
    def __init__(s,p,at,k=.95,seed=6):
        s.p=np.asarray(p,float); t=np.linspace(0,1,200); s.S=np.stack([.035*t**2+.004*np.sin(t*7),0*t,t*.40-.05*t**4],-1)+s.p; s.z0=s.p[2]+at; s.k=k; s.u=np.linspace(0,1,120); r=np.random.RandomState(seed)
        s.i=r.randint(6,115,900); s.a=r.uniform(0,6.28,900); s.n=r.normal(0,.25,(900,3)); s.l=r.uniform(.003,.007,900)*k
    def feet(s,t):
        n=np.floor(t/s.PER); q=t/s.PER-n; st=s.D1-s.D0; head=S5((q-.04)/.42); tail=S5((q-.52)/.42); return s.z0+st*(n+tail), s.z0+s.D0+st*(n+head), q
    def spine(s,t):
        a,b,q=s.feet(t); u=s.u; sh=np.exp(-((u-.50)/.20)**2); sh=(sh-sh[0]); sh/=sh.max(); D=b-a; stretch=1+.05*(D-s.D0)/(s.D1-s.D0)-.05; want=s.LB*stretch
        ux=u-.035*np.sin(2*np.pi*u)*(1-(D-s.D0)/(s.D1-s.D0))        # feet bunch at both ends when humped
        z=a+ux*D; lo,hi=0.,.03
        for _ in range(30):
            A=(lo+hi)/2; L=np.hypot(np.diff(z),np.diff(A*sh)).sum(); lo,hi=(A,hi) if L<want else (lo,A)
        reach=np.sin(np.pi*np.clip((q-.04)/.42,0,1)); off=.0056*s.k+A*sh+S5((u-.74)/.26)*(.0045*reach+.0016*np.sin(t*9.)*reach); z=z+S5((u-.7)/.3)*.0015*reach
        x=np.interp(z,s.S[:,2],s.S[:,0]); return np.stack([x+off,0*z+s.p[1]+S5((u-.8)/.2)*.0015*np.sin(t*5)*reach,z],-1),want
    def at(s,t):
        ax,L=s.spine(t); u=s.u; T=np.gradient(ax,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; B=np.array([0,1.,0]); N=np.cross(T,B); N/=np.linalg.norm(N,axis=1)[:,None]
        squash=(s.LB/L)**.8; R=.0052*s.k*squash*np.sin(np.pi*np.clip(u*.92+.04,0,1))**.33*(1+.15*np.abs(np.sin(u*np.pi*12))); th=np.arange(20)*2*np.pi/20
        V=(ax[:,None]+R[:,None,None]*(N[:,None]*np.cos(th)[None,:,None]+B*np.sin(th)[None,:,None])).reshape(-1,3); i=s.i; d=N[i]*np.cos(s.a)[:,None]+B*np.sin(s.a)[:,None]+s.n; H=(ax[i]+d*R[i][:,None]*.9)[:,None]+d[:,None]*np.linspace(0,1,4)[None,:,None]*s.l[:,None,None]; return V,H.astype(np.float32)
if __name__=='__main__':
    import sys; sys.path[:0]=['.','/home/claude/world']; import studio as St,bpy,cv2,hair as HR; from nz import grid_faces; c=Cat((0,0,0),.17); P=[]
    for t in np.arange(12)*c.PER/8:
        St.reset(260,420,8); bpy.context.scene.view_settings.exposure=3.; k=20.; V,H=c.at(t); o=[0,0,-.19]; St.mesh('c',(V+o)*k+[0,0,.9],grid_faces(120,20,True),St.clay('g',(.15,.4,.05),.6)); a=s_=c.S; q=np.arange(8)*2*np.pi/8; W=(s_[:,None]+.002*np.stack([np.cos(q),np.sin(q),0*q],-1)[None]+o)*k+[0,0,.9]; St.mesh('s',W.reshape(-1,3),grid_faces(200,8,True),St.clay('w',(.4,.3,.15),.8)); HR.curves('h',((H+o)*k+[0,0,.9]).astype(np.float32),.003,.0008,St.clay('k',(.02,.02,.02),.6)); St.shot('/tmp/c.jpg',(.2,0,.9),180,0,3.5,85); P.append(cv2.imread('/tmp/c.jpg'))
    cv2.imwrite('/tmp/v.jpg',np.vstack([np.hstack(P[:6]),np.hstack(P[6:])]))
