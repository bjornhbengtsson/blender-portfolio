"""The storks that were already there, now flying: lifted from the frames, given a wingbeat, and passed behind his head and staff. Nothing else is touched. python birds2.py clean | test f f f"""
import pickle,numpy as np,cv2,sys,os,glob
from birds import proj,OLD,OF,D,W,H
U=pickle.load(open('dump.pkl','rb')); SF=np.array([q[0] for q in U['staff']]); SP=np.array([q[1] for q in U['staff']]); F=OF[:12]
def occ(I,f):                                          # what stands in front of the sky there: his head, his shoulders, the staff
    m=np.zeros((H,W),np.uint8); L=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY); x,y=D['him'][f-50]; (a,b),z,_=proj(f,np.array([[x,y,1.80],[x,y,1.45]])); h=max(b[1]-a[1],10)*1.15; X0,X1=int(max(a[0]-1.0*h,0)),int(min(a[0]+1.05*h,W)); Y0,Y1=int(np.clip(a[1]-.9*h,0,H)),int(np.clip(b[1]+.5*h,0,H))
    if Y1>Y0: r=(L[Y0:Y1,X0:X1]<74).astype(np.uint8); r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); r=cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); m[Y0:Y1,X0:X1]=cv2.dilate(r,np.ones((3,3),np.uint8))
    s=int(np.clip(b[1]+.05*h,0,H)); m[s:,int(max(a[0]-2.*h,0)):int(min(a[0]+2.*h,W))]=1
    p=[np.interp(f,SF,SP[:,k]) for k in(0,1)]; q,_,k=proj(f,np.array([[*p,1.2],[*p,2.15]])); w=int(max(9,.09*k/z[0])); x0,x1=int(max(min(q[0,0],q[1,0])-w,0)),int(min(max(q[0,0],q[1,0])+w,W)); y0,y1=int(np.clip(q[1,1],0,H)),int(np.clip(q[0,1],0,H))
    if y1>y0 and x1>x0+4: R=I[y0:y1,x0:x1].astype(np.float32); bg=np.median(R,axis=1,keepdims=True); r=((bg.mean(-1)-R.mean(-1)>14)).astype(np.uint8); r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((9,3),np.uint8)); m[y0:y1,x0:x1]|=cv2.dilate(r,np.ones((3,3),np.uint8))
    return m
def clean(I,f):
    m=np.zeros((H,W),np.uint8)
    for b in OLD:
        p,z,k=proj(f,b)
        if (z<1).any() or not((p>-40)&(p<[W+40,H+40])).all(): continue
        cv2.fillConvexPoly(m,cv2.convexHull(p.round().astype(np.int32)),1)
    if not m.any(): return I
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))&(1-occ(I,f)); return cv2.inpaint(I,m,4,cv2.INPAINT_TELEA) if m.any() else I
r=np.random.RandomState(9); C=OLD.mean(1); FW=(OLD[:,12]+OLD[:,13]-OLD[:,10]-OLD[:,11])/2; FW[:,2]=0; FW/=np.linalg.norm(FW,axis=1)[:,None]; GO=FW.mean(0); GO/=np.linalg.norm(GO); FW=FW*.45+GO*.55; FW/=np.linalg.norm(FW,axis=1)[:,None]
PH=r.uniform(0,6.28,9); HZ=r.uniform(1.9,2.4,9); GL=r.uniform(0,6.28,9); SPD=5.2; T0=540/24.
def bird(i,t):
    act=np.clip(.62+1.5*np.sin(t*1.05+GL[i]),0,1); act=act*act*(3-2*act); ph=2*np.pi*HZ[i]*t+PH[i]; a1=act*(.58*np.sin(ph)+.10)+(1-act)*.12; a2=act*(.60*np.sin(ph-.9)-.08)-(1-act)*.02
    e=.46; ix,iz=e*np.cos(a1),e*np.sin(a1)+.04; ox,oz=ix+.56*np.cos(a1+a2),iz+.56*np.sin(a1+a2)
    w=np.array([[0,-.42,0],[0,.38,0],[-ix,.10,iz],[-ix,-.16,iz],[-ox,.02,oz],[-ox,-.12,oz],[ix,.10,iz],[ix,-.16,iz],[ox,.02,oz],[ox,-.12,oz],[.04,-.75,-.02],[-.04,-.75,-.02],[.03,.75,.03],[-.03,.75,.03],[.05,.1,-.05],[-.05,.1,-.05]])
    b=.14*np.sin(t*.6+GL[i]); w=np.stack([w[:,0]*np.cos(b)-w[:,2]*np.sin(b),w[:,1],w[:,0]*np.sin(b)+w[:,2]*np.cos(b)],-1); yaw=.10*np.sin(t*.45+PH[i]); f=FW[i]*np.cos(yaw)+np.cross([0,0,1.],FW[i])*np.sin(yaw); R=np.cross(f,[0,0,1.])
    o=C[i]+GO*SPD*(t-T0)+[.8*np.sin(t*.5+PH[i])-.8*np.sin(T0*.5+PH[i]),.8*np.sin(t*.4+GL[i])-.8*np.sin(T0*.4+GL[i]),.6*np.sin(t*.55+GL[i])-.6*np.sin(T0*.55+GL[i])-act*.10*np.sin(ph)]; return o+w[:,:1]*R+w[:,1:2]*f+w[:,2:]*[0,0,1.]
SS=8
def fly(I,f):
    if f<440: return I
    o=None; J=I.astype(np.float32)
    for i in range(9):
        P=[proj(f,bird(i,f/24.+d)) for d in(-.007,.007)]
        if P[0][1].min()<5: continue
        q=np.concatenate([p[0] for p in P]); lo=np.floor(q.min(0)).astype(int)-2; hi=np.ceil(q.max(0)).astype(int)+3
        if (hi<=0).any() or lo[0]>=W or lo[1]>=H: continue
        w,h=hi-lo; a=np.zeros((h,w),np.float32)
        for p in P:
            m=np.zeros((h*SS,w*SS),np.uint8)
            for g in F: cv2.fillPoly(m,[((p[0][g]-lo)*SS*16).round().astype(np.int32)],255,cv2.LINE_AA,4)
            a+=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/510
        if o is None: o=cv2.GaussianBlur(1-occ(I,f).astype(np.float32),(0,0),.7)
        x0,y0=np.maximum(lo,0); x1,y1=min(hi[0],W),min(hi[1],H); a=(np.clip(a*1.15,0,1)[y0-lo[1]:y1-lo[1],x0-lo[0]:x1-lo[0]]*o[y0:y1,x0:x1]*.94)[...,None]; S=J[y0:y1,x0:x1]; J[y0:y1,x0:x1]=S*(1-a)+(S*.12+np.array([12,20,36],np.float32))*a
    return np.clip(J,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='clean':
        os.makedirs('final_nb',exist_ok=True); [cv2.imwrite('final_nb/'+os.path.basename(p)[:-4]+'.png',clean(cv2.imread(p),int(os.path.basename(p)[:4]))) for p in sorted(glob.glob('final/*.jpg'))]; print(len(os.listdir('final_nb')))
    else:
        R=[]
        for f in map(int,sys.argv[2:]): a=fly(clean(cv2.imread('final/%04d.jpg'%f),f),f); R.append(cv2.resize(a[:300,360:920],None,fx=1.6,fy=1.6,interpolation=3))
        cv2.imwrite('/tmp/v.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]))
