"""One seamless sheep, sculpted from its bones. x forward, y left, z up, metres. A style dial runs from the measured Awassi to a storybook one."""
import numpy as np
from skimage.measure import marching_cubes
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
STY=[ # hs head size, ml muzzle length, es eye size, ef eyes turned forward, lf leg length, bw body width, nk neck length, rn roman nose, lg leg thickness, op eye opening
 dict(name='1 TRUE AWASSI',hs=1.,ml=1.,es=1.,ef=0.,hw=1.,lf=1.,bw=1.,nk=1.,rn=1.,lg=1.,op=1.,ear=1.),
 dict(name="2 THE PAINTER'S SHEEP",hs=1.05,ml=.94,es=1.14,ef=.10,hw=1.02,lf=.95,bw=1.06,nk=.95,rn=.85,lg=1.05,op=1.02,ear=1.02),
 dict(name='3 GENTLE REALISM',hs=1.20,ml=.84,es=1.42,ef=.22,hw=1.07,lf=.88,bw=1.12,nk=.90,rn=.65,lg=1.12,op=1.08,ear=1.08),
 dict(name='4 STORYBOOK',hs=1.38,ml=.74,es=1.66,ef=.36,hw=1.17,lf=.76,bw=1.22,nk=.80,rn=.40,lg=1.25,op=1.14,ear=1.15),
 dict(name='5 CARVED',hs=1.62,ml=.64,es=1.85,ef=.46,hw=1.30,lf=.66,bw=1.34,nk=.70,rn=.25,lg=1.32,op=1.16,ear=1.15),
 dict(name='THE SHEEP',hs=1.06,ml=.93,es=1.16,ef=.19,hw=1.035,lf=.95,bw=1.06,nk=.95,rn=.80,lg=1.05,op=1.,ear=1.02,soul=1)]
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def cone(p,a,b,ra,rb,sq=1.):
    a,b=np.array(a,float),np.array(b,float); ab=b-a; q=p-a; h=np.clip((q@ab)/(ab@ab),0,1); d=q-h[...,None]*ab
    if sq!=1.: d=d*np.array([1,1/sq,1])
    return (np.linalg.norm(d,axis=-1)-(ra+(rb-ra)*h))*(min(1,sq))
def ell(p,c,r,R=None):
    q=p-np.array(c); q=q@R.T if R is not None else q; r=np.array(r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1)+1e-9; return k0*(k0-1)/k1
