"""Original score, synthesised from scratch. 150 BPM, F minor. No samples except the real launch audio.
 python music.py onboard_raw.mp4 out.wav"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, iirnotch, filtfilt
from scipy.io import wavfile
SR=48000; FR=SR//30; BEAT=12*FR; S16=BEAT//4; END=744; DRIVE=.62; N=(END)*FR; rng=np.random.default_rng(7)
bus={k:np.zeros((N+SR*3,2)) for k in("drum","bass","lead","pad","fx","amb")}
f2s=lambda f:int(round(f*FR)); hz=lambda m:440*2**((m-69)/12)
def flt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output="sos"),x,axis=0)
def put(b,x,at,g=1.,pan=0.):
    if x.ndim==1: x=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.414
    at=int(at); x=x[:max(0,len(bus[b])-at)]; bus[b][at:at+len(x)]+=x*g
_t={}
def saw(f,n,ph=0.):                      # band-limited saw from a per-note wavetable
    H=max(1,int(min(17000/f,400)));
    if H not in _t:
        w=np.arange(4097)/4096*2*np.pi; _t[H]=sum(np.sin(h*w)/h for h in range(1,H+1))*.6
    p=(ph+np.arange(n)*f/SR)%1*4096; i=p.astype(int); r=p-i; return _t[H][i]*(1-r)+_t[H][i+1]*r
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def gate(n,rel=.012): e=np.ones(n); r=int(rel*SR); e[-r:]=np.linspace(1,0,r); e[:96]*=np.linspace(0,1,96); return e
def sweepf(x,f0,f1,k="low"):             # moving filter: crossfaded blocks
    B=2048; n=len(x); out=np.zeros(n+2*B); w=np.hanning(2*B+1)[:-1]; x=np.pad(x,(B,3*B)); 
    for j in range(0,n+B,B):
        c=f0*(f1/f0)**min(j/n,1); seg=sosfilt(butter(2,min(c,22000),k,fs=SR,output="sos"),x[max(j-2048,0):j+2*B])[-2*B:]; m=min(2*B,len(out)-j); out[j:j+m]+=(seg*w)[:m]
    return out[B:B+n]
noise=lambda n:rng.standard_normal(n)
# ---- drums
def kick(hard=1.):
    n=int(.36*SR); t=np.arange(n)/SR; f=46+210*np.exp(-t/.018)+50*np.exp(-t/.07); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.16); x=np.tanh(x*(1.6+2.2*hard)); x[:240]+=.5*noise(240)*np.linspace(1,0,240); x[-600:]*=np.linspace(1,0,600); return x
def clap():
    n=int(.3*SR); x=np.zeros(n)
    for d in(0,.009,.019): i=int(d*SR); x[i:]+=noise(n-i)*np.exp(-np.arange(n-i)/SR/(.012 if d<.015 else .10))
    s=np.sin(2*np.pi*190*np.arange(n)/SR)*np.exp(-np.arange(n)/SR/.05); return np.tanh(flt(flt(x,900,"high"),9500,"low")*.8+s*.7)
def hat(d): n=int(max(d*5,.03)*SR); return flt(noise(n),7500,"high",4)*np.exp(-np.arange(n)/SR/d)*.5
def crash(d=1.1): n=int(2.4*SR); return flt(np.stack([noise(n),noise(n)],1),4200,"high")*np.exp(-np.arange(n)/SR/d)[:,None]*.35
def impact(g=1.,d=.5):
    n=int(1.8*SR); t=np.arange(n)/SR; f=34+90*np.exp(-t/.06); x=np.tanh(2.6*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/d)); y=flt(noise(n),2600,"low")*np.exp(-t/.09)*1.1; return (x*.8+y)*g
def clank(p=1.): n=int(.35*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*p*t+i)*np.exp(-t/(.05+.05/(i+1))) for i,f in enumerate((523,1187,1873,2741,4120)))*.25+flt(noise(n),3000,"high")*np.exp(-t/.008)*.5
def tick(p): n=int(.05*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*p*t)*.5+flt(noise(n),2500,"high")*.6)*np.exp(-t/.006)
K,Kh,CL=kick(.4),kick(1.),clap()
kicks=[]
def kk(f,hard=0,g=.95): kicks.append(f2s(f)); put("drum",Kh if hard else K,f2s(f),g)
# ---- 0-48 hook: launch audio carries it, heartbeat subs under the words
for f,g in((0,.8),(12,.8),(24,1.)): put("fx",impact(.9,.35),f2s(f),g)
# ---- 48-264 build
prog=[41,41,44,39]                       # F F Ab Eb
def bassnote(m,n,cut0,cut1,drive): 
    x=saw(hz(m),n)+saw(hz(m)*1.006,n,.3)+.8*np.sin(2*np.pi*hz(m-12)*np.arange(n)/SR); return np.tanh(sweepf(x,cut0,cut1)*drive)*gate(n)
pat=[1,0,1,1,0,1,1,0,1,0,1,1,0,1,1,1]
for bar0,cut in((48,(500,250)),(96,(700,300)),(144,(1000,400)),(192,(1500,500)),(240,(2300,700))):
    for s in range(16):
        f=bar0+s*3
        if f>=300: break
        if pat[s] : put("bass",bassnote(29+(12 if s in(3,11) else 0)+(3 if bar0==192 else 0)-(2 if bar0==240 else 0),int(S16*.9),*cut,1.5),f2s(f),.42)
for f in range(48,264,12): kk(f)
for f in range(48,264,3):
    if f>=96: put("drum",hat(.018 if f%6 else .035),f2s(f),.22+.12*(f%12==6),.3 if f%6 else -.3)
for f in range(108,264,24): put("drum",CL,f2s(f),.6)
import csv,os                             # parts landing: ticks on the picture's own schedule
for i in range(60): u=rng.random(); put("fx",tick(1500+1600*u),f2s(48+9+33*u+rng.uniform(-2,2)),rng.uniform(.12,.3),1.2*rng.random()-.6)
put("fx",impact(1.,.5),f2s(96),.8); put("fx",clank(.7),f2s(96),.5); put("fx",crash(.5),f2s(96),.6)
def stab(ms,n,cut,g=1.):
    x=np.zeros((n,2))
    for m in ms:
        for d,p in((-.09,-.7),(-.04,.5),(0,0),(.05,-.4),(.1,.8)): y=saw(hz(m+d),n,rng.random()); x+=np.stack([y*(1-p)/2,y*(1+p)/2],1)
    x=flt(x,cut,"low"); return x*(env(n,.003,.22)*gate(n))[:,None]*.16*g
def whoosh(n,f0,f1): x=sweepf(noise(n),f0,f1,"low"); x=flt(x,250,"high"); return x
w=whoosh(f2s(20),300,7000)*np.linspace(0,1,f2s(20))**2; put("fx",w,f2s(100),.5)
for i,ch in enumerate(((53,60,65),(56,60,68),(58,65,70),(60,67,72))):   # one rising stab per sensor
    f=120+24*i; put("lead",stab(ch,int(.55*SR),3500+900*i),f2s(f),1.1); put("lead",stab(ch,int(.18*SR),2500+900*i),f2s(f+9),.55); put("fx",impact(.7,.18),f2s(f),.6); put("fx",clank(1+.12*i),f2s(f),.35)
for s in range(16): put("lead",stab(((60,67,72),(63,68,75))[s//8],int(.13*SR),1200+s*420),f2s(216+3*s),.5+.03*s)
put("fx",impact(1,.4),f2s(216),.8); put("fx",crash(.6),f2s(216),.6)
# ---- 264-336 the rocket closes, roll + riser, one beat of air
for f,g,p in((276,.9,.8),(288,1.,.7),(294,.8,.9),(300,1.15,.55)): put("fx",impact(1.,.42),f2s(f),g); put("fx",clank(p),f2s(f),.8); kicks.append(f2s(f))
for a,b,st in((264,300,3),(300,318,1.5),(318,330,.75)):
    for f in np.arange(a,b,st): e=(f-264)/66; put("drum",flt(CL,300+1400*e,"high"),f2s(f),.16+.38*e)
n=f2s(66); u=np.linspace(0,1,n); ph=np.cumsum(hz(41)*2**(u*3))/SR
r=sum(((ph*d+i*.3)%1*2-1) for i,d in enumerate((1,1.007,.993)))*.16; put("lead",sweepf(r,500,9000)*u**1.5,f2s(264),.9); put("fx",sweepf(noise(n),500,13000,"low")*u**2.2,f2s(264),.42)
for f,m in((300,77),(312,77),(324,77)): n=int(.13*SR); put("fx",np.sign(np.sin(2*np.pi*hz(m)*np.arange(n)/SR))*gate(n)*.35,f2s(f),.55)   # 3 2 1
# ---- 336-672 drop
A=[(41,(53,60,65,68,72)),(37,(53,56,61,65,68)),(44,(51,56,60,63,72)),(39,(51,55,58,63,70))]     # Fm Db Ab Eb
hook=[72,None,75,72,None,77,75,None,72,None,70,72,None,68,70,None]
def pluck(m,n):
    x=saw(hz(m),n)+saw(hz(m)*1.005,n,.4)+.6*saw(hz(m-12)*.997,n,.2); return np.tanh(sweepf(x,7000,1200)*.8)*env(n,.002,.13)*gate(n)
def growl(m,n,k):                         # FM bass, movement on 16ths
    t=np.arange(n)/SR; f=hz(m); mod=np.sin(2*np.pi*f*2*t)*(1+3.5*k)*np.exp(-t/.12); x=np.sin(2*np.pi*f*t+mod)+.7*saw(f,n)+.7*saw(f*1.008,n,.5); return np.tanh(flt(x,900+2600*k,"low")*1.9)*gate(n)
put("fx",impact(1.2,.9),f2s(336),1.3); put("fx",crash(1.2),f2s(336),1.2)
for b in range(7):
    b0=336+48*b; root,ch=A[b%4]; last=b==6; r=root-12 if root>=41 else root
    for q in range(4):
        kk(b0+12*q,1,1.05)
        if q%2: put("drum",CL,f2s(b0+12*q),.85)
        put("drum",hat(.06),f2s(b0+12*q+6),.5,.15)
    if b%2: kk(b0+45,1,.7)
    for s in range(16): put("drum",hat(.014),f2s(b0+3*s),.22 if s%2 else .3,.5 if s%2 else -.5)
    for s in range(16):
        if s%4==0: continue
        put("bass",growl(r+(12 if s in(3,7,14) else 0),int(S16*.95),(.3,.9,.55,1.)[(s+b)%4]),f2s(b0+3*s),.5)
    n=f2s(12*4); t=np.arange(n)/SR; put("bass",np.sin(2*np.pi*hz(r)*t)*gate(n),f2s(b0),.55)
    x=np.zeros((n,2))
    for m in ch:
        for d in(-.13,-.06,0,.06,.13): y=saw(hz(m+d),n,rng.random()); p=d*6; x+=np.stack([y*(1-p)/2,y*(1+p)/2],1)
    put("pad",flt(flt(x,250,"high"),(5200 if b>=2 else 3600),"low")*gate(n,.03)[:,None],f2s(b0),.10)
    if b>=1:
        for s,m in enumerate(hook):
            if m is None: continue
            if b%4==3 and s>10: m+=5
            put("lead",pluck(m,int(.24*SR)),f2s(b0+3*s),.42,-.15); put("lead",pluck(m+12,int(.2*SR)),f2s(b0+3*s),.16,.35)
    if b in(2,4,5): put("fx",crash(.7),f2s(b0),.7)
for f in np.arange(612,624,1.5): put("drum",CL,f2s(f),.3+.04*(f-612))
put("fx",impact(1.1,.6),f2s(624),1.1); put("fx",whoosh(f2s(20),300,9000)*np.linspace(0,1,f2s(20))**2,f2s(604),.5); put("fx",whoosh(f2s(14),300,9000)*np.linspace(0,1,f2s(14))**2,f2s(370),.4)
# ---- 672 end hit, chord rings, hook answers once
put("fx",impact(1.2,.8),f2s(672),1.3); put("fx",crash(1.1),f2s(672),1.); kk(672,1); n=f2s(72); x=np.zeros((n,2))
for m in(29,41,53,60,65,68,72):
    for d in(-.1,0,.1): y=saw(hz(m+d),n,rng.random()); x+=np.stack([y*(.5-d*3),y*(.5+d*3)],1)
u=np.arange(n)/SR; put("lead",np.stack([sweepf(x[:,c],7000,500) for c in(0,1)],1)*np.exp(-u/.9)[:,None],f2s(672),.13)
for f,m in((696,84),(702,80),(708,77),(720,84),(726,80),(732,77)): put("lead",pluck(m,int(.2*SR)),f2s(f),.2,.2)
# ---- sidechain: everything ducks under the kick
T=N+SR*3; duck=np.ones(T); dl=int(.26*SR); shape=1-.85*np.exp(-np.arange(dl)/SR/.075)
for k in kicks: m=min(dl,T-k); duck[k:k+m]=np.minimum(duck[k:k+m],shape[:m])
for b,a in(("bass",1.),("pad",1.),("lead",.55)): bus[b]*=(1-a*(1-duck))[:,None]
# echo on the lead, short bright room on the hits
d=int(S16*3); L=bus["lead"]
for i,g in((1,.30),(2,.14)): e=np.zeros_like(L); e[d*i:]=L[:-d*i]; bus["pad"]+=flt(e[:,::-1] if i%2 else e,600,"high")*g
t=np.arange(int(1.1*SR))/SR; ir=np.stack([flt(noise(len(t))*np.exp(-t*6),6000,"low") for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
snd=bus["fx"]*.5+bus["drum"]*.12+L*.35; rv=np.stack([fftconvolve(snd[:,c],ir[:,c])[:T] for c in(0,1)],1); rv=flt(rv,220,"high")*.45
# ---- the real launch: pad beeper notched out, loud where the pictures are real
import tl
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout; v=np.frombuffer(raw,"<f4").reshape(-1,2).astype(float)
for h in(1,2,3): bb,aa=iirnotch(2110*h,12,SR); v=filtfilt(bb,aa,v,axis=0)
v/=np.percentile(np.abs(v),99.7)
def real(c0,f0,f1,g,fo=6):
    a=int(c0*SR); n=min(f2s(f1-f0),len(v)-a); x=np.tanh(v[a:a+n]*1.2).copy(); m=min(f2s(fo),n); x[-m:]*=np.linspace(1,0,m)[:,None]; x[:480]*=np.linspace(0,1,480)[:,None]; put("amb",x,f2s(f0),g)
real(tl.clip(0),0,48,.95,2); real(tl.clip(336),336,480,.42,40); real(tl.clip(624),624,672,.35,10)
drm=bus["drum"]; dl_=flt(drm,180,"low"); drm=dl_*.62+(drm-dl_)*1.5
bs=bus["bass"]; bl=flt(bs,150,"low"); bm=np.tanh(flt(bs,150,"high")*2.4)*.55; bs=bl*.5+bm*1.25
fx=bus["fx"]; fl=flt(fx,150,"low"); fx=fl*.55+(fx-fl)*1.15
mix=drm+bs+bus["lead"]*2.3+bus["pad"]*2.1+fx+bus["amb"]*1.1+rv*1.3
hp=flt(mix,2200,"high",1); mix=mix+hp*.55
mute=np.ones(T); a,b=f2s(331),f2s(336); mute[a:b]=0; mute[a-400:a]=np.linspace(1,0,400); mix*=mute[:,None]   # the breath before liftoff
a=f2s(47); mix[a:f2s(48)]*=np.linspace(1,.1,f2s(1))[:,None]
mix=flt(mix,28,"high")[:N]; low=sosfiltfilt(butter(2,120,"low",fs=SR,output="sos"),mix,axis=0); mix+=(low.mean(1,keepdims=True)-low)   # mono lows
m=f2s(8); mix[-m:]*=np.linspace(1,0,m)[:,None]**1.5
from scipy.ndimage import minimum_filter1d, uniform_filter1d
mix/=np.percentile(np.abs(mix),99); mix=np.tanh(mix*.8)/.8*DRIVE
pk=np.abs(mix).max(1); W=int(.004*SR); g=np.minimum(1,.82/np.maximum(pk,1e-6)); g=uniform_filter1d(minimum_filter1d(g,2*W+1),W); mix=np.clip(mix*g[:,None],-.86,.86)
wavfile.write(sys.argv[2],SR,(mix*32767).astype(np.int16))
for a,b in((0,48),(48,120),(120,216),(216,264),(264,331),(336,480),(480,624),(624,672),(672,744)):
    s=mix[f2s(a):f2s(b)].mean(1); X=np.abs(np.fft.rfft(s))**2; fq=np.fft.rfftfreq(len(s),1/SR); tot=X.sum(); bands=[round(100*X[(fq>=l)&(fq<h)].sum()/tot) for l,h in((20,120),(120,500),(500,2000),(2000,6000),(6000,20000))]; print(a,b,"rms dB",round(20*np.log10(s.std()),1),bands)
