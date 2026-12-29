"""Measure a build: loudness by scene, spectrum balance, stereo, sync against the cue list, and spectrogram pictures.

    python analyze.py OUT_FOLDER
"""
import sys, os
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import stft, butter, sosfilt
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SR = 48000
SCENES = [("logo+intro", 0, 5.0), ("battery", 5.0, 11.0), ("eps", 13.8, 19.8), ("obc", 22.6, 28.6), ("conn", 31.4, 37.4), ("dant", 40.2, 46.2),
          ("pullback", 46.2, 50.2), ("stack", 50.2, 54.2), ("wires", 54.3, 57.3), ("frame", 57.3, 61.9), ("panels", 61.9, 66.6), ("hero", 66.6, 71.2),
          ("black", 71.5, 72.6), ("station", 73.5, 85.5), ("stars", 87.0, 89.8), ("earthrise", 89.9, 94.5), ("antennas", 94.6, 97.2), ("panels2", 97.2, 103.5),
          ("radio out", 103.6, 106.5), ("radio back", 106.6, 108.7), ("glass", 108.8, 114.5), ("luminosity", 115.1, 122.8), ("peec", 123.1, 130.6),
          ("ndant", 131.2, 137.6), ("nextage", 138.1, 145.6), ("zoom out", 145.6, 150.4), ("final orbit", 150.4, 164.6), ("settle", 164.6, 169.0), ("fade", 169.0, 172.8)]
CUES = [(0.3, "logo"), (5.0, "BATTERY title"), (13.8, "EPS title"), (22.6, "OBC title"), (31.4, "CONN title"), (40.2, "DANT title"), (46.2, "pull-back"),
        (52.35, "mate 1"), (54.0, "stack locks"), (60.0, "rails seat"), (64.85, "panel closes"), (66.6, "hero"), (71.2, "CUT"), (72.8, "station"),
        (76.9, "pod door"), (77.5, "clear"), (87.0, "stars"), (89.9, "glide in"), (94.6, "antennas"), (97.2, "panels swing"), (97.7, "stops"),
        (103.6, "radio out"), (106.6, "reply"), (108.8, "glass"), (114.5, "zoom Lum"), (117.1, "beam"), (118.2, "beam back"), (122.8, "zoom PEEC"),
        (124.4, "strike"), (130.6, "zoom NDANT"), (131.22, "flip"), (132.13, "flip"), (133.03, "flip"), (133.95, "flip"), (134.88, "flip"), (135.77, "flip"), (136.68, "flip"),
        (138.1, "zoom Nextage"), (141.1, "particle"), (145.6, "zoom out"), (148.8, "last radio"), (150.4, "final orbit"), (164.6, "settle"), (169.0, "fade")]
BANDS = [("sub<60", 20, 60), ("bass", 60, 250), ("lowmid", 250, 1000), ("mid", 1000, 4000), ("high", 4000, 12000), ("air", 12000, 20000)]
db = lambda x: 20 * np.log10(max(x, 1e-9))
rms = lambda x: float(np.sqrt((x ** 2).mean())) if len(x) else 0.0


