"""Sound for Paths of Righteousness: nature only, no music (Bjorn, 30 December 2026).

    python nature.py OUT_FOLDER [PICTURE.mp4]      mix.wav, a file per part and, with a picture, film.mp4

   0.0  the low place    close, muffled air. The fog sits on everything
   4.45 light            a shiver, and wings open like paper
   6.75 he lifts         soft wingbeats at the picture's own 8.5 a second, going away up the trail
   7-11 restored         the air clears from the top down as we rise; a far chickadee
  12.6  the painting     the chickadee of Hinds' Feet, nearer: the same hills
  16.0  he leads me      steps on dirt and gravel, each on the frame the foot lands (steps.csv, from the walk itself)
  23.6  the fir          its branches pass close on the right
  25-29 over the crest   the bank falls away and the whole valley's wind opens
  26.8  the buck         one soft step in the brush, far left
  29.6  the verse        the wind settles; one last bird

The outdoors recipe comes from projects/deer-at-first-light/film/sound/score.py. New here: the wind, leaves, gravel and
steps are recordings (studio/sound-kit/nature), where that film made them from noise.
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
gust = .55 + .45 * np.sin(.55 * T + .6)                                   # the gust that moves the plants in film.py
wind = rec("139337-wind.ogg", 2)[:N + SR]
f, tt, Z = stft(wind.T, SR, nperseg=4096, noverlap=3072)
clear = np.interp(tt, [0, 4.2, 6, 11, 15, 25, 28.5, 32], [0, 0, .22, .72, .80, .80, 1, .92])     # how much of the top gets through
cut = 420 * (9000 / 420) ** clear
tilt = 1 / (1 + (f[:, None] / cut[None]) ** 2) * (f[:, None] ** 2 / (f[:, None] ** 2 + 130 ** 2))          # the rumble on the microphone goes
_, wind = istft(Z * tilt, SR, nperseg=4096, noverlap=3072)
wind = wind.T[:N]
env = np.sqrt(uniform_filter1d((wind ** 2).mean(1), SR // 2) + 1e-14)
wind = wind / env[:, None] ** .85; wind = unit(wind)                              # its own swells mostly give way to the picture's
mid, side = wind.mean(1), (wind[:, 0] - wind[:, 1]) / 2
wide = curve((0, .25), (4, .3), (11, .75), (25, .85), (28, 1.5), (32, 1.4))
wind = np.stack([mid + side * wide, mid - side * wide], -1)
level = curve((0, -38), (4, -37), (6.5, -39), (9, -33), (12.5, -28.5), (15.5, -33), (24.0, -32.5), (27.6, -22.5), (29.5, -26), (32, -28))
parts = {"wind": wind * (db(level) * (.62 + .50 * gust))[:, None]}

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
bed = band(bed, 700, 7500)
parts["leaves"] = unit(bed) * db(curve((0, -52), (5, -47), (9, -42), (12, -38), (16, -41), (22, -39), (25, -38), (27.5, -39), (32, -43)))[:, None]

fir = np.zeros((N, 2))                                                        # the low firs and the leaning tree, close on the right
for t in np.sort(np.concatenate([rs.normal(23.7, .55, 34), rs.normal(20.4, .5, 9)])):
    put(fir, pan(band(rustle(rs.uniform(.25, .6), rs.uniform(.62, .85)), 500, 5000) * rs.uniform(.4, 1), float(np.clip(.62 + (t - 23.7) * .22, .35, .95))), t - .2)
parts["fir"] = (fir + .3 * rev(fir, NEAR)) * db(-41)

# ---- the butterfly ---------------------------------------------------------------------------------------------------------------
wings = np.zeros((N, 2))
for k in range(9): put(wings, pan(band(rustle(.05, 1.3), 1800, 9000), -.15) * db(-41 - .5 * abs(k - 4)), 4.33 + k / 28)          # shivering, to warm up
put(wings, pan(band(rustle(1.0, .8), 1500, 8000), -.12) * db(-44), 4.75); put(wings, pan(band(rustle(.7, .8), 1500, 8000), -.12) * db(-46), 6.05)
LEAVE, BEAT = 6.75, 8.5
for k in range(26):
    t = LEAVE + (k + .55) / BEAT                                                # each downstroke
    away = (t - LEAVE) / 3.0; g = -27 - 33 * away ** .8
    n = int(.085 * SR); u = np.arange(n) / SR
    puff = unit(band(rs.normal(size=n + 2000), 110, 520)[2000:]) * np.sin(np.pi * u / .085) ** 1.5               # air pushed down
    dry = band(rustle(.062, 1.1), 1400, 7000 - 4500 * min(away, 1)); m = min(n, len(dry)); puff[:m] = puff[:m] * .75 + dry[:m] * .50
    put(wings, pan(puff * rs.uniform(.8, 1.1) * db(g), -.15 + .28 * away), t - .03)
parts["wings"] = wings + .18 * rev(wings, HILL)

# ---- steps: heel, then the roll onto the toe, dirt under both and a little gravel ----------------------------------------------------
walk = rec("kenney-walking.ogg")
env = uniform_filter1d(np.abs(walk), int(.02 * SR)); hot = env > .12 * env.max()
on = np.flatnonzero(np.diff(hot.astype(int)) == 1); on = [i for j, i in enumerate(on) if j == 0 or i - on[j - 1] > .3 * SR]
SOLE = [fade(walk[max(i - 300, 0):i + int(.26 * SR)], .002, .12) for i in on if i + int(.26 * SR) < len(walk)]
SOLE = [x / np.abs(x).max() for x in SOLE]
GRIT = [fade(rec(f"179341-gravel-{k}.ogg"), .003, .08) for k in range(1, 6)]
GRIT = [x / np.abs(x).max() for x in GRIT]
STEPS = [(float(r["seconds"]), r["foot"], float(r["pace"])) for r in csv.DictReader(open(Path(__file__).with_name("steps.csv")))]
STEPS = [(16.10, "left", .35)] + STEPS + [(27.25, "left", .18)]                      # weight shifting to set off; the other foot coming to rest
feet = np.zeros((N, 2)); last = -1
for j, (t, foot, pace) in enumerate(STEPS):
    k = rs.choice([i for i in range(len(SOLE)) if i != last]); last = k
    side = -.13 if foot == "left" else .13; hard = db(-9 * (1 - pace)) * rs.uniform(.86, 1.12)
    x = np.zeros(int(.75 * SR))

    def lay(y, when, g):
        i = int(when * SR); m = min(len(y), len(x) - i); x[i:i + m] += y[:m] * g
    lay(band(at(SOLE[k], rs.uniform(.70, .78)), 70, 1500), 0, .95)                            # the heel into packed earth: low and soft
    lay(band(at(GRIT[rs.randint(5)], rs.uniform(.62, .82)), 350, 5200), .006, .20 * rs.uniform(.7, 1.3))
    roll = .15 + .05 * (1 - pace)
    lay(band(at(GRIT[rs.randint(5)], rs.uniform(.55, .72)), 300, 4200), roll, .15 * rs.uniform(.6, 1.4))
    lay(band(at(SOLE[(k + 3) % len(SOLE)], .85), 110, 1600), roll - .01, .24)
    if rs.uniform() < .45: lay(band(rustle(.30, .8), 900, 6000), rs.uniform(.02, .16), .035)                  # a leaf under the foot now and then
    put(feet, pan(x * hard, side), t - .012)
steps = feet + .20 * rev(feet, NEAR) + .07 * rev(feet, HILL)
parts["steps"] = steps * db(-14.5)

# ---- others in the fog ---------------------------------------------------------------------------------------------------------------
def chickadee(level, p, far):
    """Fee-bee-bee, as in Hinds' Feet on High Places: three plain whistles, each on one steady note."""
    out = np.zeros(int(1.2 * SR)); t0 = 0
    for fr, d in ((hz(105), .30), (hz(102), .20), (hz(102), .22)):
        n = int(d * SR); t = np.arange(n) / SR; e = np.minimum(np.minimum(t / .025, 1), np.maximum(d - t, 0) / .05); i = int(t0 * SR)
        out[i:i + n] += (np.sin(2 * np.pi * fr * t) + .03 * np.sin(4 * np.pi * fr * t)) * e * (.85 + .15 * np.sin(np.pi * t / d)); t0 += d + .035
    x = np.concatenate([pan(out, p), np.zeros((int(2.0 * SR), 2))]); return (x * (1 - far) + rev(x, HILL) * far * 1.3) * db(level)


