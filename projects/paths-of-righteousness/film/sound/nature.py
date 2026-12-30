"""Sound for Paths of Righteousness: nature only, no music (Bjorn, 30 December 2026).

    python nature.py OUT_FOLDER [PICTURE.mp4]      mix.wav, a file per part and, with a picture, film.mp4

   0.0  the low place    close, muffled air. The fog sits on everything
   4.45 light            a shiver, and wings open like paper
   6.75 he lifts         a papery flutter at the picture's own 8.5 beats a second, soon gone up the trail
   7-11 restored         the air clears from the top down as we rise
  12.6  the painting     the leaves stir on both banks
  16.0  he leads me      soft steps in damp soil, each on the frame the foot lands (steps.csv, from the walk itself)
  23.6  the fir          its branches pass close on the right
  25-29 over the crest   the bank falls away and the whole valley opens, gently
  26.8  the buck         one soft step in the brush, far left
  29.6  the verse        the wind settles; a stream far below, the still waters of the verse before

The outdoors recipe comes from projects/deer-at-first-light/film/sound/score.py. New here: the wind, leaves, gravel and
steps are recordings (studio/sound-kit/nature), where that film made them from noise. No birds: Bjorn did not like the whistled chickadee here.
"""
import csv, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly, stft, istft
from players import *

KIT = STUDIO / "sound-kit" / "nature"
FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
T = np.arange(N) / SR


