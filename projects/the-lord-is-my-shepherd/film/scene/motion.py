"""Where everything is at time t. Plain numpy, shared by the robe simulation, the picture and the sound.
World: painter's eye at the origin, +Y into the picture, +Z up, metres. Pixels are in a 2100x1260 frame."""
import json, sys
import numpy as np
F, CX, CY, STEP = 2310.0, 1050.0, 630.0, 10          # focal length and centre, pixels
SECONDS, CADENCE = 7.0, 1.12                          # length; seconds per step
WALK = 1.05                                           # metres walked over the shot

def world(px, py, d): return np.stack([(px - CX) / F * d, d, (CY - py) / F * d], -1)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def gust(t, x=0.0):
    """Wind strength, about 0.2 to 1. It travels left to right, so grass, robe and sound swell together."""
    u = t - np.asarray(x) * .16
    return .55 + .27 * np.sin(2 * np.pi * u / 4.3 - .9) + .14 * np.sin(2 * np.pi * u / 2.3 + 1.1) + .06 * np.sin(2 * np.pi * u / 1.1)

def stride(t):
    """(distance walked, step phase). Starts gently and never stops."""
    t0 = 1.0; v = lambda s: np.where(s < t0, s * s / (2 * t0), s - t0 / 2)
    k = v(np.asarray(t, float)); return WALK * k / v(np.array(SECONDS)), np.pi * k / CADENCE

class Ground:
    def __init__(self, folder):
        z = np.load(f"{folder}/depth.npz"); self.d = z["ground"]; self.z = z
        h, w = self.d.shape; X, Y = np.meshgrid(np.arange(w) * STEP, np.arange(h) * STEP)
        p = world(X, Y, self.d); from scipy.interpolate import LinearNDInterpolator
        m = (X < 1000) & (Y > 600); self.f = LinearNDInterpolator(p[m][:, :2], p[m][:, 2])
    def height(self, x, y): return self.f(x, y)

FOOT0 = world(355., 1050., 3.4927)
def path(ground, t):
    """How far the Shepherd has moved from where he was painted: (dx, dy, dz)."""
    s, _ = stride(t); dx, dy = .06 * s, s
    base = ground.height(FOOT0[0], FOOT0[1] + .02)
    rise = ground.height(FOOT0[0] + dx, FOOT0[1] + .02 + dy) - base
    return np.array([dx, dy, float(rise) * .92])

def body(ground, t):
    """Shepherd's walk: offset of the body, and roll about his feet."""
    s, ph = stride(t); on = ease(t / 1.2); o = path(ground, t)
    o = o + on * np.array([.020 * np.sin(ph), 0, .011 * (np.cos(2 * ph) - 1)])
    return o, on * np.radians(1.1) * np.sin(ph)

def feet(ground, t):
    """Offsets for left and right foot. Each one stays planted, then swings two steps ahead."""
    out = []; n = 400; ts = np.linspace(0, SECONDS + 2 * CADENCE + 1, n); phs = stride(ts)[1]
    ph = stride(t)[1]
    for side in (0, 1):
        q = (ph + (0 if side else np.pi)) / (2 * np.pi); c, u = np.floor(q), q - np.floor(q)
        swing = ease((u - .55) / .45)                   # planted for a bit over half of each cycle
        def spot(k):                                    # where the body is mid-stance of cycle k
            p = (k + .28) * 2 * np.pi - (0 if side else np.pi)
            return path(ground, min(max(np.interp(p, phs, ts), 0), SECONDS)) if p > 0 else path(ground, 0)
        a, b = spot(c), spot(c + 1); o = a + (b - a) * swing
        lift = np.sin(np.pi * np.clip((u - .55) / .45, 0, 1)); o = o + np.array([0, 0, .05 * lift]); out.append((o, lift))
    return out
