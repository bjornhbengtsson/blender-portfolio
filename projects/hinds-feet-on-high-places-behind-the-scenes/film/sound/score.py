"""Score and sound for Hinds' Feet on High Places. Original music on recorded instruments (players.py); the nature is synthesised.

    python score.py OUT_FOLDER [PICTURE.mp4]       mix.wav, music.wav, nature.wav, hooves.wav and, with a picture, film.mp4

  0.00  dark            only air
  0.92  a sure foot     the hoof strikes the granite, and the first low B comes out of it
  3.03  climbing        every footfall plays one harp note; the line climbs as he does (hooves.csv, from the walk itself)
  3.88  light           G: the violins come in with it
  9.16  set on high     the last hoof lands; home to D major, and the horn call D A D
 10.00  he looks        hush. A chickadee; his ear turns to it
 11.90  eyes meet       a solo violin holds a high F sharp
 13.00  the painting    no climax: the violin steps down and home, F sharp to A, as the camera draws back
 16.30  the verse       D major at rest; the horn call returns on single harp strings, then wind and the bird
"""
import csv, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from players import *

T = np.arange(N) / SR
STEPS = [(float(r["seconds"]), r["leg"], r["ground"]) for r in csv.DictReader(open(Path(__file__).with_name("hooves.csv")))]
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
DRAWS = []
bus = {k: np.zeros((N, 2)) for k in DESK}


def play(who, inst, note, t0, t1, level, att=.25, rel=.5, loud=.4, shape=None, speak=False):
    """One held note, sounding on the beat: the bow starts a little early. shape is a hairpin, [(time, dB), ...]."""
    DRAWS.append(1)
    lead = att * .45 if not speak else .03
    dur = t1 - t0 + lead; c = inst.clip(note, dur, loud, rel, speak); t = np.arange(len(c)) / SR
    e = np.sin(np.pi / 2 * np.clip(t / att, 0, 1)) ** 2 * np.cos(np.pi / 2 * np.clip((t - dur) / rel, 0, 1)) ** 2
    if shape: e = e * db(np.interp(t + t0 - lead, [a for a, _ in shape], [b for _, b in shape]))
    put(bus[who], c * (e * db(level))[:, None], t0 - lead + rs.uniform(-.008, .008))


def harp(note, t, level, loud=.3, ring=3.0):
    c = HARP.clip(note, ring, loud, .6); c = c * np.cos(np.pi / 2 * np.clip((np.arange(len(c)) / SR - ring) / .6, 0, 1))[:, None]
    put(bus["harp"], c * db(level - 12), t)


def chord(t0, t1, bass, cello, viola, violin, level, att=.35, rel=.55, loud=.4, shape=None):
    for who, inst, notes, g in (("bass", BASS, bass, 0), ("cello", CELLO, cello, 0), ("viola", VIOLA, viola, -1), ("violin", VIOLIN, violin, -1)):
        for n in notes: play(who, inst, n, t0, t1, level + g - 3 * np.log2(max(len(notes), 1)), att, rel, loud, shape)


# ---- the dark, and the foot ---------------------------------------------------------------------------------------
hoof = STEPS[0][0]
harp("B1", hoof, -5, .6, 5); harp("B2", hoof, -9, .3, 4)
up = [(hoof, -12), (2.4, -2), (3.9, 0)]
play("bass", BASS, "B1", hoof + .10, 3.90, -7, .7, .5, .2, up)
play("cello", CELLO, "B2", hoof + .25, 3.90, -9, 1.0, .5, .2, up); play("cello", CELLO, "F#3", hoof + .6, 3.90, -11, 1.2, .5, .2, up)
play("viola", VIOLA, "D4", 2.10, 3.90, -13, 1.1, .5, .2)

