"""what the arms really do, in clinical terms"""
import numpy as np, walk as K
from scipy.spatial.transform import Rotation as Ro
RG=K.RG; n1=K.n1; AX={}
for s in 'LR':
    h,t=RG.head,RG.tail; ac=n1(h['finger2-1.'+s]-h['finger5-1.'+s]); d0=n1(h['finger3-1.'+s]-h['wrist.'+s]); pn=n1(np.cross(d0,ac)); pn=pn if pn[2]<0 else -pn; u=n1(h['wrist.'+s]-h['lowerarm01.'+s]); pn=n1(pn-u*(pn@u)); AX[s]=(u,pn,np.cross(pn,u)*np.sign(np.cross(pn,u)@ac))
def twist(R,u):
    q=Ro.from_matrix(R).as_quat(); a=2*np.arctan2(q[:3]@u,q[3]); return (a+np.pi)%(2*np.pi)-np.pi
def meas(T,s):
    """elbow flexion; forearm roll put into the forearm bones; at the wrist: twist, bend toward palm(+)/back(-), bend toward thumb(+)/little finger(-)"""
    u,pn,ac=AX[s]; J=lambda k:K.J(T,k); g=lambda k:T[k][:3,:3]; A,B,C=J('upperarm01.'+s),J('lowerarm01.'+s),J('wrist.'+s); el=np.arccos(n1(B-A)@n1(C-B)); L=g('lowerarm02.'+s).T@g('wrist.'+s); F=g('lowerarm01.'+s).T@g('lowerarm02.'+s); tw=twist(L,u); d=L@Ro.from_rotvec(-u*tw).as_matrix()@u; d=Ro.from_rotvec(0*u).apply(d); return np.degrees([el,twist(F,u),tw,np.arcsin(np.clip(d@pn,-1,1)),np.arcsin(np.clip(d@ac,-1,1))])
if __name__=='__main__':
    np.set_printoptions(precision=0,suppress=True,linewidth=170)
    for s in 'RL':
        M=np.array([meas(K.gait(f)[0],s) for f in range(0,2*K.CYC,2)]); print(s,'cols: elbow, forearm roll, wrist twist, palm/back, thumb/little'); print(M[:18].T); print('range',np.ptp(M,axis=0),'mean',M.mean(0))
    M=meas(K.T0,'R'); print('stand R',M,'stand L',meas(K.T0,'L'))
