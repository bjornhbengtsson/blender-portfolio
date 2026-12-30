"""The sound of the morning, made from nothing but noise and arithmetic: night crickets, wind over grass, cloth, steps, waking birds, the flock. No music. python sound.py out.wav seconds"""
import numpy as np,sys; from scipy.signal import butter,sosfilt,fftconvolve; from scipy.ndimage import gaussian_filter1d as G; import wave
SR=48000; T=float(sys.argv[2]) if len(sys.argv)>2 else 27.; N=int(T*SR); t=np.arange(N)/SR; R=np.random.RandomState(12); O=np.zeros((N,2)); OFF=50/24.        # film second = act second - OFF
bp=lambda x,a,b,o=2:sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a,o=2:sosfilt(butter(o,a,'low',fs=SR,output='sos'),x); hp=lambda x,a,o=2:sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
sm=lambda a,b:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1)); slow=lambda s,seed:(lambda v:(v-v.min())/np.ptp(v))(np.interp(t,np.linspace(0,T,2000),G(np.random.RandomState(seed).normal(size=2000),s/T*2000,mode='wrap'))); pan=lambda x,p:np.stack([x*np.cos((p+1)*np.pi/4),x*np.sin((p+1)*np.pi/4)],-1); rms=lambda x:np.sqrt((x**2).mean())+1e-12
# the open air of the hillside, for everything far away
k=int(1.6*SR); ir=np.stack([R.normal(size=k),R.normal(size=k)],-1)*np.exp(-np.arange(k)/SR*4.2)[:,None]; ir=np.stack([lp(ir[:,i],3800) for i in(0,1)],-1); ir/=np.sqrt((ir**2).sum(0)); far=np.zeros((N,2)); near=np.zeros((N,2))
def add(dst,x,at,p,g): i=int(at*SR); x=x[:max(0,N-i)]; dst[i:i+len(x)]+=pan(x,p)*g
# wind: low body and a breath, two gust fields so left and right differ
g0=.35+.65*slow(1.7,1); lift=.45+.55*sm(9,17)
for ch in(0,1):
    n=R.normal(size=N); g=np.clip(g0*.7+.5*slow(1.3,5+ch),0,1.3); a=bp(n,55,260); b=bp(R.normal(size=N),260,900); O[:,ch]+=(a/rms(a)*.0115+b/rms(b)*.0085*g)*(.35+.9*g)*lift
    r=hp(R.normal(size=N),2600); r=lp(r,8500); fl=np.interp(t,np.arange(int(T*90))/90.,G(R.gamma(.7,1.,int(T*90)),1.)); O[:,ch]+=r/rms(r)*.0050*np.clip(g,0,1.2)**2.2*(.5+.6*fl)*(.65+.35*sm(2,6))      # grass
# crickets, thinning out as the light comes
for f,rate,p,am,s0 in((4350,2.3,-.6,.0060,.1),(4720,2.9,.55,.0045,.33),(3950,1.8,.1,.0030,.6)):
    ph=(t*rate+s0)%1; sy=(ph*rate**-1*28)%1; e=np.where(ph<.42,np.sin(np.pi*np.clip(sy/.75,0,1))**2,0); e*=1-sm(5.5,11.5); add(far,np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*28*t))*e,0,p,am)
# birds: a lark high up, a bunting's jingle, a dove far off, sparrow-like chips
def chirp(f0,f1,d,curve=1.,trill=0,depth=0.,harm=.12): m=int(d*SR); u=np.linspace(0,1,m); f=f0+(f1-f0)*u**curve+depth*np.sin(2*np.pi*trill*u*d); ph=2*np.pi*np.cumsum(f)/SR; e=np.sin(np.pi*u**.6)**1.3; return (np.sin(ph)+harm*np.sin(2*ph))*e
def lark(at,dur,p,g):
    a=at
    while a<at+dur:
        f=R.uniform(2900,4700); m=R.randint(3,9); d=R.uniform(.045,.11); k_=R.randint(3); q=[(f,f*R.uniform(.72,1.35),d),(f*1.2,f*.8,d*.8),(f,f*1.02,d*1.3)][k_]; c=R.uniform(.6,1.6); tr,dp=R.uniform(18,45),R.uniform(0,260); one=chirp(*q,c,tr,dp)
        for j in range(m): add(far,one,a+j*(d+.018),p,g*R.uniform(.75,1.05))
        a+=m*(d+.018)+R.uniform(.02,.12)
def bunting(at,p,g):
    for j in range(5): add(far,chirp(3300+90*j,3500+90*j,.07,1.),at+.115*j,p,g*(.6+.1*j))
    add(far,chirp(4300,3500,.34,.7,26,180),at+.62,p,g)
def dove(at,p,g):
    for o,d,f in((0,.22,470),(.30,.50,520),(.92,.26,470),(1.25,.26,470)): m=int(d*SR); u=np.linspace(0,1,m); add(far,np.sin(2*np.pi*np.cumsum(f*(1+.045*np.sin(np.pi*u)))/SR)*np.sin(np.pi*u)**.8*(1+.12*np.sin(2*np.pi*26*u*d)),at+o,p,g)
