"""Sound for the behind the scenes of Paths of Righteousness: the film's own nature sounds, and one quiet harp (Bjorn, 30 December 2026).

    SCORE_SAMPLES=FOLDER python score.py OUT_FOLDER [PICTURE.mp4]      mix.wav, harp.wav, nature.wav and, with a picture, film.mp4

FOLDER holds vcsl/, a copy of github.com/sgossner/VCSL (CC0); only its Concert Harp is played.

   0.0  the low place     fog. The harp waits for the light, then the first three notes of the tune
   7.0  the painting      the tune, whole and alone. The wind steps back
  14.0  the fog           opening chords; the highest note is the summit; two chords fall as the fog returns
  23.0  the island        slow broken chords, wider as we back away
  32.0  bare earth        down to one low string
  35.3  growing           the harp turns in threes, climbing with the fir
  45.0  the ant           three small high notes to its step, almost a smile
  48.5  the bank, stones  warmer, then sparse
  55.0  the butterfly     the tune again, an octave up, as the wings fill; then up with it
  63.9  steps of light    one string for each step (scene/film.py: .5 + .36 (n - 2) seconds into the beat)
  72.0  over the crest    the tune comes home. The stream of the still waters below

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


def roll(notes, t, level=0., gap=.085, ring=5.):
    for i, n in enumerate(notes.split()): harp(n, t + i * gap, level + (1 if i == len(notes.split()) - 1 else -1), ring)


def line(pairs, level=0., ring=4.):
    for n, t in pairs: harp(n, t, level, ring)


# the tune: up from A to the high F sharp, and home by steps. "He restores", "He leads", "for His name's sake"
line([("D2", 3.45), ("A3", 3.95), ("D4", 4.75), ("E4", 5.75)], -3, 5)
line([("D3", 7.8), ("A3", 7.8), ("D4", 8.6), ("E4", 9.4), ("F#4", 10.0), ("B2", 10.0), ("E4", 11.2), ("D4", 11.9), ("G2", 11.9), ("B3", 12.6), ("A3", 13.3), ("A2", 13.3)], -2, 4.5)
roll("D2 A2 F#3 A3 D4", 14.5, -2); line([("E4", 15.6), ("F#4", 16.2)], -3)
roll("G2 D3 B3 D4 G4", 17.0, -2); roll("D3 A3 F#4 A4 D5 F#5", 18.6, 0, .11, 6)                                    # the summit
roll("B2 F#3 D4 F#4", 20.4, -4); roll("G2 D3 B3 D4", 21.7, -6)
for t0, ch in ((23.4, "D2 A2 D3 F#3 A3 D4"), (25.7, "B1 F#2 D3 F#3 B3 D4"), (28.0, "G2 D3 G3 B3 D4 G4"), (30.0, "A2 E3 A3 C#4 E4 A4")):
    for i, n in enumerate(ch.split()): harp(n, t0 + i * .33, -4.5 + (1.5 if i == 0 else 0), 4)
line([("G3", 32.4), ("E3", 32.9), ("D3", 33.4)], -5); harp("D2", 34.1, -3, 6)


def turning(t0, step, chords, a, b):
    """Threes: low, middle, top, middle, high, middle."""
    k, n = 0, sum(m for _, m in chords)
    for ch, m in chords:
        s = ch.split()
        for i in range(m):
            harp(s[[0, 2, 4, 3, 5, 4][i % 6]], t0 + k * step, lerp_(a, b, k / n) + (2 if i % 6 == 0 else 0), 2.8); k += 1


lerp_ = lambda a, b, u: a + (b - a) * u  # noqa: E731
turning(35.4, .36, [("D2 A2 D3 F#3 A3 D4", 6), ("G2 D3 G3 B3 D4 G4", 6), ("B2 F#3 B3 D4 F#4 B4", 6), ("A2 E3 A3 C#4 E4 A4", 6)], -9, -4.5)
line([("G2", 44.1), ("D3", 44.45), ("B3", 44.8)], -6)
# the ant: quick, small and high, each string stopped early
for i, n in enumerate("D5 A5 F#5 . D5 B5 G5 . E5 A5 F#5 . D5".split()):
    if n != ".": harp(n, 45.75 + i * .24, -10 - .6 * (i % 3), .7)
turning(49.1, .36, [("G2 D3 G3 B3 D4 G4", 6), ("A2 E3 A3 C#4 E4 A4", 6)], -5.5, -6)
line([("F#2", 53.4), ("D3", 53.8), ("B2", 54.3)], -5)
line([("D3", 55.2), ("A4", 55.2), ("D5", 56.0), ("E5", 56.8), ("F#5", 57.5), ("B3", 57.5), ("E5", 58.5), ("D5", 59.1), ("G3", 59.1)], -4.5, 4)
for i, n in enumerate("D3 A3 D4 F#4 A4 D5 F#5 A5".split()): harp(n, 59.75 + i * .22, -5 + .35 * i, 4)                       # up with it
roll("D2 A2 F#3 A3 D4 F#4", 61.75, -.5, .09, 5)                                                                  # the whole world
steps = "D3 F#3 A3 D3 G3 B3 D4 E3 A3 C#4 E4 F#3 B3 D4 F#4 G3 B3 D4 G4 A4".split()
for k, n in enumerate(steps): harp(n, 63 + .5 + .36 * (k + 1), -7 + 3 * k / 19 + (1 if n in ("D3", "G3", "A3") else 0), 3.2)
line([("A2", 71.2), ("E4", 71.5)], -5)
roll("D2 A2 F#3 A3", 72.7, -3, .1, 6)
line([("A3", 74.0), ("D4", 74.9), ("E4", 75.8), ("F#4", 76.6), ("G2", 76.6), ("E4", 77.8), ("A2", 77.8), ("D4", 79.0), ("D2", 79.0), ("A2", 79.12), ("F#3", 79.24)], -3.5, 6)
HALL = space(2.4, 160, 5500, .030, 4)
harp_ = band(harp_, 45, 7000); harp_ = harp_ * .80 + rev(harp_, HALL) * .34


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
clear = np.interp(tt, [0, 3.2, 6, 7, 14, 17, 23, 31, 36, 60, 63, 71, 76, 82], [0, 0, .25, .05, .3, .75, .75, .9, .45, .5, .9, .8, 1, .92])
cut = 420 * (3200 / 420) ** clear
_, wind = istft(Z * (1 / (1 + (f[:, None] / cut[None]) ** 2)) * (f[:, None] ** 2 / (f[:, None] ** 2 + 130 ** 2)), SR, nperseg=4096, noverlap=3072)
wind = wind.T[:N]; wind = np.pad(wind, ((0, N - len(wind)), (0, 0)))
env = np.sqrt(uniform_filter1d((wind ** 2).mean(1), int(.8 * SR)) + 1e-14); wind = unit(wind / env[:, None] ** .95)
mid, side = wind.mean(1), (wind[:, 0] - wind[:, 1]) / 2
wide = curve((0, .25), (4, .3), (14, .5), (18, .9), (31, 1.5), (36, .6), (46, .35), (50, .7), (60, .7), (63, 1.5), (68, .9), (75, 1.5), (82, 1.4))
wind = np.stack([mid + side * wide, mid - side * wide], -1)
level = curve((0, -37), (6, -38), (7.5, -45), (13.5, -45), (17, -34.5), (22, -36), (27, -32), (32, -33), (36, -39), (45, -42), (49, -39), (56, -41), (60, -37), (63, -32), (68, -36), (75, -31), (82, -32))
parts = {"wind": wind * (db(uniform_filter1d(level, 2 * SR, mode="nearest")) * (.70 + .30 * gust))[:, None]}
LEAF = [unit(band(rec(f"362253-leaves-{k}.ogg"), 500)) for k in (1, 2)]


def rustle(seconds, speed=1.):
    x = LEAF[rs.randint(2)]; n = int(seconds * speed * SR); i = rs.randint(0, max(len(x) - n - 9000, 1)); y = at(x[i:i + n], speed)
    return y * np.sin(np.pi * np.linspace(0, 1, len(y))) ** 1.2


bed, t = np.zeros((N, 2)), 0.
thick = lambda t: np.interp(t, [0, 7, 8, 14, 17, 23, 31, 33, 36, 40, 45, 46, 48, 49.5, 52, 54, 60, 63, 71, 76, 82], [.3, .3, 0, 0, .8, .8, .35, .2, .5, 1.1, .5, .15, .3, 1.35, .8, .3, .4, .3, .9, .7, .5])  # noqa: E731   leaves unfolding close by, and none by the ant
while t < SEC:
    if thick(t) > .01: put(bed, pan(rustle(rs.uniform(.5, 1.0), rs.uniform(.72, 1.0)) * rs.uniform(.3, 1.) * gust[min(int(t * SR), N - 1)] ** 1.1 * thick(t), rs.uniform(-.95, .95)), t)
    t += rs.exponential(.13)
parts["leaves"] = unit(band(bed, 600, 3800)) * db(-44.5)

wings = np.zeros((N, 2))
for k in range(9): put(wings, pan(band(rustle(.05, 1.3), 1800, 9000), -.10) * db(-46 - .5 * abs(k - 4)), 3.1 + k / 28)
put(wings, pan(band(rustle(1.0, .8), 1500, 8000), -.1) * db(-48), 3.5)
for a, g in ((56.0, -50), (57.6, -49)): put(wings, pan(band(rustle(1.2, .8), 1500, 8000), -.1) * db(g), a)                 # paper unfolding
for k in range(15):                                                              # leaves the stone at 59.6: papery, no low puff
    for half, g in ((.05, 0), (.55, -7)):
        x = band(rustle(rs.uniform(.040, .062), rs.uniform(.85, 1.1)), 2000, 6500 - 3000 * k / 15); x = x / (np.abs(x).max() + 1e-9)
        put(wings, pan(x * db(-36 + g + rs.uniform(-5, 1) - 26 * k / 15), -.1 + .25 * k / 15), 59.6 + (k + half + rs.normal(0, .035)) / 8.5)
parts["wings"] = wings


def soil(seconds, speed, lo, hi):
    n = int(seconds * SR); x = LEAF[rs.randint(2)]; need = int(n * speed) + 400; i = rs.randint(0, max(len(x) - need, 1))
    y = band(at(x[i:i + need], speed), lo, hi); return unit(np.pad(y, (0, max(n - len(y), 0)))[:n])


earth = np.zeros((N, 2))                                                         # the ground giving as things push through and the stones settle
for a, b, m, g in ((33.0, 34.2, 7, -41), (35.4, 40, 14, -46), (43.6, 46, 11, -42), (48.6, 51, 7, -47), (51.4, 54.6, 16, -41)):
    for t in np.sort(rs.uniform(a, b, m)):
        d = rs.uniform(.25, .5); x = soil(d, rs.uniform(.30, .5), 90, 520); x *= np.sin(np.pi * np.linspace(0, 1, len(x))) ** 1.5
        put(earth, pan(x * db(g + rs.uniform(-6, 1)), rs.uniform(-.4, .4)), t)
for t in np.arange(45.3, 48.3, .115):                                             # six very small feet, and a dry leaf
    x = band(rustle(.026, 1.5), 2500, 9000); put(earth, pan(x / (np.abs(x).max() + 1e-9) * db(rs.uniform(-49, -43)), .15 - .1 * (t - 45.3)), t + rs.normal(0, .012))
parts["earth"] = earth

water = long_(rec("155940-water.ogg", 2), N)
env = np.sqrt(uniform_filter1d((water ** 2).mean(1), SR) + 1e-14); water = unit(band(water / env[:, None] ** .7, 260, 1900)); water = .55 * water + .6 * unit(rev(water, HILL))
parts["water"] = water * db(uniform_filter1d(curve((0, -90), (14, -80), (20, -54), (31, -47), (35, -62), (60, -60), (63, -47), (70, -47), (75, -39), (82, -38)), 2 * SR, mode="nearest"))[:, None]

# ---- mix ---------------------------------------------------------------------------------------------------------------------------------
ends = (sm(0, 2.2, T) * (1 - sm(79.8, 81.95, T)))[:, None]
nature = sum(parts.values())


def lufs(path):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    return [float(re.search(k, r)[1]) for k in (r"I:\s+(-?[\d.]+)", r"Peak:\s+(-?[\d.]+)", r"LRA:\s+(-?[\d.]+)")]


def save(path, x): wavfile.write(path, SR, (np.clip(x, -1, 1) * (2 ** 31 - 1)).astype(np.int32))


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    save(out / "a.wav", harp_ * ends); save(out / "b.wav", nature * ends)
    a, b = lufs(out / "a.wav")[0], lufs(out / "b.wav")[0]
    h, n = harp_ * ends * db(-23.0 - a), nature * ends * db(-26.5 - b)               # the harp just in front of the wind, and both quiet
    mix = h + n; save(out / "mix.wav", mix); gain = db(-21. - lufs(out / "mix.wav")[0])
    pk = np.abs(resample_poly(mix * gain, 4, 1, axis=0)).max(1).reshape(N, 4).max(1); need = np.minimum(1, db(-2.) / np.maximum(pk, 1e-9))
    g = (uniform_filter1d(minimum_filter1d(need, int(.06 * SR)), int(.03 * SR)) * gain)[:, None]
    for k, x in {"mix": mix, "harp": h, "nature": n}.items(): save(out / f"{k}.wav", x * g)
    for k in "ab": (out / f"{k}.wav").unlink()
    print("mix %.1f LUFS, true peak %.1f dB, range %.1f LU; limiter at most %.1f dB" % (*lufs(out / "mix.wav"), 20 * np.log10((g / gain).min())))
    for a in range(0, 82, 6): print(a, "harp %.0f nature %.0f" % tuple(20 * np.log10(np.sqrt((x[a * SR:(a + 6) * SR] ** 2).mean()) * gain + 1e-9) for x in (h, n)), end=" | ")
    if len(sys.argv) > 2:
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out / "film.mp4")], check=True)
