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
text(d, (52, 52), "SQUIDSAT", font("bahnschrift.ttf", 112), track=3)
d.rectangle([56, 188, 56 + 372, 192], fill=(255, 176, 64))
text(d, (56, 212), "BARE BOARDS", font("bahnschrift.ttf", 50), track=2)
text(d, (56, 270), "TO ORBIT", font("bahnschrift.ttf", 50), track=2)
text(d, (58, 344), "A 3U CubeSat, part by part", font("segoeui.ttf", 28), fill=(205, 215, 230))
im.save(OUT + "/squidsat_title_card.png"); im.convert("RGB").save(OUT + "/squidsat_title_card.jpg", quality=92)

# ---- tall card for the Short, 1080 x 1920: the finished satellite, title above, line below
hero = frame(69.6, 1280, 720).crop((352, 0, 928, 720)).resize((1080, 1350), Image.LANCZOS)
hero = ImageEnhance.Contrast(ImageEnhance.Color(hero).enhance(1.15)).enhance(1.08)
tall = Image.new("RGB", (1080, 1920), (0, 0, 0)); tall.paste(hero, (0, 330))
d = ImageDraw.Draw(tall)
w = d.textlength("SQUIDSAT", font=font("bahnschrift.ttf", 170)) + 7 * 4
text(d, ((1080 - w) / 2, 110), "SQUIDSAT", font("bahnschrift.ttf", 170), track=4)
d.rectangle([(1080 - 520) / 2, 300, (1080 + 520) / 2, 305], fill=(255, 176, 64))
s = "BARE BOARDS TO ORBIT"; fnt = font("bahnschrift.ttf", 62); w = d.textlength(s, font=fnt) + 2 * len(s)
text(d, ((1080 - w) / 2, 1700), s, fnt, track=2)
s = "in 45 seconds"; fnt = font("segoeui.ttf", 44); w = d.textlength(s, font=fnt)
text(d, ((1080 - w) / 2, 1785), s, fnt, fill=(205, 215, 230))
tall.save(OUT + "/squidsat_short_title_card.png"); tall.save(OUT + "/squidsat_short_title_card.jpg", quality=92)
print("cards written")