# ---- climbing: one footfall, one note -------------------------------------------------------------------------------
line = "B2 D3 F#3  G3 B3 D4 F#4  A3 D4 F#4 A4  B3 E4 G4 B4  D4 E4 A4 C#5  E5".split()
for (t, leg, _), n in zip(STEPS[1:-1], line): harp(n, t, -9 + 5 * sm(3, 8.7, t) + (1.5 if leg.startswith("front") else 0), .3, 2.2)
for t, n in ((3.88, "G2"), (5.05, "F#2"), (6.16, "E2"), (7.34, "A2")): harp(n, t, -8 + 3 * sm(3, 8, t), .3, 2.2)
climb = [(3.5, -10), (5.0, -7), (7.3, -3.5), (9.1, 0)]
chord(3.88, 5.05, ["G1"], ["G2", "D3"], ["B3", "D4"], ["F#4"], -4, .6, .6, .3, climb)
chord(5.05, 6.16, ["F#1"], ["A2", "D3"], ["A3", "D4"], ["F#4"], -4, .4, .6, .3, climb)
chord(6.16, 7.34, ["E1"], ["E2", "B2"], ["G3", "D4"], ["G4", "B4"], -4, .4, .6, .4, climb)
chord(7.34, 8.35, ["A1"], ["A2", "E3"], ["A3", "D4"], ["E4", "A4"], -4, .4, .5, .5, climb)
chord(8.35, 9.16, ["A1"], ["A2", "E3"], ["A3", "C#4"], ["E4", "A4"], -4, .3, .5, .6, climb)
play("horn", HORN, "A3", 8.35, 9.16, -11, .5, .3, .3, [(8.35, -6), (9.16, 0)])

# ---- set on high ------------------------------------------------------------------------------------------------------
stand = STEPS[-1][0]
settle = [(stand, 0), (9.8, -3), (10.4, -10)]
chord(stand, 10.25, ["D2"], ["D2", "A2", "F#3"], ["A3", "D4"], ["F#4", "A4", "D5"], -3, .18, 1.0, .5, settle)
for n, g in (("D2", 0), ("A2", -3), ("D4", -3), ("A4", -4), ("D5", -3), ("F#5", -4)): harp(n, stand + .012 * (midi(n) - 38) / 6, -5 + g, .6, 4)


def call(t, level, hold=1.75, rel=1.1):
    """The horn call that the film keeps: D, up to A, up to D."""
    for n, a, b, g in (("D3", 0, .36, -1), ("A3", .36, .74, 0), ("D4", .74, hold, 1)): play("horn", HORN, n, t + a, t + b, level + g, .07, .35 if n != "D4" else rel, .35, None, True)


call(stand, -6, 1.15, .55)                                                                    # gone before he looks

# ---- he looks -----------------------------------------------------------------------------------------------------------
hush = [(10.1, -4), (11.6, -4), (12.4, -2), (13.0, 5)]
play("cello", CELLO, "D3", 10.2, 13.0, -14, .9, .5, .1, hush); play("viola", VIOLA, "B3", 10.2, 12.45, -15, .9, .5, .1, hush)
play("cello", CELLO, "G2", 11.9, 12.45, -13, .5, .4, .1, hush)
play("solo", SOLO, "B4", 10.62, 11.15, -12, .22, .25, .2); play("solo", SOLO, "D5", 11.15, 11.90, -11, .16, .25, .2)
play("solo", SOLO, "F#5", 11.90, 13.02, -8, .16, .5, .2, [(11.9, -2), (12.5, 0), (13, 1)])
harp("G2", 11.90, -13, .2, 3); harp("D4", 11.90, -14, .2, 3)
for who, inst, n in (("bass", BASS, "A1"), ("cello", CELLO, "A2"), ("viola", VIOLA, "C#4"), ("viola", VIOLA, "E4")): play(who, inst, n, 12.45, 13.0, -10, .35, .35, .3, hush)

# ---- the painting, the verse: no climax. It comes home and settles ----------------------------------------------------------
rest = [(13.0, 0), (14.6, -1), (16.3, -2), (18.0, -5), (19.6, -12)]
for a, b, cello, viola in ((13.00, 14.60, ("D3", "A2"), ("A3", "D4")), (14.60, 16.30, ("D3", "G2"), ("B3", "D4")), (16.30, 19.20, ("D3", "A2"), ("A3", "D4"))):
    play("bass", BASS, "D2", a, b, -16, .6, .8, .1, rest)
    for n in cello: play("cello", CELLO, n, a, b, -15, .6, .8, .1, rest)
    for n in viola: play("viola", VIOLA, n, a, b, -16, .6, .8, .1, rest)
for n, a, b in (("F#5", 13.0, 13.8), ("E5", 13.8, 14.6), ("D5", 14.6, 15.5), ("B4", 15.5, 16.3), ("A4", 16.3, 18.6)):    # the violin steps down from the high F sharp
    play("solo", SOLO, n, a, b, -10, .2, .35 if b < 18 else 1.0, .2, rest)
