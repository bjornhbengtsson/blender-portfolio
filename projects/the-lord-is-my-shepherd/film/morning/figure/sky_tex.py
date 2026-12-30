"""The painting's sky: a heavy bank from the left, a thinner bar under it, broken open round the sun, clear along the horizon.
Clouds lie on a level sheet so they flatten with distance; each is lit by how much cloud stands between it and the sun."""
import sys; sys.path.append('/home/claude/world'); import numpy as np,cv2,os
from nz import noise,fbm,ridge,sm
W_,H_=3600,1300; AZ=75.; ZT=.80
def make(sun,col,drift=0.):
    a=np.linspace(-AZ,AZ,W_)[None,:]; v=np.linspace(0,1,H_)[:,None]; z=ZT*v**2; el=np.degrees(np.arcsin(z)); A,EL=np.broadcast_arrays(a,el); A=A.astype(np.float32); EL=EL.astype(np.float32)
    # lumps shrink and flatten toward the horizon
    g=1+EL/26.; p=np.stack([(A+drift)/6.2/g,EL/2.35/g],-1); w=np.stack([fbm(p*.8+7,3,3),fbm(p*.8+31,3,4)],-1); q=p+.85*w; big=fbm(q*.62,4,11); puff=1-np.abs(fbm(q*1.25,3,12))*2.6; puf2=1-np.abs(fbm(q*3.1+.5*w,3,14))*2.4; fine=fbm(q*7.,4,13)
    we=2.0*fbm(np.stack([A/7.,EL/3.],-1),4,15)
    low=-1.3+np.interp(A,[-75,-32,-16,-4,3,9,14,20,27,40,75],[5.,7.4,8.0,7.3,8.3,10.0,15.,12.8,9.8,8.6,7.]); bank=sm(EL+we-low,-1.4,3.6)
    if os.environ.get('FINAL'): low=-1.6+np.interp(A,[-75,-32,-16,-4,3,9,14,20,27,40,75],[5.,7.2,7.6,7.7,8.0,8.7,9.8,9.0,8.0,7.2,6.]); bank=sm(EL+we-low,-1.4,3.0)
    b=lambda e0,h,x0,x1: np.exp(-((EL+.55*we-e0)/h)**2)*sm(A,x0-4,x0+4)*(1-sm(A,x1-4,x1+4))
    bar=b(5.9,.95,-24,1)+.85*b(6.8,.65,4,12)+.75*b(6.9,.6,24,34)+.55*b(3.9,.40,-30,-15)
    D=1.05*bank+1.0*bar-.66+.95*big+.50*(puff-.45)+.24*(puf2-.45)+.22*fine; D=D+(.22*bank if os.environ.get('FINAL') else 0); D=D-1.2*(1-sm(EL,2.2,4.2))-.75*sm(fbm(q*.8+50,3,21),.10,.36)*bank; al=sm(D,-.04,.34); th=np.clip(D,0,1.5)
    sa,se=np.degrees(np.arctan2(-sun[0],-sun[1])),np.degrees(np.arcsin(sun[2]/np.linalg.norm(sun))); dx,dy=sa-A,se-EL; L=np.hypot(dx,dy)+1e-3; acc=np.zeros_like(A); 
    for i in range(1,13):
        s=.30*i**1.25; f=np.minimum(s,L); aa=A+dx/L*f; ee=np.clip(EL+dy/L*f,0,90); mx=((aa+AZ)/(2*AZ)*(W_-1)).astype(np.float32); my=(np.sqrt(np.sin(np.radians(ee))/ZT)*(H_-1)).astype(np.float32); acc+=cv2.remap(th.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(.30*1.25*i**.25)
    lit=np.exp(-acc*.34)*.72+.28*np.exp(-th*2.1); lit=lit*(.62+.75*np.clip(puff,0,1)*.7+.45*np.clip(puf2,0,1)*.5); near=np.exp(-L/17.); lit=np.clip(lit*(.45+.95*near)+.38*np.exp(-th*4.5)*near,0,1.3)
    I=lambda x,xp,C:np.stack([np.interp(x,xp,[c[j] for c in C]) for j in range(3)],-1)
    if col: base=I(EL,[0,4,9,18,40],[(.98,.56,.055),(.95,.52,.06),(.72,.33,.07),(.33,.20,.12),(.12,.12,.15)]); cl=I(lit,[0,.10,.28,.55,.9,1.3],[(.030,.022,.026),(.085,.038,.028),(.32,.10,.030),(.80,.30,.045),(1.25,.78,.20),(1.6,1.2,.5)])
    else: g=lambda x:(x,x*1.004,x*1.01); base=I(EL,[0,4,9,18,40],[g(.60),g(.57),g(.42),g(.26),g(.14)]); cl=I(lit,[0,.10,.28,.55,.9,1.3],[g(.030),g(.055),g(.15),g(.42),g(.95),g(1.3)])
    if col and os.environ.get('FINAL'): base=I(EL,[0,3,6,10,18,40],[(1.0,.60,.055),(1.08,.76,.075),(1.02,.66,.07),(.75,.36,.07),(.33,.20,.12),(.12,.12,.15)])
    base=base*(.62+.50*np.exp(-L/24.))[...,None]; return (base*(1-al[...,None])+cl*al[...,None]).astype(np.float32)
if __name__=='__main__':
    for c in(0,1): m=make((-.36,-1.,.09),c); i=slice(int(W_*(75-29)/150),int(W_*(75+29)/150)); t=int(np.sqrt(np.sin(np.radians(14))/ZT)*H_); cv2.imwrite('/tmp/sky%d.jpg'%c,cv2.resize(np.clip(m[:t,i][::-1,:,::-1],0,1)**(1/2.2)*255,(1200,300)))
    cv2.imwrite('/tmp/sky.jpg',np.vstack([cv2.imread('/tmp/sky0.jpg'),cv2.imread('/tmp/sky1.jpg')]))
