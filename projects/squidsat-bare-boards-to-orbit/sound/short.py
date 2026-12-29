"""Cut the vertical Short from the finished film: python short.py PICTURE.mp4 MIX.wav OUT.mp4

1080 x 1920. The picture is cropped to 4:5 around the satellite and sits between a title and one line per scene.
Every cut is on a bar line of the score, so the music carries straight through.
"""
import sys, os, subprocess, tempfile
import numpy as np, soundfile as sf, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
V, MIX, OUT = sys.argv[1:4]; ff = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000
# (film start, film end, crop left edge in the 1280-wide picture (a number, or a formula of seconds into the shot), line under the picture)
CUTS = [(22.6, 27.0, 500, "The flight computer wakes"),
        (57.8, 71.2, 352, "Stacked, wired, framed"),
        (71.2, 71.7, 352, ""),
        (94.3, 99.3, 232, "Antennas out. Panels open."),
        (149.7, 169.9, "290+200*min(1,max(0,(t-4)/11))", "SquidSat  ·  Sun Devil Satellite Laboratory, ASU")]
FADE = 1.6                                                                # fade to black at the end
XF = [0.03, 0.0, 0.35, 0.30]                                              # audio cross-fade at each join, seconds

# ---- sound: the film's own mix, joined on bar lines
x, sr = sf.read(MIX, dtype="float64"); assert sr == SR
out = np.zeros((0, 2))
for i, (a, b, _, _) in enumerate(CUTS):
    xf = int(XF[i - 1] * SR) if i else 0
    seg = x[int(a * SR) - xf:int(b * SR)].copy()
    if xf:
        r = np.linspace(0, 1, xf)[:, None]; out[-xf:] = out[-xf:] * (1 - r) + seg[:xf] * r; seg = seg[xf:]
    out = np.concatenate([out, seg])
n = int(FADE * SR); out[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5; out[:240] *= np.linspace(0, 1, 240)[:, None]
tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, "short.wav"); sf.write(wav, out, SR, subtype="PCM_24")
total = len(out) / SR

# ---- words: drawn once as transparent pictures
def font(name, size): return ImageFont.truetype("C:/Windows/Fonts/" + name, size)
def card(lines, path):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for (s, y, fnt, fill, track) in lines:
        w = sum(d.textlength(c, font=fnt) + track for c in s); xx = (1080 - w) / 2
        for c in s: d.text((xx, y), c, font=fnt, fill=fill); xx += d.textlength(c, font=fnt) + track
    im.save(path)
title = os.path.join(tmp, "title.png")
card([("SQUIDSAT", 96, font("bahnschrift.ttf", 120), (255, 255, 255, 255), 4), ("BARE BOARDS TO ORBIT", 226, font("bahnschrift.ttf", 40), (255, 176, 64, 255), 3)], title)
caps = []
for i, (_, _, _, s) in enumerate(CUTS):
    p = os.path.join(tmp, "cap%d.png" % i); card([(s, 1722, font("segoeui.ttf", 44 if len(s) < 30 else 36), (225, 232, 245, 255), 0)], p); caps.append(p)

# ---- picture
ins = ["-i", V, "-i", wav, "-loop", "1", "-i", title]
for p in caps: ins += ["-loop", "1", "-i", p]
g = []; t0 = 0.0; spans = []
for i, (a, b, cx, _) in enumerate(CUTS):
    g.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop=576:720:'{cx}':0,scale=1080:1350:flags=lanczos,pad=1080:1920:0:285:black,setsar=1[v{i}]")
    spans.append((t0, t0 + b - a)); t0 += b - a
g.append("".join(f"[v{i}]" for i in range(len(CUTS))) + f"concat=n={len(CUTS)}:v=1[cat]")
g.append("[cat][2:v]overlay=0:0:shortest=1[o0]"); last = "o0"
for i, (s0, s1) in enumerate(spans):
    if not CUTS[i][3]: continue
    g.append(f"[{3 + i}:v]format=rgba,fade=in:st={s0 + 0.15:.3f}:d=0.4:alpha=1,fade=out:st={s1 - 0.5:.3f}:d=0.4:alpha=1[c{i}]")
    g.append(f"[{last}][c{i}]overlay=0:0:shortest=1:enable='between(t,{s0:.3f},{s1:.3f})'[o{i + 1}]"); last = f"o{i + 1}"
g.append(f"[{last}]fade=out:st={total - FADE:.3f}:d={FADE}:color=black,format=yuv420p[v]")
subprocess.run([ff, "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(g), "-map", "[v]", "-map", "1:a", "-t", f"{total:.3f}", "-r", "30",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True)
print("short: %.1f s -> %s" % (total, OUT))
