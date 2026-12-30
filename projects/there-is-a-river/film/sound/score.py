"""Sound for There Is a River (Psalm 46:4). The place is synthesised, the strings are CC0 recordings (players.py). No climax.

    python score.py OUT_FOLDER [PICTURE.mp4]       mix.wav, stems.npz and, with a picture, film.mp4

River, leaves and bird start from Isaiah 9:2 (scene/sound.py); wind and strings from the deer film (sound/score.py).

  0.0  at the log        close, full water
  0.9  drawing back      the fall moves away on the camera's own curve; the smaller ledges open out left and right
  3.0  the light passes  leaves stir where the light goes by, and one bird sings
  8.6  the pool          the water drops to a quiet trickle
  9.7  the Hebrew        one soft low string note, D, until the end
"""
import os, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
if "SCORE_SAMPLES" not in os.environ and not (HERE.parents[3] / "studio" / "sounds" / "versilian").exists():
    os.environ["SCORE_SAMPLES"] = r"D:\blender-portfolio\studio\sounds\versilian"      # already fetched for the deer film
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from players import *

T = np.arange(N) / SR
ez = lambda a, b: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(np.clip((T - a) / (b - a), 0, 1))      # the camera's curve in world.py
back, pool = ez(.9, 8.6), ez(8.0, 10.6)                                        # 0 at the log, 1 down the stream; then settling on the pool
passing = np.exp(-((T - 5.3) / 1.75) ** 2)                                     # the light goes by the banks, fastest near 5 s
gust = .5 + .5 * np.sin(1.25 * T)                                              # the wind that moves the plants in world.py
OPEN = space(1.1, 250, 5000, .025, 9)
c2 = lambda x: np.asarray(x)[:, None]


def lively(lo, hi, rate, depth):
    """Running water in one band: left and right flicker on their own."""
    m = np.stack([slow(rate), slow(rate)], -1); return unit(band(noise(N), lo, hi)) * (1 - depth + 2 * depth * m)


def bubbles(rate, f_lo, f_hi, gain):
    """Trapped air ringing as it closes: short notes that rise a little. rate and gain are curves over the film."""
    out = np.zeros((N, 2)); n = rs.poisson(rate.mean() * SEC); cum = np.cumsum(rate) / rate.sum()
    for i in np.searchsorted(cum, rs.uniform(size=n)):
        f = np.exp(rs.uniform(np.log(f_lo), np.log(f_hi))); tau = rs.uniform(9, 20) / f; m = int(min(.12, 7 * tau) * SR); t = np.arange(m) / SR
        x = np.sin(2 * np.pi * f * (t + rs.uniform(.6, 2.2) * t * t)) * np.exp(-t / tau) * np.minimum(t / .0012, 1)
        put(out, pan(x * min(3., rs.lognormal(-.4, .75)) * (600 / f) ** .35, rs.uniform(-.85, .85)), i / SR)
    return out * c2(gain)


# ---- the water ----------------------------------------------------------------------------------------------------------
fall = lively(70, 320, 5, .35) * .55 + lively(320, 1300, 9, .30) * .85 + lively(1300, 4200, 13, .25) * .60 + lively(4200, 11000, 17, .25) * .30
far = band(fall, 160, 2600); near = np.clip(1 - back, 0, 1)
place = {}
place["fall"] = (fall * c2(near ** 1.6) + (far * .7 + rev(far, OPEN) * .5) * c2(.34 * back * (1 - .72 * pool))) * .075
ledges = lively(260, 1500, 7, .45) * .8 + lively(1500, 6500, 12, .45) * .5
place["ledges"] = ledges * c2(ez(1.2, 6.0) * (1 - .86 * ez(7.4, 10.4))) * .026 \
    + bubbles(20 + 90 * ez(.8, 5) * (1 - pool), 380, 2100, (.25 + .75 * ez(.8, 5)) * (1 - .9 * pool)) * .030
trickle = bubbles(2 + 19 * ez(7.2, 10.2), 520, 2300, ez(7.2, 10.2))
place["trickle"] = (trickle * .75 + rev(trickle, OPEN) * .40) * .055 + lively(700, 3800, 6, .5) * c2(ez(7.6, 10.4)) * .0062

# ---- the banks ----------------------------------------------------------------------------------------------------------
flutter = np.stack([slow(5), slow(5)], -1)
place["leaves"] = unit(band(noise(N), 2200, 9500)) * (.3 + .7 * flutter) * c2((.10 + .90 * passing) * (.55 + .45 * gust)) * .054
place["wind"] = unit(band(noise(N), 110, 900)) * c2((.25 + .75 * passing + .25 * pool) * (.6 + .4 * gust) * (.7 + .3 * slow(.5))) * .0085


