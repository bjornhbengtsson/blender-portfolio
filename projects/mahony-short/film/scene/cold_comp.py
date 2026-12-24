"""Cold cut compositor. python cold_comp.py out.mp4 cold.wav | --still f,f out.jpg"""
import sys, os, json, math, subprocess, numpy as np, cv2, cairocffi as cairo
_a=sys.argv; sys.argv=["x"]; import comp as K; sys.argv=_a
import tl2
from comp import ip,peak,c01,out3,crop,RAW,W,H,REPO,HERE,GX,ACC,SPD,ROLL,CT,CR
WH,DM=(1,1,1),(.60,.63,.66); END=tl2.END; FR2=HERE+"/fr2"
B5,B6,B4,MO="Barlow Medium","Barlow SemiBold","Barlow","IBM Plex Mono Medium"
def T(k,s,x,y,size,f=B5,tr=0.,rgb=WH,a=1.,al="l",wipe=1.):
    """tracked type; wipe 0..1 reveals from the left"""
    k.select_font_face(f); k.set_font_size(size); ad=[k.text_extents(c)[4]+tr*size for c in s]; w=sum(ad)-tr*size; x-={"l":0,"c":w/2,"r":w}[al]
    if a<=0 or wipe<=0: return w
    k.save(); k.rectangle(x-6,y-size*1.1,(w+12)*c01(wipe),size*1.5); k.clip(); k.set_source_rgba(*rgb,a)
    for c,v in zip(s,ad): k.move_to(x,y); k.show_text(c); x+=v
    k.restore(); return w
def fit(k,s,f,tr,width): k.select_font_face(f); k.set_font_size(100); return 100*width/(sum(k.text_extents(c)[4]+tr*100 for c in s)-tr*100)
def on(f,a,b,i=7,o=3): return out3((f-a+1)/i) if a<=f<b else 0, c01((b-f)/o) if a<=f<b else 0
def ln(k,p,w=2,a=1.,rgb=WH): k.set_line_width(w); k.set_source_rgba(*rgb,a); k.move_to(*p[0]); [k.line_to(*q) for q in p[1:]]; k.stroke()
def corners(k,x,y,w,h,l,t=2,a=1.):
    for sx,sy in((0,0),(1,0),(0,1),(1,1)): X,Y=x+w*sx,y+h*sy; dx,dy=l*(1-2*sx),l*(1-2*sy); ln(k,[(X+dx,Y),(X,Y),(X,Y+dy)],t,a)
# ---- picture
def cg(f):
    i=cv2.imread(f"{FR2}/{f:05d}.png")
    if i is None: i=np.zeros((1280,720,3),np.uint8)
    g=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY); gm=.74 if f<40 else 1-.30*c01((f-140)/35) if 140<=f<200 else .70 if 200<=f<240 else 1.
    if gm<1: g=cv2.LUT(g,np.clip(255*_x**gm,0,255).astype(np.uint8))
    g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(g,(0,0),1.4); g=cv2.addWeighted(g,1.45,b,-.45,0)
    q=cv2.resize(g,(270,480),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(cv2.subtract(q,90),(0,0),12); g=cv2.add(g,cv2.resize(cv2.convertScaleAbs(q,alpha=.55),(W,H))); return tone(g,1.12)
_x=np.linspace(0,1,256)
def tone(g,gain=1.):                      # mono with cool shadows, neutral highlights
    v=np.clip(_x*gain,0,1); v=v+.06*np.sin((v-.5)*2*np.pi); f=[np.clip(v*255+c*np.sin(np.pi*v),0,255).astype(np.uint8) for c in(5,1,-3)]; return cv2.merge([cv2.LUT(g,q) for q in f])
CL=cv2.createCLAHE(2.2,(6,6)); LINES=np.ones((H,W),np.uint8)*255; LINES[::4]=226; LINES[1::4]=240
def feed(f,h,cx=640,cy=360,color=False):
    c=tl2.clip(f); a=c*30; nb=round((tl2.clip(f+1)-c)*30) if f+1 not in(640,680,720) else 1
    i=crop(RAW[min(int(round(a)),len(RAW)-1)],cx,cy,h,W,H)
    if color: return K.grade(i)
    g=CL.apply(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY)); g=cv2.LUT(g,np.clip((np.maximum(_x-.10,0)*1.12)**1.18*255*(_x>.10),0,255).astype(np.uint8)); return tone(cv2.multiply(g,LINES,scale=1/255))
