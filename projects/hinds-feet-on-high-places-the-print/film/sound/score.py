"""Music for the print video, from the deer film's score: the same players, hall, harp and horn call D A D.

    python score.py OUT_FOLDER       mix.wav, music.wav, nature.wav

  0.0  can you see him?   one harp string at a time over a held B minor: a question
  3.6  there he is        G opens, and the solo violin finds its high F sharp
  7.0  the paint          the harp turns in threes, a chord to each shot, the violin wandering over it
 25.0  the painting       D major and the horn call, once
 32.7  on the wall        it thins; the violin steps down and home
 38.6  at rest            the horn call on single harp strings, then only air. No climax
"""
import csv, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from players import *

T = np.arange(N) / SR
NOTE = r"_(?P<note>[A-G]#?-?\d)"
V, W = "vsco/Strings/", "vcsl/"
BASS = Inst(V + "Solo Contrabass/SusVib", "SusVib" + NOTE + r"_v(?P<lay>\d)", octave=1)
CELLO = Inst(V + "Cello Section/susvib", "susvib" + NOTE + r"_v(?P<lay>\d)", octave=1)
VIOLA = Inst(V + "Viola Section/susvib", "susvib" + NOTE + r"_v(?P<lay>\d)", octave=1)
VIOLIN = Inst(V + "Violin Section/susVib", "susVib" + NOTE + r"_v(?P<lay>\d)", octave=1)
SOLO = Inst(V + "Solo Violin/Arco Vib", "ArcoVib" + NOTE + r"_(?P<lay>p|f)")
HORN = Inst("vsco/Brass/F Horn/sus", "sus" + NOTE + r"_v(?P<lay>\d)", octave=1)
HARP = Inst(W + "Chordophones/Composite Chordophones/Concert Harp", "KSHarp" + NOTE + r"_(?P<lay>mf|mp|p|f)", struck=True, octave=0)

HALL, HILL = space(2.9, 140, 7500, .028, 4), space(1.3, 250, 5000, .035, 9)
#        dry  hall  gain dB  left/right
DESK = {"bass": (.80, .30, 0, .25), "cello": (.75, .42, 0, .30), "viola": (.70, .50, 0, .12), "violin": (.65, .55, 0, -.28), "solo": (.70, .60, 0, -.05), "horn": (.45, .80, 0, -.20), "harp": (.85, .45, 0, -.10), "timpani": (.70, .55, 0, .10),
        "glass": (.50, .80, 0, .0)}
DRAWS = []; OFF = 0.0
bus = {k: np.zeros((N, 2)) for k in DESK}


def play(who, inst, note, t0, t1, level, att=.25, rel=.5, loud=.4, shape=None, speak=False):
    """One held note, sounding on the beat: the bow starts a little early. shape is a hairpin, [(time, dB), ...]."""
    DRAWS.append(1); t0, t1 = t0 + OFF, t1 + OFF
    lead = att * .45 if not speak else .03
    dur = t1 - t0 + lead; c = inst.clip(note, dur, loud, rel, speak); t = np.arange(len(c)) / SR
    e = np.sin(np.pi / 2 * np.clip(t / att, 0, 1)) ** 2 * np.cos(np.pi / 2 * np.clip((t - dur) / rel, 0, 1)) ** 2
    if shape: e = e * db(np.interp(t + t0 - lead - OFF, [a for a, _ in shape], [b for _, b in shape]))
    put(bus[who], c * (e * db(level))[:, None], t0 - lead + rs.uniform(-.008, .008))


def harp(note, t, level, loud=.3, ring=3.0):
    c = HARP.clip(note, ring, loud, .6); c = c * np.cos(np.pi / 2 * np.clip((np.arange(len(c)) / SR - ring) / .6, 0, 1))[:, None]
    put(bus["harp"], c * db(level - 12), t + OFF)


