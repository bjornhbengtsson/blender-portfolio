"""Sound for There Is a River, Behind the Scenes: the stream and the woods first, then one quiet piano (Bjorn, 31 December 2026).

    SCORE_SAMPLES=FOLDER python score.py OUT_FOLDER [PICTURE.mp4]

The water, leaves, bird and low strings are the recipes of the film's own score, which Bjorn approved at the first mix, over two of the
CC0 recordings in studio/sound-kit/nature (a small waterfall, wind). Times are seconds of the finished video.

   0.0 dry bed     only air; 1.3 the water comes over the log and down toward us
   8.0 painting    the stream far off, and the piano's first notes
  15.5 the world   the stream returns, then falls away below us as we climb
  26.5 bare earth  no water at all; earth and stones settle; the piano almost alone
  40.1 the drops   single drops, then more, then the whole fall
  47.5 the river   clear water, then white; the piano opens
  54.0 made glad   leaves, one bird, the high point of the tune, still quiet
  69.0 small things  a trickle
  76.0 the way back  up and out, in through the canvas, home; the last chord under the Hebrew
"""
import re, shutil, subprocess, sys, os
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from players import *
KIT = Path(os.environ.get("NATURE_KIT") or STUDIO / "sound-kit" / "nature"); FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
T = np.arange(N) / SR; c2 = lambda x: np.asarray(x)[:, None]
curve = lambda *k: np.interp(T, [a for a, _ in k], [b for _, b in k])
smooth = lambda x, s=.6: uniform_filter1d(uniform_filter1d(x, int(s * SR), mode="nearest"), int(s * SR), mode="nearest")
lev = lambda *k: 10 ** (smooth(curve(*k)) / 20)
OPEN = space(1.1, 250, 5000, .025, 9); gust = .5 + .5 * np.sin(1.25 * T)


def lively(lo, hi, rate, depth): m = np.stack([slow(rate), slow(rate)], -1); return unit(band(noise(N), lo, hi)) * (1 - depth + 2 * depth * m)


def bubbles(rate, f_lo, f_hi):
    out = np.zeros((N, 2)); n = rs.poisson(rate.mean() * SEC); cum = np.cumsum(rate) / rate.sum()
    for i in np.searchsorted(cum, rs.uniform(size=n)):
        f = np.exp(rs.uniform(np.log(f_lo), np.log(f_hi))); tau = rs.uniform(9, 20) / f; m = int(min(.12, 7 * tau) * SR); t = np.arange(m) / SR
        x = np.sin(2 * np.pi * f * (t + rs.uniform(.6, 2.2) * t * t)) * np.exp(-t / tau) * np.minimum(t / .0012, 1)
        put(out, pan(x * min(3., rs.lognormal(-.4, .75)) * (600 / f) ** .35, rs.uniform(-.85, .85)), i / SR)
    return out