yy,xx=np.mgrid[0:H,0:W]; VIG=(255*np.clip(1.08-.42*(((xx-W/2)/(W*.72))**2+((yy-H/2)/(H*.62))**2),0,1)).astype(np.uint8); VIG=cv2.merge([VIG]*3)
def dark(img,y0,y1,a): u=np.clip((np.arange(H)-y0)/260,0,1); v=np.clip((y1-np.arange(H))/260,0,1); m=1-a*(u*u*(3-2*u))*(v*v*(3-2*v)); return cv2.multiply(img,cv2.merge([np.repeat((m*255).astype(np.uint8)[:,None],W,1)]*3),scale=1/255)
# ---- real optical-flow tracks on the ground (Lucas-Kanade), body of the rocket masked out
def tracks(f0,f1,h):
    m=np.zeros((720,1280),np.uint8); m[70:650,450:830]=255; cv2.fillPoly(m,[np.array([[640,250],[380,720],[900,720]])],0); cv2.circle(m,(640,320),75,0,-1); out,pts,ids,nid,prev={}, np.zeros((0,1,2),np.float32),[],0,None
    for f in range(f0,f1):
        g=cv2.cvtColor(RAW[int(round(tl2.clip(f)*30))],cv2.COLOR_BGR2GRAY); g=cv2.createCLAHE(3,(8,8)).apply(g); vel={}
        if prev is not None and len(pts):
            q,st,_=cv2.calcOpticalFlowPyrLK(prev,g,pts,None,winSize=(31,31),maxLevel=4); bk,s2,_=cv2.calcOpticalFlowPyrLK(g,prev,q,None,winSize=(31,31),maxLevel=4)
            ok=(st[:,0]==1)&(np.abs(bk-pts).max((1,2))<1.2)&np.array([0<=p[0,0]<1280 and 0<=p[0,1]<720 and m[int(p[0,1]),int(p[0,0])]>0 for p in q]); vel={i:(a-b)[0] for i,a,b,o in zip(ids,q,pts,ok) if o}; pts=q[ok]; ids=[i for i,o in zip(ids,ok) if o]
        if len(pts)<9:
            mm=m.copy(); [cv2.circle(mm,(int(p[0,0]),int(p[0,1])),75,0,-1) for p in pts]; n=cv2.goodFeaturesToTrack(g,9-len(pts),.02,85,mask=mm,blockSize=9)
            if n is not None: pts=np.concatenate([pts,n.astype(np.float32)]); ids+=list(range(nid,nid+len(n))); nid+=len(n)
        prev=g; s=H/h; out[f]=[(i,(p[0,0]-640)*s+W/2,(p[0,1]-360)*s+H/2,vel.get(i,np.zeros(2))*s) for i,p in zip(ids,pts)]
    return out
TRK=tracks(480,560,700)
CALL=(("U4","GPS","MAX-8C",0,1395),("U12","MAG","BMM150",1,1235),("U3","IMU","BMI270",0,1075),("U5","BARO","BMP390",1,1010),("U1","MCU","STM32H750",0,640))
CUTS=(40,80,200,240,280,320,400,480,560,640,680,720)
def big(k,f,a,lab,val,unit,y=1430,size=250):
    w,o=a; T(k,lab,70,y-size*.88,40,B5,.22,DM,o,wipe=w); q=T(k,val,62,y,size,B5,-.01,WH,o,wipe=w*1.5); T(k,unit,62+q+26,y,72,B4,.06,WH,o,wipe=w)
