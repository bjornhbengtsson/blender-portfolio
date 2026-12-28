"""Lay the verse over the last two seconds of finished frames, so the words can change without a rerender.

  python verse.py FILM final            film/renders/final.mp4, from film/renders/final/NNNNN.png
  python verse.py FILM still IN OUT     one picture with the verse fully in
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

FROM, IN, FPS = 15.0, 1.4, 30               # seconds: when it starts to appear, how long it takes
SCALE, RIGHT, TOP = 0.80, 1790, 150         # size of the lettering, its right edge and top in a 1920x1080 frame


def verse(film):
    im = Image.open(film / "assets" / "verse.png").convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS)
    sheet = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    sheet.paste(im, (RIGHT - im.width, TOP))
    return sheet


def over(frame, sheet, show):
    if show <= 0:
        return frame
    a = sheet.getchannel("A").point(lambda v: round(v * show))
    return Image.composite(sheet.convert("RGB"), frame, a)


def main():
    film, what = Path(sys.argv[1]), sys.argv[2]
    sheet = verse(film)
    if what == "still":
        over(Image.open(sys.argv[3]).convert("RGB"), sheet, 1.0).save(sys.argv[4])
        return
    files = sorted((film / "renders" / what).glob("[0-9]*.png"))
    out = film / "renders" / f"{what}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as run:
        for i, f in enumerate(files):
            x = min(max((i / FPS - FROM) / IN, 0.0), 1.0)
            run.stdin.write(over(Image.open(f).convert("RGB"), sheet, x * x * (3 - 2 * x)).tobytes())
    if run.returncode:
        sys.exit("ffmpeg failed")
    print(f"verse: {out}, {len(files)} frames")


if __name__ == "__main__":
    main()
