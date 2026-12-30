"""The stream in motion: picks up where stream.npz stopped and writes one file of drops per film frame.   python simfilm.py FRAMES"""
import sys, os, numpy as np, time
from scipy.ndimage import gaussian_filter, map_coordinates
from sim import *
NF = int(sys.argv[1]); D = np.load('stream.npz'); h, bed, vx, vy = D['h'], D['bed'], D['vx'], D['vy']; P, V, F, S = D['P'], D['V'], D['F'], D['S']; rng = np.random.default_rng(77); I = rng.integers(0, 1 << 20, len(P)); os.makedirs('drops', exist_ok=True)
surf = bed+h; surfw = np.where(h > .004, surf, bed); jet = 1.25+2.6*np.clip((h-.18)/.15, 0, 1)*(Y < 6.6); ux_, uy_ = vx*jet, vy*jet-.10*(Y < 6.4)*(h > .1); lf, _ = ledge(X); wet = np.argwhere((h > .012) & (Y > lf+.10) & (Y < lf+.34)); w0 = (h*np.maximum(-vy, .02))[tuple(wet.T)]; wx = gx[wet[:, 1]]
samp = lambda A, p: map_coordinates(A, [(p[:, 1]-gy[0])/DX, (p[:, 0]-gx[0])/DX], order=1, mode='nearest'); sub = 6; dts = 1/24/sub; per = 3600; t0 = time.time(); WARM = 30
for f in range(-WARM, NF):
    t = f/24; w = w0*np.clip(1+.55*np.sin(wx*7.1+t*3.1)*np.sin(wx*2.3-t*1.7+1)+.35*np.sin(wx*17+t*6.3), .12, 3)     # the spill breathes: ribbons thicken and thin
    c = wet[rng.choice(len(wet), per, p=w/w.sum())]; p = np.stack([gx[c[:, 1]], gy[c[:, 0]], 0*c[:, 0]], 1)+rng.uniform(-.5, .5, (per, 3))*[DX, DX, 0]; p[:, 2] = samp(surfw, p)
    P = np.concatenate([P, p]).astype(np.float32); V = np.concatenate([V, np.zeros((per, 3))]).astype(np.float32); F = np.concatenate([F, rng.random(per)*.12]).astype(np.float32); S = np.concatenate([S, np.clip(rng.lognormal(-5.85, .42, per), .0012, .0085)]).astype(np.float32); I = np.concatenate([I, rng.integers(0, 1 << 20, per)])
    for _ in range(sub):
        z = samp(surfw, P); air = P[:, 2] > z+.012; ux, uy = samp(ux_, P), samp(uy_, P); k = np.where(air, .25, 7.)*dts; V[:, 0] += (ux-V[:, 0])*k; V[:, 1] += (uy-V[:, 1])*k; V[:, 2] -= 9.8*dts
        sp = np.linalg.norm(V, axis=1); turb = np.where(air, .05, .30)*np.clip(sp, 0, 2.5)*np.sqrt(dts)*2.2; V += rng.standard_normal(V.shape, np.float32)*turb[:, None]; P += V*dts; z2 = samp(surfw, P); hit = P[:, 2] < z2; hard = np.clip(np.where(hit, -V[:, 2], 0)-.35, 0, 3)
        P[:, 2] = np.where(hit, z2, P[:, 2]); up = hard*rng.random(len(P))**2.2*.55; V[:, 2] = np.where(hit, np.where(rng.random(len(P)) < .5, up, 0)-np.clip((samp(surfw, P-V*dts)-z2)/dts, 0, 2.5), V[:, 2]); s = np.where(hit & (hard > .2), .55, 1.); V[:, :2] *= s[:, None]; V[:, :2] += rng.standard_normal((len(P), 2), np.float32)*(hard*.28)[:, None]
        F = np.clip(F+hard*.55+np.clip(sp-1.1, 0, 2)*dts*1.1-F*dts*(.34+.5*(sp < .5)), 0, 1)
    P, V, F = P.astype(np.float32), V.astype(np.float32), F.astype(np.float32); ok = (P[:, 1] > 3.) & (np.abs(P[:, 0]) < 4) & ((F > .03) | (P[:, 1] > yaxis(P[:, 0])-2.)); P, V, F, S, I = P[ok], V[ok], F[ok], S[ok], I[ok]
    if len(P) > 540000: j = np.sort(rng.permutation(len(P))[:540000]); P, V, F, S, I = P[j], V[j], F[j], S[j], I[j]
    if f >= 0: ya = yaxis(P[:, 0]); g = (F > .035) | (P[:, 1] > ya-.75); g &= P[:, 1] < ledge(P[:, 0])[0]+.12; np.savez(f'drops/{f:04d}.npz', P=P[g], V=V[g].astype(np.float16), F=F[g].astype(np.float16), S=S[g], I=I[g].astype(np.int32))
    if f % 24 == 0: print(f, len(P), int(time.time()-t0), flush=True)
