"""Timeline: 30 fps, 150 BPM -> 1 beat = 12 frames, 1 bar = 48."""
FPS=30; END=744
OFFSET,T0,BURN,APO,SEP=3.35,.655,3.60,18.72,21.38
def clip(f):
    """output frame -> onboard clip time (s)"""
    if f<48:  return 3.52+f/30
    if f<480: return 3.86+(f-336)/30
    if f<576: return 8.66+(f-480)/96*12.29
    if f<624: return 20.95+(f-576)/48*3.45
    return 24.6+(f-624)/30
