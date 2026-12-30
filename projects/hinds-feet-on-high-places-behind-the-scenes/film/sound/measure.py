"""Checks a build: python measure.py OUT_FOLDER. Every stem's level by scene (dB above 200 Hz, what a phone plays), and whether the cues land."""
import sys
from pathlib import Path
from players import *

out = Path(sys.argv[1]); s = np.load(out / "stems.npz"); st = {k: s[k].astype(float) for k in s.files}
SC = [("foot", 2.5, 7), ("steps", 7, 10), ("canvas", 10.5, 18), ("wakes", 18, 24), ("shape", 26, 30), ("rock", 32.5, 36), ("trees", 36, 41), ("shrubs", 41, 47), ("grass", 48, 51), ("red", 51, 54), ("blue", 54.5, 57.5), ("seeds", 58, 61), ("meadow", 61.3, 63), ("deer", 65, 71.9), ("stands", 71.9, 74), ("home", 74.5, 79), ("verse", 79.5, 83), ("end", 84.5, 86)]
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
st["MIX"] = sum(st.values())
print("above 200 Hz".ljust(12) + "".join(n.rjust(8) for n, *_ in SC))
for k, x in st.items():
    y = band(x, 200); print(k.ljust(12) + "".join(f"{rms(y[int(a * SR):int(b * SR)]):8.0f}" for _, a, b in SC))
print("MIX full".ljust(12) + "".join(f"{rms(st['MIX'][int(a * SR):int(b * SR)]):8.0f}" for _, a, b in SC))
print("left-right".ljust(12) + "".join(f"{rms(st['MIX'][int(a * SR):int(b * SR), 0]) - rms(st['MIX'][int(a * SR):int(b * SR), 1]):8.1f}" for _, a, b in SC))
mono = st["MIX"].mean(1); print("mono loses", round(rms(st["MIX"]) - rms(mono), 1), "dB; DC", np.abs(st["MIX"].mean(0)).max().round(5), "; last sample", np.abs(st["MIX"][-1]).max().round(6))
h = np.abs(st["hooves"]).max(1)
import csv
for r in csv.DictReader(open(Path(__file__).with_name("hooves.csv"))):
    t = float(r["seconds"]); w = h[int((t - .06) * SR):int((t + .12) * SR)]; print(f"{t:.2f}:{(np.argmax(w) / SR - .06) * 1000:+.0f}ms/{20 * np.log10(w.max() + 1e-9):.0f}", end="  ")
print("\nstrongest pitches by scene (cents off the nearest note)")
for n, a, b in SC[1:]:
    x = sum(st[k] for k in st if k not in ("MIX", "air", "leaves", "trees", "birds", "hooves", "making")).mean(1)[int(a * SR):int(b * SR)]; m = np.abs(np.fft.rfft(x * np.hanning(len(x)), 2 ** 19)); f = np.fft.rfftfreq(2 ** 19, 1 / SR); got = []
    for _ in range(9):
        i = int(np.argmax(m * (f > 50) * (f < 1500))); q = 69 + 12 * np.log2(f[i] / 440); k = round(q); got.append(f"{'C C# D D# E F F# G G# A A# B'.split()[k % 12]}{k // 12 - 1}{(q - k) * 100:+.0f}"); m[(f > f[i] * .965) & (f < f[i] * 1.036)] = 0
    print(n.ljust(8), " ".join(got))
