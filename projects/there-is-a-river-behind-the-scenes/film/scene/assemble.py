"""Lays sky, painting and verse over mo/ and writes the video.  python film.py FPS out.mp4"""
import sys, subprocess, json, os, numpy as np
from PIL import Image
fps, outp = int(sys.argv[1]), sys.argv[2]; B = '/home/claude/bts'
src = open(B+'/words.py').read(); exec(src.split("os.makedirs(B+'/out'")[0].replace("__file__", "'/home/claude/bts/words.py'").replace('W, H = 1080, 1920', 'W, H = 1080, 1920'))
T = json.load(open(B+'/mo/track.json')); ez = lambda a, b, t: (lambda x: x*x*(3-2*x))(min(1., max(0., (t-a)/(b-a))))
WORDS = [(3.0, 7.6, V1, .70, 60), (8.8, 12.4, ['There Is a River', 's:Painted by Bjorn Bengtsson', 's:Oil on canvas, 30 × 48 in, 2025'], .085, 60), (14.6, 17.6, ['Watch the painting come to life'], .70, 60), (52.4, 57.6, V2, .72, 60), (84.6, 99, V3, .655, 50)]
black = Image.new('RGB', (W, H), (9, 8, 7)); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '720x1280', '-r', str(fps), '-i', '-', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-movflags', '+faststart', outp+'.part.mp4'], stdin=subprocess.PIPE); last = black; miss = 0
flat = lambda w: (W/2-w/2, W/2+w/2)
def full(t):      # the canvas alone: grows until it fills the width, where the film's picture sits
    q = ez(11.9, 13.5, t); w = 800+280*q; h = w*art.height/art.width; cy = (330+800*art.height/art.width/2)*(1-q)+H/2*q; im = black.copy(); im.paste(art.resize((round(w), round(h)), Image.LANCZOS), (round(W/2-w/2), round(cy-h/2))); return im
for i in range(88*fps):
    t = i/fps; n = round(t*24); f = f'{B}/mo/{n:05d}.png'
    if 8 <= t < 13.5: im = Image.blend(black, full(t), ez(8, 8.9, t))
    else:
        if os.path.exists(f):
            a = Image.open(f).resize((W, H), Image.LANCZOS)
            if 36.55 < t < 47.05: d = ez(36.6, 38.2, t)*(1-ez(45.2, 47., t)); bg = Image.new('RGBA', (W, H), tuple(round(u*(1-d)+v*d) for u, v in zip((229, 231, 232), (5, 9, 15)))+(255,)); a = Image.alpha_composite(bg, a.convert('RGBA'))
            last = a.convert('RGB')
        else: miss += 1
        im = last
        if t < 8: im = Image.blend(black, im, ez(0, 1.2, t)*(1-ez(7.4, 8., t)))
        if 13.5 <= t < 15.4: im = Image.blend(full(13.5), im, ez(13.7, 15.3, t))
        cv = ez(16.8, 17.8, t)*(1-ez(23.2, 24.2, t)) if t < 40 else ez(77.6, 78.6, t)*(1-ez(82.4, 83.6, t))
        if cv > 0 and str(n) in T and min(c[2] for c in T[str(n)]) > 0: im = Image.blend(im, hang(im, T[str(n)]), cv)
    for a0, a1, l, at, z in WORDS:
        s = ez(a0, a0+.8, t)*(1-ez(a1-.6, a1, t))
        if s > 0: im = Image.blend(im, lettering(im, l, at, z), s)
    p.stdin.write(im.resize((720, 1280), Image.LANCZOS).tobytes())
p.stdin.close(); assert p.wait() == 0; os.replace(outp+'.part.mp4', outp); print('done, missing', miss)
