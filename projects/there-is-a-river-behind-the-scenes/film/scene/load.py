import sys, os
R='/home/claude/r4'; sys.path.insert(0,R); os.chdir(R)
def load(h=960):
    src=open(R+'/world.py').read(); cut=src.index("r.fps = FPS_; r.use_persistent_data")
    sys.argv=['world.py','full','wide','/tmp/o.jpg','--film','0','--h',str(h),'--spp','24']
    G={'__name__':'world','__file__':R+'/world.py'}; exec(compile(src[:cut],'world.py','exec'),G); return G