def chord(t0, t1, bass, cello, viola, violin, level, att=.35, rel=.55, loud=.4, shape=None):
    for who, inst, notes, g in (("bass", BASS, bass, 0), ("cello", CELLO, cello, 0), ("viola", VIOLA, viola, -1), ("violin", VIOLIN, violin, -1)):
        for n in notes: play(who, inst, n, t0, t1, level + g - 3 * np.log2(max(len(notes), 1)), att, rel, loud, shape)


def call(t, level, hold=1.75, rel=1.1, loud=.35):
    """The horn call that both films keep: D, up to A, up to D."""
    for n, a, b, g in (("D3", 0, .50, -1), ("A3", .50, 1.0, 0), ("D4", 1.0, 1.0 + hold, 1)): play("horn", HORN, n, t + a, t + b, level + g, .08, .35 if n != "D4" else rel, loud, None, True)


def tune(who, inst, notes, level, att=.2, loud=.25, shape=None):
    """A line: (note, from, to), each running into the next."""
    for i, (n, a, b) in enumerate(notes): play(who, inst, n, a, b, level, att, .35 if i < len(notes) - 1 else 1.1, loud, shape)


def turning(t0, t1, chords, level, shape):
    """The harp in threes, six notes to two seconds, over whichever chord is sounding."""
    t, k = t0, 0
    while t < t1 - .01:
        notes = next(c for a, b, c in chords if a - .01 <= t < b - .01).split()
        g = float(np.interp(t, [a for a, _ in shape], [b for _, b in shape]))
        harp(notes[[0, 2, 4, 3, 5, 4][k % 6] % len(notes)], t + rs.uniform(-.006, .006), level + g + (1.5 if k % 6 == 0 else 0), .25, 2.4); t += 1 / 3; k += 1


# ---- can you see him? ------------------------------------------------------------------------------------------------
ask = [(0, -5), (2, -2), (3.6, 0)]
chord(.25, 3.6, ["B1"], ["B2", "F#3"], ["D4"], [], -12, .8, .7, .15, ask)
for t, n in ((.12, "B2"), (.12, "F#4"), (.9, "D4"), (1.7, "F#4"), (2.5, "A4"), (3.05, "C#5")): harp(n, t, -9, .3, 3)

# ---- there he is --------------------------------------------------------------------------------------------------------
see = [(3.6, -1), (5.4, 0), (7.0, -2), (13, -2), (16, -1), (19, -2), (24, 0), (25, 0)]
chord(3.6, 7.0, ["G1"], ["G2", "D3"], ["B3", "D4"], ["F#4"], -9, .6, .7, .25, see)
tune("solo", SOLO, [("D5", 3.7, 4.4), ("F#5", 4.4, 6.2), ("E5", 6.2, 8.5), ("D5", 8.5, 10.0), ("B4", 10.0, 13.0), ("D5", 13.0, 14.5), ("F#5", 14.5, 16.0), ("D5", 16.0, 19.0), ("B4", 19.0, 20.5), ("E5", 20.5, 23.5), ("A5", 23.5, 25.0)], -9.5, shape=see)
for t, n in ((3.6, "G2"), (3.6, "D5"), (4.4, "B4"), (5.2, "D4"), (6.0, "G4")): harp(n, t, -9, .3, 3)
EM, G, BM, A = ("E1", ("E2", "B2"), ("G3", "D4"), (), "E2 B2 G3 B3 E4 G4"), ("G1", ("G2", "D3"), ("B3", "D4"), ("G4",), "G2 D3 B3 D4 G4 B4"), ("B1", ("B2", "F#3"), ("A3", "D4"), ("F#4",), "B2 F#3 B3 D4 F#4 A4"), ("A1", ("A2", "E3"), ("A3", "D4"), ("E4", "A4"), "A2 E3 A3 D4 E4 A4")
paint = [(7 + 3 * k, 10 + 3 * k, *c) for k, c in enumerate((EM, G, BM, G, EM, A))]                     # three seconds each, one to a shot
for a, b, bs, ce, vi, vn, _ in paint: chord(a, b, [bs], ce, vi, vn, -8, .5, .7, .3, see)
turning(7.0, 24.9, [(a, b, h) for a, b, *_, h in paint], -9, see)
OFF = 13.0                                                                                  # from here on the times are those of the first, 30-second cut

