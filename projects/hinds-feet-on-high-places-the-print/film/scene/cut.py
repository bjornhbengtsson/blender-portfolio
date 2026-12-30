"""Puts the video together: the painting in close flight, Bjorn's close-ups, the wall from wall.py, the words and the music.

    python cut.py rough|final [--sheet]        needs renders/wall-rough or renders/wall, and renders/score/mix.wav

Close-ups go in scene/closeups/ as flowers, rock and signature (.jpg or .png). A missing one is stood in for by the photo of the whole painting.
"""
import shutil, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

H = Path(__file__).resolve().parent; F = H.parent; FPS, END, W, T = 30, 30.0, 1080, 1920
MODE = "final" if "final" in sys.argv else "rough"; WALL = F / "renders" / ("wall" if MODE == "final" else "wall-rough")
FONT = str(F / "tools/titles/fonts/EBGaramond-Latin.ttf"); NIGHT, LIGHT, INK = (14, 13, 11), (248, 243, 232), (58, 48, 38)


def ease(a, b, t):
    u = min(max((t - a) / (b - a), 0), 1); return u ** 3 * (u * (6 * u - 15) + 10)


@lru_cache(None)
def art(name="painting"):
    p = next((q for q in [H / f"{name}.jpg", H / f"closeups/{name}.jpg", H / f"closeups/{name}.png"] if q.exists()), None)
    return Image.open(p).convert("RGB") if p else None


def look(im, cx, cy, w, edge=True):
    """A camera over a flat picture: centre as a share of it, w = the share of its width that fills the frame. Drawn at twice the size, then halved."""
    if edge: cy = min(cy, 1 - w * im.width * T / W / im.height / 2)          # never past the bottom of the canvas
    k = w * im.width / (2 * W); x, y = cx * im.width - k * W, cy * im.height - k * T
    return im.transform((2 * W, 2 * T), Image.AFFINE, (k, 0, x, 0, k, y), Image.BICUBIC, fillcolor=NIGHT).reduce(2)


#          name        from  to     centre, width at the start and end;      the same place in the whole painting until the close-up arrives
CLOSE = [("flowers", 7.00, 8.75, (.50, .50, .92), (.50, .50, .78), (.43, .735, .215), (.48, .745, .20)),
         ("rock", 8.75, 10.40, (.50, .50, .78), (.50, .50, .92), (.60, .845, .24), (.585, .835, .27)),
         ("signature", 10.40, 12.1, (.50, .50, .92), (.50, .50, .80), (.33, .92, .20), (.305, .93, .18))]


def picture(t):
    if t < 7.0:
        a = .06 * t / 7 + .94 * ease(2.3, 5.4, t)                             # he is in the picture from the first frame, small; then the camera goes to him
        return look(art(), .62 - .11 * a, .52 + .005 * a, .55 * (.232 / .55) ** a)
    for n, t0, t1, p, q, r, s in CLOSE:
        if t < t1 and t < 12:
            u = (t - t0) / (t1 - t0); im = art(n); p, q = (p, q) if im else (r, s); return look(im or art(), *(x + (y - x) * u for x, y in zip(p, q)))
    u = ease(11.6, 14.0, t); w = .42 * (1 / .42) ** u; v = (w - .42) / .58
    full = art(); return look(full, .515 - .015 * v, .53 + (T / 2 / W * full.width / full.height - .53) * v, w, False)


def wall(t):
    im = Image.open(WALL / f"{round(t * FPS):05d}.png").convert("RGB"); return im if im.size == (W, T) else im.resize((W, T), Image.LANCZOS)


#        from   to    top   lines (text, size), colour, darkening behind
WORDS = [(.15, 3.6, 1330, [("Can you see him?", 96)], LIGHT, .42),
         (7.2, 11.9, 1330, [("Painted by hand", 84), ("oil on canvas", 66)], LIGHT, .55),
         (13.6, 19.0, 1475, [("He makes my feet like the feet of deer,", 60), ("And sets me on my high places.", 60), ("Psalm 18:33 NKJV", 46)], LIGHT, 0),
         (21.0, 25.6, 1350, [("Art print on thick matte paper", 68), ("12 × 16 or 18 × 24 in, from $35", 60)], INK, 0),
         (25.7, 99, 1365, [("Hinds’ Feet on High Places", 80), ("bjornbengtsson.com", 68)], INK, 0)]


@lru_cache(None)
def lettering(k):
    _, _, y, lines, col, dark = WORDS[k]; m = Image.new("L", (W, T)); d = ImageDraw.Draw(m); y0 = y
    for s, z in lines: d.text((W / 2, y), s, font=ImageFont.truetype(FONT, z), fill=255, anchor="mt"); y += z * 1.34
    yy = np.arange(T); g = np.clip((yy - y0 + 260) / 260, 0, 1) * np.clip((y + 300 - yy) / 300, 0, 1); g = g * g * (3 - 2 * g) * dark
    return np.asarray(m, "float32")[..., None] / 255, g[:, None, None].astype("float32"), np.array(col, "float32")


def frame(n):
    t = n / FPS
    if t < 19.0: x = np.asarray(picture(t), "float32")
    elif t < 19.7: u = ease(19.0, 19.7, t); x = np.asarray(picture(t), "float32") * (1 - u) + np.asarray(wall(t), "float32") * u
    else: x = np.asarray(wall(t), "float32")
    for c in (8.75, 10.40, 12.0, 7.0):                                       # short dissolves between the close shots
        if 0 <= t - c < .3: u = ease(0, .3, t - c); x = x * u + np.asarray(picture(c - 1e-3), "float32") * (1 - u)
    for k, (a, b, *_) in enumerate(WORDS):
        o = ease(a, a + .5, t) * (1 - ease(b - .45, b, t))
        if o > 0: m, g, col = lettering(k); x = x * (1 - g * o); x = x * (1 - m * o) + col * m * o
    x = x * ease(-.25, .35, t); return np.clip(x + .5, 0, 255).astype("uint8").tobytes()


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        ts = [.1, .7, 3.1, 4.4, 5.8, 7.7, 9.2, 11.4, 12.8, 14.1, 18.5, 19.4, 20.4, 21.6, 25.0, 26.4]; o = Image.new("RGB", (8 * 236, 2 * 418), (40, 40, 40))
        for i, t in enumerate(ts): o.paste(Image.frombytes("RGB", (W, T), frame(round(t * FPS))).resize((232, 412), Image.LANCZOS), (i % 8 * 236 + 2, i // 8 * 418 + 3))
        o.save(F / "renders/sheet.jpg", quality=90); sys.exit()
    FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"; out = F / "renders" / f"{MODE}.mp4"
    enc = ["-crf", "15", "-preset", "slow"] if MODE == "final" else ["-crf", "21", "-preset", "veryfast"]
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{T}", "-r", str(FPS), "-i", "-", "-i", str(F / "renders/score/mix.wav"), "-c:v", "libx264", *enc, "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "320k", "-t", str(END), "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with Pool(6) as pool:
        for b in pool.imap(frame, range(round(END * FPS)), 4): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait() or print(out))
