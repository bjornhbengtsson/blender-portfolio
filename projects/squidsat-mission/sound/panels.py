"""Three different sounds for the solar panels swinging open in orbit (film 1:37.27 to 1:37.72). Each is 4 s, starting at film 96.9 s.

    python panels.py INSPO_DIR KIT_DIR OUT_DIR     -> OUT_DIR/panels_A.wav, panels_B.wav, panels_C.wav
A  unfold: air and a warm chord opening with the panels. Nothing hits anything.
B  ka-chunk: real recordings of a heavy slider and a heavy lock, slowed down so they are the size of the panels. Dry.
C  power: no mechanism at all. The panels open and the current comes on: hum, fizz and a power-up tone.
"""
import sys, os, numpy as np, soundfile as sf
from scipy import signal
INSPO, KITD, OUTD = sys.argv[1:4]; sys.path.insert(0, os.path.join(INSPO, "audio"))
import build as B
SR = B.SR; B.N = int(4.0 * SR); rng = np.random.default_rng(7); R = 50; SW, ST = 0.37, 0.82; t = np.arange(B.N) / SR
def kit(name, rate=1.0):
    x, sr = sf.read(os.path.join(KITD, name + ".wav")); x = x.mean(1) if x.ndim > 1 else x
    return signal.resample_poly(x, int(round(SR / rate)), sr)
def out(name, b, pk):
    b = b.astype(np.float64); b *= pk / np.abs(b).max(); b *= np.clip((4.0 - t) / 0.3, 0, 1)[:, None]; sf.write(os.path.join(OUTD, name), b, SR, subtype="PCM_24")

a = B.buf()                                                                             # A: unfold
n = int((ST - SW + 0.5) * SR); u = np.arange(n) / SR; e = np.clip(u / (ST - SW), 0, 1) ** 1.5 * np.exp(-np.clip(u - (ST - SW), 0, None) / 0.16)
B.add(a, B.filt(rng.standard_normal((n, 2)), 'band', [300, 2400], 1) * e[:, None], SW, .22)
B.add(a, B.pad(rng, [R, R + 7, R + 12, R + 16], 2.6, fc=1300, a=.5, r=1.6), SW + .1, .30); B.add(a, B.air(rng, [R + 24, R + 31], 2.6, a=.5, r=1.6), SW + .1, .10)
out("panels_A.wav", a, 0.20)

b = B.buf()                                                                             # B: ka-chunk
lo = lambda x: B.filt(x, 'low', 4200)
B.add(b, lo(kit("mechanical-slider-heavy", 0.7)), SW - .05, .25)
for i, (dt, p) in enumerate(((0.0, -.5), (0.035, .5))): B.add(b, lo(kit("mechanical-lock-heavy", 0.6)), ST - 0.2 + dt, .8, p)
B.add(b, lo(kit("mechanical-latch-heavy", 0.55)), ST + .02, .5)
out("panels_B.wav", B.filt(b.astype(float), 'high', 110), 0.30)
# the one Bjorn chose: A, with the mechanism of B far underneath (about 9 dB under the air and chord)
m = B.filt(b.astype(float), 'high', 110); a2 = a.astype(np.float64) * (0.20 / np.abs(a).max()) + m * (0.07 / np.abs(m).max())
sf.write(os.path.join(OUTD, "panels_chosen.wav"), a2 * np.clip((4.0 - t) / 0.3, 0, 1)[:, None], SR, subtype="PCM_24")

c = B.buf()                                                                             # C: power
n = int(2.6 * SR); u = np.arange(n) / SR; f0 = 146.83; env = np.clip(u / 0.45, 0, 1) * np.exp(-np.clip(u - 1.2, 0, None) / 0.5)
hum = sum(np.sin(2 * np.pi * f0 * h * u + rng.uniform(0, 6.28)) / h ** 1.1 for h in (1, 2, 3, 4, 6, 8))
fizz = B.filt(B.filt(rng.standard_normal(n), 'band', [2600, 8000], 1) * (np.sin(2 * np.pi * f0 / 2 * u) > 0), 'low', 5200)
B.add(c, (0.055 * hum + 0.045 * fizz) * env, ST - .1, 1.0); B.add(c, kit("digital-power-up"), ST - .05, .05)
out("panels_C.wav", c, 0.20)
print("ok")
