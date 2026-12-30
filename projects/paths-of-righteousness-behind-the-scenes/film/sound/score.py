"""Sound for the behind the scenes of Paths of Righteousness: the film's own nature sounds, and one quiet harp (Bjorn, 30 December 2026).

    SCORE_SAMPLES=FOLDER python score.py OUT_FOLDER [PICTURE.mp4]      mix.wav, harp.wav, nature.wav and, with a picture, film.mp4

FOLDER holds vcsl/, a copy of github.com/sgossner/VCSL (CC0); only its Concert Harp is played.

The harp plays one verse of RESIGNATION, the old American tune for Isaac Watts's Psalm 23, "My Shepherd will supply my need" (first
printed 1828; Southern Harmony, 1835; public domain). Melody read from ccel.org/cceh/0005/x000527.htm. Bjorn asked for an old hymn, and a quieter harp.
At .69 seconds a beat the verse is as long as the film:

   0.6  first line       the painting, and it opens. The tune alone over single low strings
  17.2  second line      bare earth and the first growing. A fifth is added under it
  33.7  third line       the ant, the bank, the stones, the butterfly: the tune climbs, and tops out on the whole world
  50.3  last line        the steps of light, one soft string to each (film.py: every half beat), then home, over the crest

The nature sounds and their recipes are projects/paths-of-righteousness/film/sound/nature.py, which Bjorn approved. No birds, no echo on the ground.
"""
import re, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import istft, resample_poly, stft
from players import *

KIT = STUDIO / "sound-kit" / "nature"
FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
T = np.arange(N) / SR
curve = lambda *k: np.interp(T, [a for a, _ in k], [b for _, b in k])  # noqa: E731

# ---- the harp -----------------------------------------------------------------------------------------------------------------
HARP = Inst("vcsl/Chordophones/Composite Chordophones/Concert Harp", r"KSHarp_(?P<note>[A-G]#?-?\d)_(?P<lay>mf|mp|p|f)", struck=True, octave=0)
harp_ = np.zeros((N, 2))


def harp(note, t, level=0., ring=4.0):
    c = HARP.clip(note, ring, .3, .9); n = np.arange(len(c)) / SR
    c = c * (np.cos(np.pi / 2 * np.clip((n - ring) / .9, 0, 1)) * (1 - .35 * np.exp(-n / .010)))[:, None]         # the finger, not the nail
    p = (midi(note) - 62) / 60                                                                                    # low strings left of middle, high right
    put(harp_, c * [1 - max(p, 0) * .5, 1 + min(p, 0) * .5] * db(level - 14), t + rs.uniform(-.006, .006))


BEAT, START = .69, .6
A = "D4 .5 F#4 .5 A4 2 F#4 .5 E4 .5 F#4 2 A4 1 D5 2 B4 .5 A4 .5 F#4 2 D4 .5 F#4 .5 A4 2 D4 1 F#4 2 E4 1 D4 5"
B = "A4 1 D5 2 F#5 .5 D5 .5 B4 2 D5 1 E5 2 D5 .5 B4 .5 A4 2 F#4 .5 A4 .5 B4 2 A4 .5 B4 .5 D5 2 E5 1 D5 5"
UNDER_A = "D3 B2 G2 D3 F#2 A2 D3 D2".split()                                     # one low string a bar
UNDER_B = "D3 G2 A2 D3 G2 B2 D3 D2".split()
FIFTH = {"D3": "A3", "B2": "F#3", "G2": "D3", "F#2": "D3", "A2": "E3", "D2": "A2"}
UPPER = {"D3": "D4", "B2": "D4", "G2": "B3", "F#2": "A3", "A2": "A3", "D2": "D3"}
clock = lambda beat: START + BEAT * beat + (.9 * ((beat - 91) / 5) ** 2 if beat > 91 else 0)  # noqa: E731   and it slows to its last note
for v, (tune, under) in enumerate(((A, UNDER_A), (A, UNDER_A), (B, UNDER_B), (A, UNDER_A))):
    beat, words = 24 * v, tune.split()
    for n, d in zip(words[::2], map(float, words[1::2])):
        harp(n, clock(beat), -1.5 - (1.5 if d < 1 else 0) + (.8 if v == 2 else 0), min(d * BEAT + 1.6, 5)); beat += d
    for bar, low in enumerate(under):
        b = 24 * v + 1 + 3 * bar
        last = v == 3 and bar >= 6
        harp(low, clock(b), -4.5, 4 if not last else 6)
        if v in (1, 2): harp(FIFTH[low], clock(b + 1), -8.5, 2.6)
        if v == 2: harp(UPPER[low], clock(b + 2), -9.5, 2.2)