for t, n in ((13.0, "D3"), (13.8, "A3"), (14.6, "G2"), (15.5, "D4"), (16.3, "D2"), (16.33, "F#4"), (17.3, "D4"), (17.95, "A4"), (18.6, "D5")):    # last, the horn call, on single harp strings
    harp(n, t, -14 - 3 * sm(16, 19, t), .2, 2.6)

# ---- one soft timpani, bowed glass
TIMP = {"D": ("Timpani3", 1.0265), "A": ("Timpani2", .9009)}
def timp(n, t, level, v, rr=1):
    name, r = TIMP[n]; x, sr = load(str(next(ROOT.glob(f"vcsl/**/{name}_Hit_v{v}_rr{rr}_Sum.wav"))) if v != 3 or rr < 3 else "")
    fr = Fraction(SR / sr / r).limit_denominator(600); y = resample_poly(x[:int(3 * sr)], fr.numerator, fr.denominator, axis=0); y /= np.abs(y).max()
    put(bus["timpani"], y * (db(level - 8) * np.exp(-np.arange(len(y)) / SR / 1.1))[:, None], t)
timp("D", stand, -13, 2)
GLASS = Inst(W + "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow", r"glass\d" + NOTE + r"_(?P<lay>Slow)")
rs.uniform(size=180 - len(DRAWS))                       # rewriting 13 s on must not move a note, a gust or a leaf before it
play("glass", GLASS, "F#5", hoof + .3, 4.2, -22, 1.4, 1.4, .5); play("glass", GLASS, "D5", 10.2, 12.9, -24, 1.0, .8, .5)

music = {}
for k, (dry, wet, g, p) in DESK.items():
    side = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * np.sqrt(2)
    x = bus[k] * side; music[k] = (x * dry + rev(x, HALL) * wet * .55) * db(g)
low = {"harp": 45, "horn": 70, "violin": 170, "viola": 110, "solo": 180}
for k, f in low.items(): music[k] = band(music[k], f)

# ---- the place: the same gust that moves the plants in film.py ------------------------------------------------------------
gust = .55 + .45 * np.sin(.55 * T + .6); light = sm(2.6, 7.0, T); wide = sm(13.2, 16.2, T)
nature = {"air": unit(band(noise(N), 90, 700)) * ((.45 + .55 * gust) * (.8 + .2 * slow(.4)) * (.7 + .5 * wide))[:, None] * .0145}
flutter = np.stack([slow(5), slow(5)], -1)
nature["leaves"] = unit(band(noise(N), 1800, 9000)) * (gust ** 1.6 * (.35 + .65 * light) * (1 - .45 * wide))[:, None] * (.35 + .65 * flutter) * .014
nature["trees"] = unit(band(noise(N), 350, 1600)) * (gust ** 1.3 * (.15 + .85 * wide) * (.6 + .4 * slow(.6)))[:, None] * .013


def chickadee(level, p, far):
    """Fee-bee-bee: three plain whistles, each on one steady note of the chord, A and F sharp."""
    out = np.zeros(int(1.2 * SR)); t0 = 0
    for f, d in ((hz(105), .30), (hz(102), .20), (hz(102), .22)):
        n = int(d * SR); t = np.arange(n) / SR; e = np.minimum(np.minimum(t / .025, 1), np.maximum(d - t, 0) / .05)
        i = int(t0 * SR); out[i:i + n] += (np.sin(2 * np.pi * f * t) + .03 * np.sin(4 * np.pi * f * t)) * e * (.85 + .15 * np.sin(np.pi * t / d)); t0 += d + .035
    x = np.concatenate([pan(out, p), np.zeros((int(1.5 * SR), 2))]); return (x * (1 - far) + rev(x, HILL) * far * 1.3) * db(level)
birds = np.zeros((N, 2))
for t, g, p, far in ((5.35, -38, -.7, .85), (9.98, -20, .55, .35), (14.1, -40, -.6, .85), (18.15, -33, .65, .8)): put(birds, chickadee(g, p, far), t)
nature["birds"] = birds