# ---- the painting whole: the horn call, once ---------------------------------------------------------------------------------
whole = [(12, 1), (14.6, 0), (17.2, -2), (19.7, -5)]
chord(12.0, 14.6, ["D2"], ["D2", "A2", "F#3"], ["A3", "D4"], ["F#4", "A4"], -7, .3, .8, .35, whole); chord(14.6, 17.2, ["G1"], ["G2", "D3"], ["B3", "D4"], ["F#4"], -8, .5, .9, .3, whole)
chord(17.2, 19.7, ["E1"], ["E2", "B2"], ["G3", "B3"], ["G4"], -8, .6, .9, .25, whole)
for n, g in (("D2", 0), ("A2", -3), ("D4", -3), ("F#4", -4), ("A4", -4), ("D5", -5)): harp(n, 12.0 + .012 * (midi(n) - 38) / 6, -8 + g, .4, 4)
call(12.05, -9, 1.7, 1.1, .3)
for t, n in ((14.6, "G2"), (15.45, "D4"), (16.3, "B4"), (17.2, "E2"), (18.0, "B3"), (18.85, "G4")): harp(n, t, -10, .3, 3)

# ---- on the wall, and at rest --------------------------------------------------------------------------------------------------
rest = [(14.6, 0), (19.7, -1), (25.6, -1), (28.2, -5), (29.8, -13)]
for a, b, bs, ce, vi in ((19.7, 21.8, "A1", ("A2", "E3"), ("A3", "D4")), (21.8, 24.0, "G1", ("G2", "D3"), ("B3", "D4")), (24.0, 25.6, "A1", ("A2", "E3"), ("A3", "C#4")), (25.6, 29.2, "D2", ("D3", "A2"), ("A3", "D4"))): chord(a, b, [bs], ce, vi, [], -12, .7, .9, .15, rest)
tune("solo", SOLO, [("F#5", 14.6, 17.2), ("E5", 17.2, 19.0), ("D5", 19.0, 21.8), ("B4", 21.8, 22.9), ("D5", 22.9, 24.0), ("B4", 24.0, 25.6), ("A4", 25.6, 28.5)], -10, shape=rest)
for t, n in ((19.7, "A2"), (20.75, "E4"), (21.8, "G2"), (22.9, "D4"), (24.0, "A2"), (24.8, "E4"), (25.6, "D2"), (25.63, "F#4"), (26.5, "D4"), (27.2, "A4"), (27.9, "D5")): harp(n, t, -12 - 3 * sm(25, 28.5, t), .2, 2.6)

# ---- one soft timpani, bowed glass
TIMP = {"D": ("Timpani3", 1.0265), "A": ("Timpani2", .9009)}
def timp(n, t, level, v, rr=1):
    name, r = TIMP[n]; x, sr = load(str(next(ROOT.glob(f"vcsl/**/{name}_Hit_v{v}_rr{rr}_Sum.wav"))) if v != 3 or rr < 3 else "")
    fr = Fraction(SR / sr / r).limit_denominator(600); y = resample_poly(x[:int(3 * sr)], fr.numerator, fr.denominator, axis=0); y /= np.abs(y).max()
    put(bus["timpani"], y * (db(level - 8) * np.exp(-np.arange(len(y)) / SR / 1.1))[:, None], t + OFF)
timp("D", 12.0, -17, 2)
GLASS = Inst(W + "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow", r"glass\d" + NOTE + r"_(?P<lay>Slow)")
for n, a, b, g in (("F#5", .2 - OFF, 4.0 - OFF, -23), ("D5", 12.2, 16.0, -24), ("F#5", 25.6, 28.6, -25)): play("glass", GLASS, n, a, b, g, 1.2, 1.2, .5)

music = {}
for k, (dry, wet, g, p) in DESK.items():
    side = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * np.sqrt(2)
    x = bus[k] * side; music[k] = (x * dry + rev(x, HALL) * wet * .55) * db(g)
