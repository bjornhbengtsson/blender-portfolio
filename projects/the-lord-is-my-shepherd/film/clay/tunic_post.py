"""After the tunic simulation: trims the hem, takes solver noise out along the threads, lets the back of the skirt fall clear of the calves."""
import numpy as np, tunic as T, scipy.sparse as sp
from scipy.ndimage import maximum_filter1d, gaussian_filter
import glob
z=dict(np.load('tunic.npz')); V=np.load(sorted(glob.glob('stages/*tunic_f128*'))[0])['tunic_v'].astype(float); R0=T.V; n=len(V); assert n==len(R0); F=T.Q[(R0[T.Q][:,:,2]>.112).all(1)]
e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]),1),axis=0); col=T.gid%T.nx; ver=col[e[:,0]]==col[e[:,1]]
def lap(E): A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; d=np.asarray(A.sum(1)).ravel(); return sp.diags(1/np.maximum(d,1))@A,d
Av,dv=lap(e[ver]); Aa,da=lap(e); low=np.clip((1.01-V[:,2])/.10,0,1)
for i in range(120): V[:,:2]+=((low*np.where(dv==2,.7,.12))[:,None]*(Av@V-V))[:,:2]
bl=np.abs(R0[:,2]-T.CUT)<.0085; c=V[bl][:,:2].mean(0); a=np.arctan2(V[:,1]-c[1],V[:,0]-c[0]); r=np.hypot(V[:,0]-c[0],V[:,1]-c[1]); na,nz=96,20; m=V[:,2]<.95; ia=((a+np.pi)/(2*np.pi)*na).astype(int)%na; iz=np.clip((V[:,2]/.95*nz).astype(int),0,nz-1); E=np.zeros((nz,na)); np.maximum.at(E,(iz[m],ia[m]),r[m]); E=gaussian_filter(maximum_filter1d(E,11,axis=1,mode='wrap'),(2,3),mode=('nearest','wrap')); sm=lambda x:x*x*(3-2*x); E=np.maximum.accumulate(E[::-1],axis=0)[::-1]; E=gaussian_filter(E,(1.5,1),mode=('nearest','wrap')); k=sm(np.clip((V[:,1]-c[1]+.09)/.20,0,1))*sm(np.clip((.98-V[:,2])/.30,0,1))

from scipy.ndimage import map_coordinates
Ei=map_coordinates(np.c_[E[:,-4:],E,E[:,:4]],[np.clip(V[:,2]/.95*nz-.5,0,nz-1),(a+np.pi)/(2*np.pi)*na+3.5],order=1); fl=sm(np.clip((.98-V[:,2])/.62,0,1)); w_=a+.05*np.sin(V[:,2]*4)
ph=9*w_+.9*np.sin(2*w_+.6)+.5*np.sin(5*w_); pipe=(np.abs(np.cos(ph))**.8-.55)*(.7+.3*np.sin(3*w_+1))
env=Ei*.95; r2=r+k*.62*(env-r)+fl*pipe*.021; V[:,0]=c[0]+r2*np.cos(a); V[:,1]=c[1]+r2*np.sin(a)
# below the hips the cloth is laid out thread by thread round the figure, so no seam doubles back on itself
pan=(T.gid//(T.nx*T.nz_)).astype(int); row=(T.gid%(T.nx*T.nz_))//T.nx; bi=np.flatnonzero(bl); th={}
for p in (0,1):
    q=bi[pan[bi]==p]; cs=np.unique(col[q]); an=np.array([np.arctan2(np.sin(a[q[col[q]==c_]]).mean(),np.cos(a[q[col[q]==c_]]).mean()) for c_ in cs]); th[p]=(cs,an)
def ang(p,c_): cs,an=th[p]; an=np.unwrap(an); return np.interp(c_,cs,gaussian_filter(an,2,mode='nearest'))
tt=np.where(pan==0,ang(0,col),ang(1,col)); side=(T.V[:,0]); 
frc=np.exp(-(((tt+np.pi/2+np.pi)%(2*np.pi)-np.pi)/.75)**4); wT=sm(np.clip((.97-V[:,2])/.30,0,1))*(1-.72*frc); wT=np.where(row>=np.median(row[bi]),wT,0)
Et=map_coordinates(np.c_[E[:,-4:],E,E[:,:4]],[np.clip(V[:,2]/.95*nz-.5,0,nz-1),((tt+np.pi)%(2*np.pi))/(2*np.pi)*na+3.5],order=1); ph=9*tt+.9*np.sin(2*tt+.6)+.5*np.sin(5*tt)+.25*np.sin(V[:,2]*5); fl2=sm(np.clip((1.0-V[:,2])/.60,0,1)); rt=Et*.93+.022*fl2+fl2*((np.abs(np.cos(ph))**.8-.55)*(.75+.25*np.sin(3*tt+1)))*.042
XT=c[0]+rt*np.cos(tt); YT=c[1]+rt*np.sin(tt); V[:,0]=V[:,0]*(1-wT)+XT*wT; V[:,1]=V[:,1]*(1-wT)+YT*wT
for i in range(30): V[:,:2]+=((k*np.where(dv==2,.7,.2))[:,None]*(Av@V-V))[:,:2]
ins=(da>=4)
for i in range(14): V+=.5*(k*ins)[:,None]*(Aa@V-V)
for i in range(4): V+=.35*(ins*np.clip((1.02-V[:,2])/.06,.15,1))[:,None]*(Aa@V-V)
u=np.unique(F); rr=-np.ones(n,int); rr[u]=np.arange(len(u)); z['V'],z['F'],z['belt'],z['rx'],z['rz']=V[u],rr[F],bl[u],R0[u][:,0],R0[u][:,2]; np.savez('tunic.npz',**z); print('hem',V[u][:,2].min(),'belt',V[bl][:,2].mean())
