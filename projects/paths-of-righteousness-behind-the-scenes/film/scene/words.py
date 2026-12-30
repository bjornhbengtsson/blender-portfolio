"""Lays the film's colour, the painting and the words over the pictures, so all three can change without a new render.

  python words.py storyboard     storyboard/raw/NN.jpg -> storyboard/NN.jpg
  python words.py motion|final   renders/NAME/NNNNN.png -> renders/NAME-words.mp4

Needs Pillow, and track.json from film.py track.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FILM = HERE.parent
sys.path.insert(0, str(FILM / "tools"))
from grade import grade  # noqa: E402

FONT = FILM / "tools" / "titles" / "fonts" / "EBGaramond-Latin.ttf"
LIGHT, DARK, BLACK, FOG = (250, 236, 210), (38, 50, 62), (9, 8, 7), (236, 234, 228)
ASPECT = 1918 / 2560
T = json.loads((FILM / "track.json").read_text(encoding="utf-8"))
B = {k: a for k, (a, _) in T["beats"].items()}
END = T["seconds"]
low, p, m, o, g, d, h = (B[k] for k in ("the low place", "the painting", "what the fog hides", "out of the frame", "the world grows", "he leads me", "for his name's sake"))

# from, to, height on the picture (0 to 1), size, ink, lines. "small" lines are quieter. Scripture is NKJV, Psalm 23:3.
# YouTube covers the bottom fifth of a Short and its right edge, so words keep above .80.
WORDS = [
    (low + 1.0, low + 6.6, .150, 66, "dark", ["He restores my soul;"]),
    (p + .7, p + 6.4, .052, 50, "light", ["Lead me in paths of Righteousness,", "for Your name’s sake, O LORD", "small:Painted by Bjorn Bengtsson", "small:Oil on canvas, 30 × 40 in, 2025"]),
    (d + 3.4, d + 8.7, .062, 60, "dark", ["He leads me in the", "paths of righteousness"]),
    (h + 1.4, END + 9, .085, 64, "dark", ["For His name’s sake.", "small:Psalm 23:3  NKJV", "small:", "small:Bjorn Bengtsson  ·  bjornbengtsson.com"]),
]
# the true outline of the mountain, across and down on the canvas, as Bjorn drew it over the painting on 29 December 2026
RIDGE = list(zip([.235, .265, .31, .35, .388, .43, .481, .506, .536, .575, .616, .633, .67, .705, .72, .78, .82, .87, .92, .96],
                 [.468, .440, .405, .350, .287, .262, .235, .207, .181, .176, .176, .190, .210, .230, .255, .310, .355, .388, .415, .430]))


def s_(x):
    x = min(max(x, 0.), 1.)
    return x * x * (3 - 2 * x)


def sheet(w, h_, at, size, lines, dark):
    """The lettering and the soft shade behind it. Drawn at twice the size, so it is smooth."""
    u, ink = 2 * w / 1080, Image.new("L", (2 * w, 2 * h_), 0)
    q, y = ImageDraw.Draw(ink), 2 * h_ * at
    top = y - size * u
    for line in lines:
        kind, text = line.split(":", 1) if line.startswith("small:") else ("", line)
        z = 34 if kind else size
        q.text((w, y), text, font=ImageFont.truetype(str(FONT), round(z * u)), fill=205 if kind else 255, anchor="mm")
        y += (z * 1.32 if kind else size * 1.24) * u
    shade = Image.new("L", (w, h_), 0)
    ImageDraw.Draw(shade).ellipse((-w * .15, top / 2 - .035 * h_, w * 1.15, y / 2 + .03 * h_), fill=90 if dark else 0)
    return ink.resize((w, h_), Image.LANCZOS), shade.filter(ImageFilter.GaussianBlur(w * .085))


SHEETS = {}


def canvas_alpha(t):
    if t < p: return 0.
    if t < m: return s_((t - p) / 1.2)
    if t < m + 2.4: return 1 - s_((t - m - .3) / 1.7)                      # turns into the world, exactly in line
    if t < o: return 0.
    if t < d: return .97 * s_((t - o - 1.4) / 1.2) * (1 - s_((t - g - 1.9) / .8) * (1 - s_((t - g - 27.) / .8)))      # hangs where it was painted, except close up
    return 0.


def paste_canvas(im, corners, alpha, edge):
    """The real painting, unaltered, in perspective."""
    w, h_ = im.size
    art = Image.open(HERE / "painting.jpg").convert("RGB")
    c = np.array(corners) * (w, h_)
    tall = np.linalg.norm(c[3] - c[0])
    if tall < art.height * .6:                                             # shrink first, so it does not shimmer
        f = max(tall / art.height * 1.5, .02)
        art = art.resize((max(round(art.width * f), 2), max(round(art.height * f), 2)), Image.LANCZOS)
    A, to = [], ((0, 0), (art.width, 0), (art.width, art.height), (0, art.height))
    for (x, y), (u, v) in zip(c, to):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    k = np.linalg.solve(np.array(A), np.array([n for uv in to for n in uv], float))
    pic = art.transform(im.size, Image.PERSPECTIVE, k, Image.BICUBIC)
    mask = Image.new("L", (2 * w, 2 * h_), 0)
    ImageDraw.Draw(mask).polygon([tuple(x) for x in c * 2], fill=255)
    mask = mask.resize(im.size, Image.LANCZOS)
    if edge > 0:                                                           # a thin pale rim, so it reads as a canvas hanging there
        rim = Image.new("L", im.size, 0)
        ImageDraw.Draw(rim).line([tuple(x) for x in np.r_[c, c[:1]]], fill=int(240 * edge * alpha), width=max(round(w / 200), 2), joint="curve")
        im = Image.composite(Image.new("RGB", im.size, (250, 244, 232)), im, rim)
    return Image.composite(pic, im, mask.point(lambda v: round(v * alpha)))


def ridge(im, t):
    """The line, drawn left to right while the fog lifts, gone before it returns."""
    much, show = s_((t - m - 3.0) / 2.2), 1 - s_((t - m - 5.5) / .7)
    if much <= 0 or show <= 0:
        return im
    w, h_ = im.size
    k, H = 2, w / ASPECT
    n = np.linspace(0, len(RIDGE) - 1, 300)
    pts = np.stack([np.interp(n, range(len(RIDGE)), np.array(RIDGE)[:, i]) for i in (0, 1)], 1)
    for _ in range(90):                                                    # a drawn line has no corners
        pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
    pts = [(k * u * w, k * ((h_ - H) / 2 + (v - .002) * H)) for u, v in pts[:max(int(much * 300), 2)]]
    ink = Image.new("L", (k * w, k * h_), 0)
    ImageDraw.Draw(ink).line(pts, fill=round(215 * show), width=round(k * w / 170), joint="curve")
    return Image.composite(Image.new("RGB", im.size, (196, 44, 34)), im, ink.resize(im.size, Image.LANCZOS))


def finish(im, t):
    im = grade(im)
    black = Image.new("RGB", im.size, BLACK)
    if t < low + 1.2: im = Image.blend(black, im, s_((t - low) / 1.2))
    if p - .7 < t < p: im = Image.blend(im, black, s_((t - p + .7) / .7))
    if p <= t < m: im = black
    if m <= t < m + 1.4: im = Image.blend(black, im, s_((t - m) / 1.4))    # the world wakes behind the canvas
    a = canvas_alpha(t)
    if a > 0:
        im = paste_canvas(im, T["canvas"][min(round(t * T["fps"]), len(T["canvas"]) - 1)], a, float(t > o))
    im = ridge(im, t)
    w, h_ = im.size
    for k, (x0, x1, at, size, ink_, lines) in enumerate(WORDS):
        show = s_((t - x0) / .8) * (1 - s_((t - x1 + .6) / .6))
        if show <= 0: continue
        dark = ink_ == "dark"
        if (k, w) not in SHEETS: SHEETS[k, w] = sheet(w, h_, at, size, lines, dark)
        ink, shade = (q.point(lambda v: round(v * show)) for q in SHEETS[k, w])
        im = Image.composite(Image.new("RGB", im.size, FOG), im, shade)
        im = Image.composite(Image.new("RGB", im.size, DARK if dark else LIGHT), im, ink)
    return im


if __name__ == "__main__":
    if sys.argv[1] == "storyboard":
        for n, t in T["board"].items():
            raw = FILM / "storyboard" / "raw" / f"{int(n):02d}.jpg"
            if raw.exists():
                finish(Image.open(raw).convert("RGB"), t).save(FILM / "storyboard" / raw.name, quality=92)
        print("storyboard: words laid over")
    else:
        import shutil
        import subprocess
        what = sys.argv[1]
        fps, size = {"motion": (12, (720, 1280)), "final": (T["fps"], (1080, 1920))}[what]
        out = FILM / "renders" / f"{what}-words.mp4"
        cmd = [shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % size, "-r", str(fps), "-i", "-",
               "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
        black, missing = Image.new("RGB", size), []
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as run:
            for i in range(round(END * fps)):
                t, f = i / fps, FILM / "renders" / what / f"{i:05d}.png"
                if p <= t < m:                                             # the canvas alone needs no render
                    im = black
                elif f.exists():
                    im = Image.open(f).convert("RGB").resize(size, Image.LANCZOS)
                else:
                    missing.append(i); im = black
                run.stdin.write(finish(im, t).tobytes())
        print(f"{what}: {out}", f"MISSING {len(missing)} frames, first {missing[0]}" if missing else "every frame present")
