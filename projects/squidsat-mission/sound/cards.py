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
import os, numpy as np
# the lab's name under the title, then its mark in white, with the same clear space between each
lab = "Sun Devil Satellite Laboratory"; fl = font("seguisb.ttf", 28); GAP = 30                       # the same clear space above the lab's name as below it
nb = d.textbbox((52, 30), "SQUIDSAT", font=font("bahnschrift.ttf", 104))[3]; tb = d.textbbox((0, 0), "Sun Devil Satellite Laboratory".replace("y", "r"), font=fl)
ty = nb + GAP - tb[1]; text(d, (60, ty), lab, fl, fill=(225, 228, 235)); LOGO_Y = ty + tb[3] + GAP
lg = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sdsl_logo.webp")).convert("RGBA"); la = np.array(lg); ys, xs = np.nonzero(la[..., 3] > 30)
la[..., :3] = 255; lg = Image.fromarray(la).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); lg = lg.resize((150, round(lg.height * 150 / lg.width)), Image.LANCZOS)
im.paste(lg, (62, LOGO_Y), lg)                                              # and the lab's mark under its name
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