def phrase(base, steps):
    """The bulbul from Isaiah 9:2, slower and rounder: short liquid notes, each one a small glide, on the notes of the string chord."""
    out = np.zeros(int(1.6 * SR)); t0 = 0.
    for k, d in steps:
        n = int(d * SR); t = np.arange(n) / SR; f = hz(base + k) * (1 + .055 * (.5 - t / d) * rs.choice([-1, 1])) * (1 + .010 * np.sin(2 * np.pi * 26 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        i = int(t0 * SR); out[i:i + n] += (np.sin(ph) + .14 * np.sin(2 * ph)) * np.sin(np.pi * t / d) ** 1.4; t0 += d + rs.uniform(.035, .07)
    return out


birds = np.zeros((N, 2))
for t0, g, steps in ((4.05, -25, ((0, .11), (5, .13), (2, .10))), (5.35, -22, ((5, .10), (7, .12), (5, .09), (0, .16))), (7.05, -26, ((2, .11), (0, .20)))):      # A, D, B, E: one bird, one place
    x = np.concatenate([pan(phrase(93, steps), -.55), np.zeros((SR, 2))]); put(birds, (x * .65 + rev(x, OPEN) * .45) * db(g), t0)
place["bird"] = birds

# ---- one low note under the words ------------------------------------------------------------------------------------------
NOTE = r"_(?P<note>[A-G]#?-?\d)"
CELLO = Inst("vsco/Strings/Cello Section/susvib", "susvib" + NOTE + r"_v(?P<lay>\d)", octave=1)
BASS = Inst("vsco/Strings/Solo Contrabass/SusVib", "SusVib" + NOTE + r"_v(?P<lay>\d)", octave=1)
HALL = space(2.9, 90, 6000, .028, 4); strings = np.zeros((N, 2)); t0, t1 = 9.55, 16.2
for inst, level, p in ((CELLO, -19, .15), (BASS, -23, -.10)):                    # both on the same D2
    c = inst.clip("D2", t1 - t0, .1, 1.7); t = np.arange(len(c)) / SR
    e = np.sin(np.pi / 2 * np.clip(t / 1.8, 0, 1)) ** 2 * np.cos(np.pi / 2 * np.clip((t - (t1 - t0)) / 1.7, 0, 1)) ** 2
    put(strings, c * np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * np.sqrt(2) * c2(e) * db(level), t0)
place["strings"] = band(strings * .75 + rev(strings, HALL) * .30, 45)

# ---- mix --------------------------------------------------------------------------------------------------------------------
GAIN = db(6.0)                                                                  # fixed, so changing one sound never moves another
edge = sm(0, .25, T) * (1 - sm(16.7, 17.97, T))
stems = {k: x * GAIN * c2(edge) for k, x in place.items()}; mix = sum(stems.values()); top = db(-1.5)
pk = np.abs(np.stack([resample_poly(mix[:, k], 4, 1) for k in (0, 1)])).max(0).reshape(N, 4).max(1)
g = uniform_filter1d(minimum_filter1d(np.minimum(1, top / np.maximum(pk, 1e-9)), int(.06 * SR)), int(.03 * SR)); mix = mix * c2(g)

if __name__ == "__main__":
    FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    wavfile.write(out / "mix.wav", SR, (np.clip(mix, -1, 1) * (2 ** 31 - 1)).astype(np.int32))
    rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
    SC = [("log", 0, 2), ("back", 2, 4), ("light", 4, 6.5), ("settle", 6.5, 9), ("hebrew", 9.7, 11.5), ("verse", 11.5, 14), ("rest", 14, 16.5), ("end", 16.5, 18)]
    print("dB >200 Hz".ljust(11) + "".join(n.rjust(8) for n, *_ in SC))
    for k, x in {**stems, "MIX": mix}.items():
        y = band(x, 200); print(k.ljust(11) + "".join(f"{rms(y[int(a * SR):int(b * SR)]):8.0f}" for _, a, b in SC))
    print("MIX full".ljust(11) + "".join(f"{rms(mix[int(a * SR):int(b * SR)]):8.0f}" for _, a, b in SC))
    print("strings full".ljust(11) + "".join(f"{rms(stems['strings'][int(a * SR):int(b * SR)]):8.0f}" for _, a, b in SC))
    print("limiter at most %.1f dB; last sample %.6f; mono loses %.1f dB" % (20 * np.log10(g.min()), np.abs(mix[-1]).max(), rms(mix) - rms(mix.mean(1))))
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(out / "mix.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    print("LUFS", re.search(r"I:\s+(-?[\d.]+)", r)[1], " range", re.search(r"LRA:\s+(-?[\d.]+)", r)[1], " true peak", re.search(r"Peak:\s+(-?[\d.]+)", r)[1])
    if len(sys.argv) > 2:
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-t", "18",
                        "-movflags", "+faststart", str(out / "film.mp4")], check=True); print(out / "film.mp4")