def rec(name):
    raw = subprocess.run([FF, "-v", "error", "-i", str(KIT / name), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(raw, np.float32).astype(float).reshape(-1, 2)


def long_(x, n):
    f = 4 * SR; w = np.sin(np.linspace(0, np.pi / 2, f))[:, None]
    y = x[:-SR]
    while len(y) < n: y = np.concatenate([y[:-f], y[-f:] * w[::-1] + x[2 * SR:2 * SR + f] * w, x[2 * SR + f:-SR]])
    return y[:n]


even = lambda x, p=.7: unit(x / np.sqrt(uniform_filter1d((x ** 2).mean(1), SR) + 1e-14)[:, None] ** p)
place = {}
# ---- the water: near (bright) and far (dull). dB curves follow how close the lens is to it
near = lev((0, -90), (1.2, -90), (2.0, -36), (3.4, -31), (5.6, -26), (7.6, -26), (8.1, -34), (8.6, -70), (15.4, -70), (17, -34), (19.5, -39), (23, -52), (26.3, -60), (27.2, -100), (41, -100), (42.2, -42), (43.5, -33), (47, -29), (49, -36), (52, -29), (55, -34), (60, -37), (64, -38), (67.2, -31), (69, -43), (73, -44), (77, -34), (79, -44), (82, -35), (84.5, -32), (92, -33), (97, -34), (105, -34))
far_ = lev((0, -60), (1.2, -60), (3, -42), (8, -38), (9, -46), (15, -45), (18, -38), (23, -42), (26, -46), (27.4, -100), (41.5, -100), (44, -44), (52, -40), (62, -41), (75, -41), (79, -42), (84, -39), (105, -40))
fall = lively(70, 320, 5, .35) * .45 + lively(320, 1300, 9, .30) * .85 + lively(1300, 4200, 13, .25) * .60 + lively(4200, 11000, 17, .25) * .28
real = even(band(long_(rec("155940-water.ogg"), N), 120, 9000)); body = unit(fall) * .55 + real * .85; dull = band(body, 180, 1900)
place["stream"] = body * c2(near); place["far stream"] = (unit(dull) * .6 + unit(rev(dull, OPEN)) * .6) * c2(far_)
br = curve((0, .01), (1.4, .01), (3, 40), (7.8, 80), (8.4, .01), (15.5, .01), (18, 60), (26, 10), (27, .01), (40.0, .01), (40.2, 5), (41.2, 16), (43, 70), (48, 60), (54, 60), (60, 14), (69, 18), (76, 22), (80, 12), (84, 45), (95, 30), (105, 26))
bl = lev((0, -30), (8, -29), (16, -31), (27, -34), (40, -23), (41.5, -25), (44, -29), (54, -30), (62, -33), (68, -28), (76, -28), (80, -36), (85, -31), (105, -31))
b_ = bubbles(br, 420, 2200); place["drops"] = (b_ * .8 + rev(b_, OPEN) * c2(curve((0, .35), (39.5, .35), (40, .9), (44, .5), (105, .4)))) * c2(bl)
# ---- air, leaves, earth, one bird
wind = even(band(long_(rec("139337-wind.ogg"), N), 130, 2400), .9)
place["wind"] = wind * c2(lev((0, -41), (4, -44), (8, -46), (14, -44), (22, -36), (27, -37), (33, -42), (38.5, -44), (40, -56), (47, -56), (55, -43), (63, -39), (70, -46), (78, -36), (84, -42), (105, -44)) * (.7 + .3 * gust))
flutter = np.stack([slow(5), slow(5)], -1)
place["leaves"] = unit(band(noise(N), 1800, 7500)) * (.3 + .7 * flutter) * c2(lev((0, -52), (8, -60), (16, -47), (24, -52), (26.6, -44), (28.5, -56), (30, -100), (53, -100), (54.5, -46), (58, -42), (63, -41), (66, -45), (70, -53), (78, -50), (86, -47), (95, -51), (105, -52)) * (.55 + .45 * gust))
LEAF = [unit(band(rec(f"362253-leaves-{k}.ogg").mean(1), 90, 1400)) for k in (1, 2)]; STONE = [rec(f"179341-gravel-{k}.ogg").mean(1) for k in (1, 2, 3)]; earth = np.zeros((N, 2))
for a, b, m, g in ((26.6, 29.2, 14, -40), (30.4, 32.6, 9, -45), (54, 58, 9, -46), (36, 37.8, 4, -42)):        # the ground giving
    for t in np.sort(rs.uniform(a, b, m)): x = LEAF[rs.randint(2)]; d = int(rs.uniform(.3, .6) * SR); i = rs.randint(0, len(x) - d); put(earth, pan(x[i:i + d] * np.sin(np.pi * np.linspace(0, 1, d)) ** 1.5 * db(g + rs.uniform(-6, 1)), rs.uniform(-.5, .5)), t)
for t in np.sort(np.r_[rs.uniform(30.6, 32.6, 9), rs.uniform(33.2, 36.2, 13), rs.uniform(37.3, 38.2, 7)]):       # stones finding their place: soft, low, no knock
    x = resample_poly(STONE[rs.randint(3)], 1000, int(rs.uniform(430, 620))); x = band(x, 120, 1500); x = x / (np.abs(x).max() + 1e-9) * np.minimum(np.arange(len(x)) / (.012 * SR), 1); x = pan(x * db(rs.uniform(-41, -34)), rs.uniform(-.6, .6)); put(earth, x + rev(x, OPEN) * .3, t)
place["earth"] = earth


def phrase(base, steps):
    out = np.zeros(int(1.6 * SR)); t0 = 0.
    for k, d in steps:
        n = int(d * SR); t = np.arange(n) / SR; f = hz(base + k) * (1 + .055 * (.5 - t / d) * rs.choice([-1, 1])) * (1 + .010 * np.sin(2 * np.pi * 26 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        i = int(t0 * SR); out[i:i + n] += (np.sin(ph) + .14 * np.sin(2 * ph)) * np.sin(np.pi * t / d) ** 1.4; t0 += d + rs.uniform(.035, .07)
    return out


birds = np.zeros((N, 2)); A_, B_, C_ = ((0, .11), (5, .13), (2, .10)), ((5, .10), (7, .12), (5, .09), (0, .16)), ((2, .11), (0, .20))
for t0, g, steps in ((18.2, -33, A_), (57.4, -29, A_), (59.6, -28, B_), (62.9, -28, C_), (65.6, -30, A_), (79.6, -34, C_), (88.2, -32, A_), (96.9, -34, C_)):
    x = np.concatenate([pan(phrase(93, steps), -.55), np.zeros((SR, 2))]); put(birds, (x * .6 + rev(x, OPEN) * .55) * db(g), t0)
place["bird"] = birds
# ---- the piano: the softest of four layers, felt over the top. Its own small tune in D, one line for each part of the picture
PNO = Inst("vcsl/Chordophones/Zithers/Grand Piano, Kawai/Sustains", r"GPiano_sus_(?P<note>[A-G]#?-?\d)_v(?P<lay>\d)", struck=True); print("piano octave", PNO.octave, "notes", len(PNO.notes))
keys = np.zeros((N, 2))


def key(note, t, g=0., ring=5.5):
    c = PNO.clip(note, ring, .1, 1.4); n = np.arange(len(c)) / SR; p = (midi(note) - 62) / 70
    c = c * (np.minimum(n / .006, 1) * np.cos(np.pi / 2 * np.clip((n - ring) / 1.4, 0, 1)))[:, None]; put(keys, c * [1 - max(p, 0) * .5, 1 + min(p, 0) * .5] * db(g - 13), t + rs.uniform(-.012, .012))


def line(t0, beat, tune, g=0.):
    t = t0
    for w in tune.split():
        a, d = w.split(":"); d = float(d)
        if a != "-":
            for i, n in enumerate(a.split("+")): key(n, t + .02 * i, g - (1.5 if d < 1 else 0) - 2.5 * (i > 0), min(d * beat + 3.2, 7))
        t += d * beat
    return t


Q = .86
line(8.9, Q, "D3+A3:2 F#4:1 A4:3 G4:1 F#4:3 E4:2", -1)                                                       # 8.9 to 19: the painting, alone
line(18.4, Q, "D2+A2:1 A4:1 B4:1 D5:3 B2+F#3:1 A4:1 F#4:3 G2+D3:1", 0)                                        # up and round
line(29.6, 1.02, "B2:2 F#4:2 E4:2 A2:2 D4:3 -:.5 E4:1", -4)                                                   # bare earth: single notes
line(47.4, Q, "D3+A3:1 D4:1 F#4:1 A4:3 G2+D3:1 B4:1 A4:1 F#4:2", -.5)                                         # clear water
line(56.2, Q, "D2+A2:.5 F#4:.5 A4:1 D5:2 G2+D3:.5 B3:.5 E5:1 D5:2 B2+F#3:.5 D4:.5 D5:1 B4:2 A2+E3:.5 C#4:.5 B4:1 A4:2", 1)   # made glad: the high point, still soft
line(69.4, 1.0, "D3+A3:2 F#5:1 E5:1 D5:3", -4.5)                                                              # crawdad, trout
line(77.2, Q, "G2+D3:1 B3:1 D4:1 A4:2 A2+E3:1 C#4:1 E4:1 G4:2", -1)                                           # up and out, and in again
line(85.8, .95, "D3+A3:1 F#4:1 A4:2 B2+F#3:1 D4:1 F#4:2", -1.5)                                               # the verse
line(94.3, 1.05, "G2+D3:1 B3:1 E4:1 A2+D3:1 F#4:1 E4:1.5 D2+A2+D3+F#3+A3:4", -1.5)                            # home, under the Hebrew
HALL = space(2.6, 140, 5000, .030, 4); keys = band(keys, 40, 3400); place["piano"] = (keys * .75 + rev(keys, HALL) * .42) * db(-8.5)
# ---- low strings under it in three places, the same D as in the film
NOTE = r"_(?P<note>[A-G]#?-?\d)"; CELLO = Inst("vsco/Strings/Cello Section/susvib", "susvib" + NOTE + r"_v(?P<lay>\d)", octave=1); BASS = Inst("vsco/Strings/Solo Contrabass/SusVib", "SusVib" + NOTE + r"_v(?P<lay>\d)", octave=1); strings = np.zeros((N, 2))
for inst, note, t0, t1, g in ((CELLO, "D2", 39.2, 49.5, -27), (CELLO, "D2", 55.8, 60, -27), (CELLO, "G2", 58.6, 62.6, -28), (CELLO, "A2", 61.4, 66, -28), (CELLO, "D2", 93.6, 103.4, -24), (BASS, "D2", 93.6, 103.4, -28)):
    c = inst.clip(note, t1 - t0, .1, 1.7); t = np.arange(len(c)) / SR; e = np.sin(np.pi / 2 * np.clip(t / 2, 0, 1)) ** 2 * np.cos(np.pi / 2 * np.clip((t - (t1 - t0)) / 1.7, 0, 1)) ** 2; put(strings, c * c2(e) * db(g) / .12 * .12, t0)
place["strings"] = band(strings * .75 + rev(strings, HALL) * .35, 45)
# ---- mix
GAIN = db(float(os.environ.get("GAIN", 10))); edge = sm(0, .6, T) * (1 - sm(102.4, 104.9, T)); stems = {k: x * GAIN * c2(edge) for k, x in place.items()}; mix = sum(stems.values()); top = db(-1.5)
pk = np.abs(np.stack([resample_poly(mix[:, k], 4, 1) for k in (0, 1)])).max(0).reshape(N, 4).max(1); g = uniform_filter1d(minimum_filter1d(np.minimum(1, top / np.maximum(pk, 1e-9)), int(.06 * SR)), int(.03 * SR)); mix = mix * c2(g)
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); wavfile.write(out / "mix.wav", SR, (np.clip(mix, -1, 1) * (2 ** 31 - 1)).astype(np.int32)); wavfile.write(out / "piano.wav", SR, stems["piano"].astype(np.float32))
    rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); SC = [("dry", 0, 1.2), ("comes", 3, 7.5), ("paint", 9, 15), ("out", 17, 25), ("bare", 28, 38), ("drops", 40.2, 42), ("fall", 43, 47), ("river", 49, 53), ("glad", 56, 66), ("small", 69.5, 75), ("wide", 77, 81), ("verse", 85, 92), ("hebrew", 95, 102)]
    print("dB >150Hz".ljust(11) + "".join(n.rjust(7) for n, *_ in SC))
    for k, x in {**stems, "MIX": mix}.items(): y = band(x, 150); print(k.ljust(11) + "".join(f"{rms(y[int(a * SR):int(b * SR)]):7.0f}" for _, a, b in SC))
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(out / "mix.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    print("LUFS", re.search(r"I:\s+(-?[\d.]+)", r)[1], " range", re.search(r"LRA:\s+(-?[\d.]+)", r)[1], " true peak", re.search(r"Peak:\s+(-?[\d.]+)", r)[1], " limiter %.1f dB" % (20 * np.log10(g.min())), " last sample %.6f" % np.abs(mix[-1]).max(), " mono loses %.1f" % (rms(mix) - rms(mix.mean(1))))
    if len(sys.argv) > 2: subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out / "film.mp4")], check=True); print(out / "film.mp4")
