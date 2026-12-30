"""White water, made the way a river makes it: air is beaten in where the current slows, lands or breaks on a stone, then carried,
stretched into threads by the flow, and dies away. Writes foam/NNNN.png: r = foam, g = moving lumps, b = fine texture.   python foam.py FRAMES"""
import sys, os, cv2, numpy as np
from scipy.ndimage import gaussian_filter
from sim import *
NF = int(sys.argv[1]); D = np.load('stream.npz'); h, bed, vx, vy = D['h'], D['bed'], D['vx'], D['vy']; rng = np.random.default_rng(46); os.makedirs('foam', exist_ok=True)
PX = .0065; W_ = int((gx[-1]-gx[0]+DX)/PX); H_ = int((gy[-1]-gy[0]+DX)/PX)
up = lambda A, m=cv2.INTER_CUBIC: cv2.resize(A.astype(np.float32), (W_, H_), interpolation=m)
jet = 1.25+2.2*np.clip((h-.18)/.15, 0, 1)*(Y < 6.6); u0, v0 = gaussian_filter(vx*jet, .7), gaussian_filter(vy*jet-.10*(Y < 6.4)*(h > .1), .7); wet = gaussian_filter((h > .006).astype(float), .6)
pool = np.clip((6.15-Y)/.5, 0, 1); hx = X-(1.25+.10*(6.-Y)); jetp = np.exp(-(hx/(.95+.10*np.clip(6.-Y, 0, 9)))**2)      # the last fall drives a broad white tongue across the right of the pool, as painted; the left stays clear and slow
u0 = u0*(1-pool)+pool*(.10+.28*hx*jetp)*np.clip(h/.1, 0, 1); v0 = v0*(1-pool)-pool*(.10+1.15*jetp*np.clip(1-(6.-Y)*.13, .35, 1))*np.clip(h/.1, 0, 1)
sp = np.hypot(u0, v0); surf = np.where(h > .004, bed+h, bed); gzx, gzy = np.gradient(gaussian_filter(surf, .8), DX)[::-1]
down = -(u0*gzx+v0*gzy)/np.maximum(sp, .05)                                        # how steeply the water is falling along its own path
slow = -(u0*np.gradient(gaussian_filter(sp, 1), DX, axis=1)+v0*np.gradient(gaussian_filter(sp, 1), DX, axis=0))      # braking: the energy that goes into bubbles
F, P = D['F'], D['P']; rel = Y-yaxis(X); lands = np.exp(-((rel+.62+.10*np.sin(X*5))/.20)**2)*(X > -1.05)*(X < 1.5)
src = np.clip(slow*.40, 0, 1.4)+np.clip(down-.30, 0, 1)*.42+1.5*lands; src *= (rel < -.30)*np.clip(sp/.5, 0, 1); src = gaussian_filter(src, .8)*np.clip((Y-5.7)/.5, 0, 1)
src += 1.7*np.exp(-((Y-5.92-.10*np.sin(X*4)-.05*np.sin(X*11))/.22)**2)*np.exp(-(hx/1.25)**4)*np.clip(h/.08, 0, 1)+.20*jetp*np.clip((5.9-Y)/.3, 0, 1)*np.clip((Y-4.2+.35*hx)/1.2, 0, 1)      # the boil at its foot, and what keeps breaking as it runs out
turb = np.clip(sp/1.8, 0, 1)*np.clip((Y-3.6)/2.4, .45, 1)
U, V_, SRC, TURB, WET, YY = map(up, (u0, v0, src, turb, wet, Y)); gxm, gym = np.meshgrid(np.arange(W_, dtype=np.float32), np.arange(H_, dtype=np.float32))
def blobs(s, ax=1.):
    k = max(1, int(s)); a = rng.standard_normal((H_//k+2, W_//k+2)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), 1.0); a = cv2.resize(a, (W_, H_), interpolation=cv2.INTER_CUBIC); return (a/a.std()).astype(np.float32)
class Eddy:      # slow whirls that drift with the stream, so no thread ever repeats
    def __init__(s, size, amp): s.size, s.amp, s.a, s.b, s.t = size, amp, blobs(size), blobs(size), 0.
    def vel(s, dt):
        s.t += dt/.9
        if s.t >= 1: s.a, s.b, s.t = s.b, blobs(s.size), 0.
        p = (s.a*float(np.cos(s.t*np.pi/2))+s.b*float(np.sin(s.t*np.pi/2))).astype(np.float32); q = s.size*s.amp; return cv2.Sobel(p, cv2.CV_32F, 0, 1, ksize=3)/8*q, -cv2.Sobel(p, cv2.CV_32F, 1, 0, ksize=3)/8*q
E1, E2 = Eddy(24, .60), Eddy(7, .62); foam = np.zeros((H_, W_), np.float32); lump = blobs(14); fine = blobs(3); lump2 = blobs(5); g1, g2 = blobs(6), blobs(20); sub = 2; dt = 1/24/sub
for f in range(-60, NF):
    for _ in range(sub):
        a, b = E1.vel(dt), E2.vel(dt); ux = U+(a[0]+b[0])*TURB; uy = V_+(a[1]+b[1])*TURB; mx, my = (gxm-ux*dt/PX).astype(np.float32), (gym-uy*dt/PX).astype(np.float32); go = lambda A, m=cv2.INTER_CUBIC: cv2.remap(A.astype(np.float32), mx, my, m, borderMode=cv2.BORDER_REPLICATE)
        kb = np.exp(-dt/.16); g1 = g1*kb+blobs(6)*np.sqrt(1-kb**2); kb = np.exp(-dt/.35); g2 = g2*kb+blobs(20)*np.sqrt(1-kb**2); burst = np.clip(-.10+1.0*g1+.9*g2, 0, 3)**1.2; foam = np.clip(go(foam.astype(np.float32)), 0, 1.6); foam += dt*12.*SRC*burst*(1.25-np.minimum(foam, 1.25)); foam *= np.exp(-dt*(1.75-.55*(YY < 5.9)+.9*np.clip((5.0-YY)/1.2, 0, 1)))*np.clip(WET*1.5, 0, 1)
        keep = np.exp(-dt/.55); lump = go(lump)*keep+blobs(14)*np.sqrt(1-keep**2); lump2 = go(lump2)*keep+blobs(5)*np.sqrt(1-keep**2); keep = np.exp(-dt/.30); fine = go(fine)*keep+blobs(2.5)*np.sqrt(1-keep**2)
    if f >= 0: q = lambda A: np.clip(A*255, 0, 255).astype(np.uint8); cv2.imwrite(f'foam/{f:04d}.png', np.flipud(np.dstack([q(.5+.17*fine), q(.5+.12*lump+.07*lump2), q(foam/1.4)])), [cv2.IMWRITE_PNG_COMPRESSION, 1])
np.savez('foam_info.npz', turb=turb, src=src)
