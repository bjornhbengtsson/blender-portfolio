"""Fills between rendered frames by following how every pixel moves, then encodes. python interp.py out.mp4 [last]"""
import cv2,numpy as np,glob,os,subprocess,sys
import birds2 as birds; D='final_nb'; K={int(os.path.basename(f)[:4]):f for f in glob.glob(D+'/*.png')}; ks=sorted(K); END=int(sys.argv[2]) if len(sys.argv)>2 else ks[-1]; W,H=1280,720; h0,w0=720,1280
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0); dis.setPatchSize(12); dis.setPatchStride(6); dis.setVariationalRefinementIterations(3)
Y,X=np.mgrid[0:h0,0:w0].astype(np.float32); g=lambda a:cv2.createCLAHE(2.,(8,8)).apply(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)); wp=lambda a,m:cv2.remap(a,X+m[...,0],Y+m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def inv(F,t):                     # flow seen from the in-between moment
    m=F*t; 
    for _ in range(3): m=t*cv2.remap(F,X-m[...,0],Y-m[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return m
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%(W,H),'-r','24','-i','-','-vf','fade=t=in:st=0:d=0.5,fade=t=out:st=%.2f:d=0.9'%((END-ks[0])/24-.85),'-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
def out(a,f): b=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); b=birds.fly(b,f); s=cv2.GaussianBlur(b,(0,0),1.1); p.stdin.write(cv2.cvtColor(cv2.addWeighted(b,1.12,s,-.12,0),cv2.COLOR_BGR2RGB).tobytes())
A=cv2.resize(cv2.imread(K[ks[0]]),(w0,h0),interpolation=cv2.INTER_CUBIC)
for a,b in zip(ks[:-1],ks[1:]):
    if a>=END: break
    out(A,a); B=cv2.resize(cv2.imread(K[b]),(w0,h0),interpolation=cv2.INTER_CUBIC); n=b-a
    if n>1:
        ga,gb=g(A),g(B); F,Bk=dis.calc(ga,gb,None),dis.calc(gb,ga,None)
        for i in range(1,n):
            t=i/n; ma,mb=inv(F,t),inv(Bk,1-t); a_,b_=wp(A,-ma),wp(B,-mb)
            fa=cv2.remap(F,X-ma[...,0],Y-ma[...,1],1,borderMode=1); fb=cv2.remap(Bk,X-mb[...,0],Y-mb[...,1],1,borderMode=1); inc=np.linalg.norm(fa+fb,axis=2); ea=np.linalg.norm(fa+cv2.remap(Bk,X+fa[...,0]*(1-t),Y+fa[...,1]*(1-t),1,borderMode=1),axis=2); eb=np.linalg.norm(fb+cv2.remap(F,X+fb[...,0]*t,Y+fb[...,1]*t,1,borderMode=1),axis=2); wa=(1-t)/(1+ea**2); wb=t/(1+eb**2); w=cv2.GaussianBlur(wa/(wa+wb),(0,0),1.2)[...,None]; out(np.clip(a_*w+b_*(1-w),0,255).astype(np.uint8),a+i)
    A=B
out(A,END); p.stdin.close(); p.wait(); print('ok',END)
