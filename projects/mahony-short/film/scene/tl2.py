"""Cold cut. 30 fps, 90 BPM: beat = 20 frames, bar = 80. One accent: colour itself, held back until the parachute."""
END=800; OFFSET,T0=3.35,.655
def clip(f):
    if f<280: return 0.
    if f<640: return 3.86+(f-320)/30 if f<560 else 11.86+(f-560)/79*(19.22+OFFSET-11.86)   # real time, then 4x to apogee
    return 24.73+(f-680)/30
