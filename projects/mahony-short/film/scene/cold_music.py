"""Cold score: 90 BPM, D. Drone, ticks, braams, half-time industrial drums, real launch audio. python cold_music.py raw.mp4 out.wav"""
import sys, os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"music.py")).read(); src=src[:src.index("# ---- 0-48 hook")].replace("END=744","END=800").replace("default_rng(7)","default_rng(21)")
exec(src); import tl2
TT=np.arange(N+SR*3)/SR; secs=lambda f:f/30
def dist(x,g): return np.tanh(x*g)/np.tanh(g)
def braam(m,dur=2.2,g=1.,bright=2600):
    n=int(dur*SR); t=np.arange(n)/SR; x=np.zeros((n,2))
    for k,(o,a) in enumerate(((0,1.),(12,.9),(19,.35),(24,.55))):
        for d in(-.12,-.03,.05,.13): y=saw(hz(m+o+d)*1.,n,rng.random()); p=d*6; x+=np.stack([y*(1-p)/2,y*(1+p)/2],1)*a
    x=np.stack([sweepf(x[:,c],bright,260) for c in(0,1)],1); e=np.minimum(t/.012,1)*np.exp(-t/(dur*.42)); return dist(x*.42,1.8)*(e*gate(n,.2))[:,None]*g
def anvil(p=1.,d=.5):                    # struck steel, inharmonic
    n=int(1.6*SR); t=np.arange(n)/SR; x=sum(np.sin(2*np.pi*f*p*t+i*1.7)*np.exp(-t/(d/(1+i*.45)))*a for i,(f,a) in enumerate(((211,1),(467,.8),(743,.7),(1189,.6),(1723,.5),(2617,.4),(3911,.3)))); return x*.22+flt(noise(n),2500,"high")*np.exp(-t/.010)*.6
def snare():
    n=int(.9*SR); t=np.arange(n)/SR; x=flt(flt(noise(n),700,"high"),8500,"low")*np.exp(-t/.13)+np.sin(2*np.pi*np.cumsum(150+90*np.exp(-t/.02))/SR)*np.exp(-t/.09)*.9; return dist(x*.8,2.2)*.8+anvil(1.5,.18)[:n]*.35
SN,KK=snare(),kick(1.)
def blip(f0,d,g): n=int(d*SR); return np.sin(2*np.pi*f0*np.arange(n)/SR)*gate(n,.004)*g
def revhit(x): return x[::-1]*np.linspace(0,1,len(x))[(slice(None),)+(None,)*(x.ndim-1)]
# drone: two detuned lows and a breath of filtered noise, whole piece except the hold and the colour change
def drone(a,b,g,m=26):
    n=f2s(b-a); t=np.arange(n)/SR; lf=.75+.25*np.sin(2*np.pi*t*.75); x=np.stack([saw(hz(m+12)*q,n,.1)+saw(hz(m+12)*q*1.004,n,.6)+.6*saw(hz(m+19)*q,n) for q in(.998,1.002)],1); x=flt(x,420,"low")*lf[:,None]*.22+flt(np.stack([noise(n),noise(n)],1),900,"low")*.012; e=np.minimum(np.arange(n)/(.15*SR),1)*np.minimum((n-np.arange(n))/(.05*SR),1); put("pad",x*e[:,None],f2s(a),g)
drone(0,280,1.); drone(320,640,.8); drone(720,800,.8)
def ticks(a,b,g,step=5):
    for i,f in enumerate(np.arange(a,b,step)): put("drum",tick(3400 if i%4 else 2300),f2s(f),g*(1 if i%4==0 else .5+.2*(i%2)),.45*(-1)**i)
ticks(0,280,.55); 
# 0-80 two cuts, two strikes
for f,m,g in((0,26,.95),(40,25,.8),(80,26,1.)): put("lead",braam(m,2.0),f2s(f),.55*g); put("fx",impact(1.,.6),f2s(f),.9*g); put("fx",anvil(.8,.6),f2s(f),.45*g)
# 80-200 the push in: pulse tightens, filter opens
for i,f in enumerate(np.arange(80,196,10)):
    u=i/12; n=int(.3*SR); x=saw(hz(38),n)+saw(hz(38.08),n,.4); put("bass",dist(sweepf(x,300+1500*u,200),1.6)*env(n,.003,.13),f2s(f),.42+.2*u)
    if i%2==0: put("drum",KK,f2s(f),.45+.25*u)
