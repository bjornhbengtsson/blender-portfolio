"""portraits of the ten. python t33.py [i ...]"""
import sys,pickle,os; sys.path.insert(0,'.')
import numpy as np, ewes as A, studio as S, hair as R, bpy, flock
os.makedirs('ewes',exist_ok=True); ids=[int(a) for a in sys.argv[1:]] or range(12)
for i in ids:
    nm,p=A.FLOCK[i]; s=A.make(p); pickle.dump(s,open('ewes/%d.pkl'%i,'wb')); C=s['p']; P=flock.pose(s,C['neck'],C['head'],C['turn']); o=A.split(s,P); S.reset(560,620,16); sk=S.clay('sk',(.36,.345,.33),.65); wl=S.clay('wl',(.52,.505,.48),.9); hf=S.clay('hf',(.22,.21,.2),.5); ey=S.clay('ey',(.045,.04,.038),.08); ey.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.7
    for n in A.PARTS[:7]: S.mesh(n,o[n],s['F'][n],{'hoof':hf,'eyeL':ey,'eyeR':ey}.get(n,sk))
    k=np.sqrt(20/C['per']); R.curves('fl',o['fleece'].reshape(-1,8,3),.00095*k,.0004*k,wl); R.curves('cr',o['crown'].reshape(-1,8,3),.0008,.0003,wl); R.curves('la',o['lash'].reshape(-1,8,3),.0002,.00006,hf); bpy.context.scene.cycles_curves.shape='RIBBONS'
    h=o['head'].mean(0); S.rig((h[0]-.1,0,h[2]-.1),.75); S.shot('ewes/p%d.jpg'%i,h+[-.02,0,-.02],78,3,2.05,115); S.shot('ewes/f%d.jpg'%i,(-.02,0,.40),52,8,4.1,95); print(i,nm,flush=True)
import cv2
a=[cv2.imread('ewes/p%d.jpg'%i) for i in range(12) if os.path.exists('ewes/p%d.jpg'%i)]; b=[cv2.imread('ewes/f%d.jpg'%i) for i in range(12) if os.path.exists('ewes/f%d.jpg'%i)]
if len(a)==12:
    for n,x in (('faces',a),('bodies',b)):
        for i,q in enumerate(x): cv2.putText(q,'%d  %s'%(i+1,A.FLOCK[i][0]),(22,44),0,.95,(232,232,232),2,cv2.LINE_AA)
        o=np.vstack([np.hstack(x[:6]),np.hstack(x[6:])]); cv2.imwrite('ewes_%s.jpg'%n,cv2.resize(o,None,fx=.65,fy=.65,interpolation=3),[1,93])
