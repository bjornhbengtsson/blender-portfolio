import pickle,numpy as np,time; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
import board2_sets as B2; B2.REST[0]=(10,1.05,.62,-1.85,'asleep',{}); B2.REST[1]=(1,-.60,.74,1.35,'asleep',{}); B2.REST[2]=(0,-1.52,.10,.95,'asleep',{}); import flow4
d=pickle.load(open('dump.pkl','rb')); d['ob']=pickle.load(open('ob.pkl','rb')); MOVED=[o[0] for o in d['ob'] if o[0].startswith('mound') and 0<o[1]<3.5 and -13<o[2]<-10]; d['ob']=[((o[0],o[1]+1.5)+tuple(o[2:]) if o[0].startswith('mound') and 0<o[1]<3.5 and -13<o[2]<-10 else o) for o in d['ob']]; hy=lambda t:float(np.interp(t,d['ts'],d['hy'])); F_=len(d['cam']); hf=[q[0] for q in d['hull']]; hu=np.array([q[1] for q in d['hull']]); d['hull']=np.stack([np.interp(np.arange(F_),hf,hu[:,k]) for k in range(hu.shape[1])],-1); sf=np.array([q[0] for q in d['staff']]); sp=np.array([q[1] for q in d['staff']]); st=np.stack([np.interp(np.arange(F_),sf,sp[:,k]) for k in(0,1)],-1)
szs=np.random.RandomState(5).uniform(.92,1.05,80); szs[:12]=1.
def make(ob=None): return flow4.Flock(d['HX'],d['Y0'],hy,d['TE'],d['hull'],st,d['cam'],d['ob'] if ob is None else ob,szs)
if __name__=='__main__':
    t0=time.time(); F=make(); w,B=F.check(); print('time',round(time.time()-t0),'min gaps sheep/him/staff/rock',w.min(0).round(3),'worst frames',(w.argmin(0)*2/24).round(1)); 
    for b in sorted(B,key=lambda q:q[3])[:10]: print(b)
    fig,ax=p.subplots(2,5,figsize=(26,18)); th=np.linspace(0,6.3,20)
    for a,t in zip(ax.flat,(0,15,16,17,18.5,20,21.5,24,26.5,29)):
        f=min(int(t*24),F.F-1); P,R=flow4.discs(F.X[f],F.Y[f],F.size); sp=F.S[f]
        for i in range(F.n):
            for k in range(4): a.fill(-P[i,k,0]+R[i,k]*np.cos(th),-P[i,k,1]+R[i,k]*np.sin(th),color=p.cm.viridis(min(sp[i]/1.2,1)) if k<3 else 'k',alpha=.7)
        for o in d['ob']: a.fill(-o[1]+o[3]*np.cos(th),-o[2]+o[3]*np.sin(th),color='brown',alpha=.35)
        V=F.H[f].V; a.fill(-V[:,0],-V[:,1],'r'); a.plot(*-F.st[f],'m*'); a.plot(-F.cam[f][0],-F.cam[f][1],'ks',ms=9); a.set_xlim(-6,6); y=-hy(t); a.set_ylim(y-8,y+7); a.set_title(t); a.set_aspect('equal')
    p.tight_layout(); p.savefig('/tmp/v.jpg',dpi=55)