for f in(100,120,140,160): put("fx",anvil(1.3,.3),f2s(f+5),.13,.4)
n=f2s(50); put("fx",sweepf(noise(n),400,9000)*np.linspace(0,1,n)**2.5,f2s(150),.5)
for i in range(18): put("fx",blip(rng.choice([1870,2490,3110,3740]),.025,.12),f2s(86+rng.integers(0,110)),1,rng.uniform(-.7,.7))
for f,m in((200,29),(240,27)): put("lead",braam(m,1.5,bright=3400),f2s(f),.5); put("fx",impact(1.,.4),f2s(f),.9); put("fx",anvil(1.,.4),f2s(f),.4)
for i,f in enumerate((203,208,213,218,223)): put("fx",tick(2700),f2s(f),.9,(-.5,.5)[i%2]); put("fx",blip(1240+155*i,.05,.16),f2s(f))
for f in(220,250,260,270,275): put("drum",KK,f2s(f),.55)
# 280-320 the hold: nothing but the pad and two tones
for f in(280,300): put("fx",blip(980,.10,.30),f2s(f))
n=f2s(18); put("fx",revhit(crash(.5)[:n]),f2s(302),.8)
# 320 ignition
put("fx",impact(1.2,1.),f2s(320),1.4); put("lead",braam(26,3.0,bright=5200),f2s(320),.75); put("fx",crash(1.4),f2s(320),1.); put("fx",anvil(.6,.9),f2s(320),.6)
riff=[26,26,29,27]                       # D D F Eb
def reese(m,n,c): x=saw(hz(m+12),n)+saw(hz(m+12)*1.012,n,.37)+saw(hz(m)*.994,n,.71); return dist(flt(x,c,"low"),2.4)*gate(n)
for b in range(4):
    b0=320+80*b; m=riff[b]
    for f,g in((0,1.),(25,.8),(50,.9),(55,.6)):
        if b or f==0: put("drum",KK,f2s(b0+f),g); kicks.append(f2s(b0+f))
    put("drum",SN,f2s(b0+40),1.05); kicks.append(f2s(b0+40))
    if b in(1,3): put("drum",SN,f2s(b0+75),.45)
    if b: put("lead",braam(m,1.8,bright=3800),f2s(b0),.5); put("fx",impact(1.,.45),f2s(b0),.85); put("fx",crash(.8),f2s(b0),.45)
    for s in range(16):
        f=b0+5*s; put("drum",hat(.012 if s%4 else .03),f2s(f),.34 if s%2==0 else .22,.4*(-1)**s)
        if (1,0,1,1,0,1,1,0,1,0,1,1,0,1,1,1)[s]: put("bass",reese(m+(12 if s in(6,13) else 0),int(5*FR*.86),(700,1500,2600,1100)[(s+b)%4]),f2s(f),.52)
    put("fx",anvil(1.9,.25),f2s(b0+30),.22,.5); put("fx",anvil(2.3,.2),f2s(b0+65),.18,-.5)
    if b>=1:                              # two-note alarm, far back
        for k,mm in enumerate((62,None,63,None,62,None,57,None)):
            if mm: put("lead",flt(saw(hz(mm),int(.26*SR))+saw(hz(mm+.09),int(.26*SR),.5),3200,"low")*env(int(.26*SR),.004,.16)*gate(int(.26*SR)),f2s(b0+10*k),.17,.3)
n=f2s(40); put("fx",sweepf(noise(n),500,11000)*np.linspace(0,1,n)**2.5,f2s(600),.6)
# 640 apogee: weightless. 680 the chute, colour, first open chord
n=f2s(40); t=np.arange(n)/SR; put("lead",np.sin(2*np.pi*hz(86)*t)*.06*np.minimum(t/.2,1)*gate(n),f2s(640)); 
for f in(640,660): put("fx",impact(.5,.25),f2s(f),.7)
put("fx",impact(1.2,1.),f2s(680),1.3); put("fx",crash(1.6),f2s(680),1.1); put("drum",SN,f2s(680),.8)
n=f2s(56); x=np.zeros((n,2))
for m in(34,46,53,58,62,65,69):
    for d in(-.1,-.03,.04,.11): y=saw(hz(m+d),n,rng.random()); x+=np.stack([y*(.5-d*3),y*(.5+d*3)],1)
