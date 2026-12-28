"""The Shepherd at rest, his clothes read off the painting: outline, fold lines, the wrap on his left arm, the thin places the sun finds.
All curves are in the painting's own pixels (1200x720). Film frame = painting + 20 left, 60 right."""
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
from scipy.ndimage import gaussian_filter
from nz import noise,sm,grid_faces
D0=3.66; K=36/33; PIT=-.072; MPX=2.246/720
class Cam:
    def __init__(s,g,stop): s.C=np.array([-1.36,stop+D0,g+1.06]); f=np.array([0,-1.,PIT]); s.f=f/np.linalg.norm(f); s.r=np.cross(s.f,[0,0,1.]); s.r/=np.linalg.norm(s.r); s.u=np.cross(s.r,s.f); s.stop=stop
    def ray(s,x,y): x=(np.asarray(x,float)+20)/1280-.5; y=.5-np.asarray(y,float)/720; return s.f+s.r*(x*K)[...,None]+s.u*(y*K*9/16)[...,None]
    def at(s,x,y,dep): d=s.ray(x,y); t=(s.C[1]-(s.stop+dep))/-d[...,1]; return s.C+d*t[...,None]
    def px(s,P): q=np.asarray(P)-s.C; z=q@s.f; return np.stack([(q@s.r/z/K+.5)*1280-20,(.5-q@s.u/z/(K*9/16))*720,z],-1)
def line(*p): p=np.array(p,float); f=PI(p[:,1],p[:,0],extrapolate=False); a,b=p[0],p[-1]; return lambda y:np.where(y<a[1],a[0]+(y-a[1])*(p[1,0]-a[0])/(p[1,1]-a[1]),np.where(y>b[1],b[0]+(y-b[1])*(b[0]-p[-2,0])/(b[1]-p[-2,1]),np.nan_to_num(f(np.clip(y,a[1],b[1])))))
def folds(X,Y,R,seed,soft=.55,skew=.18):
    """ridges at the drawn lines, valleys between; every fold its own weight"""
    C=np.stack([r(Y) for r in R],-1); C=np.maximum.accumulate(C+np.arange(len(R))*1e-3,-1); n=len(R); ph=np.zeros_like(X); wd=np.full_like(X,30.)
    for i in range(n-1): a,b=C[...,i],C[...,i+1]; k=(X>=a)&(X<b); ph=np.where(k,i+(X-a)/np.maximum(b-a,1e-3),ph); wd=np.where(k,b-a,wd)
    ph=np.where(X<C[...,0],-(C[...,0]-X)/22.,ph); ph=np.where(X>=C[...,-1],n-1+(X-C[...,-1])/22.,ph)
    q=ph+skew*np.sin(2*np.pi*ph)*.5; c=np.abs(np.cos(np.pi*q)); h=c**soft; r=np.random.RandomState(seed); i=np.round(ph).astype(int); am=(.70+.6*r.uniform(size=n+60))[np.clip(i+30,0,n+59)]; k=np.abs(ph-i)*2; am=am*(1-k**3)+.85*k**3
    return h*am*np.clip(wd/26.,.30,1.35),ph