# ---- his feet -------------------------------------------------------------------------------------------------------------
def knock(level):
    """Horn on granite: two toes, a dry knock with no thud, then a little grit."""
    n = int(.45 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for d, g in ((0, 1.), (.011, .7)):
        u = np.maximum(t - d, 0); on = t >= d
        for f, a, tau in ((410, .55, .020), (760, .9, .017), (1240, .8, .013), (1980, .5, .009), (3100, .32, .006), (4700, .18, .004)):
            x += on * g * a * np.sin(2 * np.pi * f * (1 + .02 * g) * u) * np.exp(-u / tau)
        x += on * g * .5 * band(noise(n, 1), 1500, 8000) * np.exp(-u / .0022)
    x += .16 * band(noise(n, 1), 1800, 7000) * np.exp(-((t - .055) / .03) ** 2) * (np.abs(band(noise(n, 1), None, 180)) * 14)
    return x / np.abs(x).max() * db(level)


def tread(level):
    """A hoof into leaf litter: a soft press and a handful of small dry cracks."""
    n = int(.34 * SR); t = np.arange(n) / SR; x = .45 * unit(band(noise(n, 1), 160, 900)) * sm(0, .012, t) * np.exp(-t / .035)
    for _ in range(rs.randint(9, 15)):
        a = 0 if _ == 0 else rs.exponential(.045); m = int(rs.uniform(.003, .011) * SR); i = int(a * SR); f = rs.uniform(1200, 5200)
        c = band(rs.normal(size=m + 64), f * .6, min(f * 1.7, 11000))[:m] * np.exp(-np.arange(m) / (m / 4)); x[i:i + m] += unit(c) * np.exp(-np.arange(m) / (m / 4)) * (1.3 if _ == 0 else rs.uniform(.25, .8) * np.exp(-a / .06))
    return x / np.abs(x).max() * db(level)
feet = np.zeros((N, 2))
for t, leg, ground in STEPS:
    p = (-.18 if "left" in leg else .18) + (.12 if "front" in leg else -.12); away = 1 - .62 * sm(5.8, 8.5, t)      # the camera pulls back from his feet
    put(feet, pan(knock(-11 if t < 1 else -17) if ground == "granite" else tread(-15) * away, p if t > 1 else .06), t)
nature["hooves"] = feet + rev(feet, HILL) * .22

# ---- mix --------------------------------------------------------------------------------------------------------------------
end = 1 - sm(19.35, 19.97, T)
MUSIC, PLACE = 1.0, 1.0
GAIN = 0.9076955622587719                 # fixed, so changing one scene never moves the level of another
m = sum(music.values()) * MUSIC * end[:, None]; h = nature.pop("hooves") * PLACE * end[:, None]; a = sum(nature.values()) * PLACE * end[:, None]


def lufs(path):
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1]
    return float(re.search(r"I:\s+(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", r)[1]), float(re.search(r"LRA:\s+(-?[\d.]+)", r)[1])


def save(path, x): wavfile.write(path, SR, (np.clip(x, -1, 1) * (2 ** 31 - 1)).astype(np.int32))


if __name__ == "__main__":
    import shutil
    FF = shutil.which("ffmpeg") or r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); mix = m + h + a; save(out / "mix.wav", mix * .25)
    gain = GAIN; top = db(-1.5)
    pk = np.abs(np.stack([resample_poly(mix[:, k] * gain, 4, 1) for k in (0, 1)])).max(0).reshape(N, 4).max(1); need = np.minimum(1, top / np.maximum(pk, 1e-9))
    g = uniform_filter1d(minimum_filter1d(need, int(.06 * SR)), int(.03 * SR)) * gain
    for k, x in {"mix": mix, "music": m, "nature": a, "hooves": h}.items(): save(out / f"{k}.wav", x * g[:, None])
    np.savez(out / "stems.npz", **{k: (v * (g * end)[:, None]).astype(np.float32) for k, v in {**music, **nature, "hooves": h}.items()})
    print("mix: %.1f LUFS, true peak %.1f dB, range %.1f LU; limiter at most %.1f dB, on %.1f%% of the film" % (*lufs(out / "mix.wav"), 20 * np.log10((g / gain).min()), 100 * (g < gain * .99).mean()))
    if len(sys.argv) > 2:
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-t", "20",
                        "-movflags", "+faststart", str(out / "film.mp4")], check=True); print(out / "film.mp4")
