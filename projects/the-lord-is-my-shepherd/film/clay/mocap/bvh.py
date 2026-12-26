import numpy as np,re
from scipy.spatial.transform import Rotation as R
def load(p):
    L=open(p).read().split('\n'); names=[];par=[];off=[];ch=[];st=[];i=0;cur=-1
    while not L[i].startswith('MOTION'):
        s=L[i].split()
        if s and s[0] in('ROOT','JOINT'): names.append(s[1]);par.append(cur);cur=len(names)-1;off.append(None);ch.append(None)
        elif s and s[0]=='End': names.append(names[cur]+'_end');par.append(cur);cur=len(names)-1;off.append(None);ch.append([])
        elif s and s[0]=='OFFSET': off[cur]=[float(a) for a in s[1:]]
        elif s and s[0]=='CHANNELS': ch[cur]=s[2:]
        elif s and s[0]=='}': cur=par[cur]
        i+=1
    n=int(L[i+1].split()[-1]); dt=float(L[i+2].split()[-1]); D=np.array([[float(a) for a in l.split()] for l in L[i+3:i+3+n]]); D=D[1:]; n=len(D)
    P=np.zeros((n,len(names),3));Q=[None]*len(names);k=0
    for j,nm in enumerate(names):
        c=ch[j]; o=np.repeat(np.array(off[j])[None],n,0); q=R.identity(n)
        if c:
            d=D[:,k:k+len(c)];k+=len(c)
            if len(c)==6: o=o+d[:,:3]; d=d[:,3:]; c=c[3:]
            q=R.from_euler(''.join(a[0] for a in c),d,degrees=True)
        if par[j]<0: P[:,j]=o;Q[j]=q
        else: P[:,j]=P[:,par[j]]+Q[par[j]].apply(o);Q[j]=Q[par[j]]*q
    return names,P,Q,dt