def main():
    d = sys.argv[1]; S = {k: sf.read(os.path.join(d, "squidsat_%s.wav" % k))[0] for k in ("mix", "music", "effects")}
    mix = S["mix"]; meter = pyln.Meter(SR); info = sf.info(os.path.join(d, "squidsat_mix.wav"))
    print("FILE  %s  %d Hz  %s  %d ch  %d samples  %.4f s" % (info.format, info.samplerate, info.subtype, info.channels, info.frames, info.frames / SR))
    print("stems sum to mix: max |mix - (music+effects)| = %.2e" % np.abs(mix - S["music"] - S["effects"]).max())
    print("first sample %.2e, last sample %.2e, DC %.2e" % (np.abs(mix[0]).max(), np.abs(mix[-1]).max(), np.abs(mix.mean(0)).max()))
    print("INTEGRATED  mix %.1f LUFS   music %.1f   effects %.1f   peak %.2f dBFS" % (meter.integrated_loudness(mix), meter.integrated_loudness(S["music"]), meter.integrated_loudness(S["effects"]), db(np.abs(mix).max())))
    # short-term loudness (3 s) every second
    st = []
    for i in range(0, int(len(mix) / SR) - 2):
        seg = mix[i * SR:(i + 3) * SR]
        try: st.append(meter.integrated_loudness(seg) if rms(seg) > 1e-5 else -70)
        except Exception: st.append(-70)
    st = np.array(st); v = st[st > -60]
    print("SHORT-TERM  max %.1f LUFS at %d s, 10th-95th percentile %.1f .. %.1f (range %.1f LU)" % (st.max(), st.argmax(), np.percentile(v, 10), np.percentile(v, 95), np.percentile(v, 95) - np.percentile(v, 10)))
    print("\nSCENE          time          mix dB  music dB  fx dB  (m-fx)  corr   | band share of mix energy (dB rel. total): " + " ".join(b[0] for b in BANDS))
    filt = {b[0]: butter(4, [b[1], b[2]], "band", fs=SR, output="sos") for b in BANDS}
    for name, a, b in SCENES:
        i, j = int(a * SR), int(b * SR); x = mix[i:j]; m = S["music"][i:j]; e = S["effects"][i:j]
        c = np.corrcoef(x[:, 0], x[:, 1])[0, 1] if rms(x) > 1e-6 else 0
        tot = rms(x) + 1e-12
        bs = " ".join("%6.1f" % db(rms(sosfilt(filt[bn[0]], x.mean(1))) / tot) for bn in BANDS)
        print("%-13s %6.1f-%6.1f  %6.1f   %6.1f  %6.1f  %+5.1f  %5.2f  | %s" % (name, a, b, db(rms(x)), db(rms(m)), db(rms(e)), db(rms(m)) - db(rms(e)), c, bs))
    print("\nSYNC  for each cue: effects-stem and music-stem level in the 120 ms after the cue against the 250 ms before it (dB rise), and the loudest instant within +-150 ms")
    for t, name in CUES:
        row = "%7.2f %-14s" % (t, name)
        for k in ("effects", "music"):
            x = S[k].mean(1); i = int(t * SR)
            pre = rms(x[max(0, i - int(.25 * SR)):i]); post = rms(x[i:i + int(.12 * SR)])
            w = np.abs(x[max(0, i - int(.15 * SR)):i + int(.15 * SR)]); env = np.convolve(w, np.ones(240) / 240, "same")
            off = (env.argmax() - min(i, int(.15 * SR))) / SR * 1000 if len(env) else 0
            row += "  %s: after %6.1f dB, rise %+5.1f dB, peak at %+4.0f ms" % (k[:2], db(post), db(post) - db(pre), off)
        print(row)
    # spectrograms
    for k in ("mix", "music", "effects"):
        x = S[k].mean(1); f, t, Z = stft(x, SR, nperseg=4096, noverlap=3072); P = 20 * np.log10(np.abs(Z) + 1e-7)
        fig, axes = plt.subplots(4, 1, figsize=(22, 18))
        for q, ax in enumerate(axes):
            a, b = q * 43.2, (q + 1) * 43.2; sel = (t >= a) & (t < b)
            ax.pcolormesh(t[sel], f[1:], P[1:, sel], vmin=-100, vmax=-20, cmap="magma", shading="auto"); ax.set_yscale("log"); ax.set_ylim(25, 20000)
            for (ct, cn) in CUES:
                if a <= ct < b: ax.axvline(ct, color="cyan", lw=0.6, alpha=0.7); ax.text(ct, 21000, cn, rotation=60, fontsize=7, color="k", va="bottom")
            ax.set_xlim(a, b); ax.set_ylabel("Hz")
        fig.suptitle(k, y=0.995); fig.tight_layout(); fig.savefig(os.path.join(d, "spec_%s.png" % k), dpi=70); plt.close(fig)
    # loudness curves
    fig, ax = plt.subplots(figsize=(22, 6)); tt = np.arange(0, len(mix) / SR - 0.4, 0.1)
    for k, col in (("music", "tab:blue"), ("effects", "tab:orange"), ("mix", "k")):
        y = [db(rms(S[k][int(a * SR):int((a + 0.4) * SR)])) for a in tt]; ax.plot(tt, y, color=col, lw=1, label=k)
    for (ct, cn) in CUES: ax.axvline(ct, color="gray", lw=0.4); ax.text(ct, -8, cn, rotation=70, fontsize=7)
    ax.set_ylim(-80, -5); ax.set_xlim(0, 172.8); ax.legend(loc="lower right"); ax.set_ylabel("RMS dBFS (0.4 s)"); fig.tight_layout()
    fig.savefig(os.path.join(d, "levels.png"), dpi=75); plt.close(fig)


if __name__ == "__main__":
    main()
