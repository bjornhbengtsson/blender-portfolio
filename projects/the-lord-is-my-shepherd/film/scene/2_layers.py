"""Cut the painting into layers, fill the paint hidden behind each one, and work out depth.
Pixel numbers are in a 2100x1260 frame. Usage: python 2_layers.py SRC_FOLDER OUT_FOLDER"""
import sys, json, numpy as np, cv2
from scipy.interpolate import RBFInterpolator
SRC, OUT = sys.argv[1], sys.argv[2]
P = cv2.imread(f"{SRC}/p4k.png")                       # 4200 wide working copy
H, W = P.shape[:2]; H2, W2 = 1260, 2100
M = {k: v for k, v in np.load(f"{SRC}/masks.npz").items()}
if H != 2520: M = {k: cv2.resize(v, (W, H), interpolation=0) for k, v in M.items()}
half = lambda a: cv2.resize(a, (W2, H2), interpolation=cv2.INTER_AREA)
P2 = half(P)

def largest(m):
    n, l, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return m
    keep = np.isin(l, [i for i in range(1, n) if st[i, 4] > 3000])
    return keep.astype(np.uint8) * 255
for k in M:
    m = cv2.morphologyEx(largest(M[k]), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    M[k] = (cv2.GaussianBlur(m, (0, 0), 4) > 127).astype(np.uint8) * 255

# landscape edges: a rough line by hand, then GrabCut inside a band around it
def refine(line, band):
    """mask (uint8 0/1) of everything below the line, snapped to the paint"""
    poly = np.array(line + [(W2, H2), (0, H2)], np.int32)
    below = np.zeros((H2, W2), np.uint8); cv2.fillPoly(below, [poly], 1)
    k = np.ones((band, band), np.uint8)
    gc = np.where(below == 1, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    gc[cv2.erode(below, k) == 1] = cv2.GC_FGD; gc[cv2.dilate(below, k) == 0] = cv2.GC_BGD
    cv2.grabCut(P2, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    m = ((gc == 1) | (gc == 3)).astype(np.uint8)
    return (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5) > .5).astype(np.uint8)
hills_line = [(0, 0), (95, 0), (108, 130), (230, 160), (300, 250), (480, 285), (545, 330), (550, 455), (610, 432), (690, 405), (745, 440),
              (850, 437), (1060, 437), (1200, 453), (1330, 445), (1430, 430), (1560, 452), (1700, 460), (1800, 472), (1900, 478), (2020, 487), (2100, 482)]
ground_line = hills_line[:11] + [(748, 495), (800, 503), (855, 515), (865, 560), (915, 575), (1000, 552), (1090, 565), (1130, 610), (1160, 650), (1220, 650),
              (1290, 632), (1350, 650), (1428, 625), (1440, 690), (1480, 725), (1550, 750), (1650, 775), (1720, 780), (1800, 770), (1900, 742), (2000, 728), (2100, 718)]
notsky = refine(hills_line, 21); ground = refine(ground_line, 25) & notsky

objs = np.zeros((H2, W2), np.uint8)
for m in M.values(): objs |= (half(m) > 20).astype(np.uint8)
objs = cv2.dilate(objs, np.ones((9, 9), np.uint8))
him = np.zeros((H2, W2), np.uint8)
for k in ('shepherd', 'staff'): him |= cv2.dilate((half(M[k]) > 20).astype(np.uint8), np.ones((33, 33), np.uint8))      # also drop the painted glow around him
objs |= him; him = cv2.dilate(him, np.ones((25, 25), np.uint8))

def fill(hole, valid, even=0.):
    """Rebuild the paint in hole from real strokes found elsewhere in valid. The last step copies whole pixels, so brush detail stays sharp."""
    import ctypes
    lib = ctypes.CDLL(f"{SRC}/fill.so"); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    hole = (hole > 0).astype(np.uint8); good = ((valid > 0) & (hole == 0)).astype(np.uint8)
    sizes = [(W2 >> i, H2 >> i) for i in (4, 3, 2, 1, 0)]; nx = ny = cur = None
    need = cv2.dilate(hole, np.ones((3, 3), np.uint8))
    for i, (w, h) in enumerate(sizes):
        img = cv2.resize(P2, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
        hl = (cv2.resize(need.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > .01).astype(np.uint8)
        gd = (cv2.resize(good.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > .99).astype(np.uint8)
        sr = cv2.erode(gd, np.ones((9, 9), np.uint8), borderValue=0)
        if cur is None:
            t = cv2.inpaint(np.clip(img, 0, 255).astype(np.uint8), hl, 5, cv2.INPAINT_TELEA).astype(np.float32); nx = np.zeros((h, w), np.int32); ny = nx.copy(); init = 0
        else:
            t = cv2.resize(cur, (w, h), interpolation=cv2.INTER_LINEAR); sx = np.arange(w) % 2; sy = (np.arange(h) % 2)[:, None]
            up = lambda n: cv2.resize(n, (w, h), interpolation=cv2.INTER_NEAREST)
            nx, ny = np.ascontiguousarray((up(nx) * 2 + sx).astype(np.int32)), np.ascontiguousarray((up(ny) * 2 + sy).astype(np.int32)); init = 1
        cur = np.ascontiguousarray(np.where(hl[..., None] == 1, t, img).astype(np.float32))
        lib.level(ptr(cur), ptr(hl), ptr(sr), w, h, ptr(nx), ptr(ny), init, [14, 10, 6, 3, 1][i])
    nxs, nys = [cv2.medianBlur(n.astype(np.uint16), 5).astype(np.float32) for n in (nx, ny)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); k = W / W2
    ox, oy = [cv2.resize(n - g, (W, H), interpolation=cv2.INTER_NEAREST) * k for n, g in ((nxs, np.arange(W2)[None]), (nys, np.arange(H2)[:, None]))]
    sharp = cv2.remap(P, xx + ox.astype(np.float32), yy + oy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    voted = cv2.resize(np.clip(cur, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
    sharp = np.clip(voted.astype(np.float32) + .9 * (sharp.astype(np.float32) - cv2.GaussianBlur(sharp, (0, 0), 6)) - .9 * (voted.astype(np.float32) - cv2.GaussianBlur(voted, (0, 0), 6)), 0, 255)
    if even:                                           # take broad colour from a smooth bridge across the hole, and strokes from the copied paint
        m = 1. - need.astype(np.float32); m[(valid == 0) & (need == 0)] = 0; lv = []; c = P2.astype(np.float32) * m[..., None]; q = m
        for _ in range(9): lv.append((c, q)); c, q = cv2.pyrDown(c), cv2.pyrDown(q)
        f = c / (q[..., None] + 1e-6)
        for c, q in lv[::-1]: up = cv2.resize(f, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR); al = np.clip(q * 1.0, 0, 1)[..., None]; f = up * (1 - al) + c / (q[..., None] + 1e-6) * al
        f = cv2.GaussianBlur(f, (0, 0), 6); cn = np.clip(cur, 0, 255); low = cv2.GaussianBlur(cn, (0, 0), 30); fix = cv2.resize((cv2.GaussianBlur(f, (0, 0), 12) - low) * even, (W, H), interpolation=cv2.INTER_LINEAR)
        sharp = np.clip(sharp + fix, 0, 255)
    sharp = np.clip(sharp, 0, 255).astype(np.uint8); med = cv2.medianBlur(cv2.medianBlur(sharp, 5), 5); odd = np.abs(sharp.astype(int) - med).max(-1) > 26      # stray specks where copied patches meet
    odd = cv2.dilate(odd.astype(np.uint8), np.ones((3, 3), np.uint8))[..., None]; sharp = np.where(odd == 1, med, sharp).astype(np.float32)
    nb = cv2.resize(need, (W, H)).astype(np.float32); zone = cv2.GaussianBlur(cv2.resize(him, (W, H)).astype(np.float32), (0, 0), 20)[..., None]
    a = cv2.GaussianBlur(nb, (0, 0), 3)[..., None] * (1 - zone) + cv2.GaussianBlur(nb, (0, 0), 11)[..., None] * zone      # wide, soft join where he stood
    return (P * (1 - a) + sharp * a).astype(np.uint8)

K = lambda n: np.ones((n, n), np.uint8)
near = lambda m, n: cv2.dilate(m, K(n))
rocks = np.zeros((H2, W2), np.uint8); rocks[0:410, 0:250] = 1; rocks[1150:, 1930:] = 1; rocks[480:620, 700:930] = 1
flock_gaps = np.zeros((H2, W2), np.uint8)                              # painted scraps of sheep between the cut-out ones: never copy these
cv2.fillPoly(flock_gaps, [np.array([(590, 660), (1100, 600), (1300, 700), (1500, 730), (2060, 830), (2060, 950), (1700, 950), (1300, 1000), (600, 1000)])], 1)
tex_ground = fill(near(ground, 41) & objs, ground & (1 - rocks) & (1 - flock_gaps), .3)
below = near(ground | objs, 11); hill_ok = notsky & (1 - below); hill_only = cv2.erode(hill_ok, K(5))
tex_hills = fill((ground | objs) & near(hill_only, 361), hill_only, .8)
sky_ok = (1 - near(notsky | objs, 11))
tex_sky = fill((notsky | objs) & near(sky_ok, 301), sky_ok, .9)

soft = lambda m, s=1.6: cv2.GaussianBlur(cv2.resize(m * 255, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), s * W / 4200)
import os; os.makedirs(OUT, exist_ok=True)
png = [cv2.IMWRITE_PNG_COMPRESSION, 1]
def save(name, bgr, alpha): cv2.imwrite(f"{OUT}/{name}.png", np.dstack([bgr, alpha]), png)
save("sky", tex_sky, np.full((H, W), 255, np.uint8)); save("hills", tex_hills, soft(notsky)); save("ground", tex_ground, soft(ground))

# depth, metres from the painter's eye: points read off the painting, smooth surface between them
G = [(0,0,8),(100,200,8),(200,250,8),(0,350,7.5),(500,350,13),(0,500,7),(200,700,5.5),(0,800,5),(0,1000,4),(0,1260,2.6),(350,1050,3.6),(350,1260,2.7),
 (550,700,7.5),(550,900,5),(650,550,12),(690,440,16),(800,540,13),(1000,590,18),(1300,660,22),(1440,700,22),(1700,790,20),(2000,760,25),(2100,740,25),
 (700,900,6.5),(700,1000,4.5),(700,1260,2.8),(860,745,9),(1000,690,12),(1140,665,15),(950,810,8),(900,1110,4.3),(1100,1115,4.2),(1350,985,6),(1500,1190,3.6),(1500,1260,3.1),
 (1000,1260,2.9),(1500,905,8.5),(1690,920,10),(1820,895,12),(1990,900,12),(2100,900,13),(1860,1030,7),(2030,1145,5),(2100,1000,8),(2050,1240,3.2),(1540,800,14),(1200,790,10),(1380,850,9)]
G = np.array(G, float); r = RBFInterpolator(G[:, :2] / 1000, np.log(G[:, 2]), smoothing=.002, kernel="thin_plate_spline")
STEP = 10
gx, gy = np.arange(0, W2 + 1, STEP), np.arange(0, H2 + 1, STEP); XX, YY = np.meshgrid(gx, gy)
dg = np.exp(np.clip(r(np.c_[XX.ravel(), YY.ravel()] / 1000), np.log(2.3), np.log(28))).reshape(XX.shape)
hy = np.clip((YY - 430) / 330, 0, 1); dh = 85 * (32 / 85) ** hy
np.savez(f"{OUT}/depth.npz", ground=dg, hills=dh, sky=np.full(XX.shape, 120.))
at = lambda x, y: float(dg[min(int(y / STEP), dg.shape[0] - 1), min(int(x / STEP), dg.shape[1] - 1)])

info, bul = {}, {}
for n, m in M.items():
    ys, xs = np.nonzero(m); k = W / W2; pad = 14
    x0, x1 = max(xs.min() / k - pad, 0), min(xs.max() / k + pad, W2); y0, y1 = max(ys.min() / k - pad, 0), min(ys.max() / k + pad, H2)
    x0, x1, y0, y1 = [int(round(v)) for v in (x0, x1, y0, y1)]
    foot = y1 - pad; d = at((x0 + x1) / 2, foot) * .97
    if n == "bluerock": d = 2.75
    if n in ("footL", "footR"): d = info["shepherd"]["depth"] * 1.004
    if n == "staff": d = info["shepherd"]["depth"] * .985
    if n == "s15": d = 3.75
    a = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), (0, 0), 2.2)   # carries a hair of the paint around it
    c = (slice(int(y0 * k), int(y1 * k)), slice(int(x0 * k), int(x1 * k)))
    save(n, P[c], a[c])
    dt = cv2.distanceTransform(cv2.copyMakeBorder(half(m)[y0:y1, x0:x1], 0, 60 if n == "bluerock" else 0, 0, 0, cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[:y1 - y0]
    q = np.clip(dt / max(dt.max(), 1), 0, 1); b = cv2.GaussianBlur(np.sqrt(1 - (1 - q) ** 2), (0, 0), 8)
    wide = dt.max() * 2 / 2310 * d
    info[n] = dict(box=[x0, y0, x1, y1], depth=float(d), bulge=float(wide) * (.12 if n == "staff" else .3 if n == "shepherd" else .45))
    bul[n] = b.astype(np.float32); print(n, info[n])
np.savez_compressed(f"{OUT}/bulge.npz", **bul); json.dump(info, open(f"{OUT}/layers.json", "w"), indent=1)

# relief: fine light and dark in the paint, as height (an estimate from the photo)
g = cv2.cvtColor(P, cv2.COLOR_BGR2GRAY).astype(np.float32)
rel = np.clip(128 + 3.2 * (cv2.GaussianBlur(g, (0, 0), .8) - cv2.GaussianBlur(g, (0, 0), 9)), 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/relief.png", rel, png); cv2.imwrite(f"{OUT}/painting.png", P, png)
gg = cv2.GaussianBlur(cv2.cvtColor(P2, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.2)
ix, iy = cv2.Sobel(gg, cv2.CV_32F, 1, 0), cv2.Sobel(gg, cv2.CV_32F, 0, 1); bl = lambda a: cv2.GaussianBlur(a, (0, 0), 7)
th = .5 * np.arctan2(2 * bl(ix * iy), bl(ix * ix) - bl(iy * iy)) + np.pi / 2       # along the stroke
cv2.imwrite(f"{OUT}/strokes.png", np.dstack([np.full(th.shape, 128.), 128 - 127 * np.sin(th), 128 + 127 * np.cos(th)]).astype(np.uint8), png)
chk = np.vstack([np.hstack([cv2.resize(t, (1050, 630)) for t in (tex_sky, tex_hills)]), np.hstack([cv2.resize(tex_ground, (1050, 630)),
     cv2.applyColorMap((255 - 90 * np.log(cv2.resize(dg, (1050, 630)) / 2.3)).clip(0, 255).astype(np.uint8), 2)])])
v = np.where(cv2.resize(ground, (1050, 630))[..., None] == 1, chk[630:, :1050], chk[630:, :1050] // 3); chk[630:, :1050] = v
cv2.imwrite(f"{SRC}/chk.jpg", chk)
