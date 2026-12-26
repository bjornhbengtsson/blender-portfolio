"""bust in the wind: python t21.py MODE power"""
import sys; sys.path.insert(0,'.')
import numpy as np, man_all, wind, os
M=int(sys.argv[1]); pw=float(sys.argv[2]); z=np.load(f'figure_w{M}.npz'); o_={k:z[k] for k in z.files}
W=(-.70,.66,.04); h=wind.blow(o_['hair'],W,pw,own=o_['hair_own']); h=wind.clear(h,o_['head_v'].astype(float),o_['head_f'],.0012,.03)
for a in ('tunic','mantle'):
    V,F=o_[a+'_v'].astype(float),o_[a+'_f']; k=(V[F][:,:,2]>1.28).all(1); h=wind.clear(h,V,F[k],.004,.05)
o_['hair']=h; o_['beard']=wind.blow(o_['beard'],W,pw*.5,free=(.006,.05)); del z; o_['staff_v']=o_['staff_v']+np.array([0,0,-9.])
man_all.build=lambda *a,**k:o_
from t13 import *
scene(1000,1100,int(os.environ.get('SPP','20')),(0,-.05,.9),1.0); S.shot(f'wind_{M}.jpg',(-.035,-.05,1.60),-34,2,1.72,110)
