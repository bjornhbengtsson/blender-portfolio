"""Build the SquidSat soundtrack: music + effects -> master -> three WAVs (48 kHz, 24-bit, exactly 2:52.8) and the film with sound.

    python build.py OUT_FOLDER [PICTURE.mp4]

The same gain curve is applied to both stems, so music.wav + effects.wav is the mix, sample for sample.
"""
import sys, os, time, subprocess, importlib
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from dsp import SR, N, SEC

TARGET_LUFS = -14.5      # YouTube plays at -14; a little under leaves the quiet scenes quiet
CEILING_DB = -1.2        # true peak
MUSIC_GAIN, FX_GAIN = 1.0, 1.0


def true_peak(x):
    return max(np.abs(resample_poly(x[:, k], 4, 1)).max() for k in (0, 1))


def limiter_gain(x, ceiling):
    up = np.maximum(np.abs(resample_poly(x[:, 0], 4, 1)), np.abs(resample_poly(x[:, 1], 4, 1)))
    pk = up[:len(x) * 4].reshape(len(x), 4).max(1)
    need = np.minimum(1.0, ceiling / np.maximum(pk, 1e-9))
    look = int(0.004 * SR); rel = int(0.060 * SR)
    g = minimum_filter1d(need, 2 * look + 1)                 # look ahead and behind
    g = np.minimum(g, uniform_filter1d(minimum_filter1d(need, rel), rel))   # slow recovery
    return uniform_filter1d(g, look)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    t0 = time.time()
    import music, fx
    m, ms = music.render(); print("music %.0f s" % (time.time() - t0)); t1 = time.time()
    e, es = fx.render(); print("effects %.0f s" % (time.time() - t1))
    # the picture rests on the lab's logo for music.HOLD seconds before the film proper: everything moves back by that much,
    # and the music's prelude (written from the film's first frame) goes in front and rings over the join
    S = int(round(music.HOLD * SR)); pm, _ = music.render(only_prelude=True)
    m = np.concatenate([np.zeros((S, 2)), m]); e = np.concatenate([np.zeros((S, 2)), e]); m[:N] += pm
    m *= MUSIC_GAIN; e *= FX_GAIN
    mix = m + e
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(mix); gain = 10 ** ((TARGET_LUFS - lufs) / 20)
    g = limiter_gain(mix * gain, 10 ** (CEILING_DB / 20)) * gain
    mix *= g[:, None]; m *= g[:, None]; e *= g[:, None]
    assert len(mix) == N + S == 8400000                              # 175.000 s
    for name, x in (("mix", mix), ("music", m), ("effects", e)):
        sf.write(os.path.join(out, "squidsat_%s.wav" % name), x, SR, subtype="PCM_24")
    red = 20 * np.log10(g / gain)
    print("raw %.1f LUFS -> gain %+.1f dB; limiter works on %.1f%% of the film, deepest %.1f dB" % (lufs, 20 * np.log10(gain), 100 * (red < -0.1).mean(), red.min()))
    print("mix: %.1f LUFS integrated, true peak %.2f dBTP, %d samples = %.3f s" % (meter.integrated_loudness(mix), 20 * np.log10(true_peak(mix)), len(mix), len(mix) / SR))
    print("music %.1f LUFS, effects %.1f LUFS" % (meter.integrated_loudness(m), meter.integrated_loudness(e)))
    for nm, st in (("music", ms), ("effects", es)):
        print(nm, " ".join("%s %.4f" % kv for kv in sorted(st.items(), key=lambda kv: -kv[1])))
    if len(sys.argv) > 2:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe(); dst = os.path.join(out, "squidsat_film.mp4")
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", sys.argv[2], "-i", os.path.join(out, "squidsat_mix.wav"), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", dst], check=True)
        print("film:", dst)
    print("total %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
