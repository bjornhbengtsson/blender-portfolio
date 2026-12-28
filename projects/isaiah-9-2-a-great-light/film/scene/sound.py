"""Sound and music for Isaiah 9:2, all synthesised here: no recordings, nothing to license.
Timed to the beats in film.py (events.csv).   python sound.py OUT.wav [LAYERS_FOLDER]

  0.0  the deep        cave air, drips, a low open fifth
  3.2  out of the cleft the air opens: wind, the river far below
  4.3  thunder, far
  6.0  storm tears     thunder close; the music lifts (B flat), a single voice enters
  8.2  the rout        C; the light runs down the gorge
  9.1  dark surges back a minor dip, a low mutter
 11.9  upon them       D major; harp, birds, leaves
 15.0  stillness       the music thins to leaves, water and birds
"""
import sys, os, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000; SEC = 18.0; N = int(SEC * SR); T = np.arange(N) / SR; rs = np.random.RandomState(92)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)

def band(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x
def sm(a, b, t=T): u = np.clip((t - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def noise(n=N, ch=2): return rs.normal(size=(n, ch)) if ch > 1 else rs.normal(size=n)
def slow(rate, n=N):
    """A wandering 0..1 curve, for gusts and swells."""
    x = band(rs.normal(size=n + 2 * SR), None, rate)[2 * SR:]; return (x - x.min()) / (x.max() - x.min())
def pan(m, p): a = (p + 1) * np.pi / 4; return np.stack([m * np.cos(a), m * np.sin(a)], -1)
def unit(x): return x / (np.sqrt((x ** 2).mean()) + 1e-12)
def space(decay, lo, hi, n=None):
    n = int((n or decay * 3) * SR); ir = rs.normal(size=(n, 2)) * np.exp(-np.arange(n) / SR / (decay / 6.9))[:, None]
    ir[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]; ir = band(ir, lo, hi); return ir / np.sqrt((ir ** 2).sum(0))
def rev(x, ir, wet): return x * (1 - wet) + wet * np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], -1)
def put(bus, clip, t, g=1.0, p=None):
    c = (pan(clip, p) if clip.ndim == 1 else clip) * g; i = int(t * SR); n = min(len(c), N - i)
    if n > 0: bus[i:i + n] += c[:n]

CAVE, HALL, OPEN = space(1.9, 150, 5000), space(3.6, 120, 6500), space(1.1, 300, 4000)
mix = {}

# ---- the place ------------------------------------------------------------------------------------------------
inside = 1 - sm(2.8, 4.0)                                                         # 1 in the cleft, 0 once we are out
air = unit(band(noise(), 28, 110)) * .9 + sum(unit(band(noise(), f * .96, f * 1.04, 3)) * slow(.5)[:, None] * a for f, a in ((310, .5), (620, .35), (930, .18)))
mix["cave"] = rev(air * inside[:, None] * (.6 + .4 * slow(.3))[:, None], CAVE, .5) * .050
d = np.zeros((N, 2))
for t0, f0, p in ((.45, 1500, -.5), (1.15, 1900, .4), (1.7, 1300, -.1), (2.3, 1700, .6), (2.75, 1450, -.4)):
    t = np.arange(int(.09 * SR)) / SR; put(d, np.sin(2 * np.pi * np.cumsum(f0 * (1 + .5 * np.exp(-t / .012))) / SR) * np.exp(-t / .018), t0, rs.uniform(.6, 1), p)
mix["drips"] = rev(d, CAVE, .7) * inside[:, None] * .11

storm = sm(2.7, 3.9) * (1 - .6 * sm(8.5, 12.5))                                   # the gorge wind: comes up as we leave the cleft, eases as the light wins
mix["wind"] = unit(band(noise(), 70, 1100)) * ((.35 + .65 * slow(.45)) * storm)[:, None] * .042 \
    + unit(band(noise(), 500, 2600)) * (np.exp(-((T - 3.3) / .45) ** 2))[:, None] * .050          # the rush of air at the mouth
def thunder(dur, crack=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; e = np.minimum(t / .03, 1) * np.exp(-t / (dur / 3.2)) * (.45 + .55 * slow(5, n))
    x = unit(band(noise(n), 22, 130)) * e[:, None]
    if crack: x += unit(band(noise(n), 180, 2200)) * (np.exp(-t / .07) + .35 * np.exp(-((t - .22) / .05) ** 2))[:, None] * crack
    return x
th = np.zeros((N, 2))
put(th, thunder(3.2), 4.3, .55 * np.array([1, .7])); put(th, thunder(4.5, .5), 6.0, 1.0); put(th, thunder(2.6), 9.1, .5 * np.array([.7, 1]))
mix["thunder"] = rev(th, HALL, .35) * .16

near = .45 * sm(3.0, 4.6) + .55 * sm(11.0, 15.5)                                  # the river: far below, then the main thing left at the end
mix["river"] = unit(band(noise(), 350, 5200)) * ((.7 + .3 * slow(2.5)) * near)[:, None] * .024 + unit(band(noise(), 90, 420)) * near[:, None] * .012
mix["leaves"] = unit(band(noise(), 2600, 11000)) * (slow(.8) ** 2 * sm(10.4, 13.0))[:, None] * np.array([1, .55]) * .024

def phrase(base, notes):
    """A bulbul-like phrase: a few short liquid notes, each a little glide."""
    out = np.zeros(int(1.2 * SR)); t0 = 0.0
    for _ in range(notes):
        dur = rs.uniform(.07, .13); n = int(dur * SR); t = np.arange(n) / SR; a, b = base * rs.uniform(.8, 1.35, 2)
        f = a + (b - a) * (t / dur) ** rs.uniform(.6, 1.6) + 60 * np.sin(2 * np.pi * 38 * t); ph = 2 * np.pi * np.cumsum(f) / SR
        out[int(t0 * SR):int(t0 * SR) + n] += (np.sin(ph) + .22 * np.sin(2 * ph)) * np.sin(np.pi * t / dur) ** 1.3; t0 += dur + rs.uniform(.02, .07)
    return out
b = np.zeros((N, 2))
for t0, base, p, g in ((11.3, 2300, -.6, .7), (12.7, 2500, -.6, 1), (13.2, 2000, -.3, .7), (14.1, 2400, -.6, .9), (14.8, 1950, -.3, .8), (15.6, 2550, -.6, 1), (16.1, 2050, -.3, .7), (16.5, 2350, -.6, .6), (17.15, 2100, -.3, .6)):
    put(b, phrase(base, rs.randint(3, 6)), t0, g, p)
mix["birds"] = rev(b, OPEN, .3) * .042

# ---- the music ------------------------------------------------------------------------------------------------
def tone(m, t0, t1, att, rel, bright=6, det=.0035, vib=0.0):
    """One sustained string-like note: a few detuned voices, each a short stack of harmonics, left and right apart."""
    e = sm(t0, t0 + att) * (1 - sm(t1, t1 + rel)); out = np.zeros((N, 2))
    for c in (0, 1):
        for q in (-1, 0, 1):
            f = hz(m) * (1 + det * (q + (c - .5) * .6)) * (1 + vib * np.sin(2 * np.pi * 5.1 * T + q) * sm(t0 + .5, t0 + 1.4)); ph = 2 * np.pi * np.cumsum(f) / SR + rs.uniform(0, 6.28)
            out[:, c] += sum(np.sin(k * ph) / k ** 1.25 for k in range(1, bright + 1) if k * hz(m) < 9000)
    return out * e[:, None] / 3
def chord(notes, t0, t1, att=1.0, rel=1.6, bright=6, g=1.0): return sum(tone(m, t0, t1, att, rel, bright) * a for m, a in notes) * g

pad = chord(((38, 1), (45, .7), (50, .5)), 0.0, 6.0, 2.0, 1.4, 3, .9)                                    # D A D, dark and open
pad += chord(((53, .35),), 3.4, 6.0, 1.2, 1.2, 3)                                                       # F: the storm is minor
pad += chord(((34, 1), (46, .7), (53, .7), (58, .6), (62, .5)), 6.0, 8.2, .9, 1.4, 6)                   # B flat: the tear
pad += chord(((36, 1), (48, .7), (55, .7), (60, .6), (64, .55)), 8.2, 9.1, .8, 1.0, 7)                  # C: the rout
pad += chord(((33, 1), (45, .7), (52, .6), (57, .55), (60, .5)), 9.1, 10.2, .6, 1.0, 4, .8)             # A minor: the dark surges back
pad += chord(((36, 1), (43, .7), (55, .7), (60, .6), (64, .6), (67, .4)), 10.2, 11.9, .8, 1.2, 8)       # C again, rising
pad += chord(((38, 1), (45, .8), (50, .7), (57, .7), (62, .7), (66, .75), (69, .5), (74, .3)), 11.9, 16.2, .7, 2.8, 9, 1.15)   # D major: the light
swell = .25 + .30 * sm(5.6, 6.6) + .45 * sm(11.3, 12.6) - .35 * sm(15.2, 17.7)
mix["pad"] = rev(band(pad, 40, 7000), HALL, .5) * swell[:, None] * .046
mix["deep"] = pan(np.sin(2 * np.pi * hz(26) * T) * (sm(11.5, 12.6) * (1 - sm(13.5, 16.8)) * .8 + .25 * inside), 0) * .050     # low D under the arrival

def voice(m, t0, dur, g=1.0):
    """A plain wooden-flute voice: nearly a sine, a little breath, vibrato that comes in late."""
    n = int((dur + .5) * SR); t = np.arange(n) / SR; e = np.minimum(t / .11, 1) * (1 - sm(dur - .05, dur + .45, t))
    f = hz(m) * (1 + .006 * np.sin(2 * np.pi * 4.8 * t) * sm(.35, .9, t)) * (1 - .012 * np.exp(-t / .05)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + .28 * np.sin(2 * ph) + .10 * np.sin(3 * ph) + unit(band(rs.normal(size=n), hz(m) * .8, hz(m) * 2.5)) * .10
    return x * e * g
v = np.zeros((N, 2))
for t0, m, dur, g in ((6.3, 74, 1.45, .8), (7.8, 77, .45, .8), (8.3, 76, .95, .9), (9.3, 72, .9, .65), (10.3, 76, .65, .85), (11.0, 79, .85, 1.0),
                      (11.9, 78, 1.35, 1.0), (13.3, 81, 1.15, .9), (14.5, 78, .75, .75), (15.3, 74, 1.5, .6)):
    put(v, voice(m, t0, dur), t0, g, .12)
mix["voice"] = rev(v, HALL, .55) * .048

def pluck(m, dur=2.6):
    n = int(dur * SR); t = np.arange(n) / SR; ph = 2 * np.pi * hz(m) * t
    return sum(np.sin(k * ph * (1 + .0004 * k * k)) * np.exp(-t * (1.1 + .9 * k)) / k for k in range(1, 8)) * np.minimum(t / .003, 1)
h = np.zeros((N, 2))
for t0, m, g, p in ((11.9, 50, .9, -.3), (12.08, 57, .8, -.1), (12.26, 62, .9, .1), (12.44, 66, 1, .3), (12.62, 69, .8, .45), (12.95, 74, .7, .2),
                    (13.9, 66, .6, -.2), (14.1, 69, .6, .2), (15.0, 62, .6, -.2), (15.2, 69, .55, .25), (16.0, 62, .45, 0), (16.02, 50, .45, 0)):
    put(h, pluck(m), t0, g, p)
mix["harp"] = rev(h, HALL, .4) * .062

# ---- mix --------------------------------------------------------------------------------------------------------
out = sum(mix.values()); fade = np.minimum(1, T / .4) * (1 - sm(SEC - 1.5, SEC - .05)); out *= fade[:, None]
for k, x in mix.items(): print(f"{k:8s} rms {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12):6.1f} dB  peak {20 * np.log10(np.abs(x).max() + 1e-12):6.1f} dB")
out *= 10 ** (-19 / 20) / np.sqrt((out ** 2).mean()); out = np.tanh(out * 1.15) / 1.15; out *= min(1, .84 / np.abs(out).max())
print("rms by second:", " ".join(f"{20 * np.log10(np.sqrt((out[i * SR:(i + 1) * SR] ** 2).mean()) + 1e-9):.0f}" for i in range(int(SEC))), " peak", np.abs(out).max().round(2))
def save(path, x):
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
save(sys.argv[1], out)
if len(sys.argv) > 2:
    os.makedirs(sys.argv[2], exist_ok=True); g = .5 / max(np.abs(x).max() for x in mix.values())
    for k, x in mix.items(): save(f"{sys.argv[2]}/{k}.wav", x * fade[:, None] * g)
