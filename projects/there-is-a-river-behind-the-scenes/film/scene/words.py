"""Lays the painting, the verse and the frame notes over raw/.  python words.py  ->  out/NN.jpg, all.jpg, index.html"""
import json, os, sys, html, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import where
from PIL import Image, ImageDraw, ImageFilter, ImageFont
B = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; FT = where.FONT; INK = (250, 243, 228); art = Image.open(where.ART).convert('RGB'); PH = 1738
TITLE = ['There is a river whose streams', 'shall make glad the city of God,', 'The holy place of the tabernacle', 'of the Most High', 's:Psalm 46']; CREDIT = ['s:Painted by Bjorn Bengtsson  ·  bjornbengtsson.com', 's:Oil on canvas, 30 × 48 in, 2025']; V1, V2, V3 = ['There is a river'], ['whose streams shall make glad', 'the city of God,'], TITLE+['s:', 's:Bjorn Bengtsson  ·  bjornbengtsson.com']
#     n: (second, beat, words, height, canvas 0-1, note, camera)
A = {1: (1.5, 'The dry bed', None, .7, 0, 'Shade. The stream bed before any water: only stones.', 'Low, among the stones, looking up at the log. Still.'),
 2: (6, 'The dry bed', None, .70, 0, 'The first water comes over the log and down the dry stones toward us. This is the film’s own simulation, started from the empty bed.', 'Holds still and lets the water arrive.'),
 3: (10.5, 'The painting', TITLE, .055, 2, 'The real canvas, whole, on black.', 'Moves slowly in until the canvas fills the width.'),
 4: (15, 'Out of the frame', ['Watch the painting come to life'], .70, 0, 'The canvas turns into the 3D world, lined up with it.', 'Exactly where you stood to paint it.'),
 5: (18, 'Out of the frame', None, .7, 1, 'We step back out of the painting. It stays hanging where the picture was.', 'Draws back and climbs.'),
 6: (21, 'Out of the frame', None, .7, 1, 'The whole world: one piece of hillside, cut open at the edges, with the river running down it.', 'Rises and circles left.'),
 7: (24, 'Out of the frame', None, .7, 0, 'Round to the other side: layers of earth, and the pool cut like glass.', 'Circles round to the pool.'),
 8: (27.5, 'Bare earth', None, .7, 0, 'Everything sinks away. Bare ground, with the channel the water will follow.', 'Comes back round and starts down.'),
 9: (30, 'Stones', None, .7, 0, 'Every stone begins as a ball of clay.', 'Down close, gliding along the channel.'),
 10: (32.5, 'Stones', None, .7, 0, 'The balls are cut by flat planes, then weathered. That is how the film made them.', 'Same glide.'),
 11: (35.5, 'The log', None, .7, 0, 'The stones take their colour and moss, and the fallen tree comes to rest across the river.', 'Rises to the log.'),
 12: (39, 'The water', None, .7, 0, 'The light goes down. The first drops fall. White is fast, blue is slow.', 'Close under the log.'),
 13: (43, 'The water', None, .7, 0, 'All of it: hundreds of thousands of drops, each one moved by the physics. The heart of the film.', 'Pulls back down the stream, over the falls.'),
 14: (47, 'The water', V1, .72, 0, 'The light returns. The drops become a clear skin of water over the stones.', 'Low over the stream.'),
 15: (50, 'The water', None, .7, 0, 'Air is beaten in: foam, spray and white water.', 'Same place, so the change is easy to see.'),
 16: (54, 'Made glad', V2, .72, 0, 'Where the water passes, the bank comes up green: sedge, ferns, broad leaves.', 'Turns from the water to the bank.'),
 17: (57, 'Made glad', None, .7, 0, 'The bank fills in, and the first red shows above the log.', 'Lifts along the bank.'),
 18: (60, 'Made glad', None, .7, 0, 'The rhododendrons open.', 'Up close, sliding past.'),
 19: (63.5, 'Made glad', None, .7, 0, 'The firs rise, nearest first.', 'Over the log, looking up.'),
 20: (67, 'Small things', None, .7, 0, 'On his rock: the crawdad, still clay.', 'Down to the stones by the pool.'),
 21: (69, 'Small things', None, .7, 0, 'He gets his colour and feels about with his antennae.', 'Same place.'),
 22: (72, 'Small things', None, .7, 0, 'The trout slides through the clear water.', 'Down at the pool, following him.'),
 23: (76, 'The way back', None, .7, 0, 'Up and out. The world is whole, seen once more.', 'Wide, the payoff.'),
 24: (82, 'The way back', ['Get a print at', 'bjornbengtsson.com'], 1466/1920, 1, 'Back to the hanging canvas. It holds, with where to get a print. Then we go in through it.', 'Flies to the painter’s place and stops a step behind it.'),
 25: (95, 'The way back', None, .7, 0, 'The river alone for a moment, with no words. Then the lens pulls back to the film’s own last shot, the Hebrew comes in, and it sits.', 'Drifts in, then pulls back and holds.')}
