"""Put SquidSat, the SDSL logo and the lab's name in the bottom left for the film's last two seconds.

    python endcard.py PICTURE.mp4 LOGO OUT.mp4
"""
import sys, subprocess, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
import numpy as np
SRC, LOGO, OUT = sys.argv[1:4]; W, H, M = 1280, 720, 52
font = lambda n, s: ImageFont.truetype("C:/Windows/Fonts/" + n, s)
logo = Image.open(LOGO).convert("RGBA"); a = np.array(logo); ys, xs = np.nonzero(a[..., 3] > 30)
a[..., :3] = 255; logo = Image.fromarray(a).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))      # the same mark, in white
lw = 110; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS); lh = logo.height
card = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
t1, t2 = "SquidSat", "Sun Devil Satellite Laboratory"; f1, f2 = font("segoeuib.ttf", 40), font("segoeui.ttf", 24)
y = H - M - lh; card.alpha_composite(logo, (M, y)); x = M + lw + 22                                # one line, bottom left: logo, SquidSat, a rule, the lab
d.text((x, y + lh / 2), t1, font=f1, fill=(255, 255, 255, 255), anchor="lm"); x += d.textlength(t1, font=f1) + 18
d.line([(x, y + 14), (x, y + lh - 14)], fill=(255, 255, 255, 150), width=2); d.text((x + 18, y + lh / 2), t2, font=f2, fill=(225, 228, 235, 255), anchor="lm")
card.save(OUT + ".png")
ff = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff, "-y", "-v", "error", "-i", SRC, "-loop", "1", "-framerate", "30", "-i", OUT + ".png", "-filter_complex",
                # the lit logo (0.8 to 1.8 s) plays 3.2 times slower, so the picture rests on it 2.2 s longer; every later time moves by 2.2 s
                "[0:v]split=3[p0][p1][p2];[p0]trim=0:0.8,setpts=PTS-STARTPTS[a];[p1]trim=0.8:1.8,setpts=(PTS-STARTPTS)*3.4,minterpolate=fps=30:mi_mode=blend[b];"
                "[p2]trim=start=1.8,setpts=PTS-STARTPTS[c0];[a][b][c0]concat=n=3:v=1:a=0,fps=30[h];"
                "[1:v]format=rgba,fade=t=in:st=173.0:d=0.35:alpha=1[c];[h][c]overlay=0:0:enable='gte(t,173.0)':shortest=1,format=yuv420p[v]",
                "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-r", "30", OUT], check=True)
