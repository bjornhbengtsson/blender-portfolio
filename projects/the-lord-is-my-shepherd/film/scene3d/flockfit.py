"""Every sheep's box on the canvas (left, right, back line; 1200x720) and which way it stands. The hill and the lens then say where it is and how big."""
import numpy as np,drape
from nature import ground
STOP=-4.2
B=[ # x0,x1,top,yaw,ewe,pose,extras
 (345,490,390,-1.05,6,'graze',dict(nyaw=-.15)),(436,622,468,-.42,0,'graze',dict(nyaw=-.25)),(570,755,445,-.22,4,'graze',dict(nyaw=-.2)),
 (464,532,362,-.35,9,'graze',{}),(757,845,452,-.20,11,'graze',{}),(742,976,511,1.42,2,'graze',dict(nyaw=.42,neck=-1.62,head=.62)),
 (508,628,391,2.30,10,'adore',dict(neck=.10,head=.02,nyaw=.10,hyaw=.10,look=(.10,.08))),
 (566,618,386,-1.9,7,'stand',dict(neck=-.10,nyaw=-.3)),(630,692,384,2.75,5,'stand',dict(neck=-.45,head=.35,nyaw=-.35)),(1012,1122,506,1.45,8,'stand',dict(neck=-.30,head=.15,nyaw=.15)),(1112,1196,547,2.55,3,'graze',dict(nyaw=.3)),
 (1146,1168,514,1.2,1,'awake',{}),
 (513,562,349,-.5,None,None,{}),(548,598,346,-.25,None,None,{}),(596,616,361,-.8,None,None,{}),(612,652,356,-1.7,None,None,{}),(572,662,419,-.75,None,None,{}),(600,664,443,-.4,None,None,{}),(676,742,398,-.6,None,None,{}),(722,800,426,-.95,None,None,{}),(750,826,414,-1.1,None,None,{}),(824,884,429,-.8,None,None,{}),(846,902,447,-.35,None,None,{}),(840,922,483,-.8,None,None,{}),(900,926,447,.2,None,None,{}),(918,952,463,-.9,None,None,{}),(934,978,463,-.2,None,None,{}),(979,1018,468,-.4,None,None,{}),(1016,1066,480,-1.2,None,None,{}),(998,1026,495,.4,None,None,{}),(1062,1132,479,-1.4,None,None,{}),(1110,1150,490,-1.6,None,None,{}),(1040,1140,502,1.7,None,None,{}),(925,950,499,-.2,None,None,{}),(860,890,431,-.3,None,None,{}),(640,700,428,-.5,None,None,{}),(700,760,452,-.3,None,None,{}),(880,940,470,-.6,None,None,{}),(955,1000,486,-.9,None,None,{}),(1085,1135,498,-.5,None,None,{}),(1140,1190,500,-1.0,None,None,{})]
LEN,WID,HGT=.98,.50,.70                   # the fleece itself, in ewe units
def solve(verbose=False):
    cam=drape.Cam(float(ground(0,STOP)),STOP); out=[]
    for x0,x1,top,yaw,ewe,pose,k in B:
        import math; w=abs(math.sin(yaw))*LEN+abs(math.cos(yaw))*WID; w=max(w,WID); xc=(x0+x1)/2; t=np.linspace(1.6,45,4000); d=cam.ray(xc,300.); P=cam.C+t[:,None]*d/(-d[1]); s=np.clip((x1-x0)/1280*t*drape.K/w,.40 if ewe==1 else .76,1.04); g=ground(P[:,0],P[:,1]); h=HGT*s*(1. if pose!='awake' else .55); q=cam.px(np.stack([P[:,0],P[:,1],g+h],-1)); e=np.abs(q[:,1]-top)
        e=e+400*np.abs(np.log(((x1-x0)/1280*t*drape.K/w)/s))*.25; 
        if pose is None: s=np.full(len(t),.76); q=cam.px(np.stack([P[:,0],P[:,1],g+HGT*s],-1)); e=np.abs(q[:,1]-top)+(t>14)*99; 
        i=int(np.argmin(e)); a=np.arctan2(P[i,0]-cam.C[0],-(P[i,1]-cam.C[1])); out.append(dict(x=float(P[i,0]),y=float(P[i,1]),s=float(s[i]),yaw=yaw+a,ewe=ewe,pose=pose,k=k,dens=.42 if ewe in(0,2,4,6) else 1. if ewe==10 else .26))
        if verbose: print(ewe,'x %.2f y %.2f s %.2f err %.0f feet %.0f'%(P[i,0],P[i,1],s[i],q[i,1]-top,cam.px(np.array([P[i,0],P[i,1],g[i]]))[1]))
    return out
if __name__=='__main__': solve(True)
