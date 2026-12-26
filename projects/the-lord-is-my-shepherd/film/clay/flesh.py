"""Muscle, bone and tendon on the body. Sculpted once on the rest pose as a height along the normal, then carried to any pose. Depths in mm."""
import sys; sys.path.insert(0,'.')
import numpy as np, os, head as H, pose, man
n1=lambda v:v/np.linalg.norm(v)
def fine(V0,n=2): B=man.base()[1]['body']; v,f,u=H.compact(V0,B); return H.subdivide(v,f,n)
def sculpt(V0,k=1.,cache='flesh.npy',fresh=False):
    if os.path.exists(cache) and not fresh: return np.load(cache)
    v,f=fine(V0); c=H.Clay(v,f); base=v.copy(); r=pose.Rig(V0); h,t=r.head,r.tail; NN=c.N.copy(); rs=np.random.RandomState(5)
    def limb(a,b,ref,rad):
        """Address the skin of a limb: u along it, angle round it (0 = ref direction, + toward the second axis)."""
        ax=n1(b-a); L=np.linalg.norm(b-a); r0=n1(ref-ax*(ref@ax)); r1=np.cross(ax,r0); d=base-a; s=d@ax; rr=d-s[:,None]*ax; R=np.linalg.norm(rr,axis=1); an=np.arctan2(rr@r1,rr@r0)
        def pt(u,deg): e=np.abs((an-np.radians(deg)+np.pi)%(2*np.pi)-np.pi); m=np.flatnonzero((np.abs(s-u*L)<.010)&(R<rad)&(e<.5)); q=m[np.argsort(e[m]*.03+np.abs(s[m]-u*L))[:6]]; return base[q].mean(0)
        return lambda *q: np.array([pt(*x) for x in q])
    P=lambda path,w,d,e=.25: c.push(path,w,d*k,e,True)
    el,wr=h['lowerarm01.L'],h['wrist.L']; ac=n1(h['finger2-1.L']-h['finger5-1.L']); d0=n1(t['finger3-1.L']-h['finger3-1.L']); pn=n1(np.cross(d0,ac)); pn=pn if pn[2]<0 else -pn; ax=n1(wr-el); rd=np.sign(np.cross(ax,-pn)@ac)       # + = thumb side
    A=limb(el,wr,-pn,.075); a=lambda *q: A(*[(u,g*rd) for u,g in q])
    P(a((-.10,75),(.10,70),(.30,60),(.55,52)),13,7); P(a((.05,15),(.22,10),(.45,8)),12,5.5); P(a((.08,-115),(.25,-125),(.48,-140)),15,6); P(a((.12,150),(.3,160),(.48,170)),13,2.6)
    P(a((.08,42),(.28,34),(.52,30)),4.5,-2.0); P(a((.05,-45),(.3,-52),(.62,-55)),4.5,-1.8); P(a((.62,40),(.78,55)),7,1.6); P(a((.70,-10),(.9,-5)),9,-1.0)
    P(a((.95,-48)),7,3.4); P(a((.97,75)),7,1.8); [P(a((.70,g),(.86,g),(1.0,g)),2.2,1.1) for g in (168,186)]; P(a((.0,-70)),12,3.0); P(a((-.02,168)),12,-2.5)
    P(a((.18,60),(.32,30),(.50,38),(.66,12),(.84,20),(.98,0)),1.7,1.0,.12); P(a((.50,38),(.62,58),(.80,62)),1.5,.8,.15)
    # hand: tendons, knuckles, pads
    def back(p,side=1,off=.012): q=p-pn*off*side; i=c.T.query(q+(-pn*side)*.004)[1]; return base[i]
    for i in (2,3,4,5):
        kn=h[f'finger{i}-1.L']; s=wr*.72+kn*.28; P(np.array([back(s*(1-u)+kn*u) for u in (0,.35,.7,.95)]),2.1,1.25,.2); P(back(kn),5.0,2.4); P(back(h[f'finger{i}-2.L'],off=.008),4.0,1.4); P(back(h[f'finger{i}-3.L'],off=.007),3.6,.4)
        if i<5: kk=h[f'finger{i+1}-1.L']; m=(kn+kk)/2; P(np.array([back(wr*.45+m*.55),back(wr*.15+m*.85),back(m)]),3.6,-1.5)
        P(back((h[f'finger{i}-1.L']+t[f'finger{i}-1.L'])/2,-1,.008),6,.7)
    th=h['finger1-1.L']; P(np.array([back(wr*.75+th*.25,-1),back(th,-1)]),12,5.0); q5=h['finger5-1.L']; P(np.array([back(wr*.7+q5*.3,-1),back(wr*.25+q5*.75,-1)]),10,3.8); pc_=wr*.42+(h['finger3-1.L']+h['finger4-1.L'])/2*.58; P(back(pc_,-1),12,-3.6); k2,k5=h['finger2-1.L'],h['finger5-1.L']; P(np.array([back(wr*.16+k5*.84,-1),back(wr*.24+(k5+k2)*.38,-1),back(wr*.12+k2*.88,-1)]),1.5,-1.0,.15); P(np.array([back(wr*.30+k2*.70,-1),back(wr*.50+(k5+k2)*.25,-1),back(wr*.72+k5*.28,-1)]),1.5,-.9,.15); P(back(h['finger1-2.L'],off=.008),4.5,1.6); P(back(h['finger1-3.L'],off=.007),4,1.)
    v1=[wr*.8+h['finger4-1.L']*.2,wr*.45+h['finger3-1.L']*.3+h['finger4-1.L']*.25,wr*.15+h['finger4-1.L']*.6+h['finger5-1.L']*.25]; P(np.array([back(x) for x in v1]),1.6,.9,.15)
    # lower leg: 0 = front, + = outside
    kn,an=h['lowerleg01.L'],h['foot.L']; L_=limb(kn,an,np.array([0,-1.,0]),.10); s=np.sign(np.cross(n1(an-kn),[0,-1.,0])@np.array([1.,0,0])); l=lambda *q: L_(*[(u,g*s) for u,g in q])
    P(l((.0,0)),17,4.2); P(l((-.03,52)),11,-3.2); P(l((-.03,-52)),11,-3.2); P(l((.12,4)),8,3.0); P(l((.18,-14),(.45,-14),(.80,-18)),4.5,1.7); P(l((.14,32),(.32,30),(.60,22)),12,3.6); P(l((.2,62),(.5,64)),6,-1.8)
    P(l((.10,-128),(.24,-122),(.42,-128)),20,7.5); P(l((.10,142),(.22,138),(.36,142)),17,6.0); P(l((.10,180),(.3,180)),6,-2.4); P(l((.50,-150),(.53,180),(.47,150)),8,-2.6); P(l((.58,180),(.78,180),(.96,180)),5,3.0); P(l((.72,140),(.9,125)),8,-3.2); P(l((.72,-140),(.9,-125)),8,-3.2)
    P(l((.955,-88)),8,4.8); P(l((1.0,95)),8,4.8); P(l((.30,-70),(.42,-48),(.60,-58),(.80,-40)),1.8,1.0,.15)
    ft=base[(base[:,2]<.10)&(base[:,0]>.05)]
    for i in range(1,6):
        k_=f'toe{i}-1.L'
        if k_ not in h: continue
        kn_=h[k_]; top=lambda p: ft[np.argmin(np.hypot(ft[:,0]-p[0],ft[:,1]-p[1])*3-ft[:,2])]; st=an*.55+kn_*.45; P(np.array([top(st*(1-u)+kn_*u) for u in (0,.4,.8,1.)]),2.6,1.5); P(top(kn_),5,1.6)
    # trunk and upper arm: seen in the making-of, and it carries the cloth
    Sc=np.ptp(base[:,2])/1.72; fr=base[(np.abs(base[:,0])<.30)]; F=lambda *q: np.array([fr[np.argmin(np.hypot(fr[:,0]-x*Sc,fr[:,2]-z*Sc)*4+fr[:,1])] for x,z in q]); K=lambda *q: np.array([fr[np.argmin(np.hypot(fr[:,0]-x*Sc,fr[:,2]-z*Sc)*4-fr[:,1])] for x,z in q])
    P(F((.03,1.24),(.09,1.225),(.145,1.255)),9,-3.2); P(F((.06,1.28),(.11,1.29)),30,5); c.push(F((0,1.36),(0,1.26)),7,-2.6*k); c.push(F((0,1.19),(0,1.05)),6,-2.0*k); [P(F((.035,z),(.06,z)),12,2.0) for z in (1.17,1.12,1.07)]; P(F((.085,1.18),(.09,1.05)),7,-2.0); P(F((.025,1.402),(.07,1.405),(.13,1.418)),6,3.0); P(F((.07,1.385),(.13,1.39)),10,-3.0)
    P(K((.05,1.33),(.09,1.24)),24,3.5); c.push(K((0,1.36),(0,1.2),(0,1.02)),8,-3.5*k); P(K((.035,1.15),(.035,1.0)),14,3.5); P(K((.11,1.20),(.10,1.10)),18,3.5)
    U=limb(h['upperarm01.L'],el,-pn,.09); u=lambda *q: U(*[(x,g*rd) for x,g in q]); P(u((.05,40),(.25,30)),22,3.5); P(u((.45,130),(.65,125),(.82,120)),16,4.2); P(u((.40,-60),(.65,-60)),15,3.6); P(u((.35,20),(.42,60)),6,-2.2); P(u((.5,75),(.8,80)),5,-2.0)
    d=((c.V-base)*NN).sum(1); np.save(cache,d); return d
def apply(C,d):
    v,f=fine(C); c=H.Clay.__new__(H.Clay); N=H.normals(v,f); return v+N*d[:,None],f
