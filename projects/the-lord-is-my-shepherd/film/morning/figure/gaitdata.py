"""Real slow walking (CMU motion library, subject 7, trials 4-5), cut into strides at the right heel strike. Axes: X his left, Y behind him, Z up."""
import sys; sys.path.insert(0,'mocap')
import numpy as np
from bvh import load
from scipy.ndimage import gaussian_filter1d as gs
from scipy.spatial.transform import Rotation as R
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float); NP=100
def strides(p):
    n,P,Q,dt=load(p); ix={a:i for i,a in enumerate(n)}; P=gs(P,4,axis=0); h=P[:,0]; D=(h[-1]-h[0])*[1,0,1]; u=D/np.linalg.norm(D); l=np.cross([0,1.,0],u); A=np.stack([l,[0,1.,0],u],1)       # rest frame -> travel frame
    leg=np.linalg.norm(P[0,ix['LeftUpLeg']]-P[0,ix['LeftLeg']])+np.linalg.norm(P[0,ix['LeftLeg']]-P[0,ix['LeftFoot']]); X=np.einsum('ij,tkj->tki',C@A.T,P-h[:1])/leg; rot=lambda j:np.einsum('ij,tjk,kl->til',C@A.T,Q[ix[j]].as_matrix(),C.T)
    def eul(M): return gs(R.from_matrix(M).as_euler('ZYX'),4,axis=0)       # yaw, list, pitch
    S={}; hp=X[:,0]; t=np.arange(len(X)); fwd=-hp[:,1]; k=np.polyfit(t,fwd,1); S['fwd']=fwd-np.polyval(k,t); S['x']=hp[:,0]-np.polyval(np.polyfit(t,hp[:,0],1),t); S['z']=hp[:,2]
    for nm,j in (('pel','Hips'),('chest','Spine1'),('head','Head')): e=eul(rot(j)); S[nm+'_yaw'],S[nm+'_list'],S[nm+'_pit']=e.T
    for s_ in 'LR':
        w={'L':'Left','R':'Right'}[s_]; ua=X[:,ix[w+'ForeArm']]-X[:,ix[w+'Arm']]; fa=X[:,ix[w+'Hand']]-X[:,ix[w+'ForeArm']]; S['sw'+s_]=np.arctan2(-ua[:,1],-ua[:,2]); S['ab'+s_]=np.arctan2(ua[:,0]*(1 if s_=='L' else -1),-ua[:,2]); c=(ua*fa).sum(1)/np.linalg.norm(ua,axis=1)/np.linalg.norm(fa,axis=1); S['el'+s_]=np.arccos(np.clip(c,-1,1))
        f=X[:,ix[w+'ToeBase']]-X[:,ix[w+'Foot']]; S['fp'+s_]=np.arctan2(f[:,2],np.hypot(f[:,0],f[:,1])); a=X[:,ix[w+'Foot']]; S['fy'+s_]=-(a[:,1]-hp[:,1]); S['fz'+s_]=a[:,2]; S['fw'+s_]=-a[:,1]
    s=S['fyR']; pk=[i for i in range(12,len(s)-12) if s[i]==s[max(0,i-50):i+51].max()]; out=[]
    for a,b in zip(pk[:-1],pk[1:]):
        g=np.linspace(a,b,NP+1); out.append({q:np.interp(g,t,v) for q,v in S.items()}); out[-1]['T']=(b-a)*dt; out[-1]['len']=S['fwR'][b]-S['fwR'][a]
    return out
ST=strides('mocap/07_04.bvh')+strides('mocap/07_05.bvh')
KEYS=[k for k in ST[0] if k not in('T','len')]
MEAN={k:np.mean([s[k] for s in ST],0) for k in KEYS}
for k in KEYS:                                               # the mean stride closes on itself
    d=MEAN[k][-1]-MEAN[k][0]; MEAN[k]=MEAN[k]-d*(np.linspace(0,1,NP+1)-.5)
_r=np.random.RandomState(5); SEQ=[int(i) for i in _r.permutation(np.repeat(np.arange(len(ST)),12))]
g_=np.linspace(0,1,NP+1); WIN=np.sin(np.pi*g_)**.6
def sig(k,t,var=1.):
    """value of a signal at stride time t, with that stride's own character"""
    n=int(np.floor(t)); p=t-n; s=ST[SEQ[n%len(SEQ)]]; return np.interp(p,g_,MEAN[k]+var*(s[k]-s[k].mean()-(MEAN[k]-MEAN[k].mean()))*WIN)
if __name__=='__main__':
    print(len(ST),'strides, T',[round(s['T'],2) for s in ST],'length/leg',[round(s['len'],2) for s in ST])
    for k in KEYS:
        if k[:2] not in('fw',): print('%-10s mean %.3f  min %.3f  max %.3f  at %.2f %.2f'%(k,MEAN[k].mean(),MEAN[k].min(),MEAN[k].max(),MEAN[k].argmin()/NP,MEAN[k].argmax()/NP))
    z=MEAN['fzR']; fw=MEAN['fpR']; print('fpR',np.degrees(fw[::5]).round(0)); print('fzR',z[::5].round(3)); print('fyR',MEAN['fyR'][::5].round(2)); print('fyL',MEAN['fyL'][::5].round(2))
