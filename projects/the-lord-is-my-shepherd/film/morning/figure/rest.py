"""Him at rest: weight on the staff-side leg, other knee soft, shoulders let down, left hand on John's head, looking down to him. rest(e): e 0 stand -> 1 settled"""
import numpy as np, walk as K, pose
from walk import *
P=dict(dx=-.045,dz=-.012,pl=.055,py=-.10,pp=.045,cl=-.050,cy=.10,cp=.02,hy=.36,hp=.24,hl=.08, wr=(.395,-.140,.768), foL=(.150,-.115,.34), foR=(-.085,.02,-.16), base=(-.435,-.335), grip=(-.375,-.275), shL=-.05, shR=.03)
def rest(**kw):
    p=dict(P,**kw); a={k:x.copy() for k,x in A0.items()}
    a['root']=rz(p['py'])@ry(p['pl'])@rx(p['pp']); dy,dl,dp=p['cy']-p['py'],p['cl']-p['pl'],p['cp']
    for k,u,b in (('spine05',.20,-.01),('spine04',.22,0.),('spine03',.24,-.02),('spine02',.22,-.03),('spine01',.12,-.02)): a[k]=rz(dy*u)@ry(dl*u)@rx(dp*u+b)
    hy=p['hy']-p['cy']; hl=p['hl']-p['cl']; h=p['hp']
    a['neck01']=rx(.03+h*.30)@rz(hy*.30)@ry(hl*.3); a['neck02']=rz(.03+hy*.30)@ry(hl*.3)@rx(h*.3); a['head']=rz(.05+hy*.40)@rx(.10+h*.40)@ry(.015+hl*.4)
    a['clavicle.L']=ry(p['shL'])@A0['clavicle.L']; a['clavicle.R']=ry(p['shR'])@A0['clavicle.R']
    a['lowerarm02.L']=rot(UL,-.10); a.update(HAND(.02))
    root=np.array([p['dx'],p.get('dy',0.),PZ+p['dz']]); T=fk(a,root); FM={}
    for s_ in 'LR':
        x,y,yw=p['fo'+s_]; R=rz(yw); piv=(BALL[s_]+HEEL[s_])/2; Mf=np.eye(4); Mf[:3,:3]=R; Mf[:3,3]=piv-R@piv+np.array([x-F0[s_][0],y-F0[s_][1]+hip0[1]+.03,0]); W=(Mf@np.r_[FA[s_],1])[:3]; FM[s_]=Mf
        k1,k2='upperleg01.'+s_,'lowerleg01.'+s_; H=J(T,k1); H0,M0,W0=J(T0,k1),J(T0,k2),F0[s_]; l1,l2=np.linalg.norm(M0-H0),np.linalg.norm(W0-M0); p.get('raw') or print('reach',s_,round(np.linalg.norm(W-H)/(l1+l2),4)); M,W2=two(H,W,l1,l2,R@np.array([0,-1.,.2])); X0=np.array([1.,0,0]); Xt=n1(R@X0)
        Ra=frame(M-H,Xt)@frame(M0-H0,X0).T@T0[k1][:3,:3]; Rb=frame(W2-M,Xt)@frame(W0-M0,X0).T@T0[k2][:3,:3]; a[k1]=T[RG.par[k1]][:3,:3].T@Ra; a[k2]=Ra.T@Rb; a['foot.'+s_]=Rb.T@R@T0['foot.'+s_][:3,:3]
    T=fk(a,root)
    # left hand laid on John's head
    ks,ke,kf,kw_='upperarm01.L','lowerarm01.L','lowerarm02.L','wrist.L'; H0,M0,W0=J(T0,ks),J(T0,ke),J(T0,kw_); H=J(T,ks); l1,l2=np.linalg.norm(M0-H0),np.linalg.norm(W0-M0); W=np.array(p['wr'])-OFF; M,W2=two(H,W,l1,l2,np.array([.35,1.,-.25])); Ra,Rb=limb(T,a,ks,ke,H,M,W2,H0,M0,W0)
    # palm down, fingers forward and a little out
    d=n1(np.array(p.get('fd',(.62,-.42,-.42)))); pn=np.array(p.get('pn',(.30,-.45,.70))); d0,p0=UL,PNL; Rw=frame(d,pn)@frame(d0,p0).T; tw=twist(Rb.T@Rw,UL); a[kf]=rot(UL,tw*.88); a[kw_]=(Rb@a[kf]).T@Rw; T=fk(a,root)
    # staff held close, upright, some of his weight on it
    Lg=(c0[2]-zf)/ax0[2]-SF['dn']; base=np.array([*p['base'],zf]); g=np.array([*p['grip'],0.]); g[2]=base[2]+np.sqrt(Lg**2-((g-base)[:2]**2).sum()); axs=n1(g-base); Rs=pose.turn(ax0,axs).as_matrix(); Rh=rot(axs,p.get('psi',.10))@Rs
    ks,ke,kf,kw_='upperarm01.R','lowerarm01.R','lowerarm02.R','wrist.R'; W0=J(T0,kw_); W=g+Rh@(W0-c0); H=J(T,ks); H0,M0=J(T0,ks),J(T0,ke); l1,l2=np.linalg.norm(M0-H0),np.linalg.norm(W0-M0); M,W2=two(H,W,l1,l2,np.array([-.45,.55,-1.])); Ra,Rb=limb(T,a,ks,ke,H,M,W2,H0,M0,W0); Rw=Rh@T0[kw_][:3,:3]; tw=twist(Rb.T@Rw,UR); a[kf]=rot(UR,tw*.88); a[kw_]=(Rb@a[kf]).T@Rw; T=fk(a,root); d_=W2-W
    for s_ in 'LR':
        T['foot.'+s_]=FM[s_]@T0['foot.'+s_]
        for k in ORDER:
            if k.startswith('toe') and k.endswith(s_): T[k]=FM[s_]@T0[k]
    top=base+d_+axs*(Lg+SF['dn']); Ms=np.eye(4); Ms[:3,:3]=Rs; Ms[:3,3]=top-Rs@c0; T['staff']=Ms; p.get('raw') or print('twist',round(tw,2),'palm',np.round(J(T,'finger3-1.L')+OFF,3),'tip',np.round(J(T,'finger3-3.L','tail')+OFF,3)); p.get('raw') or print('grip gap',np.round(d_,3),'shoulder L',np.round(J(T,'upperarm01.L')+OFF,3),'hand L',np.round(J(T,'finger3-2.L')+OFF,3),'grip z',round(g[2]+OFF[2],2))
    if p.get('raw'): return T
    return np.concatenate([np.stack([T[k] for k in ORD])@I0,Ms[None]])
if __name__=='__main__':
    import sys,studio as S,cv2,bpy; z=np.load('figure_w4.npz'); C=C0+OFF; S.reset(420,620,10); bpy.context.scene.view_settings.exposure=3.; Mr=rest(**eval('dict(%s)'%(sys.argv[1] if len(sys.argv)>1 else ''))); V=K.Bind(C,k=3)(Mr); ob=S.mesh('b',V,B,S.clay('c',(.5,.45,.4),.8)); st=K.Bind(z['staff_v'],bone=K.BONE['staff'])(Mr); S.mesh('s',st,z['staff_f'],S.clay('w',(.25,.15,.08),.8)); P_=[]
    for i,az in enumerate((180,205,90,0,130)): S.shot('/tmp/rs%d.jpg'%i,(0,0,.92),az,3,4.2,85); P_.append(cv2.imread('/tmp/rs%d.jpg'%i))
    cv2.imwrite('/tmp/rs.jpg',np.hstack(P_))
