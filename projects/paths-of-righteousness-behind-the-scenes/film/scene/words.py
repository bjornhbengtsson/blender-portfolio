"""Lays the film's colour, the painting and the words over the pictures, so all three can change without a new render.

  python words.py storyboard     storyboard/raw/NN.jpg -> storyboard/NN.jpg
  python words.py motion|final   renders/NAME/NNNNN.png -> renders/NAME-words.mp4
  python words.py assets         ../assets: the same things as files, so ffmpeg alone can lay them over (RENDER.bat). Run it again after any change here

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
T = json.loads((FILM / "track.json").read_text(encoding="utf-8"))
B = {k: a for k, (a, _) in T["beats"].items()}
END = T["seconds"]
p, m, o, g, d, h = (B[k] for k in ("the painting", "the painting opens", "out of the frame", "the world grows", "he leads me", "for his name's sake"))

# from, to, height on the picture (0 to 1), size, ink, lines. "small" lines are quieter. Scripture is NKJV, Psalm 23:3.
# YouTube covers the bottom fifth of a Short and its right edge, so words keep above .80.
WORDS = [
    (p + .5, p + 5.6, .052, 50, "light", ["Lead me in paths of Righteousness,", "for Your name’s sake, O LORD", "small:Painted by Bjorn Bengtsson", "small:Oil on canvas, 30 × 40 in, 2025"]),
    (d + 6.1, h + 1.1, .062, 60, "dark", ["He leads me in the", "paths of righteousness"]),
    (h + 1.4, END + 9, .085, 64, "dark", ["For His name’s sake.", "small:Psalm 23:3  NKJV", "small:", "small:Bjorn Bengtsson  ·  bjornbengtsson.com"]),
]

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
    if t < m: return 1.                                                    # there from the first frame
    return 1 - s_((t - m - .3) / 1.7)                                      # turns into the world, exactly in line, and is not seen again


def paste_canvas(im, corners, alpha, only_mask=False):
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
    if only_mask: return mask
    return Image.composite(pic, im, mask.point(lambda v: round(v * alpha)))


def finish(im, t):
    im = grade(im)
    black = Image.new("RGB", im.size, BLACK)
    if p <= t < m: im = black
    if m <= t < m + 1.4: im = Image.blend(black, im, s_((t - m) / 1.4))    # the world wakes behind the canvas
    a = canvas_alpha(t)
    if a > 0:
        im = paste_canvas(im, T["canvas"][min(round(t * T["fps"]), len(T["canvas"]) - 1)], a)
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
    elif sys.argv[1] == "assets":
        import subprocess
        A = FILM / "assets"
        A.mkdir(exist_ok=True)
        size = (1080, 1920)
        with subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(T["fps"]), "-i", "-",
                               "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv444p", str(A / "opening.mp4")], stdin=subprocess.PIPE) as run:
            for i in range(round(m * T["fps"])):
                run.stdin.write(finish(Image.new("RGB", size), i / T["fps"]).tobytes())
        full = Image.new("RGB", size)
        c = T["canvas"][round((m + .1) * T["fps"])]
        pic, mask = paste_canvas(full, c, 1.), paste_canvas(full, c, 1., True)
        pic.putalpha(mask); pic.save(A / "canvas.png")
        for k, (x0, x1, at, z, ink_, lines) in enumerate(WORDS[1:], 1):
            ink, shade = (np.asarray(q, float) / 255 for q in sheet(*size, at, z, lines, ink_ == "dark"))
            al = ink + shade * (1 - ink)
            rgb = (np.array(DARK) * ink[..., None] + np.array(FOG) * (shade * (1 - ink))[..., None]) / np.maximum(al, 1e-6)[..., None]
            Image.fromarray(np.dstack([rgb, al * 255]).round().astype(np.uint8), "RGBA").save(A / f"words-{k}.png")
            print(f"words-{k}.png: {x0 - m:.2f} to {x1 - m:.2f} s after the opening")
    else:
        import shutil
        import subprocess
        what = sys.argv[1]
        fps, size = {"motion": (8, (720, 1280)), "final": (T["fps"], (1080, 1920))}[what]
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
