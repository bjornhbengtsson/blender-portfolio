"""Lays sky, painting and verse over mo/ and writes the video.  python film.py FPS out.mp4"""
import sys, subprocess, json, os, numpy as np
from PIL import Image
fps, outp = int(sys.argv[1]), sys.argv[2]; B = '/home/claude/bts'
src = open(B+'/words.py').read(); exec(src.split("os.makedirs(B+'/out'")[0].replace("__file__", "'/home/claude/bts/words.py'").replace('W, H = 1080, 1920', 'W, H = 1080, 1920'))
T = json.load(open(B+'/mo/track.json')); ez = lambda a, b, t: (lambda x: x*x*(3-2*x))(min(1., max(0., (t-a)/(b-a))))
WORDS = [(8.8, 12.4, TITLE, .055, 50), (8.8, 12.4, CREDIT, 1492/1920, 50), (14.6, 17.6, ['Watch the painting come to life'], .70, 60), (45.9, 51., V1, .72, 60), (52.4, 57.6, V2, .72, 60)]
black = Image.new('RGB', (W, H), (9, 8, 7)); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '720x1280', '-r', str(fps), '-i', '-', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-movflags', '+faststart', outp+'.part.mp4'], stdin=subprocess.PIPE); last = black; miss = 0
flat = lambda w: (W/2-w/2, W/2+w/2)
def full(t):      # the canvas alone: grows until it fills the width, where the film's picture sits
    q = ez(12.2, 13.5, t); w = 640+440*q; h = w*art.height/art.width; cy = (412+640*art.height/art.width/2)*(1-q)+H/2*q; im = black.copy(); im.paste(art.resize((round(w), round(h)), Image.LANCZOS), (round(W/2-w/2), round(cy-h/2))); return im
V = np.load('/home/claude/blender-portfolio/projects/there-is-a-river/film/scene/verse_layers.npz'); UP = 215      # the film's own lettering, lifted clear of YouTube's buttons
yy = np.clip((np.mgrid[:H, :W][0]-(1265+91-UP))/150., 0, 1).astype(np.float32); LOW = (yy*yy*(3-2*yy))[..., None]
def place(m): o = np.zeros((H, W), np.float32); y0 = 91-UP; o[max(y0, 0):y0+1738] = m[max(-y0, 0):].astype(np.float32)/255; return o[..., None]
LAY = [(place(V[f'm{i}']), place(V[f'g{i}']), float(V['t'][i])-9.7) for i in range(5)]
def original_end(im, t):      # the grade and the timing of the film's last seconds (film.py there), starting as the lens comes to rest
    a = np.asarray(im, np.float32); d = ez(93.2, 95.2, t)*LOW; a = a+(np.asarray(im.filter(ImageFilter.GaussianBlur(5)), np.float32)-a)*.75*d; a = a*(1-np.array([.66, .58, .50], np.float32)*d)
    for m, g, dt in LAY:
        q = ez(94.4+dt, 95.5+dt, t)
        if q: a = a*(1-g*.55*q); a = a*(1-m*q)+np.array([247., 240., 222.], np.float32)*m*q
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
HOLD = 2.      # the painting, which needs no render, waits so its title can be read
for i in range(round((103+HOLD)*fps)):
    t = i/fps; t = t if t < 10 else max(10., t-HOLD); n = round(t*24); f = f'{B}/mo/{n:05d}.png'
    if 8 <= t < 13.5: im = Image.blend(black, full(t), ez(8, 8.9, t))
    else:
        if os.path.exists(f):
            a = Image.open(f).resize((W, H), Image.LANCZOS)
            if 36.55 < t < 47.05: d = ez(36.6, 38.2, t)*(1-ez(45.2, 47., t)); bg = Image.new('RGBA', (W, H), tuple(round(u*(1-d)+v*d) for u, v in zip((229, 231, 232), (5, 9, 15)))+(255,)); a = Image.alpha_composite(bg, a.convert('RGBA'))
            last = a.convert('RGB'); f2 = f'{B}/mo2/{n:05d}.png'
            if t >= 98 and os.path.exists(f2): last = Image.blend(last, Image.open(f2).convert('RGB').resize((W, H), Image.LANCZOS), ez(98., 99.1, t))
        elif t >= 99 and os.path.exists(f'{B}/mo2/{n:05d}.png'): last = Image.open(f'{B}/mo2/{n:05d}.png').convert('RGB').resize((W, H), Image.LANCZOS)
        else: miss += 1
        im = last
        if t < 8: im = Image.blend(black, im, ez(0, 1.2, t)*(1-ez(7.4, 8., t)))
        if 13.5 <= t < 15.4: im = Image.blend(full(13.5), im, ez(13.7, 15.3, t))
        cv = ez(16.8, 17.8, t)*(1-ez(23.2, 24.2, t)) if t < 40 else ez(77.6, 78.6, t)*(1-ez(87.05, 88.1, t))
        pr = ez(81.9, 82.7, t)*(1-ez(85.6, 86.2, t))      # under the canvas, so its shade never touches the painting
        if pr > 0: im = Image.blend(im, lettering(im, ['Get a print at', 'bjornbengtsson.com'], 1466/1920, 52), pr)
        if cv > 0 and str(n) in T and min(c[2] for c in T[str(n)]) > 0: im = Image.blend(im, hang(im, T[str(n)]), cv)
    for a0, a1, l, at, z in WORDS:
        s = ez(a0, a0+.8, t)*(1-ez(a1-.6, a1, t))
        if s > 0: im = Image.blend(im, lettering(im, l, at, z), s)
    if t > 93.: im = original_end(im, t)
    p.stdin.write(im.resize((720, 1280), Image.LANCZOS).tobytes())
p.stdin.close(); assert p.wait() == 0; os.replace(outp+'.part.mp4', outp); print('done, missing', miss)
