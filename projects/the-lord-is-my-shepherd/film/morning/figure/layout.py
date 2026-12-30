"""Where every sheep of the painting stands, read off the picture and dropped onto the hill through the last frame's lens.
(centre x, feet y) in the 1200x712 picture, body height in it, turn, ewe"""
import sys; sys.path.append('/home/claude/world'); import numpy as np
from nature import ground
STOP=-4.2
def ray(px,py):
    g=float(ground(0,STOP)); C=np.array([-1.36,STOP+3.75,g+1.12]); f=np.array([0,-3.75,-.27]); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); d=f+r*(px/1200-.5)*36/33+u*(.5-py/712)*36/33*9/16
    t=np.linspace(.8,60,6000); P=C+t[:,None]*d; h=P[:,2]-ground(P[:,0],P[:,1]); i=np.argmax(h<0); return P[i],float(t[i])
P_=[ # name, x, feet, height, yaw, ewe, lod
 ('Mop',650,642,190,-.26,4,0),('Matriarch',516,616,154,.38,0,0),('Lost',408,508,122,.95,9,1),('Chubby',797,548,102,-.30,6,1),('Ram',885,676,168,1.98,2,0),('Cheeky',1040,594,88,1.45,8,1),('Shy',612,488,78,-.95,7,1),('Curious',493,446,74,.10,5,1),('Peter',768,496,74,-.60,11,1),('Sleeper',1160,668,120,-.50,3,1),('Newborn',985,640,64,2.35,1,0)]
FAR=[(535,404,46,.35),(578,402,44,-.45),(630,384,28,-1.2),(655,446,56,-.4),(706,468,62,-.2),(745,470,60,-.7),(878,540,52,-.1),(842,486,50,-.5),(868,492,46,.2),(900,500,44,-.6),(928,508,46,-.2),(955,520,56,.05),(985,520,46,-.6),(1012,522,44,.3),(1045,520,44,-.9),(1085,522,40,.9),(1118,560,78,1.25),(1128,516,36,-.4),(1165,522,34,.5),(1190,530,36,-.7),(690,432,40,-.5),(800,478,40,-.4),(1070,505,28,-.3),(1010,500,26,.6),(1150,500,26,-.8)]
def size(ewe,_c={}):
    """height of the back when grazing, from the ewe herself"""
    import pickle
    if ewe not in _c: S=pickle.load(open('/home/claude/figure/ewes/%d.pkl'%ewe,'rb')); o=S['off']; F=S['V'][o[7]:o[8]]; _c[ewe]=float(np.percentile(F[(F[:,0]<.15)&(F[:,0]>-.3)][:,2],98))
    return _c[ewe]
def place(px,py,h,yaw,ewe):
    """size tells the distance, distance and picture tell the spot"""
    g=float(ground(0,STOP)); C=np.array([-1.36,STOP+3.75,g+1.12]); f=np.array([0,-3.75,-.27]); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); d=f+r*(px/1200-.5)*36/33+u*(.5-py/712)*36/33*9/16; p=C+d*.60/(h/712*36/33*9/16)
    return float(p[0]),float(p[1]),float(np.clip(.60/size(ewe),.72,1.1))
def flock():
    near=[(*place(x,y,h,a,e)[:2],a,'graze',e,place(x,y,h,a,e)[2]*(.62 if e==1 else 1),(i*.37)%1,l) for i,(n,x,y,h,a,e,l) in enumerate(P_)]; near[2]=(-.28,-6.35)+near[2][2:]; near[-1]=(-3.15,-5.15,1.3)+near[-1][3:]; far=[(*place(x,y,h,a,6)[:2],a) for x,y,h,a in FAR]; return near,far
