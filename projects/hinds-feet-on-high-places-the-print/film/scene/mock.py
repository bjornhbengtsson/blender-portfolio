"""Rough key frames for the pitch, from the photo of the painting:  python mock.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = Path(__file__).parent; A = Image.open(H / "painting.jpg").convert("RGB"); W0, H0 = A.size; W, T = 540, 960
F = str(next((H.parent / "tools").rglob("EBGaramond-Latin.ttf")))


def crop(cx, cy, w):
    w = w * W0; h = w * T / W; x = min(max(cx * W0 - w / 2, 0), W0 - w); y = min(max(cy * H0 - h / 2, 0), H0 - h)
    return A.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, T), Image.LANCZOS)


def shade(im, a, b, k):
    y = np.linspace(0, 1, T); m = np.clip((y - a) / .12, 0, 1) * np.clip((b - y) / .12, 0, 1) * k
    return Image.fromarray((np.asarray(im) * (1 - m[:, None, None])).astype("uint8"))


def say(im, lines, y, fill=(248, 243, 232)):
    d = ImageDraw.Draw(im)
    for s, z in lines:
        f = ImageFont.truetype(F, z); d.text((W / 2, y), s, font=f, fill=fill, anchor="mt"); y += z * 1.32
    return im


def wall(w, cy):
    yy, xx = np.mgrid[0:T, 0:W]; r = np.random.RandomState(4)
    sun = np.zeros((T, W))
    for _ in range(150):                                                   # leaf shadows
        x, y, a, s = r.uniform(-50, W + 50), r.uniform(-50, T), r.uniform(0, 3.1), r.uniform(12, 34)
        u = (xx - x) * np.cos(a) + (yy - y) * np.sin(a); v = -(xx - x) * np.sin(a) + (yy - y) * np.cos(a); sun += np.exp(-(u / s) ** 2 - (v / (s * .4)) ** 2)
    light = 1 - .20 * np.clip(sun, 0, 1) * np.clip(1.1 - xx / W, 0, 1); light *= 1.04 - .16 * yy / T
    base = Image.fromarray(np.clip(light[..., None] * np.array([226, 216, 201]), 0, 255).astype("uint8"))
    h = int(w * 4 / 3); x, y = (W - w) // 2, int(cy - h / 2); sh = Image.new("L", (W, T), 0); ImageDraw.Draw(sh).rectangle((x + 7, y + 9, x + w + 7, y + h + 10), fill=110)
    base.paste((70, 58, 46), (0, 0), sh.filter(ImageFilter.GaussianBlur(9))); paper = Image.new("RGB", (w, h), (247, 245, 240)); b = int(w * .055)
    paper.paste(A.resize((w - 2 * b, h - 2 * b), Image.LANCZOS), (b, b)); lit = np.asarray(paper) * (.35 + .65 * light[y:y + h, x:x + w, None]); base.paste(Image.fromarray(np.clip(lit, 0, 255).astype("uint8")), (x, y))
    return base


dark = (62, 52, 42)
full = Image.new("RGB", (W, T), (14, 13, 11)); a = A.resize((W, int(W * H0 / W0)), Image.LANCZOS); full.paste(a, (0, 0))
frames = [say(shade(crop(.72, .42, .27), .60, .90, .55), [("Can you see him?", 46)], 660), crop(.50, .525, .27),
          say(shade(crop(.57, .80, .30), .66, 1.1, .6), [("Painted by hand", 40), ("oil on canvas", 28)], 740),
          say(full, [("He makes my feet like the feet of deer,", 29), ("And sets me on my high places.", 29), ("Psalm 18:33 NKJV", 18)], 735),
          say(wall(330, 400), [("Art print on thick matte paper", 30), ("12 × 16 in", 25), ("18 × 24 in", 25)], 690, dark),
          say(wall(400, 380), [("Hinds’ Feet on High Places", 36), ("bjornbengtsson.com", 28)], 710, dark)]
out = Image.new("RGB", (3 * W + 40, 2 * T + 30), (30, 29, 27))
for i, f in enumerate(frames): f.save(H.parent / f"storyboard/pitch-{i + 1}.jpg", quality=90); out.paste(f, (10 + i % 3 * (W + 10), 10 + i // 3 * (T + 10)))
out.save(H.parent / "storyboard/pitch.jpg", quality=90)
