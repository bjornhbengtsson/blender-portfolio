"""Small numpy noise and mesh helpers."""
import numpy as np
def _h(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 15)) & 0xffffff) / 0xffffff
def noise(p, s=0):
    """Value noise, -1 to 1. p (...,2) or (...,3)."""
    p = np.asarray(p, float); p = p if p.shape[-1] == 3 else np.concatenate([p, 0 * p[..., :1] + .37], -1)
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * f * (f * (f * 6 - 15) + 10); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _h(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, s) * np.abs(1 - a - f[..., 0]) * np.abs(1 - b - f[..., 1]) * np.abs(1 - c - f[..., 2])
    return r * 2 - 1
def fbm(p, o=5, s=0, g=.5, l=2.03):
    p = np.asarray(p, float); r, a, t = 0, 1., 0
    for k in range(o): r = r + a * noise(p, s + k * 17); t += a; a *= g; p = p * l + 11.3
    return r / t
def ridge(p, o=5, s=0):
    p = np.asarray(p, float); r, a, t = 0, 1., 0
    for k in range(o): r = r + a * (1 - 2 * np.abs(noise(p, s + k * 17))); t += a; a *= .5; p = p * 2.07 + 7.7
    return r / t
def sm(x, a=0., b=1.): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def grid_faces(h, w, wrap=False):
    n = w if wrap else w - 1; j, i = np.meshgrid(np.arange(h - 1), np.arange(n), indexing="ij"); a = (j * w + i).ravel(); b = (j * w + (i + 1) % w).ravel()
    return np.stack([a, b, b + w, a + w], -1)