def rec(name, ch=1):
    raw = subprocess.run([FF, "-v", "error", "-i", str(KIT / name), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    return x.reshape(-1, ch) if ch > 1 else x


def at(x, speed): return resample_poly(x, 1000, int(round(1000 * speed)), axis=0)        # lower speed: slower and deeper


def fade(x, a=.004, b=.03):
    n = len(x); t = np.arange(n) / SR; e = sm(0, a, t) * (1 - sm(n / SR - b, n / SR, t)); return x * (e if x.ndim == 1 else e[:, None])


HILL, NEAR = space(1.5, 250, 5000, .045, 9), space(.35, 300, 7000, .006, 3)
curve = lambda *k: np.interp(T, [a for a, _ in k], [b for _, b in k])  # noqa: E731

# ---- the air: one recording of wind, heard through fog, then clear, then wide ------------------------------------------------
gust = .72 + .28 * np.sin(.55 * T + .6)                                   # the gust that moves the plants in film.py, at rest
wind = rec("139337-wind.ogg", 2)[:N + SR]
f, tt, Z = stft(wind.T, SR, nperseg=4096, noverlap=3072)
clear = np.interp(tt, [0, 4.2, 6, 11, 15, 25, 28.5, 32], [0, 0, .22, .72, .80, .80, 1, .92])     # how much of the top gets through
cut = 420 * (3200 / 420) ** clear                                             # never bright: hiss is what keeps wind from sounding peaceful
tilt = 1 / (1 + (f[:, None] / cut[None]) ** 2) * (f[:, None] ** 2 / (f[:, None] ** 2 + 130 ** 2))          # the rumble on the microphone goes
_, wind = istft(Z * tilt, SR, nperseg=4096, noverlap=3072)
wind = wind.T[:N]
env = np.sqrt(uniform_filter1d((wind ** 2).mean(1), int(.8 * SR)) + 1e-14)
wind = wind / env[:, None] ** .95; wind = unit(wind)                              # its own swells mostly give way to the picture's
mid, side = wind.mean(1), (wind[:, 0] - wind[:, 1]) / 2
wide = curve((0, .25), (4, .3), (11, .75), (25, .85), (28, 1.5), (32, 1.4))
wind = np.stack([mid + side * wide, mid - side * wide], -1)
level = curve((0, -36), (4, -36), (7, -37), (12.5, -32), (16, -33.5), (23, -33), (28, -27.5), (32, -29.5))
parts = {"wind": wind * (db(uniform_filter1d(level, 3 * SR, mode='nearest')) * (.70 + .30 * gust))[:, None]}

# ---- leaves: recorded rustles laid over one another, as thick as the gust -------------------------------------------------------
LEAF = [unit(band(rec(f"362253-leaves-{k}.ogg"), 500)) for k in (1, 2)]


def rustle(seconds, speed=1.):
    """A piece of a recorded rustle with soft ends."""
    x = LEAF[rs.randint(2)]; n = int(seconds * speed * SR); i = rs.randint(0, max(len(x) - n - 9000, 1)); y = at(x[i:i + n], speed)
    return y * np.sin(np.pi * np.linspace(0, 1, len(y))) ** 1.2


bed = np.zeros((N, 2)); t = 0.
while t < SEC:                                                                 # both banks, many small stirrings
    g = gust[min(int(t * SR), N - 1)]
    put(bed, pan(rustle(rs.uniform(.5, 1.0), rs.uniform(.72, 1.0)) * rs.uniform(.3, 1.) * g ** 1.1, rs.uniform(-.95, .95)), t); t += rs.exponential(.13)
bed = band(bed, 600, 3800)
parts["leaves"] = unit(bed) * db(uniform_filter1d(curve((0, -56), (6, -52), (12, -44), (16, -46), (22, -45), (27, -46), (32, -50)), 2 * SR, mode='nearest'))[:, None]

fir = np.zeros((N, 2))                                                        # the low firs and the leaning tree, close on the right
for t in np.sort(np.concatenate([rs.normal(23.7, .55, 34), rs.normal(20.4, .5, 9)])):
    put(fir, pan(band(rustle(rs.uniform(.4, .8), rs.uniform(.5, .7)), 400, 3000) * rs.uniform(.4, 1), float(np.clip(.62 + (t - 23.7) * .22, .35, .95))), t - .2)
parts["fir"] = (fir + .3 * rev(fir, NEAR)) * db(-45)

# ---- the butterfly ---------------------------------------------------------------------------------------------------------------
wings = np.zeros((N, 2))
for k in range(9): put(wings, pan(band(rustle(.05, 1.3), 1800, 9000), -.15) * db(-46 - .5 * abs(k - 4)), 4.33 + k / 28)          # shivering, to warm up
put(wings, pan(band(rustle(1.0, .8), 1500, 8000), -.12) * db(-48), 4.75); put(wings, pan(band(rustle(.7, .8), 1500, 8000), -.12) * db(-50), 6.05)
LEAVE, BEAT = 6.75, 8.5
for k in range(17):
    # A butterfly moves next to no air: any low puff turns it into a bird. Only the scales are heard, brushing at the top of the
    # stroke and, fainter, at the bottom: dry, high, each one blurring into the next, never two alike.
    away = k / 17
    for half, g in ((.05, 0), (.55, -7)):
        t = LEAVE + (k + half + rs.normal(0, .035)) / BEAT
        touch = band(rustle(rs.uniform(.040, .062), rs.uniform(.85, 1.1)), 2000, 6500 - 3000 * away); touch = touch / (np.abs(touch).max() + 1e-9)
        put(wings, pan(touch * db(-34.5 + g + rs.uniform(-5, 1) - 26 * away), -.15 + .28 * away), t)
parts["wings"] = wings

# ---- steps: soft, damp soil giving way. Nothing hard and no echo: fog and earth take both (Bjorn, 30 December 2026) ----------------------
GRIT = [rec(f"179341-gravel-{k}.ogg") for k in range(1, 6)]
STEPS = [(float(r["seconds"]), r["foot"], float(r["pace"])) for r in csv.DictReader(open(Path(__file__).with_name("steps.csv")))]
STEPS = [(16.10, "left", .35)] + STEPS + [(27.25, "left", .18)]                      # weight shifting to set off; the other foot coming to rest


def swell(n, peak, tail):
    """Pressure of a foot: comes on over peak seconds, never as a click, then lets go."""
    t = np.arange(n) / SR; return sm(0, peak, t) * np.exp(-np.maximum(t - peak, 0) / tail) * (1 - sm(.55 * n / SR, n / SR, t))


def soil(seconds, speed, lo, hi):
    """Recorded leaves slowed until they are crumbling earth."""
    n = int(seconds * SR); x = LEAF[rs.randint(2)]; need = int(n * speed) + 400; i = rs.randint(0, max(len(x) - need, 1))
    y = band(band(at(x[i:i + need], speed), lo, hi), None, hi); y = np.pad(y, (0, max(n - len(y), 0)))[:n]; return unit(y)


feet = np.zeros((N, 2))
for t, foot, pace in STEPS:
    n = int(.62 * SR); x = np.zeros(n); hard = db(-8 * (1 - pace)) * rs.uniform(.85, 1.12)

    def lay(y, when, g):
        i = int(when * SR); m = min(len(y), n - i); x[i:i + m] += y[:m] * g
    m = int(.30 * SR)
    lay(unit(band(rs.normal(size=m + 9600), 48, 125)[9600:]) * swell(m, .046, .055), 0, .80 * rs.uniform(.85, 1.1))          # weight going into the ground
    lay(soil(.30, rs.uniform(.30, .40), 100, 340) * swell(m, .055, .055), .0, .62)                                      # the heel sinking
    lay(soil(.34, rs.uniform(.34, .46), 110, 420) * swell(int(.34 * SR), .085, .055), .125 + .04 * (1 - pace), .36)         # the roll to the toe
    lay(soil(.30, rs.uniform(.55, .70), 420, 1300) * swell(m, .050, .050), .03, .045 * rs.uniform(.5, 1.3))                 # crumbs
    x = band(x, 45, 850); x = x / np.sqrt(uniform_filter1d(x ** 2, int(.05 * SR)).max())                       # every step equally gentle
    put(feet, pan(x * hard, -.10 if foot == "left" else .10), t - .034)
parts["steps"] = feet * db(-34)

# ---- others in the fog ---------------------------------------------------------------------------------------------------------------
buck = np.zeros((N, 2))
for t, g in ((26.72, 0), (26.98, -5)): put(buck, pan(band(rustle(.30, .6), 350, 2600), -.62) * db(g), t)
parts["buck"] = (buck * .5 + rev(buck, HILL) * .9) * db(-35)

# ---- still waters: a small stream far down in the valley. Psalm 23:2 comes just before the verse of this film ---------------------------
water = rec("155940-water.ogg", 2)[:N]; water = np.pad(water, ((0, N - len(water)), (0, 0)))
env = np.sqrt(uniform_filter1d((water ** 2).mean(1), SR) + 1e-14)
water = unit(band(water / env[:, None] ** .7, 260, 1900)); water = .55 * water + .6 * unit(rev(water, HILL))
parts["water"] = water * db(uniform_filter1d(curve((0, -90), (9, -70), (13, -51), (22, -47), (27, -37.5), (32, -36.5)), 2 * SR, mode="nearest"))[:, None]

# ---- mix -------------------------------------------------------------------------------------------------------------------------------
ends = (sm(0, 2.6, T) * (1 - sm(29.6, 31.95, T)))[:, None]
mix = sum(parts.values()) * ends


def lufs(path):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    return [float(re.search(k, r)[1]) for k in (r"I:\s+(-?[\d.]+)", r"Peak:\s+(-?[\d.]+)", r"LRA:\s+(-?[\d.]+)")]


def save(path, x): wavfile.write(path, SR, (np.clip(x, -1, 1) * (2 ** 31 - 1)).astype(np.int32))


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    save(out / "raw.wav", mix); gain = db(-21.5 - lufs(out / "raw.wav")[0]); (out / "raw.wav").unlink()
    pk = np.abs(resample_poly(mix * gain, 4, 1, axis=0)).max(1).reshape(N, 4).max(1); need = np.minimum(1, db(-2.) / np.maximum(pk, 1e-9))
    g = uniform_filter1d(minimum_filter1d(need, int(.06 * SR)), int(.03 * SR)) * gain
    save(out / "mix.wav", mix * g[:, None])
    for k, x in parts.items(): save(out / f"{k}.wav", x * ends * g[:, None])
    print("gain %.1f dB; mix %.1f LUFS, true peak %.1f dB, range %.1f LU; limiter at most %.1f dB" % (20 * np.log10(gain), *lufs(out / "mix.wav"), 20 * np.log10((g / gain).min())))
    if len(sys.argv) > 2:
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out / "film.mp4")], check=True)