e=np.exp(-np.arange(n)/SR/1.3)*gate(n,.35); put("lead",np.stack([sweepf(x[:,c],6500,900) for c in(0,1)],1)*e[:,None],f2s(680),.12)
put("lead",braam(26,2.6),f2s(720),.6); put("fx",impact(1.1,.9),f2s(720),1.1); put("fx",anvil(.7,.9),f2s(720),.5); ticks(740,780,.3)
# ---- mix
T=N+SR*3; duck=np.ones(T); dl=int(.3*SR); sh_=1-.8*np.exp(-np.arange(dl)/SR/.085)
for k in kicks: m=min(dl,T-k); duck[k:k+m]=np.minimum(duck[k:k+m],sh_[:m])
for b,a in(("bass",1.),("pad",.9),("lead",.45)): bus[b]*=(1-a*(1-duck))[:,None]
t=np.arange(int(2.6*SR))/SR; ir=np.stack([flt(noise(len(t))*np.exp(-t*2.3),4200,"low") for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))   # big dark hangar
snd=bus["fx"]*.55+bus["drum"]*.16+bus["lead"]*.35; rv=np.stack([fftconvolve(snd[:,c],ir[:,c])[:T] for c in(0,1)],1); rv=flt(rv,200,"high")*.75
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout; v=np.frombuffer(raw,"<f4").reshape(-1,2).astype(float)
for h in(1,2,3): bb,aa=iirnotch(2110*h,12,SR); v=filtfilt(bb,aa,v,axis=0)
v/=np.percentile(np.abs(v),99.7)
def real(c0,f0,f1,g,fi=.01,fo=6,lp=None):
    a=int(c0*SR); n=min(f2s(f1-f0),len(v)-a); x=np.tanh(v[a:a+n]*1.2); x=flt(x,lp,"low") if lp else x.copy(); m=min(f2s(fo),n); x[-m:]*=np.linspace(1,0,m)[:,None]; k=int(fi*SR); x[:k]*=np.linspace(0,1,k)[:,None]; put("amb",x,f2s(f0),g)
real(tl2.clip(280),280,320,2.2,.1,1,900); real(3.86,320,420,.85,fo=60); real(tl2.clip(480),480,560,.25,.3,20); real(tl2.clip(640),640,680,.55,.1,1); real(24.73,680,724,.6,fo=14)
def bal(x,f,lo,hi): l=flt(x,f,"low"); return l*lo+(x-l)*hi
mix=bal(bus["drum"],170,.62,1.35)+flt(bus["bass"],150,"low")*.5+dist(flt(bus["bass"],150,"high"),2.)*.75+bal(bus["lead"],140,.6,1.55)+bus["pad"]*1.25+bal(bus["fx"],150,.6,1.1)+bus["amb"]+rv
mute=np.ones(T)
for a,b,g in((276,280,0.),(316,320,.0),(637.5,640,0.)):
    a,b=f2s(a),f2s(b); mute[a:b]=g; mute[a-700:a]=np.linspace(1,g,700); 
mix*=mute[:,None]; mix+=flt(mix,2200,"high",1)*.5
mix=flt(mix,28,"high")[:N]; low=sosfiltfilt(butter(2,120,"low",fs=SR,output="sos"),mix,axis=0); mix+=low.mean(1,keepdims=True)-low
m=f2s(24); mix[-m:]*=np.linspace(1,0,m)[:,None]**1.5
from scipy.ndimage import minimum_filter1d, uniform_filter1d
mix/=np.percentile(np.abs(mix),99); mix=np.tanh(mix*.8)/.8*.68
pk=np.abs(mix).max(1); W_=int(.004*SR); g=np.minimum(1,.82/np.maximum(pk,1e-6)); g=uniform_filter1d(minimum_filter1d(g,2*W_+1),W_); mix=np.clip(mix*g[:,None],-.86,.86)
wavfile.write(sys.argv[2],SR,(mix*32767).astype(np.int16))
for a,b in((0,80),(80,200),(200,276),(280,316),(320,400),(400,560),(560,636),(640,680),(680,720),(720,800)):
    s=mix[f2s(a):f2s(b)].mean(1); X=np.abs(np.fft.rfft(s))**2; fq=np.fft.rfftfreq(len(s),1/SR); print(a,b,"rms",round(20*np.log10(s.std()+1e-9),1),[round(100*X[(fq>=l)&(fq<h)].sum()/X.sum()) for l,h in((20,120),(120,500),(500,2000),(2000,6000),(6000,20000))])
