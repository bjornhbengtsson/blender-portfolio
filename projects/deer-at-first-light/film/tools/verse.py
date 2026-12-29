"""Lay Psalm 18:33 over the held last frame, so the words can change without a rerender.

  python verse.py FILM motion|final     film/renders/NAME-verse.mp4, from film/renders/NAME/NNNNN.png
  python verse.py FILM still IN OUT     one picture with the verse fully in
  python verse.py FILM asset            assets/verse.png, which RENDER.bat uses
Needs Pillow with raqm, which sets the Hebrew right to left with its vowel points.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = Path(__file__).resolve().parent / "titles" / "fonts"
FROM, IN = 16.0, 1.3                                   # seconds: when it starts to appear, how long it takes
HEBREW = "מְשַׁוֶּה רַגְלַי כָּאַיָּלוֹת וְעַל בָּמֹתַי יַעֲמִידֵנִי"          # Psalm 18:34 in Hebrew numbering, Masoretic Text, accents left out
ENGLISH = ["He makes my feet like the feet of deer,", "And sets me on my high places."]
SOURCE = "Psalm 18:33  NKJV"
INK = (250, 236, 210)


def sheet(w, h):
    """The lettering and the soft shade behind it, as RGBA."""
    k = 2
    W, H = w * k, h * k
    u = W / 1080
    ink = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ink)
    heb, eng, src = (ImageFont.truetype(str(FONTS / n), round(s * u), layout_engine=ImageFont.Layout.RAQM) for n, s in
                     (("FrankRuhlLibre-Hebrew.ttf", 60), ("EBGaramond-Latin.ttf", 40), ("EBGaramond-Latin.ttf", 27)))
    y = H * .792
    d.text((W / 2, y), HEBREW, font=heb, fill=255, anchor="mm", direction="rtl", language="he")
    for i, line in enumerate(ENGLISH):
        d.text((W / 2, y + (84 + 50 * i) * u), line, font=eng, fill=240, anchor="mm")
    d.text((W / 2, y + 196 * u), SOURCE, font=src, fill=185, anchor="mm")
    ink = ink.resize((w, h), Image.LANCZOS)
    shade = Image.new("L", (w, h), 0)
    ImageDraw.Draw(shade).ellipse((-w * .10, h * .70, w * 1.10, h * 1.02), fill=150)
    return ink, shade.filter(ImageFilter.GaussianBlur(w * .09))


def over(frame, made, show):
    if show <= 0:
        return frame
    ink, shade = (m.point(lambda v: round(v * show)) for m in made)
    frame = Image.composite(Image.new("RGB", frame.size, (6, 6, 5)), frame, shade)
    return Image.composite(Image.new("RGB", frame.size, INK), frame, ink)


def main():
    film, what = Path(sys.argv[1]), sys.argv[2]
    if what == "asset":                                # the lettering as one picture, for ffmpeg alone to lay over (RENDER.bat)
        ink, shade = sheet(1080, 1468)
        a, b = (np.asarray(m, float) / 255 for m in (ink, shade))
        al = a + b * (1 - a)
        rgb = (np.array(INK) * a[..., None] + np.array((6, 6, 5)) * (b * (1 - a))[..., None]) / np.maximum(al, 1e-6)[..., None]
        (film / "assets").mkdir(exist_ok=True)
        Image.fromarray(np.dstack([rgb, al * 255]).round().astype(np.uint8), "RGBA").save(film / "assets" / "verse.png")
        return
    if what == "still":
        im = Image.open(sys.argv[3]).convert("RGB")
        over(im, sheet(*im.size), 1.0).save(sys.argv[4], quality=93)
        return
    fps, up = {"motion": (12, 2), "final": (30, 1)}[what]
    files = sorted((film / "renders" / what).glob("[0-9]*.png"))
    w, h = (n * up for n in Image.open(files[0]).size)
    made, out = sheet(w, h), film / "renders" / f"{what}-verse.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
           "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as run:
        for i, f in enumerate(files):
            x = min(max((i / fps - FROM) / IN, 0.0), 1.0)
            run.stdin.write(over(Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS), made, x * x * (3 - 2 * x)).tobytes())
    if run.returncode:
        sys.exit("ffmpeg failed")
    print(f"verse: {out}, {len(files)} frames")


if __name__ == "__main__":
    main()