XW=.90
class Sheep:
    def __init__(s,st,pitch=.62,turn=0.,seed=0):
        s.st=st; s.lf=st['lf']; s.drop=.42*(1-st['lf']); s.th=pitch; s.turn=turn; nk=st['nk']
        s.H0=np.array([.245+.225*nk,0,.60+.262*nk-s.drop]); c,q=np.cos(pitch),np.sin(pitch); ct,cq=np.cos(turn),np.sin(turn); s.A=np.array([c*ct,c*cq,-q]); s.Y=np.array([-cq,ct,0]); s.B=np.cross(s.A,s.Y); s.HS=st['hs']*1.03
        a,b,y=.082,.0095,(.0385-.006*st['ef'])*st['hw']; n=np.array([.36+1.05*st['ef'],.90-.35*st['ef'],.16]); n/=np.linalg.norm(n); s.er=.0135*st['es']/st['hs']**.35; s.ec=np.array([a,y+.001-(s.er-.0135)*.80,b+(s.er-.0135)*.15]); s.en=n
    def h2w(s,l): return s.H0+s.HS*(l[...,0:1]*s.A+l[...,1:2]*s.Y+l[...,2:3]*s.B)
    def w2h(s,p): q=(p-s.H0)/s.HS; return np.stack([q@s.A,q@s.Y,q@s.B],-1)
    def squash(s,l):
        """shorter muzzles: beyond the eyes the face is compressed"""
        ml=s.st['ml']; a=l[...,0]; a=np.where(a>.085,.085+(a-.085)/ml,a); return np.stack([a,l[...,1]/s.st['hw'],l[...,2]],-1)
    def head(s,l,fine=True):
        st=s.st; q=s.squash(l); q=q.copy(); y=np.abs(q[...,1]); p=np.stack([q[...,0],y,q[...,2]],-1); rn=st['rn']
        d=ell(p,(.040,0,-.004),(.060,.045,.047)); k=.018
        br=[(.045,.0,.020,.029),(.105,.0,.0185+.012*rn,.0245),(.160,.0,.006+.0125*rn,.0215),(.205,.0,-.0100+.006*rn,.0195)]
        for i in range(3): d=smin(d,cone(p,br[i][:3],br[i+1][:3],br[i][3],br[i+1][3]),k)
        d=smin(d,cone(p,(.065,.0,-.016),(.200,0,-.026),.041,.0245),k); d=smin(d,cone(p,(.050,.024,-.050),(.185,.007,-.050),.0245,.0135),.016); d=smin(d,ell(p,(.075,.026,-.026),(.048,.022,.034)),.016)
        d=smin(d,ell(p,(.212,.0,-.021),(.026,.0265,.0265)),.012); d=smin(d,ell(p,(.219,.0105,-.0335),(.017,.0125,.0115)),.007); d=smin(d,ell(p,(.198,0,-.0535),(.021,.0150,.0115)),.008)
        q=l.copy(); p=np.stack([p[...,0],np.abs(l[...,1]),p[...,2]],-1); hw=st['hw']; pw=p/np.array([1,hw,1])
        # brow, orbit rim, cheekbone running forward from the eye
        ec=s.ec; er=s.er; d=smin(d,ell(p,(ec[0]-.003,ec[1]-.007,ec[2]+er*.70),(er*1.45,er*.90,er*.72)),.016); d=smin(d,np.linalg.norm(p-(ec-s.en*er*.22),axis=-1)-er*1.13,.018); d=smin(d,cone(p,(ec[0]+er*.8,ec[1]-.004,ec[2]-er*1.15),(.150,.020*hw,-.014),.0085,.006),.014)
        if fine:
            # lids: a thin shell on the ball, opened along an almond that tilts down toward the nose
            e=p-ec; n=s.en; u=np.array([1.,0,.36 if st.get('soul') else -.09]); u=u-(u@n)*n; u/=np.linalg.norm(u); v=np.cross(n,u); v=v if v[2]>0 else -v; U,V,Nn=e@u,e@v,e@n; w=er*1.02; hu=er*.50*st['op']; hl=er*.37*st['op']; uu=np.clip(U/w,-1,1); up=hu*.98*(1-np.abs(uu)**2.1)*(1+.14*uu)+.02*er*uu; lo=-hl*(1-np.abs(uu)**2.3)-.10*er*uu
            if st.get('soul'): up=er*.66*np.clip(1-np.abs(uu+.06)**2.3,0,1)**.80+.03*er*uu-.10*er*sm(uu,.55,1.); lo=-er*.47*np.clip(1-np.abs(uu)**2.2,0,1)**.85-.10*er*sm(uu,.35,1.)
            R_=np.linalg.norm(e,axis=-1); lid=np.abs(R_-er*1.075)-er*.088; op=np.maximum(np.maximum(V-up,lo-V),np.maximum(np.abs(U)-w,-Nn)); d=np.maximum(d,-(R_-er*1.02)); d=smin(d,np.where(Nn>-er*.3,lid,9.),er*.10); d=-smin(-d,op+0*d,er*.05); d=np.maximum(d,-(R_-er*1.004))
            fold=np.abs(V-(up+er*.42))-.0; d=d+.0010*st['es']*np.exp(-(fold/(er*.10))**2)*np.exp(-(U/(er*.95))**4)*(Nn>0)*np.exp(-((R_-er*1.2)/(er*.3))**2)          # crease above the lid
            if st.get('soul'):
                on=(Nn>0)*np.exp(-((R_-er*1.15)/(er*.35))**2); d=d-.00115*st['es']*np.exp(-((V-(lo-er*.27))/(er*.17))**2)*np.exp(-(U/(er*.95))**4)*on+.0006*st['es']*np.exp(-((V-(lo-er*.52))/(er*.12))**2)*np.exp(-(U/(er*.8))**4)*on-.0011*st['es']*np.exp(-((V-(up+er*.20))/(er*.14))**2)*np.exp(-(U/(er*1.0))**4)*on
            nt=np.minimum(cone(pw,(.2335,.0060,-.0135),(.2265,.0170,-.0045),.0031,.0042),cone(pw,(.2265,.0170,-.0045),(.2160,.0205,-.0075),.0042,.0014)); d=-smin(-d,nt,.0045)
            ph=np.maximum(np.abs(q[...,1])-.0010,np.abs(p[...,2]+.026)-.014); d=d+.0022*np.exp(-(q[...,1]/.0022)**2)*sm(p[...,0],.212,.226)*sm(-p[...,2],.010,.020)*(1-sm(-p[...,2],.040,.046))
            ml=-.0425+.010*sm(.205-p[...,0],0,.055); mo=np.exp(-((p[...,2]-ml)/.0019)**2)*sm(p[...,0],.150,.170); d=d+.0030*mo; d=d-.0016*np.exp(-((p[...,2]-ml-.0065)/.0045)**2)*sm(p[...,0],.165,.195)
        return d*s.HS*min(1,st['ml'])*.9
    def body(s,p):
        x_=p[...,0]; bk=.013*np.exp(-((x_+.27)/.10)**2)-.015*np.exp(-((x_-.03)/.13)**2)+.006*np.exp(-((x_-.20)/.06)**2); p=np.stack([np.where(x_<0,x_/XW,x_),p[...,1],p[...,2]-bk*sm(p[...,2],.40,.56)],-1)      # shorter behind, a living back line
        st=s.st; dz=s.drop; bw=st['bw']; y=np.abs(p[...,1]); q=np.stack([p[...,0],y,p[...,2]+dz],-1); lz=np.where(p[...,2]<.42*s.lf,p[...,2]/s.lf,p[...,2]+dz); L=np.stack([p[...,0],y,lz],-1); g=st['lg']; k=.05
        d=ell(q,(.09,0,.560),(.255,.103*bw,.142)); d=smin(d,ell(q,(-.10,0,.540),(.265,.112*bw,.135*bw**.3)),k); d=smin(d,ell(q,(-.31,0,.585),(.145,.098*bw,.100)),k); d=smin(d,cone(q,(.215,0,.655),(-.33,0,.652),.040,.040),k); d=smin(d,ell(q,(.275,0,.505),(.105,.080*bw,.110)),.06)
        by=.0
        for a,b,ra,rb,kk in (((.165,.050*bw,.655),(.278,.078*bw,.515),.040,.045,.055),((.278,.078*bw,.510),(.205,.086*bw,.425),.045,.040,.045)): d=smin(d,cone(q,a,b,ra,rb),kk)
        f=y*0+.080*bw**.6; yy=.080*bw**.6
        for a,b,ra,rb,kk in (((.205,yy,.430),(.232,yy,.255),.037,.0205,.03),((.236,yy,.245),(.232,yy,.105),.0150,.0132,.010),((.232,yy,.095),(.258,yy,.050),.0150,.0160,.010)): d=smin(d,cone(L,a,b,ra*g,rb*g),kk)
        d=smin(d,ell(L,(.238,yy,.243),(.0215*g,.0205*g,.029)),.012); d=smin(d,ell(L,(.229,yy,.095),(.0185*g,.0180*g,.0175)),.010); d=smin(d,ell(L,(.217,yy,.083),(.007*g,.012*g,.008)),.005)
        hy=.076*bw**.6
        for a,b,ra,rb,kk in (((-.315,.052*bw,.610),(-.240,.080*bw,.462),.088,.052,.065),((-.240,.080*bw,.452),(-.392,hy,.275),.048,.0195,.045),((-.420,hy,.288),(-.345,hy,.400),.0095,.022,.018)): d=smin(d,cone(q if a[2]>.5 else L,a,b,ra*(1 if a[2]>.4 else g),rb*(g if b[2]<.3 else 1)),kk)
        d=smin(d,ell(q,(-.385,.050*bw,.545),(.062,.052*bw,.105)),.045); d=smin(d,ell(L,(-.402,hy,.262),(.0215*g,.0175*g,.030)),.012); d=smin(d,ell(L,(-.422,hy,.288),(.0125*g,.0115*g,.014)),.008); d=smin(d,cone(L,(-.402,hy,.250),(-.386,hy,.105),.0160*g,.0140*g),.010); d=smin(d,ell(L,(-.387,hy,.095),(.0185*g,.0180*g,.0175)),.010); d=smin(d,cone(L,(-.386,hy,.093),(-.357,hy,.050),.0150*g,.0160*g),.010)
        # the fat tail: two lobes, a notch, the tip turned up between
        tl=ell(q,(-.452,.034,.505),(.040,.044,.085)); tl=smin(tl,ell(q,(-.458,.043,.452),(.042,.043,.050)),.02); tl=smin(tl,cone(q,(-.395,0,.640),(-.440,.012,.560),.036,.036),.03); d=smin(d,tl,.022)
        # neck: deep, narrow, set into the shoulders
        n1=np.array([.245,0,.590]); H=s.H0+[0,0,dz]; m=(n1+H)/2+[-.004,0,.012]; h1=H-np.array([.012,0,.018])
        d=smin(d,cone(p+np.array([0,0,dz]),n1,m,.108,.074,.80),.05); d=smin(d,cone(p+np.array([0,0,dz]),m,h1,.074,.052*s.HS**.6,.84),.03); return d
    def hoof(s,p):
        p=np.stack([np.where(p[...,0]<0,p[...,0]/XW,p[...,0]),p[...,1],p[...,2]],-1)
        g=s.st['lg']; bw=s.st['bw']; y=np.abs(p[...,1]); o=np.full(p.shape[:-1],9.)
        for x0,y0 in((.258,.080*bw**.6),(-.357,.076*bw**.6)):
            for m in(-1,1):
                a=np.array([x0,y0+m*.0095*g,.046*s.lf]); b=np.array([x0+.021*g,y0+m*.0118*g,.012]); q=np.stack([p[...,0],y,p[...,2]],-1); c=cone(q,a,b,.0112*g,.0142*g); c=np.maximum(c,-p[...,2]+.001); c=np.maximum(c,(p[...,0]-x0-.0)*.55+(p[...,2]-.052*s.lf)*.83-.004); o=np.minimum(o,c)
        return o
    def full(s,p,fine=False):
        l=s.w2h(p); far=np.linalg.norm(p-s.h2w(np.array([.10,0,-.01])),axis=-1)>.27*s.HS; b=s.body(p); h=np.where(far,np.linalg.norm(p-s.h2w(np.array([.10,0,-.01])),axis=-1)-.18*s.HS,9.); 
        if (~far).any(): h[~far]=s.head(l[~far],fine)
        return smin(b,h,.022*s.HS)
    def grid(s,lo,hi,vx,fine):
        ax=[np.arange(a,b+vx,vx) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); V=np.concatenate([s.full(G[i:i+16],fine) for i in range(0,len(ax[0]),16)]); v,f,_,_=marching_cubes(V,0.); return np.array(lo)+v*vx,f[:,::-1]
    def meshes(s,vh=.0016,vb=.0048):
        """head fine, body coarser, meeting inside the neck where wool covers; same surface on both sides"""
        c=s.h2w(np.array([.10,0,-.01])); r=.20*s.HS; H=s.grid(c-[r,r*.72,r],c+r*np.array([1,.72,1]),vh,True); nd=np.array([.62,0,.78]); np_=s.H0-nd*.035; fh=H[0][H[1]].mean(1); w=s.w2h(fh); cut=((fh-np_)@nd>-.004)|((w[:,0]>-.002)&(w[:,2]>-.092)); H=(H[0],H[1][cut])
        B=s.grid([-.56,-.24*s.st['bw'],-.004],[.70,.24*s.st['bw'],s.H0[2]+.12*s.HS],vb,False); fb=B[0][B[1]].mean(1); w=s.w2h(fb); cut=((fb-np_)@nd<.004)&~((w[:,0]>.004)&(w[:,2]>-.086)&(np.linalg.norm(w,axis=1)<.3)); B=(B[0],B[1][cut])
        ax=[np.arange(a,b,.0022) for a,b in(((-.42),.33),(-.14*s.st['bw'],.14*s.st['bw']),(-.002,.075))]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); v,f,_,_=marching_cubes(s.hoof(G),0.); F=(np.array([a[0] for a in ax])+v*.0022,f[:,::-1]); return H,B,F
    def ear(s,m,droop=.0):
        """a leaf rolled at the root, opening and hanging: outer and inner face"""
        e=s.st['ear']/s.HS**.35; nu,nv=46,23; t=np.linspace(0,1,nu)[:,None]; v=np.linspace(-1,1,nv)[None,:]; L=.150*e/s.HS; W=.040*e/s.HS*np.sin(np.pi*np.clip(t*.93+.055,0,1))**.70*(1+.10*np.sin(np.pi*t)); W[-1]=0
        ang=.62+droop+.88*sm(t,.0,.70); a=np.cumsum(np.r_[np.zeros((1,1)),np.full((nu-1,1),L/(nu-1))]*1,0); dy=np.cumsum(np.cos(ang)*L/(nu-1),0); dz=-np.cumsum(np.sin(ang)*L/(nu-1),0); c=np.stack([.010-.006*t,.022*s.st['hw']+dy,.020+dz],-1); roll=1.25*(1-sm(t,0,.45))+.42; ph=v*roll; r=W/np.maximum(np.sin(np.minimum(roll,1.5)),.3)
        nrm=np.stack([0*t-np.sin(.55),np.cos(.55)*np.sin(ang),np.cos(.55)*np.cos(ang)],-1); k_=.55; fr=np.stack([0*t+np.cos(k_),np.sin(k_)*np.sin(ang),np.sin(k_)*np.cos(ang)],-1); f=np.cos(.55); tw=fr*f+nrm*np.sin(.55)*0; X=(r*np.sin(ph))[...,None]*fr; Z=(r*(np.cos(ph)-np.cos(roll)))[...,None]*nrm; P=c+X+Z; N_=np.sin(ph)[...,None]*fr*0+nrm*np.cos(ph)[...,None]; N_=N_+np.sin(ph)[...,None]*fr; N_/=np.linalg.norm(N_,axis=-1,keepdims=True); th=(.0022*(1-t*.6))[...,None]/s.HS; O=np.concatenate([(P+N_*th).reshape(-1,3),(P-N_*th).reshape(-1,3)]); i=np.arange(nu*nv).reshape(nu,nv); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); k=nu*nv; ed=np.r_[i[:,0],i[-1,1:],i[::-1,-1][1:]]; e2=np.stack([ed[:-1],ed[1:],ed[1:]+k,ed[:-1]+k],-1); F=np.concatenate([q[:,::-1],q+k,e2]); O[:,1]*=m; F=F if m>0 else F[:,::-1]; return s.h2w(O),F,k
    def eye(s,m,look=(0,0)):
        th=np.linspace(0,np.pi*.62,60); ph=np.arange(96)*2*np.pi/96; n=s.en*[1,m,1]; g=n+np.array([look[0],m*look[1]*0,0])+np.array([0,0,look[1]]); g/=np.linalg.norm(g); up=s.A*0; W_=np.array([0,0,1.]); v=np.array([W_@s.A,W_@s.Y,W_@s.B]); v=v-(v@g)*g; v/=np.linalg.norm(v); u=np.cross(v,g); D=np.stack([np.outer(np.sin(th),np.cos(ph)),np.outer(np.sin(th),np.sin(ph)),np.outer(np.cos(th),0*ph+1)],-1).reshape(-1,3); bul=1+.035*np.exp(-(np.arccos(np.clip(D[:,2],-1,1))/.62)**4); P=s.ec*[1,m,1]+s.er*bul[:,None]*(D[:,:1]*u+D[:,1:2]*v+D[:,2:]*g); i=np.arange(59)[:,None]*96; j=np.arange(96)[None]; F=np.stack([i+j,i+(j+1)%96,i+96+(j+1)%96,i+96+j],-1).reshape(-1,4); return s.h2w(P),F[:,::-1] if 0 else F,D
if __name__=='__main__':
    import time
    for i in(0,2,4):
        t=time.time(); S=Sheep(STY[i]); H,B,F=S.meshes(.003,.008); print(STY[i]['name'],[len(a[0]) for a in(H,B,F)],round(time.time()-t,1))
