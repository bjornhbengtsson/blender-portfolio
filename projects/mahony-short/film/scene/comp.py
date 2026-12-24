"""Cut, type and flight data over the Blender frames. python comp.py out.mp4 | --still f,f,f out.jpg"""
import sys, os, math, subprocess, numpy as np, pandas as pd, cv2, cairocffi as cairo
import tl
REPO=os.environ["REPO"]; HERE=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920
AMB,WHT,DIM=(1,.60,.18),(1,1,1),(.62,.66,.72)
cv2.setNumThreads(2)
c01=lambda x:min(max(x,0.),1.); out3=lambda x:1-(1-c01(x))**3
# ---- data
d=pd.read_csv(REPO+"/data/joseph_squared_flight_data.csv"); t=d.Time.values; col=lambda n:d[n].values
GX=col("Pre-converted Gyro X"); SPD=np.linalg.norm(np.stack([col(f"Velo {k}") for k in "XYZ"],1),axis=1)
ACC=np.linalg.norm(np.stack([col(f"Pre-converted Accel {k}") for k in "XYZ"],1),axis=1)/9.80665
ALT=col("Barometric Altitude"); ALT=ALT-np.median(ALT[:16]); ROLL=np.r_[0,np.cumsum((GX[1:]+GX[:-1])/2*np.diff(t))]; ROLL=np.abs(ROLL-np.interp(tl.T0,t,ROLL))
Q=np.stack([col(f"Unit Quaternion {k}") for k in "WXYZ"],1); NZ=-(2*(Q[:,1]*Q[:,3]-Q[:,0]*Q[:,2])); TILT=np.degrees(np.arccos(np.clip(NZ,-1,1)))
cam=np.load(REPO+"/hud/camera_roll.npy"); good=(cam[:,2]>12)&np.isfinite(cam[:,1]); CT=cam[good,0]-1/60-tl.OFFSET; CR=pd.Series(cam[good,1]).rolling(5,center=True,min_periods=1).median().values
ip=lambda x,a:float(np.interp(x,t,a))
def peak(x,a): m=(t>=tl.T0-.2)&(t<=x); return max(float(a[m].max()) if m.any() else 0,ip(x,a))
# ---- footage
cap=cv2.VideoCapture(REPO+"/media/onboard_raw.mp4"); RAW=[]
while True:
    ok,i=cap.read()
    if not ok: break
    RAW.append(i)
def raw(f):
    """footage for output frame f; sped-up parts average the frames they skip (real motion blur)"""
    a,b=tl.clip(f)*30,tl.clip(f+1)*30 if f+1 not in(48,480,576,624) else tl.clip(f)*30+1
    ids=range(int(round(a)),max(int(round(a))+1,int(round(a+(b-a)*.6)))); ids=[min(i,len(RAW)-1) for i in ids]
    return RAW[ids[0]] if len(ids)==1 else np.mean([RAW[i] for i in ids],0).astype(np.uint8)
