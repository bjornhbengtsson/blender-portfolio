"""Cloth for 'A morning with him': frame PRE is t=TS; before it he is let down from the stand onto the stone. -> a3_*.npy"""
import sys
TS=11.0
CCS='''    CC=np.zeros((N,nz,2))
    for f in range(N):
        for i,h in enumerate(H0+DZ[f]): q=near(body[f][tor],TU[f][sk],h); CC[f,i]=(np.percentile(q,3,0)+np.percentile(q,97,0))/2
    CC=gaussian_filter(CC,(1.5,2.5,0),mode='nearest')
'''
s=open('walk_sim.py').read()
def rq(a,b,n=1):
    global s; assert a in s,a[:70]; s=s.replace(a,b,n)
rq("import bpy, numpy as np, man, walk as K, studio as S, os\nN,PRE=K.N,K.PRE;","import bpy, numpy as np, man, walk as K, studio as S, os, act3 as act\nPRE=64; N=PRE+int(round((act.T_END-%r)*24))+1;"%TS)
a=s.index("Ms=[K.mats("); b=s.index("def pc2"); s=s[:a]+"""TS=%r
tof=lambda f:TS+max(f-PRE,0)/24.
MA_=[act.act(tof(f)) for f in range(N)]; np.save('a3_mats.npy',np.array(MA_[PRE:])); I=np.stack([np.eye(4)]*len(MA_[0]))
def anim(bind):
    P0=bind(I); P1=bind(MA_[0]); out=np.zeros((N,)+P0.shape,np.float32);
    for f in range(N): k=float(sm(np.array(f/38.))); out[f]=P0*(1-k)+P1*k if f<PRE else bind(MA_[f])
    return out
NZ_=np.array([M[K.ORD.index('neck01')]@np.r_[K.J(K.T0,'neck01')+K.OFF*0,1.] for M in MA_])[:,2]; DZ=NZ_-(K.J(K.T0,'neck01'))[2]; DZ[:PRE]=DZ[PRE]*sm(np.arange(PRE)/38.)
def near(Q,t_,h):
    for w in(1,1.6,2.5,4,7,12,20,40):
        q=np.concatenate([Q[np.abs(Q[:,2]-h)<.028*w][:,:2],t_[np.abs(t_[:,2]-h)<.02*w][:,:2]])
        if len(q)>40 and (np.ptp(q,0)>.12).all(): return q
    return q
def floor(): S.mesh('floor',np.array([[-3,3,.012],[3,3,.012],[3,-14,.012],[-3,-14,.012]],float),np.array([[3,2,1,0]])); o=bpy.data.objects['floor']; o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.01; o.collision.cloth_friction=20
"""%TS+s[b:]
for n in('body','tunic','mantle','form'): s=s.replace("'walk_%s.npy'"%n,"'a3_%s.npy'"%n)
s=s.replace("-.78*gust(f),.62*gust(f)","-.60*gust(f),.48*gust(f)")
for k in('drv','wb','wt','wf'): s=s.replace('/tmp/%s.pc2'%k,'/tmp/a3%s.pc2'%k)
rq("lowf=bf[((_fo[bf]>.4)|(C[bf][:,:,2]<1.02)).all(1)]","_fl=K.RG.W[:,[i for i,k in enumerate(K.ORD) if k.endswith('.L') and k.startswith(('lowerarm','wrist','meta','finger'))]].sum(1); lowf=bf[((_fo[bf]>.4)|(C[bf][:,:,2]<1.02)).all(1)&(_fl[bf]<.05).all(1)]")
rq("q=Q[np.abs(Q[:,2]-h)<.028][:,:2]-CX[f]; t_=TT if j else TS; q=np.concatenate([q,t_[np.abs(t_[:,2]-h)<.02][:,:2]-CX[f]]);","t_=TT if j else TS; q=near(Q,t_,h)-CC[f,i];"); rq("-e[:,2]/np.maximum(dn,1e-6),9).min(1)","np.maximum(-e[:,2],.02)/np.maximum(dn,1e-6),9).min(1).clip(.03,.40)"); rq("    for f in range(N):\n        P=body[f]; TT=",CCS+"    for f in range(N):\n        P=body[f]; TT="); rq("CX[:,None,None]+Rm","CC[:,:,None]+Rm"); CCS='''    CC=np.zeros((N,nz,2))
    for f in range(N):
        for i,h in enumerate(H0+DZ[f]): q=near(body[f][tor],TU[f][sk],h); CC[f,i]=(np.percentile(q,3,0)+np.percentile(q,97,0))/2
    CC=gaussian_filter(CC,(1.5,2.5,0),mode='nearest')
'''
rq("P=body[f]; TT=","H=H0+DZ[f]; P=body[f]; TT="); rq("H=np.linspace(.80,1.50,nz)","H0=H=np.linspace(.80,1.50,nz)"); rq("k=sm((H-.93)","H=H0; k=sm((H-.93)"); rq("V[...,2]=H[None,:,None]","V[...,2]=H0[None,:,None]+DZ[:,None,None]")
rq("    print('mantle pins'","    for i in range(3,int(nv*.62)): pin[i]=np.maximum(pin[i],.60*(1-i/(nv*.62))**1.3)\n    print('mantle pins'")
rq("'/tmp/a3wf.pc2',.007,5)","'/tmp/a3wf.pc2',.007,40)")
rq("sc=start(); col('body'","sc=start(); floor(); col('body'"); rq("sc=start(); _fo","sc=start(); floor(); _fo")
rq("    V=np.zeros((N,nz,na,3),np.float32);","    for i in range(nz-12,-1,-1): Rm[:,i]=np.minimum(Rm[:,i],Rm[:,i+1]+.005)\n    V=np.zeros((N,nz,na,3),np.float32);")
if 'form' in sys.argv: s=s.replace("np.save('a3_form.npy',fv[::12]);","np.save('a3_form.npy',fv[::6]); print('DZ',DZ[::30].round(2)); sys.exit();")
exec(compile(s,'act2_sim','exec'))
