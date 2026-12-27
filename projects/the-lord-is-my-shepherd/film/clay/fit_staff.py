"""find the staff motion that keeps the wrist straight, the elbow easy and the hand calm"""
import json,numpy as np,walk as K,arms as A
from scipy.optimize import minimize
KY=['dn','gx','g0','g1','b0','px','py','r0','rc','rs','k0','kc','ks']; X0=np.array([.14,.085,-.44,-.30,-.62,-.45,.35,0,0,0,0,0,0.]); SC=np.array([.05,.03,.06,.06,.08,.3,.3,.3,.15,.15,.06,.06,.06]); LO=np.array([.05,.02,-.52,-.40,-.80,-1.,-.2,-1.2,-.4,-.4,-.1,-.1,-.1]); HI=np.array([.24,.13,-.32,-.18,-.50,-.1,1.2,1.2,.4,.4,.1,.1,.1]); FR=np.arange(0,K.CYC,2.25)+K.CYC
def cost(x,full=False):
    p=X0+x*SC; pen=((np.maximum(LO-p,0)+np.maximum(p-HI,0))/SC); K.SF.update(dict(zip(KY,np.clip(p,LO,HI)))); m=[];h=[];er=[]
    for f in FR: T,e=K.gait(f); m.append(A.meas(T,'R')); h.append(K.J(T,'wrist.R')-[0,-K.v*f,0]); er.append(e); el=K.J(T,'lowerarm01.R'); 
    m=np.array(m);h=np.array(h); c=((m[:,3]+11)**2).mean()+1.3*((m[:,4]+4)**2).mean()+.02*((m[:,0]-88)**2).mean()+.03*np.ptp(m[:,0])**2+.03*np.maximum(np.abs(m[:,1])-55,0).mean()**2+.5*(np.ptp(h[:,2])*100)**2+1e6*np.mean(np.square(er))+40*(pen**2).sum()+.10*np.square(x).sum()
    return (c,m,h) if full else c
if __name__=='__main__':
    c,m,h=cost(np.zeros(13),True); np.set_printoptions(precision=0,suppress=True,linewidth=170); print('start',c); print(m.T); b=None
    for s0 in (0,.9,-.9):
        x=np.zeros(13); x[7]=s0; r=minimize(cost,x,method='Powell',options=dict(maxiter=14,ftol=1e-3)); print(s0,r.fun,flush=True); b=r if b is None or r.fun<b.fun else b
    c,m,h=cost(b.x,True); print('best',c); print(m.T); print('hand travel cm',np.ptp(h,axis=0)*100); json.dump({k:float(K.SF[k]) for k in KY},open('staff_fit.json','w'),indent=1); print({k:round(K.SF[k],3) for k in KY})
