"""Face, ears, legs and wool-in-wind for the ten ewes."""
import sys; sys.path.insert(0,'.'); sys.path.append('/home/claude/world')
import numpy as np, ewes as E, flock
from nz import noise,sm,grid_faces
def key(t,k):
    """smooth keyframes [(time,value)...]"""
    T=[a for a,_ in k]; V=[b for _,b in k]
    if t<=T[0]: return V[0]
    for i in range(len(T)-1):
        if t<T[i+1]: u=(t-T[i])/(T[i+1]-T[i]); return V[i]+(V[i+1]-V[i])*u*u*(3-2*u)
    return V[-1]
def blink(t,times,d=.20):
    b=0.
    for s in times: u=(t-s)/d; b=max(b,np.sin(np.pi*np.clip(u,0,1))**.6 if 0<u<1 else 0.)
    return b
def G(x,s): return np.exp(-(x/s)**2)
class Ewe:
    def __init__(s,S,frac=1.):
        s.S=S; C=S['p']; E.cfg(C); s.C=C=E.C; s.hs=C['hs'] or E.lerp(1.20,1.42); s.c0=np.array([.47,0,.80]); lf=C['legs']; s.lf=lf; s.off=S['off']; o=s.off
        s.shift=np.array([0,0,-.34*(1-lf)]); s.neckz=0
        V=S['V'].astype(float); s.V=V; s.w={k:v.astype(float) for k,v in S['w'].items()}
        # head sits where make() left it (scaled, rolled, dropped with the legs)
        s.h0=s.raw(V[o[1]:o[2]]); s.lh=E.loc(s.h0)
        a,y,b=s.lh.T; ml=-.0285+.0075*sm(np.abs(y),.004,.030)+.013*C['smile']*sm(.225-a,0,.055); k=sm(ml-b,-.0012,.0022)*sm(a,.060,.150); k=np.where(a>.262,k,k); s.jw=k; s.ml=ml
        s.EC=[E.EC*np.array([1,m,1.]) for m in(-1,1)]; s.rb=E.RB_; s.UW,s.UH,s.LH=E.UW,E.UH,E.LH; s.ax=[tuple(v*np.array([1,m,1.]) for v in(E.EU,E.EV,E.EN)) for m in(-1,1)]
        # eyeball with its pole looking out: pupil, iris, white
        th=np.r_[np.linspace(0,.50,7),np.linspace(.56,.94,6),np.linspace(1.0,np.pi,14)]; ph=np.arange(40)*2*np.pi/40; s.eb=np.stack([np.sin(th)[:,None]*np.cos(ph),np.sin(th)[:,None]*np.sin(ph),np.cos(th)[:,None]+0*ph],-1).reshape(-1,3); s.eF=grid_faces(27,40,True); ring=s.eF.min(1)//40; s.eM=np.where(ring<6,0,np.where(ring<12,1,2))
        s.lu=np.linspace(-1,1,25); s.lF=grid_faces(9,25)
        n=(o[8]-o[7])//8; per=C['per']; s.fk=np.arange(n)
        s.nf,s.nc=n,(o[9]-o[8])//8; R=V[o[7]:o[8]].reshape(-1,8,3); s.fL=np.linalg.norm(R[:,-1]-R[:,0],axis=1); Rc=V[o[8]:o[9]].reshape(-1,8,3); s.cL=np.linalg.norm(Rc[:,-1]-Rc[:,0],axis=1)
        N0=np.array([.21,0,.57])+s.shift; N1=np.array([.47,0,.80])+s.shift; s.N0,s.N1=N0,N1; s.ln=np.linalg.norm(N1-N0); s.nd=(N1-N0)/s.ln
        root=V.copy(); 
        for j in (7,): root[o[j]:o[j+1]]=np.repeat(V[o[j]:o[j+1]].reshape(-1,8,3)[:,0],8,0)
        isn=np.zeros(len(V),bool); isn[S['nt']:o[1]]=True; isn[o[7]:o[8]]=np.repeat(S['neckstrand'],8); s.sp=np.where(isn,np.clip((root-N0)@s.nd/s.ln,1e-4,1),0.)
        for j in (1,2,3,5,6,8,9): s.sp[o[j]:o[j+1]]=2.
    def bend(s,A,sp,neck,head,turn,stretch=1.):
        """the neck bends as one long curve; the head pivots at its end"""
        n=40; u=np.linspace(0,1,n+1); an=neck*(.55+.45*sm(u,0.,.9)); a0=np.arctan2(s.nd[2],s.nd[0]); mid=(an[1:]+an[:-1])/2+a0; ds=s.ln*stretch/n; X=np.r_[0,np.cumsum(np.cos(mid)*ds)]+s.N0[0]; Z=np.r_[0,np.cumsum(np.sin(mid)*ds)]+s.N0[2]; hd=sp>1.5; q=np.where(hd,1.,sp); m=q>0; q=q[m]; hh=hd[m]; P=A.copy(); p=A[m]; base=s.N0+q[:,None]*s.ln*s.nd; l=p-base; a=np.interp(q,u,an)+head*np.where(hh,1.,sm(q,.72,1.)*.8); c,k=np.cos(a),np.sin(a); x=c*l[:,0]-k*l[:,2]; z=k*l[:,0]+c*l[:,2]; y=l[:,1]
        th=turn*.6*np.where(hh,1.,sm(q,.72,1.)*.8); x,y=np.cos(th)*x-np.sin(th)*y,np.sin(th)*x+np.cos(th)*y; x=x+np.interp(q,u,X)-s.N0[0]; z=z+np.interp(q,u,Z); ps=turn*.4*(.4+.6*sm(q,0,.8)); P[m]=np.stack([s.N0[0]+np.cos(ps)*x-np.sin(ps)*y,np.sin(ps)*x+np.cos(ps)*y,z],-1); return P
    def raw(s,P):
        q=(P-s.shift-s.c0); a,b,u=q@E.AX,q[:,1],q@E.UP; r=-s.C['roll']; b,u=np.cos(r)*b-np.sin(r)*u,np.sin(r)*b+np.cos(r)*u; return s.c0+(a[:,None]*E.AX+b[:,None]*np.array([0,1.,0])+u[:,None]*E.UP)/s.hs
    def put(s,H,roll=0.):
        q=(H-s.c0)*s.hs; r=s.C['roll']+roll; a,b,u=q@E.AX,q[:,1],q@E.UP; b,u=np.cos(r)*b-np.sin(r)*u,np.sin(r)*b+np.cos(r)*u; return s.c0+s.shift+a[:,None]*E.AX+b[:,None]*np.array([0,1.,0])+u[:,None]*E.UP
    def morph(s,l,jw,c):
        """l head-local points: jaw, side chew, smile, brow, nose"""
        l=l.copy(); a,y,b=l.T.copy(); sg=np.sign(y); ay=np.abs(y); KA=E.KA
        g=G(a-.168,.028)*G(ay-.032,.018)*G(b+.018,.014)*c['smile']; l[:,2]+=.0135*g; l[:,0]-=.017*g; l[:,1]+=sg*.0055*g
        g=G(a-.105,.034)*G(ay-.045,.022)*G(b+.012,.020); l[:,1]+=sg*g*(.0045*c['smile']+.0035*c['puff']*(1+.0*sg)); l[:,2]+=.003*g*c['smile']
        g=G(a-.040,.030)*G(ay-.040,.022)*sm(b,.015,.040); l[:,2]+=.0065*g*c['brow']
        g=G(a-.232,.018)*G(ay-.018,.013)*G(b-.008,.014); l[:,1]+=sg*.0030*g*c['nose']; l[:,2]+=.0028*g*c['nose']
        th=c['jaw']*.26; ha,hb=.055/KA,-.022; q0,q1=l[:,0]/KA-ha,l[:,2]-hb; n0=np.cos(th)*q0+np.sin(th)*q1; n1=-np.sin(th)*q0+np.cos(th)*q1; l[:,0]+=((n0+ha)*KA-l[:,0])*jw; l[:,2]+=(n1+hb-l[:,2])*jw; l[:,1]+=c['side']*.0085*jw*sm(a,.09,.2); return l
    def legs(s,P,g,h,lift,stamp=None):
        """lateral-sequence walk, each leg solved so the hoof stays put while it bears weight"""
        lf=s.lf; C=s.C; Z=lambda z:z*lf if z<.34 else z-.34*(1-lf); X=lambda x:x if x>.24 else .24+(x-.24)*C['xb']; o=s.off
        for nm,ph,top,kn,ft,fw in (('bl',.0,(-.305,.47),(-.378,.245),(-.352,.088),-1),('fl',.25,(.235,.47),(.241,.283),(.236,.086),1),('br',.5,(-.305,.47),(-.378,.245),(-.352,.088),-1),('fr',.75,(.235,.47),(.241,.283),(.236,.086),1)):
            m=np.flatnonzero(s.w[nm]>1e-3); W=s.w[nm][m][:,None]; A=np.array([X(top[0]),Z(top[1])]); K=np.array([X(kn[0]),Z(kn[1])]); B=np.array([X(ft[0]),Z(ft[1])]); u=(g/(2*np.pi)+ph)%1.; D=.64
            if u<D: q=u/D; dx=h*(1-2*q); dz=.020*sm(np.array(q),.80,1.); tilt=-.55*float(sm(np.array(q),.78,1.))
            else: q=(u-D)/(1-D); e=q*q*(3-2*q); dx=h*(-1+2*e); dz=.020*(1-e)+lift*np.sin(np.pi*q)**1.1; tilt=-.55*(1-e)-.75*np.sin(np.pi*min(q*1.15,1.))+.15*np.sin(np.pi*q)*q
            if stamp is not None:
                if nm!='fr': continue
                dx=.030*stamp; dz=.085*stamp; tilt=-.9*stamp
            A1=A+np.array([.22*dx,0]); T=B+np.array([dx,dz]); l1,l2=np.linalg.norm(K-A),np.linalg.norm(B-K); d=T-A1; L=np.linalg.norm(d); Lm=(l1+l2)*.9995; 
            if L>Lm: T=A1+d*Lm/L; d=T-A1; L=Lm
            ca=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1); an=np.arctan2(d[1],d[0]); off=np.arccos(ca)*fw; K1=A1+l1*np.array([np.cos(an+off),np.sin(an+off)])
            ang=lambda p,q:np.arctan2(q[1]-p[1],q[0]-p[0]); a1=ang(A1,K1)-ang(A,K); a2=ang(K1,T)-ang(K,B); a3=tilt
            p=P[m]; pz=p[:,2]; x,z=p[:,0],pz
            def T_(c0,c1,a): X_,Z_=x-c0[0],z-c0[1]; return np.stack([c1[0]+np.cos(a)*X_-np.sin(a)*Z_,c1[1]+np.sin(a)*X_+np.cos(a)*Z_],-1)
            k1=sm(-z,-(K[1]+.030),-(K[1]-.030))[:,None]; k2=sm(-z,-(B[1]+.014),-(B[1]-.010))[:,None]; q=T_(A,A1,a1)*(1-k1)+T_(K,K1,a2)*k1*(1-k2)+T_(B,T,a3)*k1*k2
            P[m,0]+=(q[:,0]-x)*W[:,0]; P[m,2]+=(q[:,1]-z)*W[:,0]
        return P
    def frame(s,neck=0.,head=0.,turn=0.,roll=0.,lids=0.,low=0.,gaze=(0.,0.),jaw=0.,side=0.,smile=0.,puff=0.,brow=0.,nose=0.,ears=((0,0),(0,0)),breath=0.,gait=None,h=.11,lift=.05,t=0.,wind=0.,wdir=(0,1.,0),jig=0.,stretch=1.,sway=0.,stamp=None):
        o=s.off; P=s.V.copy(); c=dict(jaw=jaw,side=side,smile=smile,puff=puff,brow=brow,nose=nose)
        if gait is not None: P=s.legs(P,gait,h,lift)
        if stamp is not None: P=s.legs(P,0.,0.,0.,stamp)
        P[o[1]:o[2]]=s.put(E.wor(s.morph(s.lh,s.jw,c)),roll)
        for i,(up,fwd) in enumerate(ears):
            j=2+i; Q=s.raw(P[o[j]:o[j+1]]); l=E.loc(Q); n=780; b=np.array([.004,(-1,1)[i]*.054,.022]); q=l[:n]-b; r=sm(np.linalg.norm(q,axis=1),.0,.075); m=(-1,1)[i]
            a=up*(.35+.65*r)*m; y,z=q[:,1].copy(),q[:,2].copy(); q[:,1]=np.cos(a)*y-np.sin(a)*z; q[:,2]=np.sin(a)*y+np.cos(a)*z; a=fwd*(.4+.6*r)*m; x,y=q[:,0]/E.KA,q[:,1].copy(); q[:,0]=(np.cos(a)*x+np.sin(a)*y)*E.KA; q[:,1]=-np.sin(a)*x+np.cos(a)*y; l[:n]=q+b
            if s.C['sprig'] and i==1: l[n:]=s.morph(l[n:],np.ones(len(l)-n),dict(c,smile=0,puff=0,brow=0,nose=0))
            P[o[j]:o[j+1]]=s.put(E.wor(l),roll)
        # crown turns with the head
        if roll: 
            for j in (8,9): P[o[j]:o[j+1]]=s.put(s.raw(P[o[j]:o[j+1]]),roll)
        ex=[]
        for i,m in enumerate((-1,1)):
            EU,EV,EN=s.ax[i]; Ec=s.EC[i]; gd=EN+EU*(gaze[0]*(m if 0 else 1))+EV*gaze[1]+np.array([0,.0,0]); gd=gd+np.array([0,gaze[2] if len(gaze)>2 else 0,0]); gd/=np.linalg.norm(gd); X=np.cross(EV,gd); X/=np.linalg.norm(X); Y=np.cross(gd,X); eb=Ec+s.rb*(s.eb[:,:1]*X+s.eb[:,1:2]*Y+s.eb[:,2:]*gd)
            lo_=np.clip(low+.22*lids,0,1); cu=np.sqrt(np.clip(1-(s.lu*.985)**2,0,1)); uu=s.lu*s.UW*1.08; L=[]
            top=s.UH*cu; bot=-s.LH*cu; edge=top+(bot*.55-top)*np.clip(lids,-.25,1.)+.42*uu*np.clip(5*lids*(1-lids)**2,0,1); edge=np.clip(edge,bot*.9,top*1.25+1e-4); edgeL=np.minimum(bot+(top*.35-bot)*lo_,edge-.0004)
            for e0,e1,sgn in ((s.UH*1.9,edge,1),(-s.LH*1.9,edgeL,-1)):
                k=np.linspace(0,1,9)[:,None]; v=e0+(e1[None]-e0)*np.minimum(k/.86,1.); rr=s.rb+.0046-.0048*np.maximum(k-.86,0)/.14-.0036*sm(np.abs(s.lu)[None],.90,1.)-.0045*(1-sm(k,0,.22))+0*v; w=np.sqrt(np.maximum(rr**2-uu**2-v**2,1e-7)); L.append((Ec+uu[None,:,None]*EU+v[...,None]*EV+w[...,None]*EN).reshape(-1,3))
            uu2=np.linspace(-.9,.9,22); ee=np.interp(uu2,s.lu,edge); U=uu2*s.UW; r0=Ec+U[:,None]*EU+ee[:,None]*EV+np.sqrt(np.maximum((s.rb+.0040)**2-U**2-ee**2,1e-7))[:,None]*EN; tt=np.linspace(0,1,8)[None,:,None]; ln=(.0065+.0018*np.sin(np.arange(22)*2.4))[:,None,None]; dn=.2-1.1*np.clip(lids,0,1); la=r0[:,None]+ln*(tt*(EN+dn*EV)+tt**2*.40*EV+tt*(uu2*.45)[:,None,None]*EU)
            ex.append([s.put(E.wor1(q),roll) for q in(eb,L[0],L[1],la.reshape(-1,3))])
        n0=len(P); A=np.concatenate([P]+[q for e in ex for q in e]); nx=len(A)-n0; A[:,1]*=1+.016*np.sin(breath); A[:,1]+=sway*sm(-A[:,0],.36,.52)*(np.arange(len(A))<n0); A=s.bend(A,np.r_[s.sp,np.full(nx,2.)],neck,head,turn,stretch); P=A[:n0]; r={}; i=n0
        for m,e in zip('LR',ex):
            for nm,q in zip(('ball','up','lo','lash'),e): r[nm+m]=A[i:i+len(q)]; i+=len(q)
        F=P[o[7]:o[8]].reshape(-1,8,3); Cw=P[o[8]:o[9]].reshape(-1,8,3); d=np.array(wdir,float); tt=np.linspace(0,1,8)
        for Q,Ln,am in ((F,s.fL,.62),(Cw,s.cL,.80)):
            if wind<=0 and jig==0: continue
            q=Q[:,0]; cl=np.round(q/.012)*.012; g=.62+.75*noise((cl@np.array([[1.,0],[0,1.],[.0,.6]])-d[:2]*t*1.05)/.24,51)+.30*noise((cl[:,:2]+cl[:,2:]*.7-d[:2]*t*1.6)/.075,52); fl=.13*np.sin(t*15+cl[:,0]*60+cl[:,2]*47); b=wind*np.clip(g+fl*np.clip(g,0,1),-.10,1.5)*am*np.minimum(Ln,.10)
            Q+=(b[:,None]*tt**1.5)[...,None]*d; Q[...,2]-=(.30*np.abs(b)[:,None]*tt**2); Q[...,2]+=(jig*np.minimum(Ln,.07))[:,None]*tt**1.4
        r.update(body=P[:o[7]],fleece=F,crown=Cw); return r
