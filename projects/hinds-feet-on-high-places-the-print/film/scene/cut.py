r"""Puts the video together: the painting in close flight (run blend.py first), Bjorn at work, the signature, the wall from wall.py, the words and the music.

    python cut.py rough|final [--sheet]        needs renders/wall-rough or renders/wall, and renders/score/mix.wav

The live shots of Bjorn painting are cut from a phone clip, as numbered frames in renders/live/1 to 3:
    ffmpeg -ss 4.30 (then 11.90, 17.80) -t 1.75 -i CLIP -an -vf "fps=30,minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1080:1920:flags=lanczos" -q:v 2 renders/live/1/%04d.jpg
"""
import shutil, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

H = Path(__file__).resolve().parent; F = H.parent; FPS, END, W, T = 30, 43.0, 1080, 1920
MODE = "final" if "final" in sys.argv else "rough"; WALL = F / "renders" / ("wall" if (F / "renders/wall/00899.png").exists() else "wall-rough")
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


@lru_cache(None)
def close(): return Image.open(F / "renders/art-big.jpg").convert("RGB")       # the painting with Bjorn's close-ups laid in, from blend.py


def canvas(cx, cy, w, edge=True):
    """The painting: from the close-ups when near, from the one main photo when far, as the wall scene uses."""
    u = ease(.6, .85, w); a = look(close(), cx, cy, w, edge) if u < 1 else None; b = look(art(), cx, cy, w, edge) if u > 0 else None
    return Image.blend(a, b, u) if a and b else a or b


@lru_cache(None)
def signature():
    """Levelled, with the ground under the canvas faded to black, and lifted a little so the name reads."""
    im = Image.open(H / "closeups/signature.jpg").convert("RGB"); im = im.rotate(3.4, Image.BICUBIC, center=(im.width / 2, .757 * im.height))
    y = np.arange(im.height)[:, None, None] / im.height; m = np.clip((.752 - y) / .022, 0, 1); m = m * m * (3 - 2 * m)
    return Image.fromarray((255 * (np.asarray(im, "float32") / 255) ** .74 * m + np.array(NIGHT) * (1 - m) + .5).astype("uint8"))


@lru_cache(None)
def toned(name, g=1.25): return art(name).point([round(255 * (i / 255) ** g) for i in range(256)] * 3)       # these two were taken in brighter light than the rest


CUTS = (7, 10, 13, 16, 19, 22, 24.95)      # a chord of the music to each: mixing the green, the brush by the deer, the brush in the leaves, flowers, treetop, signature, then the whole


