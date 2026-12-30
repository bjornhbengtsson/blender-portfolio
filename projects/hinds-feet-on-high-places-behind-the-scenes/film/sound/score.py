"""Score and sound for the behind the scenes video. Built from the deer film's score: the same players, hall, horn call D A D and harp line.

    python score.py OUT_FOLDER [PICTURE.mp4]       mix.wav, music.wav, nature.wav, hooves.wav and, with a picture, film.mp4

  0.0  the rock         the film's opening: air, the hoof, a low B out of the granite; one harp note for each step
 10.0  the painting     the horn call, then a solo violin alone with the canvas
 18.0  comes to life    D major opens under the violin as the world wakes, and rises with the camera
 30.0  bare earth       everything thins to one low B; each cut in the rock is a small stone tap
 36.0  trees            the harp starts to turn in threes, and the strings climb with the firs
 41.0  shrubs, grass    fuller and warmer, then thin again
 50.8  each flower      its own voice on the same three notes: paintbrush violin, lupine horn, seed heads harp and glass
 61.0  the meadow       the one gentle high point: the horn call over the whole world. It falls away by 64
 64.0  the deer         one harp note for each hoof, climbing as he does
 74.0  home             the violin steps down and home; the horn call returns on single harp strings. No climax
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


# ---- the dark, and the foot ---------------------------------------------------------------------------------------
hoof = STEPS[0][0]
harp("B1", hoof, -5, .6, 5); harp("B2", hoof, -9, .3, 4)
up = [(hoof, -12), (5.2, -3), (8.5, 0), (10.0, -5)]
play("bass", BASS, "B1", hoof + .10, 8.5, -8, .9, .6, .2, up); play("bass", BASS, "G1", 8.5, 9.9, -9, .5, 1.0, .2, up)
play("cello", CELLO, "B2", hoof + .3, 8.5, -10, 1.2, .6, .2, up); play("cello", CELLO, "F#3", hoof + 1.2, 8.5, -12, 1.4, .6, .2, up)
play("viola", VIOLA, "D4", 5.2, 9.9, -14, 1.4, 1.0, .2, up); play("cello", CELLO, "G2", 8.5, 9.9, -11, .5, 1.0, .2, up); play("cello", CELLO, "D3", 8.5, 9.9, -12, .5, 1.0, .2, up)
line = "B2 D3 F#3  G3 B3 D4 F#4  A3 D4 F#4 A4  B3 E4 G4 B4  D4 E4 A4 C#5  E5".split()
climb1, climb2 = [s for s in STEPS[1:] if s[0] < 12], [s for s in STEPS if s[0] > 60]
for (t, leg, _), n in zip(climb1, line): harp(n, t, -10 + (1.5 if leg.startswith("front") else 0), .3, 2.6)

# ---- the painting: almost nothing, so it can be looked at ----------------------------------------------------------------
still = [(10, -6), (12, 0), (16, 0), (18, 3)]
call(10.8, -13, 1.9, 1.3, .2)
for a, b, bs, ce, vi in ((10.4, 13.4, "D2", ("A2", "D3"), ("F#3",)), (13.4, 15.7, "G1", ("G2", "D3"), ("B3",)), (15.7, 18.1, "A1", ("A2", "E3"), ("D4",))):
    chord(a, b, [bs], ce, vi, [], -13, .9, .9, .15, still)
tune("solo", SOLO, [("A4", 13.4, 14.5), ("B4", 14.5, 15.3), ("D5", 15.3, 16.6), ("E5", 16.6, 18.05)], -12, shape=still)
for t, n in ((13.4, "G2"), (14.5, "D4"), (15.7, "A2"), (16.6, "E4"), (17.4, "A4")): harp(n, t, -14, .2, 3)

# ---- it comes to life, and we rise out of it -------------------------------------------------------------------------------
wake = [(18, -7), (20.4, -3), (24, -1), (27, 0), (28.5, -2), (30, -6), (31.8, -14)]
for a, b, bs, ce, vi, vn in ((18.0, 20.4, "D2", ("D3", "A3"), ("F#4",), ("A4",)), (20.4, 22.8, "B1", ("B2", "F#3"), ("D4",), ("F#4", "B4")), (22.8, 25.0, "G1", ("G2", "D3"), ("B3", "D4"), ("G4", "B4")),
                             (25.0, 27.0, "A1", ("A2", "E3"), ("C#4", "E4"), ("A4",)), (27.0, 29.9, "D2", ("D2", "A2", "F#3"), ("A3", "D4"), ("F#4", "A4")), (29.9, 31.6, "G1", ("G2", "D3"), ("B3",), ())):
    chord(a, b, [bs], ce, vi, vn, -7, .8, .9, .3, wake)
tune("solo", SOLO, [("F#5", 18.1, 19.9), ("E5", 19.9, 20.6), ("D5", 20.6, 22.8), ("B4", 22.8, 23.6), ("D5", 23.6, 25.0), ("E5", 25.0, 27.0), ("F#5", 27.0, 29.6), ("D5", 29.6, 31.2)], -9, shape=wake)
rise = [(18.0, 20.4, "D3 A3 D4 F#4 A4 D5"), (20.4, 22.8, "B2 F#3 B3 D4 F#4 B4"), (22.8, 25.0, "G2 D3 B3 D4 G4 B4"), (25.0, 27.0, "A2 E3 A3 C#4 E4 A4"), (27.0, 30.2, "D3 A3 D4 F#4 A4 D5")]
for a, b, c in rise:
    for i, n in enumerate(c.split()): harp(n, a + i * (b - a) / 6, -11 + float(np.interp(a, [x for x, _ in wake], [y for _, y in wake])) * .5, .25, 3)
call(27.0, -12, 1.8, 1.2, .3)

# ---- bare earth, and the rock -----------------------------------------------------------------------------------------------
bare = [(31, -10), (33, -4), (35.5, -2), (36.6, 0)]
play("bass", BASS, "B1", 31.4, 36.0, -11, 1.4, .8, .15, bare); play("cello", CELLO, "B2", 32.0, 36.0, -13, 1.4, .8, .15, bare); play("cello", CELLO, "F#3", 34.0, 36.0, -14, 1.2, .8, .15, bare)
for t, n in ((32.9, "B1"), (33.5, "F#3"), (35.0, "B2"), (35.6, "D3")): harp(n, t, -11, .3, 3.5)

# ---- it grows: the harp turns in threes, two seconds to the bar --------------------------------------------------------------
grow = [(36, -9), (39, -4.5), (41, -2.5), (45, -1.5), (47.5, -5), (50.5, -7), (57, -5.5), (60, -3.5), (61.4, 0), (62.4, 0), (63.2, -4), (64.4, -13)]
G_ = [(36, 38, "G1", ("G2", "D3"), ("B3",), (), "G2 D3 G3 B3 D4 G4"), (38, 40, "F#1", ("A2", "D3"), ("D4",), ("F#4",), "F#2 D3 A3 D4 F#4 A4"),
      (40, 42, "E1", ("E2", "B2"), ("G3", "D4"), ("G4",), "E2 B2 G3 B3 E4 G4"), (42, 44, "A1", ("A2", "E3"), ("A3", "C#4"), ("E4", "A4"), "A2 E3 A3 C#4 E4 A4"),
      (44, 46, "B1", ("B2", "F#3"), ("B3", "D4"), ("F#4", "B4"), "B2 F#3 B3 D4 F#4 B4"), (46, 48, "G1", ("G2", "D3"), ("B3", "D4"), ("G4",), "G2 D3 B3 D4 G4 B4"),
      (48, 50, "D2", ("D3", "A3"), ("D4",), (), "D3 A3 D4 F#4 A4 D5"), (50, 52, "D2", ("D3",), ("A3",), (), "D3 A3 D4 F#4 A4 D5"), (52, 54, "G1", ("G2", "D3"), ("B3",), (), "G2 D3 B3 D4 G4 B4"),
      (54, 56, "E1", ("E2", "B2"), ("G3",), (), "E2 B2 G3 B3 E4 G4"), (56, 58, "A1", ("A2", "E3"), ("A3",), (), "A2 E3 A3 C#4 E4 A4"),
      (58, 60, "G1", ("G2", "D3"), ("B3", "D4"), ("G4",), "G2 D3 B3 D4 G4 B4"), (60, 61.35, "A1", ("A2", "E3"), ("A3", "C#4"), ("E4", "A4"), "A2 E3 A3 C#4 E4 A4"),
      (61.35, 64.2, "D2", ("D2", "A2", "F#3"), ("A3", "D4"), ("F#4", "A4", "D5"), "D3 A3 D4 F#4 A4 D5")]
for a, b, bs, ce, vi, vn, _ in G_: chord(a, b, [bs], ce, vi, vn, -6, .5, .7, .35, grow)
turning(36, 62.9, [(a, b, h) for a, b, *_, h in G_], -8, grow)
tune("violin", VIOLIN, [("D5", 40.0, 42.0), ("C#5", 42.0, 44.0), ("D5", 44.0, 45.0), ("F#5", 45.0, 46.0), ("E5", 46.0, 47.0), ("D5", 47.0, 48.8)], -11, .4, .3, grow)
flower = [(50, 0), (64, 0)]
tune("solo", SOLO, [("A4", 51.0, 51.7), ("D5", 51.7, 52.4), ("F#5", 52.4, 54.1)], -9.5, shape=flower)                                         # paintbrush
for n, a, b in (("B3", 54.7, 55.3), ("E4", 55.3, 55.9), ("G4", 55.9, 57.6)): play("horn", HORN, n, a, b, -13, .10, .4 if b < 57 else 1.0, .25, None, True)       # lupine
for n, t in (("D5", 58.15), ("G5", 58.7), ("B5", 59.25), ("D6", 59.75)): harp(n, t, -8, .3, 3)                                                    # seed heads, with the glass below
tune("solo", SOLO, [("B4", 58.7, 60.0), ("C#5", 60.0, 61.35), ("D5", 61.35, 63.6)], -11, shape=[(58, -2), (61.4, 0), (63.6, -6)])
call(61.35, -7, 1.5, .9, .35)

# ---- the deer: one footfall, one note, as in the film ---------------------------------------------------------------------------
stand = climb2[-1][0]
for i, ((t, leg, _), n) in enumerate(zip(climb2, line[2:])): harp(n, t, -9 + 2.5 * i / 15 + (1.5 if leg.startswith("front") else 0), .3, 2.4)
walk = [(64.2, -12), (66.4, -5), (70, -1.5), (71.9, 0), (73.4, -4), (74.6, -9)]
for a, b, bs, ce, vi, vn in ((64.5, 66.4, "B1", ("B2", "F#3"), ("D4",), ()), (66.4, 67.9, "G1", ("G2", "D3"), ("B3", "D4"), ()), (67.9, 69.3, "F#1", ("A2", "D3"), ("A3", "D4"), ("F#4",)),
                             (69.3, 70.6, "E1", ("E2", "B2"), ("G3", "D4"), ("G4", "B4")), (70.6, stand, "A1", ("A2", "E3"), ("A3", "C#4"), ("E4", "A4")), (stand, 74.6, "D2", ("D2", "A2", "F#3"), ("A3", "D4"), ("F#4", "A4"))):
    chord(a, b, [bs], ce, vi, vn, -7, .5, .8 if b < 74 else 1.4, .3, walk)
for n, g in (("D2", 0), ("A2", -3), ("D4", -3), ("F#4", -4), ("A4", -4)): harp(n, stand + .012 * (midi(n) - 38) / 6, -10 + g, .4, 4)

# ---- home: no climax. The violin steps down, and the call returns on single harp strings ----------------------------------------------
rest = [(74.4, -5), (77.5, 0), (80.5, 0), (83, -3), (85.6, -12)]
for a, b, bs, cello, viola in ((74.4, 77.0, "G1", ("G2", "D3"), ("B3", "D4")), (77.0, 78.8, "A1", ("A2", "E3"), ("A3", "C#4")), (78.8, 81.4, "D2", ("D3", "A2"), ("A3", "D4")),
                               (81.4, 83.0, "D2", ("D3", "G2"), ("B3", "D4")), (83.0, 85.3, "D2", ("D3", "A2"), ("A3", "D4"))):
    chord(a, b, [bs], cello, viola, [], -11, .8, .9, .15, rest)
tune("solo", SOLO, [("B4", 74.9, 76.0), ("D5", 76.0, 77.0), ("E5", 77.0, 78.8), ("F#5", 78.8, 79.8), ("E5", 79.8, 80.6), ("D5", 80.6, 81.6), ("B4", 81.6, 82.5), ("A4", 82.5, 85.0)], -10, shape=rest)
for t, n in ((74.6, "G2"), (75.8, "D4"), (77.0, "A2"), (77.9, "E4"), (78.8, "D2"), (78.83, "F#4"), (79.8, "A3"), (81.4, "G2"), (82.2, "D4"), (83.0, "D3"), (83.7, "A3"), (84.4, "D4")): harp(n, t, -13 - 3 * sm(81, 84.5, t), .2, 2.8)

# ---- one soft timpani, bowed glass
TIMP = {"D": ("Timpani3", 1.0265), "A": ("Timpani2", .9009)}
def timp(n, t, level, v, rr=1):
    name, r = TIMP[n]; x, sr = load(str(next(ROOT.glob(f"vcsl/**/{name}_Hit_v{v}_rr{rr}_Sum.wav"))) if v != 3 or rr < 3 else "")
    fr = Fraction(SR / sr / r).limit_denominator(600); y = resample_poly(x[:int(3 * sr)], fr.numerator, fr.denominator, axis=0); y /= np.abs(y).max()
    put(bus["timpani"], y * (db(level - 8) * np.exp(-np.arange(len(y)) / SR / 1.1))[:, None], t)
timp("D", stand, -17, 2); timp("D", 61.35, -14, 2)
GLASS = Inst(W + "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow", r"glass\d" + NOTE + r"_(?P<lay>Slow)")
for n, a, b, g in (("F#5", hoof + .5, 8.4, -23), ("D5", 18.0, 22.4, -23), ("F#5", 31.6, 36.0, -25), ("D5", 57.8, 61.0, -20), ("F#5", 78.8, 82.5, -25)): play("glass", GLASS, n, a, b, g, 1.4, 1.4, .5)

music = {}
for k, (dry, wet, g, p) in DESK.items():
    side = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * np.sqrt(2)
    x = bus[k] * side; music[k] = (x * dry + rev(x, HALL) * wet * .55) * db(g)
low = {"harp": 45, "horn": 70, "violin": 170, "viola": 110, "solo": 180}
for k, f in low.items(): music[k] = band(music[k], f)

# ---- the place: the same gust that moves the plants in film.py ------------------------------------------------------------
from sys import path as _p; _p.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "flightkit"))
FT = np.interp(T, [0, 2.5, 5.5, 8, 10, 18, 64, 72, 74, 86], [0, .92, 2.1, 3.5, 4.7, 20, 47.6, 52.6, 53.4, 65.4])      # the wind's own clock, near enough to the picture's
gust = .55 + .45 * np.sin(.55 * FT + .6); light = np.interp(T, [0, 5, 9, 10, 18, 20, 86], [.2, .4, .9, 1, 1, 1, 1])
# how near the leaves are: with the painting there is no wind at all, over the bare earth almost none, and it comes back with the shrubs and grass
wide = np.interp(T, [0, 9, 10.2, 17.8, 20, 26, 31, 32, 37, 41, 44, 48, 60, 62, 63.6, 64.4, 73.8, 75, 79, 86], [.25, .3, 0, 0, .7, .35, .3, .12, .2, .5, .9, .8, .6, .5, .15, .5, .5, .3, .9, .9])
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
for t, g, p, far in ((6.2, -38, -.7, .85), (22.0, -36, .6, .8), (48.4, -33, -.55, .7), (73.0, -31, .5, .6), (80.2, -36, -.6, .85), (84.2, -33, .65, .8)): put(birds, chickadee(g, p, far), t)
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
    p = (-.18 if "left" in leg else .18) + (.12 if "front" in leg else -.12)
    put(feet, pan(knock(-11 if t < 3 else -17) if ground == "granite" else tread(-15 if t < 12 else -19), p if t > 3 else .06), t)
nature["hooves"] = feet + rev(feet, HILL) * .22

# ---- the making: a tap for each cut of the rock (scene/grow.py: eleven cuts), and leaves opening close by
make = np.zeros((N, 2))
for k in range(11):
    for start, g, p in ((32.9, -21, -.2), (33.5, -25, .25)):
        t = start + 3.1 * (.20 + .48 * (k + .3) / 11); x = knock(g + rs.uniform(-2, 1)); x = x[::1] if k % 2 else np.interp(np.arange(0, len(x), 1.18), np.arange(len(x)), x)
        put(make, pan(x, p + rs.uniform(-.1, .1)), t)
for _ in range(210):
    t = rs.choice([rs.uniform(41.6, 47.5), rs.uniform(42, 46), rs.uniform(47.6, 50.4)]); m = int(rs.uniform(.004, .014) * SR); f = rs.uniform(1800, 6000)
    c = band(rs.normal(size=m + 64), f * .6, min(f * 1.6, 11000))[:m] * np.exp(-np.arange(m) / (m / 4)); put(make, pan(unit(c) * np.exp(-np.arange(m) / (m / 4)) * db(rs.uniform(-46, -36)), rs.uniform(-.8, .8)), t)
nature["making"] = make + rev(make, HILL) * .25

# ---- mix --------------------------------------------------------------------------------------------------------------------
end = 1 - sm(84.6, 85.95, T)
MUSIC, PLACE = 1.0, 1.0
GAIN = 1.267                 # fixed, so changing one scene never moves the level of another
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
        subprocess.run([FF, "-y", "-v", "error", "-i", sys.argv[2], "-i", str(out / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-t", "86",
                        "-movflags", "+faststart", str(out / "film.mp4")], check=True); print(out / "film.mp4")
