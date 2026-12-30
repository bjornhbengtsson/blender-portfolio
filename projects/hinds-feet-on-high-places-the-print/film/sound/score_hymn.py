"""A third soundtrack for the print video: the old hymn tune MARTYRDOM, for Psalm 42, "As pants the hart for cooling streams".
Hugh Wilson, about 1800; this form Robert A. Smith, Edinburgh 1825. Public domain. Read note by note from the 1825 printing
(hymnologyarchive.com/alas-and-did-my-saviour-bleed, figure 3) and moved from B flat to D. The harmony and setting are new.

    python score_hymn.py OUT_FOLDER       mix.wav, music.wav, nature.wav

A bar is three beats, 2.25 seconds, so four bars are 9 seconds and the lines meet the picture:
  0  the harp alone     6.25  line 1, flute: at work          15.25  line 2, solo violin: the details
 22  line 3, both: the whole painting and the verse        31  line 4, flute: on the wall     38.5  Amen, G to D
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
FLUTE = Inst("vsco/Woodwinds/Flute/susvib", r"susvib" + NOTE + r"_v(?P<lay>\d)")
HARP = Inst(W + "Chordophones/Composite Chordophones/Concert Harp", "KSHarp" + NOTE + r"_(?P<lay>mf|mp|p|f)", struck=True, octave=0)

HALL, HILL = space(2.9, 140, 7500, .028, 4), space(1.3, 250, 5000, .035, 9)
#        dry  hall  gain dB  left/right
DESK = {"bass": (.80, .30, 0, .25), "cello": (.75, .42, 0, .30), "viola": (.70, .50, 0, .12), "violin": (.65, .55, 0, -.28), "solo": (.70, .60, 0, -.05), "horn": (.45, .80, 0, -.20), "harp": (.85, .45, 0, -.10), "flute": (.62, .60, 0, .10)}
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


def tune(who, inst, notes, level, att=.2, loud=.25, shape=None):
    """A line: (note, from, to), each running into the next."""
    for i, (n, a, b) in enumerate(notes): play(who, inst, n, a, b, level, att, .35 if i < len(notes) - 1 else 1.1, loud, shape)


# ---- the hymn ---------------------------------------------------------------------------------------------------------
BEAT = .75
bar = lambda n: 7 + 2.25 * n
CH = {"D": ("D2", ("D2", "A2"), ("F#3", "D4"), "D2 A2 D3 F#3 A3 D4"), "D/F#": ("F#1", ("F#2", "D3"), ("A3", "D4"), "F#2 A2 D3 A3 D4 F#4"), "D/A": ("A1", ("A2", "D3"), ("F#3", "D4"), "A2 D3 F#3 A3 D4 F#4"),
      "G": ("G1", ("G2", "D3"), ("B3", "D4"), "G2 D3 G3 B3 D4 G4"), "A": ("A1", ("A2", "E3"), ("A3", "C#4"), "A2 E3 A3 C#4 E4 A4"), "A/C#": ("C#2", ("C#3", "A2"), ("E3", "A3"), "C#3 E3 A3 C#4 E4 A4"),
      "Bm": ("B1", ("B2", "F#3"), ("B3", "D4"), "B2 F#3 B3 D4 F#4 B4"), "Em": ("E1", ("E2", "B2"), ("G3", "D4"), "E2 B2 G3 B3 D4 G4")}
HARMONY = {-3: "D:3", -2: "Bm:3", -1: "G:2 A:1", 0: "D:2 G:1", 1: "D/F#:2 Bm:1", 2: "D/A:2 A:1", 3: "D:2 D/F#:1", 4: "D:2 Bm:1", 5: "G:2 D/F#:1", 6: "A:2 A/C#:1", 7: "D:2 A/C#:1",
           8: "Bm:2 D/F#:1", 9: "G:2 D/F#:1", 10: "A:2 D/F#:1", 11: "D:1 G:1 Em:1", 12: "D/A:2 A:1", 13: "D:3", 14: "G:3", 15: "D:3"}
arc = [(0, -5), (4, -3), (7, -2), (16, -1), (22, 0), (30, 0), (33, -2), (38.5, -4), (40.75, -6), (43, -9)]
at = lambda t: float(np.interp(t, *zip(*arc)))

for b, cs in HARMONY.items():
    t = bar(b)
    for c in cs.split():
        n, q = c.split(":"); q = int(q); bs, ce, vi, h = CH[n]; h = h.split(); top = {"D": "F#4", "D/F#": "F#4", "D/A": "F#4", "G": "G4", "A": "E4", "A/C#": "E4", "Bm": "F#4", "Em": "G4"}[n]
        chord(t, t + q * BEAT, [bs], ce, vi, (top,) if 4 <= b <= 10 else (), -10.5, .4 if q > 1 else .28, .7, .25, arc)
        for k in range(2 * q if b < 15 else 5):
            u = t + k * BEAT / 2 * (1.0 if b < 15 else 1.12); harp(h[{1: (0, 3), 2: (0, 2, 3, 4), 3: (0, 2, 3, 4, 5, 4)}[q][k]], u + rs.uniform(-.008, .008), -7.5 + at(u) + (1.5 if k == 0 else -.8 * (k % 2)), .3, 2.8)
        t += q * BEAT


def sing(who, inst, start, words, level, att=.12, loud=.3):
    """The tune, written as (note, beats). A dash is a breath."""
    t, notes = start, []
    for w in words.split():
        n, q = w.split(":"); d = float(q) * BEAT
        if n != "-": notes.append((n, t, t + d))
        t += d
    tune(who, inst, notes, level, att, loud, arc)


up = lambda n: bar(n) - BEAT                                                   # each line starts on the beat before its bar
sing("flute", FLUTE, up(0), "A4:1  D5:2 B4:1  A4:2 D5:.5 E5:.5  F#5:2 E5:1  D5:1.8", -6.5)
sing("solo", SOLO, up(4), "F#5:1  A5:2 F#5:.5 E5:.5  D5:2 F#5:1  E5:1.8", -9, .2)
sing("solo", SOLO, up(7), "A5:1  F#5:2 E5:1  D5:2 F#5:1  G5:2 F#5:1  E5:1.8", -8.5, .2)
sing("flute", FLUTE, up(7), "E5:1  D5:2 C#5:1  B4:2 D5:1  B4:2 D5:1  C#5:1.8", -12)                       # under the violin
sing("flute", FLUTE, up(11), "F#5:1  A4:1 B4:1 D5:.5 E5:.5  F#5:2 E5:1  D5:3", -7)
sing("solo", SOLO, bar(14), "D5:3  D5:1.8", -13, .3, .2); sing("flute", FLUTE, bar(14), "B4:3  A4:2", -9.5, .3)          # Amen
play("horn", HORN, "A3", bar(7), bar(8), -17, .5, .8, .2, arc); play("horn", HORN, "F#3", bar(8), bar(9), -17, .5, .9, .2, arc)

music = {}
for k, (dry, wet, g, p) in DESK.items():
    side = np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * np.sqrt(2)
    x = bus[k] * side; music[k] = (x * dry + rev(x, HALL) * wet * .55) * db(g)
low = {"harp": 45, "horn": 70, "flute": 200, "violin": 170, "viola": 110, "solo": 180}
for k, f in low.items(): music[k] = band(music[k], f)

# ---- the place: the same gust that moves the plants in film.py ------------------------------------------------------------
gust = .55 + .45 * np.sin(.55 * (T - 13) + .6); light = np.ones(N)                                    # the same gust that moves the leaves in wall.py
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
for t, g, p, far in ((2.2, -30, .5, .6), (39.6, -32, -.55, .7)): put(birds, chickadee(g, p, far), t)
nature["birds"] = birds


# ---- mix --------------------------------------------------------------------------------------------------------------------
end = 1 - sm(41.8, 42.95, T)
MUSIC, PLACE = 1.0, 1.0
GAIN = 1.14                 # fixed, so changing one scene never moves the level of another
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
