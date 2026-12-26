"""Nature sound, no music, timed from motion.py so wind, robe, steps and grazing land with the picture.
python 4_sound.py SOUNDS_FOLDER LAYERS_FOLDER OUT.wav"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample
from motion import *
S, L, OUT = sys.argv[1:4]; SR = 48000; N = int(SECONDS * SR); T = np.arange(N) / SR; rs = np.random.RandomState(23)
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{S}/{f}.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
def band(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x
unit = lambda x: x / (np.sqrt((x ** 2).mean()) + 1e-9)
cut = lambda x, at: x[int(at * SR):int(at * SR) + N].copy()
def pan(m, p): a = (p + 1) * np.pi / 4; return np.stack([m * np.cos(a), m * np.sin(a)], -1)
def swell(x): return np.stack([gust(T, x - .7), gust(T, x + .7)], -1)
ir = rs.normal(size=(int(.9 * SR), 2)) * np.exp(-np.arange(int(.9 * SR)) / SR / .22)[:, None]; ir = band(ir, 300, 3500); ir /= np.sqrt((ir ** 2).sum(0))
def far(x, wet): return x * (1 - wet) + wet * np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], -1)      # open hillside, faint
mix = {}
mix["wind"] = unit(band(cut(load("nature/wind"), 12), 70, 900)) * swell(0) ** 1.5 * .040
mix["grass"] = unit(band(cut(load("nature/wind-in-trees"), 14), 1100, 9000)) * swell(0) ** 2.2 * .026
mix["birds"] = far(unit(band(cut(load("animals/birds"), float(sys.argv[4]) if len(sys.argv) > 4 else 28), 1200)) * .020, .45)
mix["flock"] = far(unit(band(cut(load("animals/sheep"), float(sys.argv[5]) if len(sys.argv) > 5 else 4), 160, 3600)) * .013, .45)
leaves = load("nature/walk-on-leaves").mean(1); e = np.sqrt(np.convolve(leaves ** 2, np.ones(2400) / 2400, "same")); hits = [i for i in range(SR, len(leaves) - SR, 480) if e[i] == e[max(i - 9600, 0):i + 9600].max() and e[i] > np.percentile(e, 80)]
def add(bus, clip, t, p, g): 
    i = int(t * SR); c = pan(clip * g, p); 
    if i < 0: c = c[-i:]; i = 0
    n = min(len(c), N - i); bus[i:i + n] += c[:n] if n > 0 else 0
def grain(sec, rate=1.0, att=.02):
    i = hits[rs.randint(len(hits))]; n = int(sec * SR * rate); g = leaves[i - n // 3:i - n // 3 + n]; g = resample(g, int(sec * SR)); w = np.minimum(1, np.arange(len(g)) / SR / att) * np.exp(-np.maximum(0, np.arange(len(g)) / SR - sec * .35) / (sec * .22)); return unit(g * w)
# soft steps in grass, when each foot comes down
st = np.zeros((N, 2)); ph = stride(T)[1]
for k in range(1, int(ph[-1] / np.pi) + 1): add(st, band(grain(.42), 140, 2600), T[np.searchsorted(ph, k * np.pi)] - .10, -.5, .030 * rs.uniform(.85, 1.1))
mix["steps"] = st
# grazing: small pulls and tears of grass, from the ram and the ewe on the right; hooves shuffling further back
gz = np.zeros((N, 2))
for t0, p, g in ((.7, .35, 1), (1.35, .35, .8), (2.0, .85, .5), (3.2, .35, 1), (3.75, .35, .85), (4.3, .35, .7), (4.9, .85, .5), (5.8, .35, 1), (6.35, .35, .8)):
    for j in range(2): add(gz, band(grain(.16, 1.5, .006), 900, 7000), t0 + j * .13 + rs.uniform(0, .04), p, .026 * g * (1, .6)[j])
for t0 in np.arange(.4, 6.6, .83): add(gz, band(grain(.5, .7), 90, 1300), t0 + rs.uniform(-.2, .2), rs.uniform(-.1, .8), .011)
mix["grazing"] = gz
# the robe: soft cloth rustle that follows how fast the simulated cloth is really moving
R = np.load(f"{L}/robe.npz"); v = np.linalg.norm(np.diff(R["move"], axis=0), axis=2); v = np.sort(v, 1)[:, -len(R["px"]) // 4:].mean(1); v = np.interp(T, (np.arange(len(v)) + .5) / 24, np.convolve(v, np.ones(3) / 3, "same")); v = v / np.percentile(v, 95)
n = rs.normal(size=N); crackle = band(np.abs(band(rs.normal(size=N), None, 28)) ** 2, None, 40); crackle /= crackle.mean()
mix["robe"] = pan(unit(band(n, 350, 2400)) * np.clip(v, 0, 1.3) ** 1.6 * (.35 + .65 * np.clip(crackle, 0, 3)) * .013, -.5)
out = sum(mix.values()); fade = np.minimum(1, T / .35) * np.minimum(1, (SECONDS - T) / .7); out *= (np.sin(fade * np.pi / 2) ** 2)[:, None]
for k, b in mix.items(): print(f"{k:8s} rms {20 * np.log10(np.sqrt((b ** 2).mean())):6.1f} dB  peak {20 * np.log10(np.abs(b).max()):6.1f} dB")
g = 10 ** (-23.5 / 20) / np.sqrt((out ** 2).mean()); out *= min(g, .7 / np.abs(out).max()); print("peak", np.abs(out).max().round(2))
import wave; w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes()); w.close()
