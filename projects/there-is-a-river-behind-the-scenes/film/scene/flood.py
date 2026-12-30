"""The stream itself: a rocky bed, a fallen log for a sill, shallow water run over it until it settles, then hundreds of
thousands of drops carried by that current. Writes stream.npz.   python sim.py"""
import numpy as np, time
from scipy.ndimage import gaussian_filter, map_coordinates
rng = np.random.default_rng(46); DX = .03
gx = np.arange(-3.0, 4.2, DX); gy = np.arange(2.2, 13.4, DX); X, Y = np.meshgrid(gx, gy)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
Y0 = [-9, 3, 5.4, 6.2, 6.7, 7.5, 8.4, 9.2, 10.2, 11.0, 11.6, 12.6, 14, 16, 90]
XL = [-1.9, -1.55, -1.25, -.70, -.50, -.50, -.55, -.60, -.68, -.90, -1.0, -1.3, -2.6, -6, -9]
XR = [4.2, 4.0, 3.7, 3.15, 2.55, 1.95, 1.55, 1.38, 1.30, 1.32, 1.30, 1.25, .5, -3, -6]
PY = [-9, 4.3, 5.95, 6.12, 6.42, 6.6, 7.45, 7.55, 7.80, 8.0, 8.75, 8.85, 9.10, 9.3, 10.7, 11.0, 11.25, 11.6, 13, 90]     # three broad ledges, as painted, stepping down to the pool
PZ = [-.42, -.42, -.38, -.25, .26, .32, .38, .42, .66, .70, .74, .78, .98, 1.00, .98, 1.05, 1.52, 1.50, 1.62, 1.9]
wob = lambda y, p: .09*np.sin(y*3.1+p)+.05*np.sin(y*7.3+2*p)+.025*np.sin(y*15+p)
xl = lambda y: np.interp(y, Y0, XL)+wob(y, 1.); xr = lambda y: np.interp(y, Y0, XR)+wob(y, 4.)
W0 = [0, 0, 0, .03, .36, .42, .47, .52, .76, .80, .84, .88, 1.08, 1.10, 1.10, 1.15, 2.10, 2.14, 2.14, 2.16]
def fb(x, y, s, o=5, seed=0):
    r = np.random.default_rng(seed); t = 0*(x+y)
    for i in range(o):
        for _ in range(3): a = r.uniform(0, 6.283); k = s*1.95**i*r.uniform(.8, 1.2); t = t+.56**i*np.sin(k*(x*np.cos(a)+y*np.sin(a))+r.uniform(0, 6.283))
    return t/3
LA, LB, LR = np.array([-4.9, 10.15, 1.99]), np.array([1.95, 11.45, 1.915]), .165
# The fallen tree, solved from the canvas: one straight trunk. Its top edge leaves the left side of the frame at 43% of the height and
# reaches the water a third of the way across at 47.5%. It lies about 27 degrees to the picture, near end left, far end right.
TILT, PLAN = .2555, .50
def yaxis(x): return 11.0+PLAN*np.asarray(x, float)
def rad(x): return .172-.012*np.clip(np.asarray(x, float)+2.7, -2, 5)
def rise(x): return TILT*np.maximum(-.75-np.asarray(x, float), 0)
def ledge(x): x = np.asarray(x, float); return yaxis(x)+.24-.37*sm(-.82, -.42, x)+.035*np.sin(x*5.3+1)+.025*np.sin(x*12.1), 2.050+.026*np.sin(x*4.6+.4)+.022*np.sin(x*9.7+2)+.012*np.sin(x*21)     # the rock lip that holds the pool, just behind the trunk
def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); el, er = xl(y)-x, x-xr(y); e = np.maximum(el, er); yz = y-(yaxis(np.clip(x, -1.6, 1.8))-11.12)*sm(9.6, 10.7, y); yz = yz+(.17*np.sin(x*1.9+.8)+.07*np.sin(x*4.7+2)+.10*(x-.5))*sm(5.7, 6.2, y)*sm(9.9, 9.2, y); z = np.interp(yz, PY, PZ); w = np.interp(yz, PY, W0)
    ylog = yaxis(x); yr = y+np.clip(11.2-ylog, 0, 1.9); terr = np.interp(yr, [-9, 7.6, 8.6, 10.2, 11.02, 11.25, 11.7, 13.2, 90], [0, .60, .74, 1.12, 1.62, 1.84, 1.93, 2.06, 2.16])+.86*rise(x)*sm(9.6, 11.1, yr)*sm(24, 14, yr); w = w+(terr-w)*sm(.15, .75, el)*sm(6.5, 8.2, y)   # on the left the ground climbs to the log and carries on behind it
    left = .16+.30*sm(0, 1.0, el)+.10*sm(1.5, 4, el)+.06*np.clip(el-2, 0, 20); right = .16+.50*sm(0, .9, er)+.62*sm(.6, 2.6, er)*(1-.5*sm(12, 17, y))+.06*np.clip(er-2, 0, 20)
    side = np.where(el > er, left*(1-.72*sm(.15, .75, el)*sm(7.2, 8.8, y)), right); zz = z+(np.minimum(z, w)-z)*sm(.15, .75, el); land = np.maximum(zz, w)+side*(1-.55*sm(10.8, 12.4, y))+.10*fb(x, y, 1.4, 5, 3)*sm(0, .8, e)+1.0*sm(14, 26, y)+.05*np.clip(y-26, 0, 80)
    z = z+.29*sm(1.1, -.9, x)*sm(6.0, 5.3, y); b = z+.05*fb(x, y, 5., 5, 9)*sm(6, 6.6, y)+.04*fb(x, y, 4., 4, 5); k = sm(-.22, .10, e); return b*(1-k)+land*k
