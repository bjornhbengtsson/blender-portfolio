"""The film's own scene, unchanged, up to the point where it would start to render."""
import sys, os
from where import RIVER as R
sys.path.insert(0, R); os.chdir(R)
def load(h=960):
    src=open(R+'/world.py').read(); cut=src.index("r.fps = FPS_; r.use_persistent_data")
    sys.argv=['world.py','full','wide','none.jpg','--film','0','--h',str(h),'--spp','24']
    import plants4, unfold; unfold.install(plants4)
    G={'__name__':'world','__file__':R+'/world.py'}; exec(compile(src[:cut],'world.py','exec'),G); return G
