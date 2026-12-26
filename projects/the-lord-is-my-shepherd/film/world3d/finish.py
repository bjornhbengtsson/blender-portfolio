"""Light and colour finish: bloom, sun shafts, and a colour curve built on the painting (gold light, violet-grey shade). No strokes, no filter."""
import os, sys, numpy as np, cv2; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
import OpenEXR
from nz import sm
def read(f): p = OpenEXR.File(f).channels(); a = p["RGB"].pixels if "RGB" in p else (p["RGBA"].pixels[..., :3] if "RGBA" in p else np.stack([p[c].pixels for c in "RGB"], -1)); return a.astype(np.float32)
def finish(c, sun=None, expo=1.15, out=None, seed=0):
    H, W = c.shape[:2]; c = np.nan_to_num(np.maximum(c, 0)); c = np.minimum(c, 30); s = W / 1920
    q = cv2.resize(c, (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = np.maximum(q - .95, 0); b = b / (1 + b * .12); g = sum(w * cv2.GaussianBlur(b, (0, 0), r * s / 4) for w, r in ((.09, 8), (.055, 30), (.035, 95), (.018, 260)))
    if sun is not None:                                        # shafts: smear the bright sky away from the sun
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); sx, sy = np.float32(sun[0] * W / 4), np.float32(sun[1] * H / 4); m = np.minimum(q @ np.array([.3, .6, .1], np.float32), 2.5); m = m * np.exp(-((xx - sx) ** 2 + (yy - sy) ** 2) / (2 * (W / 4 * .26) ** 2)).astype(np.float32); a = 0; n = 48
        for k in range(n): f = np.float32(1 - .75 * k / n); a = a + cv2.remap(m, sx + (xx - sx) * f, sy + (yy - sy) * f, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (1 - k / n)
        g = g + (a / n * 2)[..., None] * np.array([.095, .054, .020], np.float32)
    c = (c + cv2.resize(g.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)) * expo
    l = c @ np.array([.25, .62, .13], np.float32); t = (l * (1 + l / 9.)) / (1 + l * .92); x = c * (t / (l + 1e-6))[..., None]; o = np.maximum(x.max(-1, keepdims=True) - 1, 0); x = np.minimum(x, 1) + o * np.array([0, .26, .20], np.float32); x = np.clip(x, 0, 1) ** (1 / 2.2)
    L = (x @ np.array([.3, .59, .11], np.float32))[..., None]; sh = 1 - sm(L, .02, .42); x = x + sh * .30 * (L * np.array([1.0, .92, 1.20], np.float32) + np.array([.022, .016, .040], np.float32) - x); x = L + (x - L) * 1.10; x = x - .062 * np.sin(2 * np.pi * np.clip(x, 0, 1)) + 0 * np.sin((np.clip(x, 0, 1) - .5) * 2 * np.pi) * 1.0
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; x = x * (1 - .16 * np.clip((xx ** 2 * .8 + yy ** 2 * .7), 0, 1.6) ** 1.5)[..., None]; x = x + np.random.RandomState(seed).normal(0, .0025, (H, W, 1))
    if out and (W, H) != out: x = cv2.resize(x.astype(np.float32), out, interpolation=cv2.INTER_LANCZOS4)
    return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == "__main__":
    im = read(sys.argv[1]); i = np.unravel_index(cv2.GaussianBlur(im.max(-1), (0, 0), 5).argmax(), im.shape[:2]); sun = (i[1] / im.shape[1], i[0] / im.shape[0]) if im.max() > 8 else None; cv2.imwrite(sys.argv[2], finish(im, sun, out=(1920, 1080))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
