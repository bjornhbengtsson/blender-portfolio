"""Checks a build: python measure.py OUT_FOLDER. Every stem's level by scene (dB above 200 Hz, what a phone plays), and whether the cues land."""
import sys
from pathlib import Path
from players import *

out = Path(sys.argv[1]); s = np.load(out / "stems.npz"); st = {k: s[k].astype(float) for k in s.files}
SC = [("dark", 0, .9), ("foot", .92, 3), ("climb1", 3, 6.1), ("climb2", 6.1, 9.1), ("high", 9.16, 10.2), ("hush", 10.2, 11.9), ("eyes", 11.9, 13), ("bloom1", 13, 14.5), ("bloom2", 14.5, 16.3), ("verse", 16.3, 17.7), ("amen", 17.7, 19.2), ("end", 19.2, 20)]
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
    x = sum(st[k] for k in st if k not in ("MIX", "air", "leaves", "trees", "birds", "hooves")).mean(1)[int(a * SR):int(b * SR)]; m = np.abs(np.fft.rfft(x * np.hanning(len(x)), 2 ** 19)); f = np.fft.rfftfreq(2 ** 19, 1 / SR); got = []
    for _ in range(9):
        i = int(np.argmax(m * (f > 50) * (f < 1500))); q = 69 + 12 * np.log2(f[i] / 440); k = round(q); got.append(f"{'C C# D D# E F F# G G# A A# B'.split()[k % 12]}{k // 12 - 1}{(q - k) * 100:+.0f}"); m[(f > f[i] * .965) & (f < f[i] * 1.036)] = 0
    print(n.ljust(8), " ".join(got))
