"""contact sheet of the bare walk"""
import sys; sys.path.insert(0,'.')
import numpy as np, walk as K, studio as S, bpy
P=[]; z=np.load('figure_w4.npz'); b=K.Bind(z['body_v']); st=K.Bind(z['staff_v'],bone=K.BONE['staff']); sd=K.Bind(z['sandal_v'])
for az in (90,0):
    for i,f in enumerate(np.linspace(0,K.CYC,9)[:8]):
        M,_=K.mats(f); S.reset(300,470,6); S.mesh('b',b(M),z['body_f'],S.clay()); S.mesh('s',st(M),z['staff_f'],S.clay('st',(.3,.28,.26),.7)); S.mesh('sd',sd(M),z['sandal_f'],S.clay('sd',(.25,.23,.22),.7)); y=-K.v*f; S.rig((0,y,.9),1.0); S.mesh('fl',[(-4,-6,0),(4,-6,0),(4,4,0),(-4,4,0)],[(0,1,2,3)],S.clay('fl',(.08,.08,.085),.9)); p=f'/tmp/w{az}{i}.jpg'; S.shot(p,(0,y,.9),az,3,5.9,85); P.append(p)
S.sheet(P,'walk1.jpg',8,2400)