def bulge(X,L,R,p=2.2): s=np.clip((X-(L+R)/2)/np.maximum((R-L)/2,1),-1,1); return (1-np.abs(s)**p)**(1/p)
# --- mantle
ML=line((150,110),(124,128),(112,150),(95,200),(87,250),(84,290),(112,330),(150,362),(183,388),(198,420),(216,447),(246,466)); MR=line((176,110),(226,119),(250,131),(262,158),(275,195),(285,230),(293,248),(305,268),(313,283),(304,300),(297,324),(305,337),(315,352),(312,371),(300,391),(287,405),(296,417),(299,430),(275,443),(281,455),(288,468))
RID=[line((122,135),(116,190),(119,250),(135,320),(170,380)),line((130,132),(136,170),(150,210),(172,258),(188,310),(203,368),(218,430),(226,455)),line((150,128),(163,175),(185,232),(207,300),(224,360),(238,420),(247,466)),line((185,122),(205,178),(226,232),(247,285),(266,335),(286,372),(302,392)),line((214,124),(222,188),(238,240),(257,290),(277,338),(302,365)),line((238,132),(256,205),(272,262),(287,318),(312,352))]
# --- the wrap over his left forearm (columns)
BX=np.array([71,80,88,95,104,115,120,128,145,165,180,188.]); BT=np.array([279,266,258,253,250,250,251,253,262,285,328,362.]); BB=np.array([297,314,346,388,394,397,378,368,375,385,390,393.])
SW=[line((284,71),(284,95),(278,125),(292,150),(362,188)),line((294,71),(305,95),(303,125),(318,155),(370,188)),line((302,71),(322,92),(324,125),(336,155),(377,188)),line((312,71),(340,92),(341,125),(353,155),(383,188)),line((330,71),(355,92),(357,125),(369,155),(389,188)),line((350,71),(384,95),(388,125),(396,155),(402,188))]
# --- tunic
TL=line((352,119),(400,121),(440,126),(480,130),(520,132),(560,134),(600,136)) if 0 else line((119,352),(121,400),(126,440),(130,480),(132,520),(134,560),(136,605)); TR=line((288,352),(286,450),(284,520),(287,605))
TB=PI([0,.10,.24,.34,.42,.52,.60,.75,.88,1.],[566,567,571,592,599,601,592,586,589,594])
TRI=[line((121,360),(127,440),(137,570)),line((148,380),(158,450),(172,570)),line((160,390),(182,470),(202,535),(210,600)),line((192,400),(208,480),(222,545),(228,600)),line((244,440),(250,520),(252,600)),line((262,440),(265,520),(267,600)),line((283,440),(281,520),(284,600))]
def surf(cam):
    """-> dict name:(V,F,thin,glow)"""
    g=float(cam.C[2]-1.06); o={}
    y=np.linspace(110,468,720)[:,None]; u=np.linspace(0,1,460)[None]; L,R=ML(y),MR(y); wob=1.1*noise(np.c_[y.ravel()/9.,0*y.ravel()],3)[:,None]; X=L+(R-L)*u+wob*np.abs(2*u-1)**8; Y=y+0*X; Y=Y+(2.2*noise(np.stack([X/14.,0*X],-1).reshape(-1,2),5).reshape(X.shape))*sm(Y,425,468)
    h,ph=folds(X+4.5*noise(np.stack([X/40.,Y/60.],-1).reshape(-1,2),6).reshape(X.shape),Y,RID,4); h=.45+(h-.45)*np.clip(.95+.8*noise(np.stack([X/34.,Y/90.],-1).reshape(-1,2),8).reshape(X.shape),.35,1.5); grow=.014+.050*sm(Y,135,300); w=noise(np.stack([X/38.,Y/75.],-1).reshape(-1,2),7).reshape(X.shape); sml=noise(np.stack([ph*2.3,Y/120.],-1).reshape(-1,2),9).reshape(X.shape); tiny=noise(np.stack([ph*6.,Y/34.],-1).reshape(-1,2),10).reshape(X.shape)
    wear=ML(np.minimum(Y,300.)); b=bulge(X,wear-4,np.maximum(MR(Y),285*sm(Y,150,250)+0*Y)+3); top=np.sqrt(np.clip((Y-104)/70.,0,1)); d=.045+.165*b*top+grow*(h-.45)+.010*w+.006*sml+.0022*tiny
    # shoulder blades, the hollow of the spine
    d+=.012*np.exp(-((X-160)/24)**2-((Y-168)/34)**2)+.010*np.exp(-((X-222)/20)**2-((Y-172)/34)**2)
    e=np.minimum(u,1-u)*(R-L); d-=.020*np.exp(-(1-u)*(R-L)/4.)*sm(Y,300,340); zz=sm(Y,330,350)*sm(X-(R-34),0,34); d+=.018*zz*np.sin((Y-337)/17.*np.pi)
    d=np.where((Y>300),np.maximum(d,.07),d); D_=d.copy(); d=d-.055*sm(Y,262,280)*(1-sm(X-(118+(Y-262)*.42),-6,16))*(1-sm(Y,392,404)); d=gaussian_filter(d,(1.6,1.3)); thin=.04+.13*np.exp(-(MR(Y)-X)/9.)*sm(Y,120,170); glow=.42*np.exp(-(MR(Y)-X)/13.)*sm(Y,322,345)+.28*np.exp(-(MR(Y)-X)/5.)*sm(Y,125,160); o['mantle']=(cam.at(X,Y,d),grid_faces(720,460),thin,glow); Dm=D_
    xx=np.linspace(71,188,300)[None]; v=np.linspace(0,1,260)[:,None]; T,B=PI(BX,BT)(xx),PI(BX,BB)(xx); X=xx+0*v; Y=T+(B-T)*v; wq=noise(np.stack([X/30.,Y/24.],-1).reshape(-1,2),13).reshape(X.shape); h,ph=folds(Y+7*wq,X,SW,11,.5,.25); h=.35+(h-.35)*np.clip(.75+1.1*noise(np.stack([X/26.,Y/20.],-1).reshape(-1,2),14).reshape(X.shape),.12,1.5); w=noise(np.stack([X/16.,Y/9.],-1).reshape(-1,2),17).reshape(X.shape); cr=noise(np.stack([X/7.,ph*2.4],-1).reshape(-1,2),18).reshape(X.shape); base=.045+.165*bulge(X,82,290); bb=bulge(X,68,196,2.4)*bulge(v+0*X,0.,1.,3.0)
    vv=np.clip((Y-110)/358*719,0,719); uu=np.clip((X-ML(Y))/np.maximum(MR(Y)-ML(Y),1)*459,0,459); from scipy.ndimage import map_coordinates; under=map_coordinates(gaussian_filter(Dm,(12,46)),[vv,uu],order=1); in_=np.exp(-np.maximum(ML(Y)-X,0)/14.); under=np.where(Y>388,.10,under)*in_+.06*(1-in_)
    d=under+.006+.040*bb+.058*(h-.35)*bb**.5*(.45+.55*sm(X,72,100))+.014*w*bb+.010*cr*bb-.050*sm(X,166,186)*(1-sm(Y,352,380))-.03*(1-sm(v+0*X,0,.10)); o['wrap']=(cam.at(X,Y,gaussian_filter(d,1.2)),grid_faces(260,300),.06+0*X,0*X)
    u=np.linspace(0,1,420)[None]; v=np.linspace(0,1,520)[:,None]; Y=352+(TB(u)-352)*v; L,R=TL(Y),TR(Y); X=L+(R-L)*u; h,ph=folds(X,Y,TRI,21,.6,.15); w=noise(np.stack([X/30.,Y/60.],-1).reshape(-1,2),27).reshape(X.shape); sml=noise(np.stack([ph*2.6,Y/90.],-1).reshape(-1,2),28).reshape(X.shape); fan=sm(Y,350,450); d=-.03+.115*bulge(X,L-2,R+2,2.4)+(.010+.030*fan)*(h-.45)+.008*w+.0035*sml+.03*fan*np.exp(-((X-(150+(Y-400)*.30))/20)**2); d=np.minimum(d,.150); Dt=d; Xt,Yt=X,Y
    pan=sm(X,253,259)*(1-sm(X,287,289)); thin=.04+.02*pan; glow=(.52*pan*(.70+.30*h)+.22*sm(X,226,250)*(1-pan)*(1-h))*sm(Y,440,470); o['tunic']=(cam.at(X,Y,gaussian_filter(d,1.2)),grid_faces(520,420),thin,glow)
    # what stands inside the cloth and stops the sun
    yy=np.linspace(118,596,60)[:,None]; th=np.linspace(0,2*np.pi,40)[None]; c=np.interp(yy,[118,170,300,400,596],[196,190,190,192,192]); hw=np.interp(yy,[118,150,300,400,596],[40,66,72,56,48]); X=c+hw*.8*np.cos(th); P=cam.at(X,yy+0*X,-.02+.045*np.sin(th)); o['core']=(P,grid_faces(60,40,True),0*X,0*X)
    # linings just inside, short of the lit edge
    y=np.linspace(116,462,150)[:,None]; u=np.linspace(.03,1,120)[None]; L,R=ML(y),MR(y)-13; X=L+(R-L)*u; dd=map_coordinates(gaussian_filter(Dm,5),[(y+0*X-110)/358*719,np.clip((X-L)/np.maximum(MR(y)-L,1)*459,0,459)],order=1)-.030; o['core2']=(cam.at(X,y+0*X,dd),grid_faces(150,120),0*X,0*X)
    y=np.linspace(356,592,120)[:,None]; X=TL(y)+3+(np.minimum(TR(y),253)-TL(y)-3)*np.linspace(0,1,120)[None]; dd=.062*bulge(X,TL(y)-2,TR(y)+2,2.4)-.055; dd=np.minimum(dd,.03); yb=TB(np.clip((X-TL(y))/(TR(y)-TL(y)),0,1))-4; o['core3']=(cam.at(X,np.minimum(y+0*X,yb),dd),grid_faces(120,120),0*X,0*X)
    # the staff, tucked in against him
    s=np.linspace(0,1,120)[:,None]**1.25; q=PI([0,.10,.32,.55,1.],[327,318,308,288,262])(s); yv=174+(594-174)*s; th=np.arange(18)*2*np.pi/18; rad=5.6*(1-.12*s)*(1+.05*noise(np.c_[s.ravel()*22,0*s.ravel()],41)[:,None]+.12*np.exp(-((s-.10)/.012)**2)+.10*np.exp(-((s-.27)/.010)**2))*np.sqrt(np.clip(1-(1-np.clip(s/.035,0,1))**2,0,1))*(1+.05*noise(np.stack([np.cos(th)[None]*1.5+0*s,np.sin(th)[None]*1.5+s*24],-1).reshape(-1,2),42).reshape(120,18)); P=cam.at(q+rad*np.cos(th)[None],yv+0*rad,0*rad-.035); P[...,1]+=rad*MPX*np.sin(th)[None]; o['staff']=(P,grid_faces(120,18,True),0*rad,0*rad)
    return o
