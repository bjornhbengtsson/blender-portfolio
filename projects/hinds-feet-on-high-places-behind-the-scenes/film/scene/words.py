"""Lays the painting and the words over the pictures, so both can change without a new render.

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
FONTS = FILM / "tools" / "titles" / "fonts"
INK = (250, 236, 210)
T = json.loads((FILM / "track.json").read_text(encoding="utf-8"))
B = {k: a for k, (a, _) in T["beats"].items()}
END = T["seconds"]
r, p, o, g, d, h = (B[k] for k in ("the rock", "the painting", "out of the frame", "the world grows", "the deer", "home"))

# from, to, height on the picture (0 to 1), size, lines. "small" lines are quieter. Scripture is NKJV: Psalm 18:31-33 and 36, Habakkuk 3:19
# YouTube covers the bottom fifth of a Short and its right edge, so words keep above .80.
WORDS = [
    (r + .6, r + 4.8, .70, 60, ["For who is God, except the Lord?", "And who is a rock, except our God?"]),
    (r + 5.3, r + 9.4, .70, 60, ["It is God who arms me with strength,", "And makes my way perfect."]),
    (p + .7, p + 5.0, .088, 56, ["Hinds’ Feet on High Places", "small:Painted by Bjorn Bengtsson", "small:Oil on canvas, 30 × 40 in, 2026"]),
    (o + .5, o + 4.4, .70, 60, ["Watch the painting come to life"]),
    (d + .4, d + 4.3, .715, 60, ["You enlarged my path under me,", "So my feet did not slip."]),
    (d + 4.8, d + 9.6, .715, 60, ["The LORD God is my strength", "small:Habakkuk 3:19  NKJV"]),
    (h + 5.6, END + 9, .675, 58, ["He makes my feet like the feet of deer,", "And sets me on my high places.", "small:Psalm 18  NKJV", "small:", "small:Bjorn Bengtsson  ·  bjornbengtsson.com"]),
]


def s_(x):
    x = min(max(x, 0.), 1.)
    return x * x * (3 - 2 * x)


def font(size, name="EBGaramond-Latin.ttf"):
    f = ImageFont.truetype(str(FONTS / name), round(size))
    return f


def sheet(w, h_, at, size, lines):
    """The lettering and the soft shade behind it. Drawn at twice the size, so it is smooth."""
    u, ink = 2 * w / 1080, Image.new("L", (2 * w, 2 * h_), 0)
    q, y = ImageDraw.Draw(ink), 2 * h_ * at
    top = y - size * u
    for line in lines:
        kind, text = line.split(":", 1) if line.startswith("small:") else ("", line)
        z = 34 if kind else size
        q.text((w, y), text, font=font(z * u), fill=205 if kind else 255, anchor="mm")
        y += (z * 1.32 if kind else size * 1.28) * u
    ink = ink.resize((w, h_), Image.LANCZOS)
    shade = Image.new("L", (w, h_), 0)
    ImageDraw.Draw(shade).ellipse((-w * .15, top / 2 - .035 * h_, w * 1.15, y / 2 + .03 * h_), fill=165)
    return ink, shade.filter(ImageFilter.GaussianBlur(w * .085))


SHEETS = {}


def canvas_alpha(t):
    if t < p: return 0.
    if t < o: return s_((t - p) / 1.2)
    if t < o + 2.4: return 1 - s_((t - o - .2) / 1.9)                      # turns into the world, exactly in line
    if t < d: return .96 * s_((t - o - 3.0) / 1.2) * (1 - s_((t - g - 1.6) / .7) * (1 - s_((t - g - 31.6) / 1.)))     # hangs in front of it, except close up
    if h <= t < h + 6.6: return .96 * (1 - s_((t - h - 1.9) / 1.3))
    return 0.


def paste_canvas(im, corners, alpha, edge):
    """The real painting, unaltered, in perspective."""
    w, h_ = im.size
    art = Image.open(HERE / "painting.jpg").convert("RGB")
    c = np.array(corners) * (w, h_)
    A = []
    for (x, y), (u, v) in zip(c, ((0, 0), (art.width, 0), (art.width, art.height), (0, art.height))):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    k = np.linalg.solve(np.array(A), np.array([n for uv in ((0, 0), (art.width, 0), (art.width, art.height), (0, art.height)) for n in uv], float))
    tall = np.linalg.norm(c[3] - c[0])
    if tall < art.height * .6:                                             # shrink first, so it does not shimmer
        f = max(tall / art.height * 1.5, .02)
        small = art.resize((max(round(art.width * f), 2), max(round(art.height * f), 2)), Image.LANCZOS)
        k = k.copy(); k[:3] *= small.width / art.width; k[3:6] *= small.height / art.height; art = small
    pic = art.transform(im.size, Image.PERSPECTIVE, k, Image.BICUBIC)
    m = Image.new("L", (2 * w, 2 * h_), 0)
    ImageDraw.Draw(m).polygon([tuple(x) for x in c * 2], fill=255)
    m = m.resize(im.size, Image.LANCZOS)
    if edge > 0:                                                           # a thin warm rim, so it reads as a canvas hanging there
        rim = Image.new("L", im.size, 0)
        ImageDraw.Draw(rim).line([tuple(x) for x in np.r_[c, c[:1]]], fill=int(230 * edge * alpha), width=max(round(w / 270), 1), joint="curve")
        im = Image.composite(Image.new("RGB", im.size, (255, 206, 140)), im, rim)
    return Image.composite(pic, im, m.point(lambda v: round(v * alpha)))


def finish(im, t):
    w, h_ = im.size
    if t < r + 1.2: im = Image.blend(Image.new("RGB", im.size), im, s_((t - r) / 1.2))
    if p - .6 < t < p: im = Image.blend(im, Image.new("RGB", im.size), s_((t - p + .6) / .6))
    if o <= t < o + 1.4: im = Image.blend(Image.new("RGB", im.size, (9, 8, 7)), im, s_((t - o) / 1.4))      # the world wakes behind the canvas
    if p <= t < o: im = Image.new("RGB", im.size, (9, 8, 7))
    for cut in (d,):
        x = 1 - min(abs(t - cut) / .35, 1)
        if x > 0: im = Image.blend(im, Image.new("RGB", im.size), s_(x))
    a = canvas_alpha(t)
    if a > 0:
        im = paste_canvas(im, T["canvas"][min(round(t * T["fps"]), len(T["canvas"]) - 1)], a, float(t > o + 2.4))
    for k, (x0, x1, at, size, lines) in enumerate(WORDS):
        show = s_((t - x0) / .8) * (1 - s_((t - x1 + .6) / .6))
        if show <= 0: continue
        if (k, w) not in SHEETS: SHEETS[k, w] = sheet(w, h_, at, size, lines)
        ink, shade = (m.point(lambda v: round(v * show)) for m in SHEETS[k, w])
        im = Image.composite(Image.new("RGB", im.size, (6, 6, 5)), im, shade)
        im = Image.composite(Image.new("RGB", im.size, INK), im, ink)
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
        ff = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
        out = FILM / "renders" / f"{what}-words.mp4"
        cmd = [ff, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % size, "-r", str(fps), "-i", "-",
               "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
        black, missing = Image.new("RGB", size), []
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as run:
            for i in range(round(END * fps)):
                t, f = i / fps, FILM / "renders" / what / f"{i:05d}.png"
                if p <= t < o:                                             # the canvas alone needs no render
                    im = black
                elif f.exists():
                    im = Image.open(f).convert("RGB").resize(size, Image.LANCZOS)
                else:
                    missing.append(i); im = black
                run.stdin.write(finish(im, t).tobytes())
        print(f"{what}: {out}", f"MISSING {len(missing)} frames, first {missing[0]}" if missing else "every frame present")
