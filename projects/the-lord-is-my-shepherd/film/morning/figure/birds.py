"""Storks on passage: lifts the frozen birds and midges out of the finished frames and flies living ones through. python birds.py clean | test f f f"""
import pickle,numpy as np,cv2,sys,os,glob
cv2.setNumThreads(2); D=pickle.load(open('cams.pkl','rb')); W,H=1280,720
def proj(f,P):
    M,ln,sw,fd,fs=D['cam'][f]; q=(np.asarray(P,float)-M[:3,3])@M[:3,:3]; z=-q[...,2]; k=ln/sw*W; return np.stack([W/2+k*q[...,0]/np.maximum(z,1e-3),H/2-k*q[...,1]/np.maximum(z,1e-3)],-1),z,k
def world(f,u,v,d):
    M,ln,sw,_,_=D['cam'][f]; k=ln/sw*W; return M[:3,:3]@(np.array([(u-W/2)/k,-(v-H/2)/k,-1.])*d)+M[:3,3]
BUG=D['ob']['insects'][0].reshape(70,54,3); OLD,OF=D['ob']['storks']; OLD=OLD.reshape(9,16,3)
def clean(I,f):
    m=np.zeros((H,W),np.uint8); M,ln,sw,fd,fs=D['cam'][f]; L=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32); sd=np.sqrt(np.maximum(cv2.blur(L*L,(25,25))-cv2.blur(L,(25,25))**2,0)); med=cv2.medianBlur(I,21).astype(np.int16)
    for b in OLD:
        p,z,k=proj(f,b)
        if (z<1).any() or not((p>-40)&(p<[W+40,H+40])).all(): continue
        cv2.fillConvexPoly(m,cv2.convexHull(p.round().astype(np.int32)),1); 
    m=cv2.dilate(m,np.ones((7,7),np.uint8)); n=np.zeros_like(m)
    for b in BUG:
        p,z,k=proj(f,b)
        if (z<.12).any(): continue
        c=p.mean(0); r=np.abs(p-c).max()+.5*(ln*ln/fs)*abs(z.mean()-fd)/z.mean()/(fd*1000-ln)/sw*W+3.5
        if r>40 or not(-r<c[0]<W+r and -r<c[1]<H+r): continue
        x,y=int(np.clip(c[0],0,W-1)),int(np.clip(c[1],0,H-1))
        if med[y,x].mean()>105 and sd[y,x]<16: cv2.circle(n,(int(c[0]),int(c[1])),int(r),1,-1)
    m=((m|n)>0).astype(np.uint8); return cv2.inpaint(I,m,4,cv2.INPAINT_TELEA) if m.any() else I
# ---- the living ones
F0,F1=415,696; r=np.random.RandomState(3); A=world(470,1190,95,78.); B=world(696,965,92,185.); VEL=(B-A)/((696-470)/24.); FW=VEL/np.linalg.norm(VEL); RT=np.cross(FW,[0,0,1.]); RT/=np.linalg.norm(RT); UP=np.cross(RT,FW)
OFF=np.array([[0,0,0],[-3.4,-3.2,.3],[3.1,-3.8,-.4],[-6.6,-7.0,.9],[6.8,-7.4,.2],[-10.4,-10.2,.4],[10.0,-12.0,-.7],[-13.1,-15.5,1.3],[4.4,-15.0,1.6]])+r.normal(0,.55,(9,3)); PH=r.uniform(0,6.28,9); HZ=r.uniform(1.75,2.15,9); GL=r.uniform(0,6.28,9)
def bird(i,t):                                        # one bird at time t (s): beats, then glides, body rising against the stroke
    act=np.clip(.5+1.6*np.sin(t*.95+GL[i]),0,1); act=act*act*(3-2*act); ph=2*np.pi*HZ[i]*t+PH[i]; a1=act*(.62*np.sin(ph)+.10)+(1-act)*.07; a2=act*(.70*np.sin(ph-.95)-.10)-(1-act)*.05; sw_=act*.10*np.cos(ph); fold=1-act*.20*np.clip(np.cos(ph-.5),0,1)
    V=[];P=[]
    for s in(1,-1):
        e=np.array([s*.44*np.cos(a1),.08,.44*np.sin(a1)+.04]); t_=e+np.array([s*.60*fold*np.cos(a1+a2),-.10+sw_,.60*fold*np.sin(a1+a2)]); k=len(V); V+=[[s*.03,.17,.04],e+[0,.05,0],t_+[0,.03,0],t_+[0,-.12,0],e+[0,-.24,0],[s*.03,-.20,.03]]; P+=[[k,k+1,k+4,k+5],[k+1,k+2,k+3,k+4]]
    k=len(V); V+=[[0,.86,.02],[.035,.45,.03],[.075,.18,-.02],[.06,-.20,0],[.05,-.42,.01],[.012,-.80,-.03],[-.012,-.80,-.03],[-.05,-.42,.01],[-.06,-.20,0],[-.075,.18,-.02],[-.035,.45,.03]]; P+=[list(range(k,k+11))]
    k=len(V); V+=[[0,.45,.06],[0,.18,.10],[0,-.35,.05],[0,-.42,-.02],[0,.05,-.09],[0,.45,0]]; P+=[list(range(k,k+6))]
    b=.16*np.sin(t*.7+GL[i]); V=np.array(V,float); V=np.stack([V[:,0]*np.cos(b)-V[:,2]*np.sin(b),V[:,1],V[:,0]*np.sin(b)+V[:,2]*np.cos(b)],-1)*1.12
    o=OFF[i]+[.5*np.sin(t*.41+PH[i]),.6*np.sin(t*.33+GL[i]),.45*np.sin(t*.52+PH[i])-act*.07*np.sin(ph)]; q=o+V; return A+VEL*(t-470/24.)+np.array([0,0,1.])*1.6*np.sin((t-19.6)*.35)+q[:,:1]*RT+q[:,1:2]*FW+q[:,2:]*UP,P