birds = np.zeros((N, 2))
for t, g, p, far in ((8.7, -42, .7, .9), (12.55, -31, .55, .6), (14.5, -42, -.75, .9), (21.7, -41, -.7, .9), (30.0, -34, .65, .8)): put(birds, chickadee(g, p, far), t)
parts["birds"] = birds
buck = np.zeros((N, 2))
for t, g in ((26.72, 0), (26.98, -5)): put(buck, pan(band(rustle(.30, .6), 350, 2600), -.62) * db(g), t)
parts["buck"] = (buck * .5 + rev(buck, HILL) * .9) * db(-30)

# ---- mix -------------------------------------------------------------------------------------------------------------------------------
ends = (sm(0, 1.6, T) * (1 - sm(30.6, 31.95, T)))[:, None]
mix = sum(parts.values()) * ends


def lufs(path):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    return [float(re.search(k, r)[1]) for k in (r"I:\s+(-?[\d.]+)", r"Peak:\s+(-?[\d.]+)", r"LRA:\s+(-?[\d.]+)")]


def save(path, x): wavfile.write(path, SR, (np.clip(x, -1, 1) * (2 ** 31 - 1)).astype(np.int32))


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    save(out / "raw.wav", mix); gain = db(-20.0 - lufs(out / "raw.wav")[0]); (out / "raw.wav").unlink()
    pk = np.abs(resample_poly(mix * gain, 4, 1, axis=0)).max(1).reshape(N, 4).max(1); need = np.minimum(1, db(-2.) / np.maximum(pk, 1e-9))
    g = uniform_filter1d(minimum_filter1d(need, int(.06 * SR)), int(.03 * SR)) * gain
    save(out / "mix.wav", mix * g[:, None])
    for k, x in parts.items(): save(out / f"{k}.wav", x * ends * g[:, None])
    print("gain %.1f dB; mix %.1f LUFS, true peak %.1f dB, range %.1f LU; limiter at most %.1f dB" % (20 * np.log10(gain), *lufs(out / "mix.wav"), 20 * np.log10((g / gain).min())), "soles", len(SOLE))
    if len(sys.argv) > 2:
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out / "film.mp4")], check=True)