def hairwarp(cam,H,crown=27.,end=121.):
    """the painting's head of hair: narrow at the crown, falling wide and wavy on his shoulders"""
    q=cam.px(H.reshape(-1,3)); lo,hi=np.percentile(q[:,1],[.05,99.0]); yb=np.linspace(lo,hi,25); a=np.array([np.percentile(q[np.abs(q[:,1]-b)<(hi-lo)/24][:,0],[1.5,98.5]) for b in yb]); y2=crown+(q[:,1]-lo)/(hi-lo)*(end-crown); al,ar=np.interp(q[:,1],yb,a[:,0]),np.interp(q[:,1],yb,a[:,1]); s=(q[:,0]-al)/np.maximum(ar-al,1)
    L=PI([27,32,42,58,74,90,106,122,160],[200,190,182,178,172,165,158,154,152])(np.clip(y2,27,160)); R=PI([27,32,42,58,74,90,106,122,160],[214,226,234,240,243,243,244,248,250])(np.clip(y2,27,160)); x2=L+(R-L)*s; n=noise(np.stack([x2/7.,y2/9.],-1),51); x2+=2.0*n*sm(y2,55,95); C=cam.C; d0=(H.reshape(-1,3)[:,1]-cam.stop); P=cam.at(x2,y2,d0+.05*sm(y2,95,122)); return P.reshape(H.shape)