for k in range(23):                                                               # the steps of light: broken chords of the last line, very soft
    b = 73 + k * .5; low = UNDER_A[min(int((b - 73) // 3), 7)]
    if k % 6: harp([FIFTH[low], UPPER[low], FIFTH[low], UPPER[low], UPPER[low]][k % 6 - 1], clock(b), -10.5, 1.8)
HALL = space(2.4, 160, 5500, .030, 4)
harp_ = band(harp_, 45, 4800); harp_ = harp_ * .80 + rev(harp_, HALL) * .34


# ---- the place: recipes from the film's nature.py ----------------------------------------------------------------------------------
def rec(name, ch=1):
    raw = subprocess.run([FF, "-v", "error", "-i", str(KIT / name), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    return x.reshape(-1, ch) if ch > 1 else x


def long_(x, n):
    """Hold a recording on by crossfading into itself."""
    f = 4 * SR; w = np.sin(np.linspace(0, np.pi / 2, f))[:, None]
    while len(x) < n:
        x = np.concatenate([x[:-f], x[-f:] * w[::-1] + x[2 * SR:2 * SR + f] * w, x[2 * SR + f:]])
    return x[:n]


def at(x, speed): return resample_poly(x, 1000, int(round(1000 * speed)), axis=0)


HILL, NEAR = space(1.5, 250, 5000, .045, 9), space(.35, 300, 7000, .006, 3)
gust = .72 + .28 * np.sin(.55 * T + .6)
wind = long_(rec("139337-wind.ogg", 2), N)
f, tt, Z = stft(wind.T, SR, nperseg=4096, noverlap=3072)
clear = np.interp(tt, [0, 6, 8.5, 10, 18, 23, 47, 50, 58, 63, 69], [.15, .25, .7, .75, .9, .45, .5, .9, .8, 1, .92])
cut = 420 * (3200 / 420) ** clear
_, wind = istft(Z * (1 / (1 + (f[:, None] / cut[None]) ** 2)) * (f[:, None] ** 2 / (f[:, None] ** 2 + 130 ** 2)), SR, nperseg=4096, noverlap=3072)
wind = wind.T[:N]; wind = np.pad(wind, ((0, N - len(wind)), (0, 0)))
env = np.sqrt(uniform_filter1d((wind ** 2).mean(1), int(.8 * SR)) + 1e-14); wind = unit(wind / env[:, None] ** .95)
mid, side = wind.mean(1), (wind[:, 0] - wind[:, 1]) / 2
wide = curve((0, .3), (6, .5), (9, .9), (18, 1.5), (23, .6), (33, .35), (37, .7), (47, .7), (50, 1.5), (55, .9), (62, 1.5), (69, 1.4))
wind = np.stack([mid + side * wide, mid - side * wide], -1)
level = curve((0, -41), (5.5, -40), (8.5, -34.5), (10, -35), (14, -32), (19, -33), (23, -38), (32, -41), (36, -38), (43, -40), (47, -36.5), (50, -32), (55, -35.5), (62, -31), (69, -32))
parts = {"wind": wind * (db(uniform_filter1d(level, 2 * SR, mode="nearest")) * (.70 + .30 * gust))[:, None]}
LEAF = [unit(band(rec(f"362253-leaves-{k}.ogg"), 500)) for k in (1, 2)]


def rustle(seconds, speed=1.):
    x = LEAF[rs.randint(2)]; n = int(seconds * speed * SR); i = rs.randint(0, max(len(x) - n - 9000, 1)); y = at(x[i:i + n], speed)
    return y * np.sin(np.pi * np.linspace(0, 1, len(y))) ** 1.2


bed, t = np.zeros((N, 2)), 0.
thick = lambda t: np.interp(t, [0, 6, 8.5, 10, 18, 20, 23, 27, 32, 33, 35, 36.5, 39, 41, 47, 50, 58, 63, 69], [0, 0, .8, .8, .35, .2, .5, 1.1, .5, .15, .3, 1.35, .8, .3, .4, .3, .9, .7, .5])  # noqa: E731   leaves unfolding close by, and none by the ant
while t < SEC:
    if thick(t) > .01: put(bed, pan(rustle(rs.uniform(.5, 1.0), rs.uniform(.72, 1.0)) * rs.uniform(.3, 1.) * gust[min(int(t * SR), N - 1)] ** 1.1 * thick(t), rs.uniform(-.95, .95)), t)
    t += rs.exponential(.13)
parts["leaves"] = unit(band(bed, 600, 3800)) * db(-44.5)

wings = np.zeros((N, 2))
for a, g in ((43.0, -50), (44.6, -49)): put(wings, pan(band(rustle(1.2, .8), 1500, 8000), -.1) * db(g), a)                 # paper unfolding
for k in range(15):                                                              # leaves the stone at 46.6: papery, no low puff
    for half, g in ((.05, 0), (.55, -7)):
        x = band(rustle(rs.uniform(.040, .062), rs.uniform(.85, 1.1)), 2000, 6500 - 3000 * k / 15); x = x / (np.abs(x).max() + 1e-9)
        put(wings, pan(x * db(-36 + g + rs.uniform(-5, 1) - 26 * k / 15), -.1 + .25 * k / 15), 46.6 + (k + half + rs.normal(0, .035)) / 8.5)
parts["wings"] = wings


def soil(seconds, speed, lo, hi):
    n = int(seconds * SR); x = LEAF[rs.randint(2)]; need = int(n * speed) + 400; i = rs.randint(0, max(len(x) - need, 1))
    y = band(at(x[i:i + need], speed), lo, hi); return unit(np.pad(y, (0, max(n - len(y), 0)))[:n])


earth = np.zeros((N, 2))                                                         # the ground giving as things push through and the stones settle
for a, b, m, g in ((20.0, 21.2, 7, -41), (22.4, 27, 14, -46), (30.6, 33, 11, -42), (35.6, 38, 7, -47), (38.6, 42, 16, -41)):
    for t in np.sort(rs.uniform(a, b, m)):
        d = rs.uniform(.25, .5); x = soil(d, rs.uniform(.30, .5), 90, 520); x *= np.sin(np.pi * np.linspace(0, 1, len(x))) ** 1.5
        put(earth, pan(x * db(g + rs.uniform(-6, 1)), rs.uniform(-.4, .4)), t)
for t in np.arange(32.3, 35.3, .115):                                             # six very small feet, and a dry leaf
    x = band(rustle(.026, 1.5), 2500, 9000); put(earth, pan(x / (np.abs(x).max() + 1e-9) * db(rs.uniform(-49, -43)), .15 - .1 * (t - 32.3)), t + rs.normal(0, .012))
parts["earth"] = earth

water = long_(rec("155940-water.ogg", 2), N)
env = np.sqrt(uniform_filter1d((water ** 2).mean(1), SR) + 1e-14); water = unit(band(water / env[:, None] ** .7, 260, 1900)); water = .55 * water + .6 * unit(rev(water, HILL))
parts["water"] = water * db(uniform_filter1d(curve((0, -90), (6, -80), (11, -54), (18, -47), (22, -62), (47, -60), (50, -47), (57, -47), (62, -39), (69, -38)), 2 * SR, mode="nearest"))[:, None]

# ---- mix ---------------------------------------------------------------------------------------------------------------------------------
ends = (sm(0, .5, T) * (1 - sm(66.6, 68.95, T)))[:, None]
nature = sum(parts.values())


def lufs(path):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    return [float(re.search(k, r)[1]) for k in (r"I:\s+(-?[\d.]+)", r"Peak:\s+(-?[\d.]+)", r"LRA:\s+(-?[\d.]+)")]


def save(path, x): wavfile.write(path, SR, (np.clip(x, -1, 1) * (2 ** 31 - 1)).astype(np.int32))


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    save(out / "a.wav", harp_ * ends); save(out / "b.wav", nature * ends)
    a, b = lufs(out / "a.wav")[0], lufs(out / "b.wav")[0]
    h, n = harp_ * ends * db(-27.5 - a), nature * ends * db(-25. - b)                  # the harp stands behind the wind (Bjorn: quieter)
    mix = h + n; save(out / "mix.wav", mix); gain = db(-22. - lufs(out / "mix.wav")[0])
    pk = np.abs(resample_poly(mix * gain, 4, 1, axis=0)).max(1).reshape(N, 4).max(1); need = np.minimum(1, db(-2.) / np.maximum(pk, 1e-9))
    g = (uniform_filter1d(minimum_filter1d(need, int(.06 * SR)), int(.03 * SR)) * gain)[:, None]
    for k, x in {"mix": mix, "harp": h, "nature": n}.items(): save(out / f"{k}.wav", x * g)
    for k in "ab": (out / f"{k}.wav").unlink()
    print("mix %.1f LUFS, true peak %.1f dB, range %.1f LU; limiter at most %.1f dB" % (*lufs(out / "mix.wav"), 20 * np.log10((g / gain).min())))
    for a in range(0, 66, 6): print(a, "harp %.0f nature %.0f" % tuple(20 * np.log10(np.sqrt((x[a * SR:(a + 6) * SR] ** 2).mean()) * gain + 1e-9) for x in (h, n)), end=" | ")
    if len(sys.argv) > 2:
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out / "film.mp4")], check=True)