SS=8
def fly(I,f):
    I=I.astype(np.float32)
    if f>=F0:
        for i in range(9):
            pr=[]; 
            for d in(-.012,0,.012): V,P=bird(i,f/24.+d); p,z,k=proj(f,V); pr.append(p)
            al=np.concatenate(pr); lo=np.floor(al.min(0)).astype(int)-2; hi=np.ceil(al.max(0)).astype(int)+3
            if (hi<=0).any() or lo[0]>=W or lo[1]>=H or z.min()<5: continue
            w,h=hi-lo; a=np.zeros((h,w),np.float32)
            for p in pr:
                m=np.zeros((h*SS,w*SS),np.uint8)
                for q in P: cv2.fillPoly(m,[((p[q]-lo)*SS*16).round().astype(np.int32)],255,cv2.LINE_AA,4)
                a+=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255/3
            x0,y0=np.maximum(lo,0); x1,y1=min(hi[0],W),min(hi[1],H); a=cv2.GaussianBlur(a,(0,0),.5)[y0-lo[1]:y1-lo[1],x0-lo[0]:x1-lo[0],None]*.90; S=I[y0:y1,x0:x1]; lum=np.clip((S.mean(-1,keepdims=True)-205)/50,0,1); a=a*(1-.55*lum); I[y0:y1,x0:x1]=S*(1-a)+(S*.20+np.array([14,22,38],np.float32))*a
    # midges, never still
    t=f/24.; G=cv2.GaussianBlur(I,(0,0),4)
    for j in range(70):
        q=BUG[j].mean(0)+np.array([.10*np.sin(2.1*t+j)+.045*np.sin(7.3*t+2.1*j)+.018*np.sin(17*t+j),.10*np.sin(1.7*t+3*j)+.05*np.sin(6.1*t+j),.07*np.sin(2.6*t+5*j)+.04*np.sin(8.2*t+1.3*j)+.015*np.sin(19*t+2*j)]); p,z,k=proj(f,q); M,ln,sw,fd,fs=D['cam'][f]
        if z<.5 or not(6<p[0]<W-7 and 6<p[1]<H-7): continue
        c=.5*(ln*ln/fs)*abs(z-fd)/z/(fd*1000-ln)/sw*W; rad=.0058*k/z; sg=np.hypot(max(rad*.55,.45),c*.5); x,y=int(p[0]),int(p[1]); vis=float(np.clip((G[y,x].mean()-125)/40,0,1)); am=min(.75,.62*(rad*.55)**2*1.9/sg**2)*vis
        if am<.02 or sg>4: continue
        n=int(3*sg)+1; x0,x1,y0,y1=max(x-n,0),min(x+n+1,W),max(y-n,0),min(y+n+1,H); yy,xx=np.mgrid[y0:y1,x0:x1]; a=am*np.exp(-((xx-p[0])**2+(yy-p[1])**2)/2/sg**2)[...,None]; I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-a)+np.array([20,38,62])*a
    return np.clip(I,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='clean':
        os.makedirs('final_clean',exist_ok=True)
        for p in sorted(glob.glob('final/*.jpg')):
            o='final_clean/'+os.path.basename(p)[:-4]+'.png'
            if not os.path.exists(o): cv2.imwrite(o,clean(cv2.imread(p),int(os.path.basename(p)[:4])),[1,1])
        print('clean',len(os.listdir('final_clean')))
    else:
        R=[]
        for f in map(int,sys.argv[2:]): c=clean(cv2.imread('final/%04d.jpg'%f),f); a=fly(c,f); R.append(a[:400])
        cv2.imwrite('/tmp/v.jpg',np.vstack(R))