def chip(at,p,g): add(far,chirp(R.uniform(3600,5200),R.uniform(2600,3600),R.uniform(.03,.06),.7),at,p,g)
def bleat(at,f0,d,p,g,young=False):
    m=int(d*SR); u=np.linspace(0,1,m); trem=R.uniform(7.5,9.5); f=f0*(1+.10*np.sin(np.pi*u**.7)-.10*u)*(1+.035*np.sin(2*np.pi*trem*u*d)+.006*G(R.normal(size=m),SR*.004)*np.sqrt(SR*.004)); ph=np.cumsum(f)/SR; src=2*(ph%1)-1; src=src-lp(src,60)+.10*R.normal(size=m); k_=1.28 if young else 1.
    y=sum(a*bp(src,fc*k_*.90,fc*k_*1.11,1) for fc,a in((640,1.),(1180,.75),(2450,.35),(3400,.15))); y*=np.clip(u/.06,0,1)*np.clip((1-u)/.22,0,1)**1.2*(1-.42*(.5+.5*np.sin(2*np.pi*trem*u*d+1.))); y/=np.abs(y).max(); add(far,y,at,p,g); add(near,y,at,p,g*.35)
dove(3.2,-.75,.010); dove(9.6,-.7,.008); bunting(6.1,.6,.010); bunting(12.6,-.45,.013); bunting(19.3,.65,.013); lark(10.8,3.2,.25,.0085); lark(15.0,4.6,.35,.0110); lark(20.8,5.4,.15,.0120)
for a in np.sort(np.r_[R.uniform(8,14,7),R.uniform(13,26.3,26)]): chip(a,R.uniform(-.9,.9),R.uniform(.003,.009))
bleat(12.35,330,.85,.45,.030); bleat(13.55,520,.55,.30,.026,True); bleat(16.4,290,1.0,-.65,.026); bleat(18.9,350,.75,.7,.020); bleat(22.3,310,.9,-.35,.015); bleat(24.4,500,.5,.25,.011,True)
# his steps through the grass, the staff, the cloak
import json; W0=14.7-OFF; ST=json.load(open('steps.json'))
for j,(st,side) in enumerate(ST):
    st-=.10
    if st>T-.4: break
    m=int(.42*SR); u=np.linspace(0,1,m); x=bp(R.normal(size=m),900,6500)*(np.exp(-((u-.28)/.13)**2)+.6*np.exp(-((u-.62)/.16)**2)); th=lp(R.normal(size=m),130)*np.exp(-((u-.22)/.05)**2); lv=.046*(1-.75*sm(20,26)[int(st*SR)]); add(near,x/np.abs(x).max(),st,(.10 if side=='R' else -.16),lv); add(near,th/np.abs(th).max(),st,0,lv*.9)
    if j%2==0: q=int(.12*SR); v=np.linspace(0,1,q); s_=(bp(R.normal(size=q),220,900))*np.exp(-v*9); add(near,s_/np.abs(s_).max(),st+.10,.25,lv*.55)
# many small feet
for a in R.uniform(W0+.6,T-.2,230): m=int(R.uniform(.06,.16)*SR); x=bp(R.normal(size=m),1100,5200)*np.hanning(m); add(near,x/np.abs(x).max(),a,R.uniform(-.9,.9),R.uniform(.002,.0075)*(1-.6*sm(20,26)[int(a*SR)]))
c=lp(hp(R.normal(size=N),180),1100); fl=G(np.interp(t,np.arange(int(T*24))/24.,R.gamma(.8,1.,int(T*24))),SR*.05); near+=pan(c/rms(c)*fl*(sm(7.5,9.5)*(1-.6*sm(16,20))),.0)*.0065
# the caterpillar: almost nothing
for a in np.arange(.15,2.7,.075): m=int(.012*SR); x=hp(R.normal(size=m),3500)*np.hanning(m); add(near,x/np.abs(x).max(),a+R.uniform(-.02,.02),.15,.0035*(.4+.6*abs(np.sin(2*np.pi*a/1.55))))
wet=np.stack([fftconvolve(far[:,i],ir[:,i])[:N] for i in(0,1)],-1); O+=near+far*.55+wet*.55
f=np.clip(t/1.2,0,1)**1.5*np.clip((T-t)/1.6,0,1)**1.2; O*=f[:,None]; pk=np.abs(O).max(); print('peak',pk,'rms dB',20*np.log10(rms(O))); O*=.62/pk; O=np.tanh(O*1.15)/1.15
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((O*32767).astype('<i2').tobytes()); w.close()
if len(sys.argv)>3:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p; fig,ax=p.subplots(3,1,figsize=(18,12)); ax[0].plot(t[::20],O[::20,0],lw=.4); ax[1].specgram(O.mean(1),NFFT=2048,Fs=SR,noverlap=1024,vmin=-140,vmax=-50,cmap='magma'); ax[1].set_ylim(0,9000); ax[2].plot(t[::2400],[20*np.log10(rms(O[i:i+4800])) for i in range(0,N,2400)][:len(t[::2400])]); ax[2].set_ylabel('dB'); p.tight_layout(); p.savefig(sys.argv[3],dpi=60)
