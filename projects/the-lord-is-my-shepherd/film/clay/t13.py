import sys; sys.path.insert(0,'.')
import numpy as np, studio as S, bpy, man_all, hair as R, time
WOOL=int(__import__('os').environ.get('WOOL','0')); o=man_all.build('figure.npz' if not WOOL else 'figure_w%d.npz'%WOOL,fresh='-f' in sys.argv,wool=WOOL); foc=o['focus']; print('head',foc.round(3))
def scene(w,h,spp,at,r):
    S.reset(w,h,spp); bpy.context.scene.cycles.max_bounces=2; S.rig(at,r); c=S.clay(); t=S.clay('tunic',(.47,.45,.42),.85); m=S.clay('mantle',(.36,.345,.33),.9); d=S.clay('hair',(.30,.285,.27),.6)
    S.mesh('body',o['body_v'],o['body_f'],c); S.mesh('head',o['head_v'],o['head_f'],c); S.mesh('eyes',o['eyes_v'],o['eyes_f'],S.clay('e',(.55,.54,.52),.12))
    for n,q,th in (('tunic',t,.0015),('mantle',m,.0035)): x=S.mesh(n,o[n+'_v'],o[n+'_f'],q,1); k=x.modifiers.new('t','SOLIDIFY'); k.thickness=th; k.offset=1
    S.mesh('belt',o['belt_v'],o['belt_f'],S.clay('belt',(.26,.25,.24),.8),1); S.mesh('sandal',o['sandal_v'],o['sandal_f'],S.clay('sandal',(.25,.235,.22),.6)); R.curves('tassel',o['tassel'],.0013,.0010,S.clay('ts',(.4,.38,.36),.9)); R.curves('fringe',o['fringe'],.0007,.0004,m); S.mesh('band',o['band_v'],o['band_f'],m)
    S.mesh('rod',o['rod_v'],o['rod_f'],S.clay('rod',(.27,.25,.235),.65)); S.mesh('staff',o['staff_v'],o['staff_f'],S.clay('st',(.30,.28,.26),.7)); R.curves('hair',o['hair'],.00009,.00003,d); R.curves('beard',o['beard'],.00009,.00003,d); R.curves('brow',o['brow'],.00008,.00002,d); R.curves('lash',o['lash'],.00006,.00001,d); bpy.context.scene.cycles_curves.shape='RIBBONS'
    f=S.mesh('floor',[(-4,-4,0),(4,-4,0),(4,4,0),(-4,4,0)],[(0,1,2,3)],S.clay('fl',(.05,.052,.057),.9))
if __name__=='__main__':
    P=[]; scene(620,1000,20,(0,-.05,.9),1.0)
    for i,az in enumerate((0,-40,50,180)): S.shot(f'/tmp/f{i}.jpg',(-.05,-.05,.90),az,4,6.1,85); P.append(f'/tmp/f{i}.jpg')
    S.sheet(P,'f1.jpg',4,2480); S.shot('/tmp/fclose.jpg',(-.02,-.06,1.12),-12,4,2.9,85) if False else None; bpy.context.scene.render.resolution_x,bpy.context.scene.render.resolution_y=900,1000; S.shot('/tmp/fc.jpg',foc[:3]+[0,0,-.05],-28,1,1.5,110)
    if '-d' in sys.argv: S.shot('/tmp/fd.jpg',(0.03,-.08,.12),-35,18,1.3,85)
