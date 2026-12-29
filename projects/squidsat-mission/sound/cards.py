"""Title cards for YouTube: python cards.py PICTURE.mp4 OUT_FOLDER"""
import sys, subprocess, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
V, OUT = sys.argv[1], sys.argv[2]; ff = imageio_ffmpeg.get_ffmpeg_exe()
F = "C:/Windows/Fonts/"
font = lambda name, size: ImageFont.truetype(F + name, size)

def frame(t, w=1280, h=720):
    raw = subprocess.run([ff, "-v", "error", "-ss", str(t), "-i", V, "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (w, h), raw)

def text(d, xy, s, fnt, fill=(255, 255, 255), track=0, shadow=True):
    x, y = xy
    for ch in s:
        if shadow: d.text((x + 3, y + 4), ch, font=fnt, fill=(0, 0, 0))
        d.text((x, y), ch, font=fnt, fill=fill); x += d.textlength(ch, font=fnt) + track
    return x

# ---- wide card, 1280 x 720: the deployed satellite over Earth, title on the left where the sky is empty
im = frame(100.5); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.08)
shade = Image.new("L", im.size, 0); ds = ImageDraw.Draw(shade)
for x in range(700): ds.line([(x, 0), (x, 720)], fill=int(150 * (1 - x / 700) ** 1.5))
im = Image.composite(Image.new("RGB", im.size, (0, 0, 0)), im, shade)
d = ImageDraw.Draw(im)
text(d, (52, 30), "SQUIDSAT", font("bahnschrift.ttf", 104), track=3)        # the name alone, clear of the antenna
import os, numpy as np                                                       # the lab's logo in white, beneath the name
logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdsl_logo.webp")).convert("RGBA"); la = np.array(logo); ys, xs = np.nonzero(la[..., 3] > 30)
la[..., :3] = 255; logo = Image.fromarray(la).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); logo = logo.resize((140, round(logo.height * 140 / logo.width)), Image.LANCZOS)
LY0 = 384; LX0 = 92; im.paste(logo, (LX0, LY0), logo)
lab = "Sun Devil Satellite Laboratory"; fl = font("seguisb.ttf", 11); wl = d.textlength(lab, font=fl)               # the lab's name under its mark, as on the lab's own logo
text(d, (LX0 + (140 - wl) / 2, LY0 + logo.height + 6), lab, fl, fill=(225, 228, 235), shadow=False)
im.save(OUT + "/squidsat_title_card.png"); im.convert("RGB").save(OUT + "/squidsat_title_card.jpg", quality=92)

# ---- tall card for the Short, 1080 x 1920: the finished satellite, title above, line below
hero = frame(69.6, 1280, 720).crop((352, 0, 928, 720)).resize((1080, 1350), Image.LANCZOS)
hero = ImageEnhance.Contrast(ImageEnhance.Color(hero).enhance(1.15)).enhance(1.08)
tall = Image.new("RGB", (1080, 1920), (0, 0, 0)); tall.paste(hero, (0, 330))
d = ImageDraw.Draw(tall)
w = d.textlength("SQUIDSAT", font=font("bahnschrift.ttf", 170)) + 7 * 4
text(d, ((1080 - w) / 2, 110), "SQUIDSAT", font("bahnschrift.ttf", 170), track=4)
d.rectangle([(1080 - 520) / 2, 300, (1080 + 520) / 2, 305], fill=(255, 176, 64))
s = "MISSION"; fnt = font("bahnschrift.ttf", 96); w = d.textlength(s, font=fnt) + 2 * len(s)
text(d, ((1080 - w) / 2, 1672), s, fnt, track=2)
s = "in 45 seconds"; fnt = font("segoeui.ttf", 44); w = d.textlength(s, font=fnt)
text(d, ((1080 - w) / 2, 1800), s, fnt, fill=(205, 215, 230))
tall.save(OUT + "/squidsat_short_title_card.png"); tall.save(OUT + "/squidsat_short_title_card.jpg", quality=92)
print("cards written")