def frame(f):
    x=tl2.clip(f)-tl2.OFFSET; Tm=x-tl2.T0
    if f<280 or 400<=f<480 or 560<=f<640 or f>=720:
        img=cg(f)
        if f>=720: img=cv2.convertScaleAbs(img,alpha=1.0)
    elif f<320: img=feed(f,700-14*(f-280)/40)
    elif f<400: l=f-320; img=feed(f,690-120*math.exp(-l/7))
    elif f<560: img=feed(f,700)
    elif f<680: img=feed(f,700,640-150*c01((f-640)/40))
    else: img=feed(f,(720-110*math.exp(-(f-680)/6))/1.04,600,360,True); hv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV); hv[...,1]=cv2.convertScaleAbs(hv[...,1],alpha=1.3); img=cv2.cvtColor(hv,cv2.COLOR_HSV2BGR)
    amp=0
    if 320<=f<400: amp=15*math.exp(-(f-320)/26)+3
    if 680<=f<720: amp=20*math.exp(-(f-680)/4)
    if amp: img=cv2.warpAffine(img,np.float32([[1,0,amp*math.sin(f*2.3)],[0,1,amp*math.cos(f*3.1)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    if f<680 or f>=720: img=cv2.multiply(img,VIG,scale=1/255)
    if 280<=f<400 or 480<=f<560 or 640<=f<720: img=dark(img,960,2600,.72 if f<680 else .5); img=dark(img,-260,420,.5)
    if 240<=f<280 or 140<=f<200 or f<80: img=dark(img,1080,2100,.8)
    if 400<=f<480: img=dark(img,1080,2100,.55)
    buf=cv2.cvtColor(img,cv2.COLOR_BGR2BGRA); s=cairo.ImageSurface.create_for_data(memoryview(buf).cast("B"),cairo.FORMAT_RGB24,W,H); k=cairo.Context(s); fo=cairo.FontOptions(); fo.set_antialias(cairo.ANTIALIAS_GRAY); fo.set_hint_metrics(cairo.HINT_METRICS_OFF); k.set_font_options(fo)
    J=json.load(open(f"{FR2}/{f:05d}.json")) if os.path.exists(f"{FR2}/{f:05d}.json") else {}
    # ---- standing HUD line: clock left, source right
    if 280<=f<720:
        T(k,f"T{'+' if Tm>=0 else '−'}00:{abs(Tm):04.1f}",70,196,46,MO); src="FLIGHT LOG" if 400<=f<480 or 560<=f<640 else "ONBOARD CAMERA"; T(k,src,1010,194,36,B6,.16,al="r"); ln(k,[(70,226),(1010,226)],2,.35)
        X=lambda t:70+940*(t+1.5)/22.8; ln(k,[(70,226),(X(Tm),226)],3); [ln(k,[(X(t),219),(X(t),233)],2,.9 if Tm>=t else .4) for t in(0,tl2_b,tl2_a,tl2_s)]
    # ---- words
    if f<80:
        w,o=on(f,2,78,10); z=fit(k,"MAHONY",B6,.30,830); T(k,"MAHONY",70,1440,z,B6,.30,WH,o,wipe=w); z=fit(k,"ATTITUDE FILTER",B5,.22,830); T(k,"ATTITUDE FILTER",70,1540,z,B5,.22,DM,on(f,20,78,10)[1],wipe=on(f,20,78,10)[0])
    if 140<=f<200:
        w,o=on(f,140,199,10); z=fit(k,"FLIGHT COMPUTER",B6,.16,830); T(k,"FLIGHT COMPUTER",70,1545,z,B6,.16,WH,o,wipe=w); ln(k,[(70,1455),(70+830*w,1455)],2,.6*o)
    if 200<=f<240:
        for i,(r,n,p,side,y) in enumerate(CALL):
            w,o=on(f,202+4*i,240,6,1); 
            if w<=0 or r not in J: continue
            cx,cy=J[r][0]*W,J[r][1]*H; xe=70 if side==0 else 1010; xs=xe+(1 if side==0 else -1)*150; e=lambda a,b:a+(b-a)*w
            q=22 if r!="U1" else 92; q=62 if r=="U4" else q; corners(k,cx-q,cy-q,2*q,2*q,q*.5,3,o); s0=-1 if side==0 else 1; ly=cy+{"U5":-95,"U12":70}.get(r,0); x1=xe-s0*165; p0=(cx+s0*q,cy); g=lambda a,b:(a[0]+(b[0]-a[0])*w,a[1]+(b[1]-a[1])*w); ln(k,[p0,g(p0,(x1,ly)),g(p0,(xe,ly))],2,.8*o); cy=ly
            al="l" if side==0 else "r"; T(k,n,xe,cy-16,54,B6,.06,WH,o,al,w); T(k,p,xe,cy+36,25,MO,0,DM,o,al,w)
    if 240<=f<280:
        w,o=on(f,241,280,8,1); z=fit(k,"MICROCONTROLLER",B6,.12,830); T(k,"MICROCONTROLLER",70,1450,z,B6,.12,WH,o,wipe=w); w,o=on(f,255,280,8,1); T(k,"EMBEDDED C CODE",70,1545,fit(k,"EMBEDDED C CODE",B5,.2,830),B5,.2,DM,o,wipe=w)
    if 320<=f<400: big(k,f,on(f,324,399),"PEAK ACCELERATION",f"{peak(x,ACC):.1f}","G")
    if 400<=f<480:
        big(k,f,on(f,401,479),"PEAK SPEED" if x>3.56 else "SPEED",f"{peak(x,SPD):.0f}","M/S",1500); 
    if 480<=f<560:
        for i,px,py,v in TRK.get(f,[]):
            if not(40<px<W-40 and 270<py<1180): continue
            corners(k,px-32,py-32,64,64,17,3.5,1); T(k,f"{i:02d}",px+42,py-10,28,MO,0,WH,.85); n=math.hypot(*v)
            if n>1.5: z=min(3,75/n); ln(k,[(px,py),(px+v[0]*z,py+v[1]*z)],3.5,1); k.arc(px,py,5,0,7); k.fill()
        w,o=on(f,482,559); T(k,"ROLL RATE  °/S",70,1240,40,B5,.22,DM,o,wipe=w)
        for y,n,v in((1360,"GYRO",abs(ip(x,GX))),(1512,"CAMERA",abs(float(np.interp(x,CT,CR))))): T(k,n,70,y-6,52,B5,.12,WH,o,wipe=w); T(k,f"{v:.0f}",900,y,150,B5,0,WH,o,"r",w); ln(k,[(70,y+24),(900,y+24)],2,.3*o)
        w,o=on(f,515,559); T(k,"0.999 CORRELATION",70,1606,46,B6,.12,WH,o,wipe=w)
    if 560<=f<640:
        for z,h in((50,500),(100,1000),(150,1500),(200,2000)):
            if f"h{h}" in J: px,py=J[f"h{h}"][0]*W,J[f"h{h}"][1]*H
            if py<262: continue
            hit=ip(x,HI)>=h; T(k,f"{h:,} M",px+26,py+12,38,MO,0,WH if hit else DM,1 if hit else .55)
        px,py=J.get("R",[.5,.5]); px*=W; py*=H; corners(k,px-62,py-78,124,156,26,2.5)
    if 640<=f<680: big(k,f,on(f,641,680,6,1),"APOGEE","2,115","M")
    if 680<=f<720:
        w,o=on(f,682,720,6,1); T(k,"FIRST FLIGHT",70,1390,fit(k,"FIRST FLIGHT",B6,.1,830),B6,.1,WH,o,wipe=w); w,o=on(f,690,720,6,1); T(k,"SUCCESS",70,1580,fit(k,"SUCCESS",B6,.1,830),B6,.1,WH,o,wipe=w)
    if f>=720:
        q=c01((796-f)/14); L=lambda s_,y,fc,tr,a0,rgb,wd=None,sz=None: T(k,s_,540,y,sz or fit(k,s_,fc,tr,wd),fc,tr,rgb,q,"c",out3((f-a0)/9))
        L("MAHONY",1330,B6,.30,724,WH,760); L("ATTITUDE FILTER",1412,B5,.24,729,WH,760); L("FULL FILM + CODE ON GITHUB",1520,B5,.12,742,DM,None,38); L("bjornhbengtsson",1576,MO,0,746,WH,None,40); L("SUN DEVIL ROCKETRY",1660,B5,.22,750,DM,None,30)
    s.flush(); o=cv2.cvtColor(buf,cv2.COLOR_BGRA2BGR)
    for c in CUTS:                        # two-frame signal tear on every cut
        if c<=f<c+2 and c not in(40,80,720):
            r=np.random.default_rng(f)
            for _ in range(7): y=int(r.integers(0,H-160)); h=int(r.integers(12,150)); o[y:y+h]=np.roll(o[y:y+h],int(r.integers(-130,130)),1)
    for h,g in((320,.95),(680,1.),(0,.0)):
        if h<=f<h+6 and g: v=g*(1-(f-h)/6)**2; o=cv2.addWeighted(o,1-v,np.full_like(o,255),v,0)
    if 276<=f<280 or 316<=f<320 or 638<=f<640: o[:]=0
    if f>=788: o=cv2.convertScaleAbs(o,alpha=max(0,(799-f)/11))
    return cv2.subtract(cv2.add(o,K.GP[f%4]),K.GN[f%4])
tl2_b,tl2_a,tl2_s=3.60-tl2.T0,18.72-tl2.T0,21.38-tl2.T0
VZ=-K.col("Velo Z"); HI=np.r_[0,np.cumsum((VZ[1:]+VZ[:-1])/2*np.diff(K.t))]
if __name__=="__main__":
    if sys.argv[1]=="--still":
        r=[cv2.resize(frame(int(q)),(432,768),interpolation=cv2.INTER_AREA) for q in sys.argv[2].split(",")]; n=6
        while len(r)%n: r.append(r[0]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)])); sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",sys.argv[2],"-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","-c:a","aac","-b:a","320k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
    for f in range(END): p.stdin.write(cv2.cvtColor(frame(f),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
