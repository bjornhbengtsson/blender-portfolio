"""Lays Bjorn's close-up photos onto the photo of the whole painting, so the camera can go close and stay sharp.

    python blend.py        writes renders/art-big.jpg, 5000 wide

Each photo is lined up by its brushwork (a homography found by Gauss-Newton, coarse to fine), its broad colour is taken from the main photo, and its edges are feathered.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates
from scipy.signal import fftconvolve

H = Path(__file__).resolve().parent; BIG = 5000
PHOTOS = [("hillside", .52), ("rock-left", .31), ("flowers", .26), ("deer", .18)]        # and about how much of the painting's width each shows


def grey(im): return np.asarray(im.convert("L"), "float32")
def norm(a, s): m = blur(a, s); return (a - m) / np.sqrt(blur((a - m) ** 2, s) + 20)
def warp(M, x, y): q = M[2, 0] * x + M[2, 1] * y + M[2, 2]; return (M[0, 0] * x + M[0, 1] * y + M[0, 2]) / q, (M[1, 0] * x + M[1, 1] * y + M[1, 2]) / q


def find(main, ph, share):
    """Slides the photo over the painting at a range of sizes and keeps the best place."""
    n = 700; a = grey(main.resize((n, round(n * main.height / main.width)), Image.LANCZOS)); best = (-1,)
    for f in np.linspace(.8, 1.25, 24):
        w = round(share * f * n); P = grey(ph.resize((w, round(w * ph.height / ph.width)), Image.LANCZOS)); k = w / 12; T = norm(P, k); T = (T - T.mean()) / T.std(); c = fftconvolve(norm(a, k), T[::-1, ::-1], "valid") / T.size
        i = np.unravel_index(c.argmax(), c.shape)
        if c[i] > best[0]: best = (c[i], w / n, i[1] / n, i[0] / n)
    return best


def align(main, ph, share):
    """Homography from the photo (units of its width) to the painting (units of the painting's width)."""
    A, B = main.height / main.width, ph.height / ph.width; c, share, x0, y0 = find(main, ph, share); print(f"  found at {x0:.3f}, {y0 / A:.3f}, {share:.3f} wide, match {c:.2f}")
    M = np.array([[share, 0, x0], [0, share, y0], [0, 0, 1.]]); score = 0
    for n in (90, 140, 220, 360, 560):                                       # how many samples wide the photo is at each step
        P = norm(grey(ph.resize((n, round(n * B)), Image.LANCZOS)), n / 14); k = min(1, n / share / main.width); a = grey(main.resize((round(main.width * k), round(main.height * k)), Image.LANCZOS)); a = norm(blur(a, .5 * max(1, main.width * k * share / n)), main.width * k * share / 14)
        yy, xx = np.mgrid[4:P.shape[0] - 4, 4:n - 4]; x, y = xx.ravel() / n, yy.ravel() / n; t = P[yy, xx].ravel(); gy, gx = np.gradient(a); s = main.width * k
        for _ in range(40):
            u, v = warp(M, x, y); c = [v * s, u * s]; ok = (u > .003) & (u < .997) & (v > .003) & (v < A - .003)
            i, dx, dy = (map_coordinates(g, c, order=1, mode="nearest") for g in (a, gx * s, gy * s)); r = (t - i) * ok; w = ok / (1 + (r / 1.0) ** 2)
            z = M[2, 0] * x + M[2, 1] * y + M[2, 2]; e = -(dx * u + dy * v) / z; J = np.stack([dx * x / z, dx * y / z, dx / z, dy * x / z, dy * y / z, dy / z, e * x, e * y], 1)
            Jw = J * w[:, None]; hh = Jw.T @ J; d = np.linalg.solve(hh + 1e-3 * np.diag(np.diag(hh)), Jw.T @ r); M = M + np.append(d, 0).reshape(3, 3)
            if abs(d).max() < 1e-6: break
        score = np.corrcoef(t[ok], i[ok])[0, 1]
    return M, score


if __name__ == "__main__":
    main = Image.open(H / "painting.jpg").convert("RGB"); A = main.height / main.width; big = np.asarray(main.resize((BIG, round(BIG * A)), Image.LANCZOS), "float32").copy(); base = big.copy()
    for name, share in PHOTOS:
        ph = Image.open(H / f"closeups/{name}.jpg").convert("RGB"); M, c = align(main, ph, share); B = ph.height / ph.width
        cx, cy = warp(M, np.array([0, 1, 1, 0.]), np.array([0, 0, B, B])); print(f"{name}: match {c:.3f}, corners x {np.round(cx, 3)} y {np.round(cy / A, 3)}", flush=True)
        if c < .6: sys.exit("not lined up")
        x0, x1 = (int(np.clip(f, 0, BIG)) for f in (cx.min() * BIG, cx.max() * BIG + 1)); y0, y1 = (int(np.clip(f, 0, big.shape[0])) for f in (cy.min() * BIG, cy.max() * BIG + 1))
        yy, xx = np.mgrid[y0:y1, x0:x1]; u, v = warp(np.linalg.inv(M), (xx + .5) / BIG, (yy + .5) / BIG); f = max(1, ph.width / (share * BIG)); src = np.asarray(ph, "float32")
        if f > 1.2: src = blur(src, (.4 * f, .4 * f, 0))
        lay = np.stack([map_coordinates(src[..., j], [v * ph.width - .5, u * ph.width - .5], order=1, mode="nearest") for j in range(3)], -1)
        m = np.clip(np.minimum.reduce([u, 1 - u, v, B - v]) / .09, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; s = .02 * BIG
        inside = ((u > 0) & (u < 1) & (v > 0) & (v < B)).astype("float32")[..., None]; soft = lambda z: blur(z * inside, (s, s, 0)) / np.maximum(blur(inside, (s, s, 0)), 1e-3)
        b = base[y0:y1, x0:x1]; mb, ml = soft(b), soft(lay); sb, sl = (np.sqrt(soft((z - k) ** 2) + 9) for z, k in ((b, mb), (lay, ml)))
        lay = np.clip(mb + (lay - ml) * np.clip(sb / sl, .6, 1.5), 0, 255); big[y0:y1, x0:x1] = big[y0:y1, x0:x1] * (1 - m) + lay * m
    Image.fromarray((big + .5).clip(0, 255).astype("uint8")).save(H.parent / "renders/art-big.jpg", quality=95, subsampling=0)