# ---- stones: (x, y, radius, height factor, lift). Edges first, then the ones that shape each fall
R = []
for _ in range(210):
    y = rng.uniform(4.2, 12.4); s = rng.random() < .5; r = np.clip(rng.lognormal(-2.05, .55), .05, .36); x = (xl(y)-rng.normal(.02, .14)) if s else (xr(y)+rng.normal(.02, .16)); R.append((float(x), y, r, rng.uniform(.6, 1.), -.25*r))
for x, y, r, h, l in ((1.30, 7.98, .25, .95, .02), (1.62, 7.72, .22, .9, 0), (.98, 8.12, .13, .8, 0), (.50, 8.42, .12, .8, .02), (.10, 6.30, .17, .7, -.05), (.72, 6.24, .15, .7, -.05), (1.42, 6.34, .18, .7, -.05), (2.05, 6.30, .16, .7, -.05), (.25, 7.68, .15, .7, -.05), (.85, 8.98, .16, .7, -.05), (.12, 9.02, .15, .7, -.05),
 (-.2, 10.75, .24, .7, -.05), (1.0, 10.7, .28, .8, 0), (-.80, 10.8, .3, 1, .05), (1.25, 11.0, .3, 1.2, .1), (-.95, 11.05, .34, 1.2, .1), (-.64, 5.98, .34, .85, 0), (-.98, 6.15, .30, .9, 0), (-1.02, 5.12, .27, .80, .06)): R.append((x, y, r, h, l))
R = [(x, y+(float(yaxis(x))-11.12 if y > 10.4 else 0), r, h, l) for x, y, r, h, l in R]; R = np.array(R); base = ground(X, Y); bed = base.copy()
for x, y, r, h, l in R:
    q = ((X-x)**2+(Y-y)**2)/r**2; z0 = float(ground(x, y))+l; bed = np.where(q < 1, np.maximum(bed, z0+h*r*np.sqrt(np.clip(1-q, 0, 1))), bed)
# ---- the log: it lies right across the stream and the pool behind it spills over
def logtop(x): x = np.asarray(x, float); r = rad(x); return yaxis(x), 2.12-r-TILT*(x+.75), r
ly, lz, lr = logtop(X); d = np.abs(Y-ly)*.894; lt = np.where(d < lr, lz+np.sqrt(np.clip(lr**2-d**2, 0, None)), -9); bed = np.maximum(bed, lt); lf, lt_ = ledge(X); inl = (X > -1.5) & (X < 2.1); bed = np.where(inl & (Y > lf) & (Y < lf+.55), np.maximum(bed, lt_-.10*np.clip((Y-lf-.12)/.43, 0, 1)), bed)
if True:
    t0 = time.time(); g, dt, n = 9.8, .0045, 14000; h = np.where(Y > lf+.1, np.maximum(2.08-bed, 0), np.maximum(-bed, 0)); fx = np.zeros((h.shape[0], h.shape[1]+1)); fy = np.zeros((h.shape[0]+1, h.shape[1])); src = (Y > 13.1) & (bed < 1.95); q = .23/src.sum()/DX**2
    n = 7000; keep = []
    for i in range(n):
        if i % 90 == 0: keep.append((i*dt, h.astype(np.float32).copy(), (.5*(fx[:, 1:]+fx[:, :-1])/np.maximum(h, .02)).astype(np.float32), (.5*(fy[1:]+fy[:-1])/np.maximum(h, .02)).astype(np.float32)))
        s = bed+h; dx_ = s[:, :-1]-s[:, 1:]; hx = np.maximum(np.maximum(s[:, :-1], s[:, 1:])-np.maximum(bed[:, :-1], bed[:, 1:]), 0); fx[:, 1:-1] = (fx[:, 1:-1]+dt*g*hx*dx_/DX)/(1+dt*.9/np.maximum(hx, .012)**.6*.25)*(hx > 1e-4)
        dy_ = s[:-1]-s[1:]; hy = np.maximum(np.maximum(s[:-1], s[1:])-np.maximum(bed[:-1], bed[1:]), 0); fy[1:-1] = (fy[1:-1]+dt*g*hy*dy_/DX)/(1+dt*.9/np.maximum(hy, .012)**.6*.25)*(hy > 1e-4)
        fx[:, 1:-1] = np.clip(fx[:, 1:-1], -3*hx, 3*hx); fy[1:-1] = np.clip(fy[1:-1], -3*hy, 3*hy)
        out = (np.maximum(fx[:, 1:], 0)-np.minimum(fx[:, :-1], 0)+np.maximum(fy[1:], 0)-np.minimum(fy[:-1], 0))*dt/DX; k = np.minimum(1, h/np.maximum(out, 1e-9))
        fx[:, 1:-1] = np.where(fx[:, 1:-1] > 0, fx[:, 1:-1]*k[:, :-1], fx[:, 1:-1]*k[:, 1:]); fy[1:-1] = np.where(fy[1:-1] > 0, fy[1:-1]*k[:-1], fy[1:-1]*k[1:])
        h = np.maximum(h-dt/DX*(np.diff(fx, axis=1)+np.diff(fy, axis=0))+dt*q*src, 0); lo = Y < 2.5; h[lo] = np.maximum(-bed[lo], 0)

    np.savez_compressed('/home/claude/bts/flood.npz', t=[k[0] for k in keep], h=[k[1] for k in keep], vx=[k[2] for k in keep], vy=[k[3] for k in keep], bed=bed, gx=gx, gy=gy); print('flood', len(keep), time.time()-t0)
    for k in keep[::6]:
        w=(k[1]>.006)&(Y<11.0)&(Y>5.9); print(round(k[0],1), 'front y', Y[w].min().round(2) if w.any() else None)
