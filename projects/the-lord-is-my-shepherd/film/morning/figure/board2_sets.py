"""Where everyone is in each still of 'A morning with him'. (who, dx + = picture left, dy + = toward us, yaw, pose, extras), about him"""
import os,numpy as np
Z=lambda **k:dict(k)
REST=[(10,.98,.42,-1.95,'asleep',Z()),(1,-.60,.66,1.35,'asleep',Z()),(0,-1.45,.02,.95,'asleep',Z()),(4,1.85,-.65,-1.1,'asleep',Z()),(6,-2.05,1.05,2.0,'asleep',Z()),(9,.25,-1.15,.4,'asleep',Z()),(2,-3.0,-.7,1.2,'awake',Z()),(5,2.65,.75,-2.0,'asleep',Z()),(7,-.95,-1.75,2.5,'asleep',Z()),(8,1.15,-2.0,-.7,'asleep',Z()),(11,-2.0,-2.2,.4,'asleep',Z()),(3,-3.1,1.75,1.5,'asleep',Z())]
WAKE={10:('adore',Z(neck=.12,head=.12)),1:('adore',Z(neck=.1)),0:('rising',Z()),4:('awake',Z()),6:('awake',Z()),9:('adore',Z()),2:('stand',Z()),5:('rising',Z()),7:('awake',Z()),8:('stand',Z()),11:('stand',Z()),3:('awake',Z())}
WALK=[(10,.95,.55,-.12,'walk',Z(neck=.05)),(1,-.75,.75,.15,'walk',Z(neck=.08)),(0,-1.55,.15,.22,'walk',Z()),(4,1.75,-.45,-.25,'walk',Z()),(6,-1.15,1.75,.18,'walk',Z()),(9,-.55,-1.5,.1,'walk',Z(neck=.05)),(2,-2.55,-.7,.3,'walk',Z()),(5,2.65,.35,-.35,'walk',Z()),(7,.9,-1.9,-.15,'graze',Z()),(8,.55,2.15,-.10,'walk',Z()),(11,-2.4,1.5,.3,'walk',Z()),(3,1.75,1.7,-.2,'walk',Z())]
def ring(n,seed,lo,hi,a0,a1,near,gap,yaw,front=.45):
    r=np.random.RandomState(seed); P=[(q[1],q[2]) for q in near]+[(0,0)]; o=[]; k=0
    while len(o)<n and k<60000:
        k+=1; d=lo+(hi-lo)*r.uniform()**1.3; a=r.uniform(a0,a1); x,y=-np.sin(a)*d,-np.cos(a)*d
        if min(np.hypot(x-p[0],y-p[1]) for p in P)<gap: continue
        P.append((x,y)); o.append((x,y,r.normal(*yaw)))
    return o
def sets():
    n=int(os.environ['SHOT'])
    if n<=3: return REST,ring(34,8,2.4,11.,-.9,1.1,REST,1.0,(0,1.6))
    if n==4: N=[(q[0],q[1],q[2],q[3],*WAKE[q[0]]) for q in REST]; return N,ring(34,8,2.4,11.,-.9,1.1,REST,1.0,(0,1.2))
    if n==5: return WALK,ring(26,5,2.6,10.,-1.0,1.1,WALK,.95,(.05,.25))
    r=np.random.RandomState(4); W2=[(q[0],q[1]*.95,q[2]+.35,q[3],q[4],q[5]) for q in WALK]; P=[(q[1],q[2]) for q in W2]+[(0,0),(0,-.8),(0,-1.6)]; F=[]
    while len(F)<62:
        y=r.uniform(.6,8.2) if len(F)<50 else r.uniform(-3,.5); w=.9+.30*max(y,0); x=r.normal(.25*np.sin(y*.55),w*.75)
        if min(np.hypot(x-p[0],y-p[1]) for p in P)<.78: continue
        P.append((x,y)); F.append((x,y,r.normal(0,.18)))
    return W2,F