low = {"harp": 45, "horn": 70, "violin": 170, "viola": 110, "solo": 180}
for k, f in low.items(): music[k] = band(music[k], f)

# ---- the place: the same gust that moves the plants in film.py ------------------------------------------------------------
gust = .55 + .45 * np.sin(.55 * (T - OFF) + .6); light = np.ones(N)                                    # the same gust that moves the leaves in wall.py
wide = np.interp(T, [0, 6.5, 7.5, 32, 33.5, 43], [.45, .45, .15, .15, .75, .75])

nature = {"air": unit(band(noise(N), 90, 700)) * ((.45 + .55 * gust) * (.8 + .2 * slow(.4)) * (.10 + 1.0 * wide))[:, None] * .0145}
flutter = np.stack([slow(5), slow(5)], -1)
nature["leaves"] = unit(band(noise(N), 1800, 9000)) * (gust ** 1.6 * light * wide * 1.1)[:, None] * (.35 + .65 * flutter) * .014
nature["trees"] = unit(band(noise(N), 350, 1600)) * (gust ** 1.3 * wide * (.6 + .4 * slow(.6)))[:, None] * .013


def chickadee(level, p, far):
    """Fee-bee-bee: three plain whistles, each on one steady note of the chord, A and F sharp."""
    out = np.zeros(int(1.2 * SR)); t0 = 0
    for f, d in ((hz(105), .30), (hz(102), .20), (hz(102), .22)):
        n = int(d * SR); t = np.arange(n) / SR; e = np.minimum(np.minimum(t / .025, 1), np.maximum(d - t, 0) / .05)
        i = int(t0 * SR); out[i:i + n] += (np.sin(2 * np.pi * f * t) + .03 * np.sin(4 * np.pi * f * t)) * e * (.85 + .15 * np.sin(np.pi * t / d)); t0 += d + .035
    x = np.concatenate([pan(out, p), np.zeros((int(1.5 * SR), 2))]); return (x * (1 - far) + rev(x, HILL) * far * 1.3) * db(level)
birds = np.zeros((N, 2))
for t, g, p, far in ((4.55, -30, .5, .6), (39.6, -32, -.55, .7)): put(birds, chickadee(g, p, far), t)
nature["birds"] = birds


# ---- mix --------------------------------------------------------------------------------------------------------------------
end = 1 - sm(41.8, 42.95, T)
MUSIC, PLACE = 1.0, 1.0
GAIN = 1.12                 # fixed, so changing one scene never moves the level of another
m = sum(music.values()) * MUSIC * end[:, None]; a = sum(nature.values()) * PLACE * end[:, None]


def lufs(path):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1]), float(re.search(r"LRA:\s+(-?[\d.]+)", r)[1])


def save(path, x): wavfile.write(path, SR, (np.clip(x, -1, 1) * (2 ** 31 - 1)).astype(np.int32))


if __name__ == "__main__":
    import shutil
    FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); mix = m + a; save(out / "mix.wav", mix * .25)
    gain = GAIN; top = db(-1.5)
    pk = np.abs(np.stack([resample_poly(mix[:, k] * gain, 4, 1) for k in (0, 1)])).max(0).reshape(N, 4).max(1); need = np.minimum(1, top / np.maximum(pk, 1e-9))
    g = uniform_filter1d(minimum_filter1d(need, int(.06 * SR)), int(.03 * SR)) * gain
    for k, x in {"mix": mix, "music": m, "nature": a}.items(): save(out / f"{k}.wav", x * g[:, None])
    np.savez(out / "stems.npz", **{k: (v * (g * end)[:, None]).astype(np.float32) for k, v in {**music, **nature}.items()})
    print("mix: %.1f LUFS, true peak %.1f dB, range %.1f LU; limiter at most %.1f dB, on %.1f%% of the film" % (*lufs(out / "mix.wav"), 20 * np.log10((g / gain).min()), 100 * (g < gain * .99).mean()))
    if len(sys.argv) > 2:
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-t", str(SEC),
                        "-movflags", "+faststart", str(out / "film.mp4")], check=True); print(out / "film.mp4")