def picture(t):
    if t < 7.0:
        a = .06 * t / 7 + .94 * ease(2.3, 5.4, t)                             # he is in the picture from the first frame, small; then the camera goes to him
        return canvas(.62 - .12 * a, .52 + .02 * a, .55 * (.2 / .55) ** a)
    if t < 16:                                                                # Bjorn at work, at half speed: 60 frames for each second of the clip, shown at 30
        k = int((t - 7) // 3); return Image.open(F / f"renders/live/{k + 1}/{round((t - 7 - 3 * k) * 30) + 3:04d}.jpg").convert("RGB")
    if t < 19: v = (t - 16) / 3; return look(toned("brushwork"), .42 + .04 * v, .45 + .06 * v, .62, False)
    if t < 22: v = (t - 19) / 3; return look(toned("treetop", 1.1), .59, .43 + .06 * v, .62, False)
    if t < 24.95: return look(signature(), .52, .488, .66 - .03 * (t - 22) / 3, False)
    u = ease(24.75, 27.2, t); w = .26 * (1 / .26) ** u; v = (w - .26) / .74; full = art()     # out of the flowers to the whole painting
    return canvas(.54 - .04 * v, .75 + (T / 2 / W * full.width / full.height - .75) * v, w, False)


def wall(t):                                                                  # rendered for the first, 30-second cut, 13 seconds earlier
    im = Image.open(WALL / f"{round((t - 13) * FPS):05d}.png").convert("RGB"); return im if im.size == (W, T) else im.resize((W, T), Image.LANCZOS)


#        from   to    top   lines (text, size), colour, darkening behind
WORDS = [(.15, 3.6, 1330, [("Can you see him?", 96)], LIGHT, .42),
         (7.4, 15.7, 300, [("Painted by hand", 84), ("oil on canvas", 66)], LIGHT, .55),
         (26.8, 32.0, 1475, [("He makes my feet like the feet of deer,", 60), ("And sets me on my high places.", 60), ("Psalm 18:33 NKJV", 46)], LIGHT, 0),
         (34.0, 38.6, 1350, [("Art print on thick matte paper", 68), ("12 × 16 or 18 × 24 in, from $35", 60)], INK, 0),
         (38.7, 99, 1365, [("Hinds’ Feet on High Places", 80), ("bjornbengtsson.com", 68)], INK, 0)]


@lru_cache(None)
def lettering(k):
    _, _, y, lines, col, dark = WORDS[k]; m = Image.new("L", (W, T)); d = ImageDraw.Draw(m); y0 = y
    for s, z in lines: d.text((W / 2, y), s, font=ImageFont.truetype(FONT, z), fill=255, anchor="mt"); y += z * 1.34
    yy = np.arange(T); g = np.clip((yy - y0 + 260) / 260, 0, 1) * np.clip((y + 300 - yy) / 300, 0, 1); g = g * g * (3 - 2 * g) * dark
    return np.asarray(m, "float32")[..., None] / 255, g[:, None, None].astype("float32"), np.array(col, "float32")


def frame(n):
    t = n / FPS
    if t < 32.0: x = np.asarray(picture(t), "float32")
    elif t < 32.7: u = ease(32.0, 32.7, t); x = np.asarray(picture(t), "float32") * (1 - u) + np.asarray(wall(t), "float32") * u
    else: x = np.asarray(wall(t), "float32")
    for c in CUTS:                                       # short dissolves between the close shots
        if 0 <= t - c < .5: u = ease(0, .5, t - c); x = x * u + np.asarray(picture(c - 1e-3), "float32") * (1 - u)
    for k, (a, b, *_) in enumerate(WORDS):
        o = ease(a, a + .5, t) * (1 - ease(b - .45, b, t))
        if o > 0: m, g, col = lettering(k); x = x * (1 - g * o); x = x * (1 - m * o) + col * m * o
    x = x * ease(-.25, .35, t); return np.clip(x + .5, 0, 255).astype("uint8").tobytes()


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        ts = [.7, 3.1, 6.8, 8.5, 11.5, 14.5, 17.0, 18.8, 19.7, 21.8, 23.5, 25.6, 26.2, 27.5, 33.4, 34.6]; o = Image.new("RGB", (8 * 236, 2 * 418), (40, 40, 40))
        for i, t in enumerate(ts): o.paste(Image.frombytes("RGB", (W, T), frame(round(t * FPS))).resize((232, 412), Image.LANCZOS), (i % 8 * 236 + 2, i // 8 * 418 + 3))
        o.save(F / "renders/sheet.jpg", quality=90); sys.exit()
    FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"; out = F / "renders" / f"{MODE}.mp4"
    enc = ["-crf", "15", "-preset", "slow"] if MODE == "final" else ["-crf", "21", "-preset", "veryfast"]
    p = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{T}", "-r", str(FPS), "-i", "-", "-i", str(F / "renders/score/mix.wav"), "-c:v", "libx264", *enc, "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "320k", "-t", str(END), "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with Pool(6) as pool:
        for i in range(0, round(END * FPS), 48):                               # a block at a time, or frames pile up in memory while the encoder works
            for b in pool.map(frame, range(i, min(i + 48, round(END * FPS))), 4): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait() or print(out))