def crop(img,cx,cy,h,ow,oh,rot=0):       # centre + height in source px -> ow x oh
    s=oh/h; c,sn=math.cos(rot)*s,math.sin(rot)*s; M=np.array([[c,-sn,ow/2-(c*cx-sn*cy)],[sn,c,oh/2-(sn*cx+c*cy)]])
    o=cv2.warpAffine(img,M,(ow,oh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); b=cv2.GaussianBlur(o,(0,0),2.2); return cv2.addWeighted(o,1.45,b,-.45,0)
_g=np.linspace(0,1,256); GRADE=np.clip((_g+.10*np.sin((_g-.5)*2*np.pi)*.9)*255,0,255).astype(np.uint8)
def grade(o): o=cv2.LUT(o,GRADE); h=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY); return cv2.addWeighted(o,1.06,cv2.merge([h]*3),-.06,0)
def cg(f):
    p=f"{HERE}/fr/{f:05d}.png"
    if not os.path.exists(p): return np.zeros((840 if 384<=f<576 else H,W,3),np.uint8)
    i=cv2.imread(p); o=cv2.resize(i,(W,round(i.shape[0]*1.5)),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(o,(0,0),1.4); o=cv2.addWeighted(o,1.4,b,-.4,0)
    q=cv2.resize(i,(270,round(i.shape[0]*.375)),interpolation=cv2.INTER_AREA); q=cv2.subtract(q,(110,110,110,0)); q=cv2.GaussianBlur(q,(0,0),9); return cv2.add(o,cv2.resize(cv2.convertScaleAbs(q,alpha=.8),(W,o.shape[0]),interpolation=cv2.INTER_LINEAR))
GR=[np.random.default_rng(i).normal(0,1,(H//2,W//2)) for i in range(4)]; GR=[cv2.resize(g,(W,H)) for g in GR]; GP=[cv2.merge([np.clip(g*5,0,255).astype(np.uint8)]*3) for g in GR]; GN=[cv2.merge([np.clip(-g*5,0,255).astype(np.uint8)]*3) for g in GR]
def shade(img,y0,y1,a):                  # darken a band for type, soft edges
    y=np.arange(H); u=np.clip((y-y0)/320,0,1); v=np.clip((y1-y)/320,0,1); m=1-a*(u*u*(3-2*u))*(v*v*(3-2*v)); return cv2.multiply(img,cv2.merge([np.repeat((m*255).astype(np.uint8)[:,None],W,1)]*3),scale=1/255)
# ---- type
def face(k,f,b=False): k.select_font_face(f,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if b else cairo.FONT_WEIGHT_NORMAL)
BLK="Inter Display Black"; MONO="B612 Mono"; SB="Inter Display"
def T(k,s,x,y,size,rgb=WHT,a=1.,f=BLK,al="l",b=False,track=0,shadow=.0):
    face(k,f,b); k.set_font_size(size); adv=[k.text_extents(c)[4]+track for c in s] if track else None
    w=sum(adv)-track if track else k.text_extents(s)[4]; x-= {"l":0,"c":w/2,"r":w}[al]
    if shadow: k.set_source_rgba(0,0,0,shadow*a); k.move_to(x+4,y+6); k.show_text(s) if not track else None
    k.set_source_rgba(*rgb,a)
    if track:
        for c,v in zip(s,adv): k.move_to(x,y); k.show_text(c); x+=v
    else: k.move_to(x,y); k.show_text(s)
    return w
def slam(k,f,f0,s,y,size,rgb=WHT,f1=9999,x=540,fit=930,shadow=.5):
    """word lands from 1.5x in 4 frames, leaves in 3"""
    if not f0<=f<f1: return
    face(k,BLK); k.set_font_size(size); w=k.text_extents(s)[4]; size*=min(1,fit/w); u=(f-f0+1)/4; z=1+.5*(1-out3(u)); a=c01(u*1.6)*c01((f1-f)/3)
    k.save(); k.translate(x,y-size*.36); k.scale(z,z); T(k,s,0,size*.36,size,rgb,a,al="c",shadow=shadow); k.restore()
def tag(k,s,x,y,a=1.):                   # small panel label
    face(k,MONO,True); k.set_font_size(26); w=k.text_extents(s)[4]; k.set_source_rgba(0,0,0,.6*a); k.rectangle(x-14,y-32,w+28,46); k.fill(); k.set_source_rgba(*AMB,a); k.rectangle(x-14,y-32,5,46); k.fill(); T(k,s,x+2,y,26,WHT,a,MONO,b=True)
def line(k,p,w,rgb,a=1.):
    k.set_line_width(w); k.set_source_rgba(*rgb,a); k.set_line_join(cairo.LINE_JOIN_ROUND); k.move_to(*p[0]); [k.line_to(*q) for q in p[1:]]; k.stroke()
SENS=(("IMU","SPIN + G-FORCE"),("MAG","MAGNETIC FIELD"),("BARO","ALTITUDE"),("GPS","POSITION"))
HITS=(0,48,96,120,144,168,192,216,276,288,300,336,384,480,576,624,672)
SEAM=840
def shake(f):
    a=0
    for h,g in((96,16),(276,16),(288,18),(294,14),(300,24),(624,26),(672,14)):
        if f>=h: a+=g*math.exp(-(f-h)/3.2)
    if 336<=f<384: a+=17*math.exp(-(f-336)/30)+5
    if 10<=f<48: a+=7
    return a*math.sin(f*2.4+1),a*math.cos(f*3.1)
def frame(f):
    x=tl.clip(f)-tl.OFFSET; dx,dy=shake(f)
    # ---- picture
    if f<48 or 336<=f<384:
        l=f if f<48 else f-336; h=720-(70*out3(l/40) if f<48 else 150*math.exp(-l/9)); img=grade(crop(raw(f),640,360 if f<48 else 330+30*out3(l/14),h/1.06,W,H,dx*.0006)); img=np.roll(img,(int(dy),int(dx)),(0,1)) if False else cv2.warpAffine(img,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    elif 384<=f<576:
        img=np.zeros((H,W,3),np.uint8); img[:SEAM]=cg(f); v=grade(crop(raw(f),640,372,690,W,H-SEAM)); o=round((1-out3((f-383)/7))*600); img[SEAM+o:]=v[:H-SEAM-o]
    elif 576<=f<672:
        l=f-576
        if f<624: u=c01(l/40); u=u*u*(3-2*u); img=grade(crop(raw(f),640-250*u,360,720/1.03,W,H))
        else: l=f-624; img=grade(crop(raw(f),600,360,(720-120*math.exp(-l/5))/1.05,W,H)); img=cv2.warpAffine(img,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    else:
        img=cg(f)
        if dx or dy: img=cv2.warpAffine(img,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
    if f<48: img=shade(img,60,1000,.55)
    if 48<=f<116: img=shade(img,1050,1700,.75*c01((f-50)/6)*c01((116-f)/5))
    if 120<=f<264: img=shade(img,1000,1700,.72)
    if 336<=f<384: img=shade(img,60,900,.5)
    if 576<=f<672: img=shade(img,900,1760,.66)
    if f>=672: img=shade(img,960,1900,.86)
    buf=cv2.cvtColor(img,cv2.COLOR_BGR2BGRA); s=cairo.ImageSurface.create_for_data(memoryview(buf).cast("B"),cairo.FORMAT_RGB24,W,H); k=cairo.Context(s); fo=cairo.FontOptions(); fo.set_antialias(cairo.ANTIALIAS_GRAY); fo.set_hint_metrics(cairo.HINT_METRICS_OFF); k.set_font_options(fo)
    # ---- words
    if f<48: slam(k,max(f,3),0,"MY CODE",470,215); slam(k,f,12,"FLEW ON",640,185); slam(k,f,24,"THIS ROCKET",800,185,AMB)
    slam(k,f,60,"FLIGHT",1470,190,f1=114); slam(k,f,96,"COMPUTER",1640,190,AMB,f1=114)
    for i,(a,b) in enumerate(SENS):
        f0=120+24*i
        if f0<=f<f0+24: slam(k,f,f0,a,1400,330); slam(k,f,f0+5,b,1510,78,AMB)
    if 216<=f<264: slam(k,f,216,"MICROCONTROLLER",1290,170); slam(k,f,228,"EMBEDDED",1450,170); slam(k,f,240,"C CODE",1625,190,AMB)
    for i,n in enumerate("321"):
        f0=300+12*i; e=min(f0+12,331)
        if f0<=f<e: slam(k,f,f0,n,1150,620,AMB if i==2 else WHT,shadow=.0)
    if 336<=f<384:
        slam(k,f,336,"LIFTOFF",400,200); 
        if f>=342: g=peak(x,ACC); T(k,f"{g:.1f} G",540,640,250 if g>=10 else 250,AMB,c01((f-341)/3),al="c",shadow=.5)
    if 384<=f<576:
        a=c01((f-384)/5); k.set_source_rgba(*AMB,a); k.rectangle(0,SEAM-3,W*out3((f-383)/8),6); k.fill()
        tag(k,"FLIGHT LOG",574,170,a); tag(k,"ONBOARD CAMERA",54,SEAM+64,a)
        def stat(y,lab,val,unit,size,rgb): T(k,lab,560,y,30,DIM,a,MONO,b=True); w=T(k,val,556,y+size*.86,size,rgb,a); T(k,unit,556+w+14,y+size*.86,size*.36,rgb,a)
        if f<480:
            stat(262,"SPEED",f"{peak(x,SPD) if x>3.6 else ip(x,SPD):.0f}","M/S",190,WHT); stat(568,"TILT",f"{ip(x,TILT):.1f}°","",92,WHT); stat(700,"ROLL SINCE LIFTOFF",f"{ip(x,ROLL):,.0f}°","",92,AMB)
            if f>=431: T(k,f"{277.3*2.23694:.0f} MPH",560,492,46,AMB,c01((f-430)/4))
        else:
            stat(258,"ROLL SINCE LIFTOFF",f"{peak(x,ROLL):,.0f}°","",150,AMB)
            X0,X1,Y0,Y1=560,1020,515,692; px=lambda q:X0+(X1-X0)*(q-tl.T0-.4)/(17.2-tl.T0-.4); py=lambda v:Y1-(Y1-Y0)*(abs(v))/430
            line(k,[(X0,Y1),(X1,Y1)],2,DIM,.5); m=(t>tl.T0+.4)&(t<min(x,17.2)); tt,gg=t[m][::3],GX[m][::3]
            mc=(CT>tl.T0+.4)&(CT<min(x,17.2))
            for q,v in list(zip(CT[mc],CR[mc]))[::7]: k.new_path(); k.arc(px(q),py(v),7,0,7); k.set_source_rgba(*AMB,1); k.fill()
            if len(tt)>2: line(k,[(px(q),py(v)) for q,v in zip(tt,gg)],3.5,WHT)
            T(k,"SPIN RATE",X0,478,30,DIM,1,MONO,b=True); w=T(k,"— GYRO",X0,735,26,WHT,1,MONO,b=True); k.new_path(); k.arc(X0+w+42,726,8,0,7); k.set_source_rgba(*AMB,1); k.fill(); T(k,"CAMERA",X0+w+60,735,26,AMB,1,MONO,b=True)
            if f>=540: T(k,"0.999 CORRELATION",X0,785,34,WHT,c01((f-539)/4),MONO,b=True)
    if 576<=f<624:
        slam(k,f,576,"APOGEE",1235,120); T(k,f"{peak(x,ALT):,.0f} M",540,1440,235,AMB,c01((f-576)/3),al="c",shadow=.5); T(k,"6,940 FT ABOVE THE PAD",540,1530,50,WHT,c01((f-600)/4),SB,"c",True) if f>=600 else None
    if 624<=f<672: slam(k,f,624,"FIRST FLIGHT",1310,150); slam(k,f,648,"SUCCESS",1480,185,AMB)
    if f>=672:
        slam(k,f,672,"MAHONY",1330,190); slam(k,f,678,"ATTITUDE FILTER",1440,118,AMB)
        a=c01((f-690)/5); T(k,"FULL FILM + CODE ON GITHUB",540,1535,46,WHT,a,SB,"c",True); T(k,"bjornhbengtsson",540,1597,40,AMB,a,MONO,"c",True); T(k,"Sun Devil Rocketry",540,1662,32,DIM,a,SB,"c",True)
    s.flush(); o=cv2.cvtColor(buf,cv2.COLOR_BGRA2BGR); o=cv2.subtract(cv2.add(o,GP[f%4]),GN[f%4])
    # ---- flashes and fades
    for h,g in((96,.35),(300,.3),(336,1.),(384,.25),(576,.3),(624,1.),(672,.45)):
        if h<=f<h+5: v=g*(1-(f-h)/5)**2; o=cv2.addWeighted(o,1-v,np.full_like(o,255),v,0)
    if 331<=f<336: o=(o*0) if f>=333 else o//3
    if f>=738: o=cv2.convertScaleAbs(o,alpha=(743-f)/6)
    return o
if __name__=="__main__":
    if sys.argv[1]=="--still":
        r=[cv2.resize(frame(int(q)),(432,768),interpolation=cv2.INTER_AREA) for q in sys.argv[2].split(",")]; n=6
        while len(r)%n: r.append(r[0]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)])); sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",sys.argv[2],"-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709","-c:a","aac","-b:a","320k","-shortest","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
    for f in range(tl.END): p.stdin.write(cv2.cvtColor(frame(f),cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); sys.exit(p.wait())
