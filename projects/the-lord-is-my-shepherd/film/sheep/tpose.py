from show import *
import time
ci=int(sys.argv[1]); names=sys.argv[2].split(','); col=int(sys.argv[3]); I=[]
for nm in names:
    t0=time.time(); sc=reset(640,560,16,(.42,.36,.28) if col else (.10,.105,.115),.55 if col else 1.); e=Ewe(ci,colour=col,close=True,dens=.6,lids=1. if nm=='asleep' else 0.,**POSES[nm]); mesh('fl',np.array([[-9,-9,0],[9,-9,0],[9,9,0],[-9,9,0]]),np.array([[0,1,2,3]]),mat('fl',(.24,.235,.23) if not col else (.30,.24,.15),.9))
    if col: sun((-.6,.5,-.55),4.2,.06,(1,.80,.55)); sun((.8,.5,-.25),1.6,.3,(1,.62,.32)); sun((0,-1,-.3),.9,.5,(.8,.88,1))
    else: sun((-.5,.6,-.7),3.4,.08); sun((.7,.5,-.35),1.1,.5); sun((0,-1,-.4),1.5,.4)
    k=e.D['scale']; m=np.array([.06,0,.36])*k; I.append(np.vstack([shoot(m+np.array([1.55,-2.0,.45])*k,m,65),shoot(m+np.array([.0,-2.6,.12])*k,m,65)])); print(nm,round(time.time()-t0),flush=True)
cv2.imwrite('/tmp/pose_%d.jpg'%ci,np.hstack(I))