END = 105
A = {n: (v[0]+2*(v[0] > 13), *v[1:]) for n, v in A.items()}
F = lambda z: ImageFont.truetype(FT, round(z))
def lettering(im, lines, at, big=60):
    ink = Image.new('L', (W, H)); q = ImageDraw.Draw(ink); y = H*at; top = y-big; low = at > .3
    for l in lines:
        s = l.startswith('s:'); z = 34 if s else big; q.text((W/2, y), l[2:] if s else l, font=F(z), fill=215 if s else 255, anchor='mm'); y += z*1.32
    sh = Image.new('L', (W, H)); not lines[0].startswith('s:') and at > .1 and ImageDraw.Draw(sh).ellipse((-W*.15, top-.05*H, W*1.15, y+.02*H), fill=200); sh = sh.filter(ImageFilter.GaussianBlur(95)); im = Image.composite(Image.new('RGB', im.size, (8, 14, 16)), im, sh); return Image.composite(Image.new('RGB', im.size, INK), im, ink)
def hang(im, c):
    c = np.array(c)[:, :2]*(W, H); a0 = art; tall = np.linalg.norm(c[3]-c[0]); f = min(1, tall/art.height*1.5); a0 = art.resize((max(4, round(art.width*f)), max(4, round(art.height*f))), Image.LANCZOS); uv = ((0, 0), (a0.width, 0), (a0.width, a0.height), (0, a0.height)); M, b = [], []
    for (x, y), (u, v) in zip(c, uv): M += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]; b += [u, v]
    k = np.linalg.solve(np.array(M, float), np.array(b, float)); m = Image.new('L', (2*W, 2*H)); ImageDraw.Draw(m).polygon([tuple(p*2) for p in c], fill=255); rim = Image.new('L', (W, H)); ImageDraw.Draw(rim).line([tuple(p) for p in np.r_[c, c[:1]]], fill=255, width=6, joint='curve'); im = Image.composite(Image.new('RGB', im.size, (246, 240, 226)), im, rim); return Image.composite(a0.transform(im.size, Image.PERSPECTIVE, k, Image.BICUBIC), im, m.resize((W, H), Image.LANCZOS))
if __name__ == '__main__':
    T = json.load(open(where.CACHE+'/track.json'))
    os.makedirs(where.FILM+'/storyboard', exist_ok=True); cards = []; small = []
    for n, (t, beat, words, at, cv, note, camera) in A.items():
        p = f'{where.CACHE}/raw/{n:02d}.png'
        if cv == 2: im = Image.new('RGB', (W, H), (9, 8, 7)); a = art.resize((640, round(640*art.height/art.width)), Image.LANCZOS); im.paste(a, ((W-640)//2, 412)); im = lettering(im, CREDIT, 1492/1920)
        elif os.path.exists(p):
            im = Image.open(p)
            if im.mode == 'RGBA': bg = Image.new('RGBA', im.size, (5, 9, 15, 255)); im = Image.alpha_composite(bg, im)
            im = im.convert('RGB').resize((W, H), Image.LANCZOS)
        else: continue
        if words: im = lettering(im, words, at, 52 if n in (3, 24, 25) else 60)
        if cv == 1: im = hang(im, T[str(n)])
        im.save(f'{where.FILM}/storyboard/{n:02d}.jpg', quality=90); s = im.resize((360, 640), Image.LANCZOS); q = ImageDraw.Draw(s); q.rounded_rectangle((8, 8, 52, 40), 6, fill=(0, 0, 0)); q.text((30, 24), str(n), font=F(24), fill=(255, 255, 255), anchor='mm'); small.append(s); cards.append(f'<div><img src="{n:02d}.jpg" alt="Frame {n}"><p><b>{n}</b> &nbsp;{t:g} s &nbsp;{beat}</p><p>{html.escape(note)}</p><p class="c">Camera: {html.escape(camera)}</p></div>')
    def sheet(ims, cols, name): R = -(-len(ims)//cols); o = Image.new('RGB', (cols*364-4, R*644-4), (17, 17, 17)); [o.paste(s, (i % cols*364, i//cols*644)) for i, s in enumerate(ims)]; o.save(f'{where.FILM}/storyboard/{name}.jpg', quality=88)
    sheet(small, 7, 'all'); len(small) == 25 and [sheet(small[:8], 4, 'part-1'), sheet(small[8:16], 4, 'part-2'), sheet(small[16:], 5, 'part-3')]
    open(where.FILM+'/storyboard/index.html', 'w').write(f'<!doctype html><meta charset="utf-8"><title>Storyboard, {END} s</title><style>body{{background:#111;color:#ddd;font:15px system-ui,sans-serif;margin:24px}}img{{width:100%;display:block}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:24px 16px}}b{{color:#fff;font-size:18px}}p{{margin:6px 0 0}}.c{{color:#999}}</style><h1>There Is a River, Behind the Scenes: storyboard, {END} s</h1><div class="g">'+'\n'.join(cards)+'</div>')
    print(len(cards), 'frames')
