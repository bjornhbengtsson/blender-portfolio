"""Play the CC0 instrument recordings (VCSL and VSCO 2 CE, Versilian Studios) at any pitch and length.

The recordings are not in this repo. `python sampler.py fetch` downloads the folders the score uses (about 1 GB)
into studio/sounds/versilian (git ignores it), or set SQUIDSAT_SAMPLES to where they already are.
"""
import os, re, sys, glob, json, urllib.request, urllib.parse
from fractions import Fraction
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from dsp import SR, rs, n2m, fade

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("SQUIDSAT_SAMPLES") or os.path.join(HERE, "..", "..", "..", "studio", "sounds", "versilian")
I, M, C = "Idiophones/Struck Idiophones/", "Membranophones/Struck Membranophones/", "Chordophones/"
LIBS = [
    {"repo": "sgossner/VCSL", "dir": "vcsl", "paths": [
        "LICENSE", I + "Marimba/", I + "Claps/", I + "Shaker, Small/", I + "Woodblock/", I + "Cajon/", I + "Glockenspiel/", I + "Vibraphone/",
        I + "Suspended Cymbal 1/", I + "Mark Trees/", I + "Hand Chimes/", I + "Tambourine 1/", "Idiophones/Friction Idiophones/Wine Glasses/",
        M + "Frame Drum/", M + "Bass Drum 1/", M + "Timpani 1/Hit/", C + "Composite Chordophones/Concert Harp/",
        C + "Zithers/Upright Piano, Knight/Sustains/Player_vl1_", C + "Zithers/Upright Piano, Knight/Sustains/Player_vl2_"]},
    {"repo": "sgossner/VSCO-2-CE", "dir": "vsco", "paths": [
        "LICENSE", "Strings/Violin Section/susVib/", "Strings/Viola Section/susvib/", "Strings/Cello Section/susvib/", "Strings/Violin Section/Pizz/", "Strings/Cello Section/spic/", "Brass/F Horn/sus/"]},
]


def fetch():
    """Download only the files the score uses, straight from GitHub."""
    for lib in LIBS:
        api = "https://api.github.com/repos/%s/git/trees/HEAD?recursive=1" % lib["repo"]
        tree = json.load(urllib.request.urlopen(urllib.request.Request(api, headers={"User-Agent": "sampler"}), timeout=60))["tree"]
        want = [e["path"] for e in tree if e["type"] == "blob" and any(e["path"].startswith(p) for p in lib["paths"])]
        for k, p in enumerate(want):
            dst = os.path.join(ROOT, lib["dir"], p)
            if os.path.exists(dst) and os.path.getsize(dst) > 0: continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            url = "https://raw.githubusercontent.com/%s/HEAD/%s" % (lib["repo"], urllib.parse.quote(p))
            with open(dst, "wb") as fh: fh.write(urllib.request.urlopen(url, timeout=180).read())
            print("\r%s %d/%d" % (lib["dir"], k + 1, len(want)), end="")
        print()
    print("samples in", os.path.abspath(ROOT))


_files, _notes = {}, {}


def load(path):
    """Read a recording as stereo float at its own rate, peak 1, with the silence before the first sound removed."""
    if path not in _files:
        x, sr = sf.read(path, dtype="float32", always_2d=True)
        if x.shape[1] == 1: x = np.repeat(x, 2, 1)
        x = x[:, :2]; pk = np.abs(x).max() + 1e-12
        on = np.argmax(np.abs(x).max(1) > pk * 0.02); on = max(0, on - int(0.003 * sr))
        _files[path] = (x[on:] / pk, sr)
    return _files[path]


def repitch(x, ratio):
    """Play x faster by `ratio` (higher pitch, shorter)."""
    if abs(ratio - 1) < 1e-4: return x.astype(np.float64)
    fr = Fraction(1 / ratio).limit_denominator(400)
    return resample_poly(x.astype(np.float64), fr.numerator, fr.denominator, axis=0)


def cents_off(path, nominal_hz):
    """How far a recording is from the note it is named for, in cents (0 when that cannot be told)."""
    x, sr = load(path); m = x.mean(1); a = int(0.10 * sr); n = 131072; seg = m[a:a + n]
    if len(seg) < n: seg = np.pad(seg, (0, n - len(seg)))
    sp = np.abs(np.fft.rfft(seg * np.hanning(n))); best = (0.0, 0.0)
    for h in (1, 2):                                                     # the fundamental, or failing that the octave above it
        c = nominal_hz * h; i0, i1 = int(c * 0.955 * n / sr), int(c * 1.047 * n / sr) + 2
        if i1 >= len(sp) or i0 < 2: continue
        i = i0 + int(np.argmax(sp[i0:i1]))
        if sp[i] > best[0] and 0 < i < len(sp) - 1:
            y0, y1, y2 = np.log(sp[i - 1:i + 2] + 1e-12); d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
            best = (sp[i], 1200 * np.log2((i + d) * sr / n / c))
        if h == 1 and best[0] > 0.2 * sp.max(): break
    return float(best[1]) if abs(best[1]) < 45 and nominal_hz > 120 else 0.0


def pitch_of(path, lo=40.0, hi=2500.0):
    """The recording's fundamental in Hz: the lowest clear peak that the strongest peak is a whole multiple of."""
    x, sr = load(path); m = x.mean(1); a = int(0.08 * sr); seg = m[a:a + 65536]
    if len(seg) < 65536: seg = np.pad(seg, (0, 65536 - len(seg)))
    sp = np.abs(np.fft.rfft(seg * np.hanning(65536))); fr = np.fft.rfftfreq(65536, 1 / sr); sp[(fr < lo) | (fr > hi * 4)] = 0
    top = fr[np.argmax(sp)]; best = top
    for k in (2, 3, 4, 5, 6):
        c = top / k
        if c < lo: break
        i = np.argmin(np.abs(fr - c)); loc = sp[max(0, i - 3):i + 4].max()
        if loc > 0.12 * sp.max(): best = fr[max(0, i - 3) + np.argmax(sp[max(0, i - 3):i + 4])]
    return float(best)


def f2m(fr):
    return 69 + 12 * np.log2(fr / 440.0)


class Kit:
    """Unpitched hits: named groups of files, played round-robin."""
    def __init__(self, folder, groups):
        self.g = {}
        for name, pat in groups.items():
            files = sorted(glob.glob(os.path.join(ROOT, folder, pat)))
            if not files: raise FileNotFoundError(f"no samples for {name}: {folder}/{pat} (run: python sampler.py fetch)")
            self.g[name] = files
        self.i = {k: 0 for k in self.g}

    def hit(self, name, tune=1.0, dur=None, rel=0.05, which=None):
        files = self.g[name]; k = self.i[name] % len(files) if which is None else which % len(files); self.i[name] += 1
        key = (files[k], round(tune, 4), dur)
        if key not in _notes:
            x, sr = load(files[k])
            if dur: x = x[:int((dur + rel) * sr * tune) + 64]
            y = repitch(x, tune * sr / SR)
            if dur: y = y[:int((dur + rel) * SR)]
            _notes[key] = fade(y.copy(), 0.0, min(rel, len(y) / SR / 2))
        return _notes[key]


class Inst:
    """Pitched instrument: the nearest recorded note is repitched. Layers (soft to loud) are chosen by vel 0..1.
    The octave the file names use is checked against the sound itself, because the libraries do not agree on it."""
    def __init__(self, folder, pattern, layers=None, sustain=False, glob_pat="*.wav", longest=8.0, octave=None, retune=False):
        self.notes = {}; self.sustain = sustain; self.layers = layers; self.longest = longest
        rx = re.compile(pattern); found = []
        for p in sorted(glob.glob(os.path.join(ROOT, folder, glob_pat))):
            m = rx.search(os.path.basename(p))
            if m: found.append((n2m(m.group("note")), m.groupdict().get("lay") or "", p))
        if not found: raise FileNotFoundError(f"no samples in {folder} (run: python sampler.py fetch)")
        if octave is None:
            mid = sorted(found)[len(found) // 3: len(found) // 3 + 5]
            octave = int(np.median([round((f2m(pitch_of(p)) - k) / 12.0) for k, _, p in mid]))
        self.octave = octave
        for k, lay, p in found: self.notes.setdefault(k + 12 * octave, {}).setdefault(lay, []).append(p)
        self.keys = np.array(sorted(self.notes))
        self.fix = {p: cents_off(p, 440.0 * 2 ** ((k + 12 * octave - 69) / 12)) for k, _, p in found} if retune else {}   # some recordings are not quite on their note

    def note(self, midi, dur=None, vel=0.7, att=0.0, rel=0.12):
        """midi may be fractional. Returns a stereo clip, peak near 1 (the layer carries the loudness, the caller the gain)."""
        k = int(self.keys[np.argmin(np.abs(self.keys - midi))]); lays = self.notes[k]
        order = [l for l in (self.layers or sorted(lays)) if l in lays] or sorted(lays)
        lay = order[min(len(order) - 1, int(vel * len(order)))]
        path = lays[lay][rs.randint(len(lays[lay]))]
        d = None if dur is None else round(dur, 2)
        key = (path, round(midi, 3), d, att, rel)
        if key not in _notes:
            x, sr = load(path); ratio = 2 ** ((midi - k - self.fix.get(path, 0.0) / 100) / 12) * sr / SR
            want = self.longest if d is None else d + rel
            x = x[:int(want * SR * ratio) + 64] if not (self.sustain and d is not None) else x
            y = repitch(x, ratio); n = int(want * SR)
            if len(y) < n and self.sustain:                              # hold longer than the recording: cross-fade a loop of its middle
                a, b = int(len(y) * 0.30), int(len(y) * 0.80); seg = y[a:b]; xf = min(int(0.5 * SR), len(seg) // 3)
                out = y[:b].copy()
                while len(out) < n:
                    out[-xf:] = out[-xf:] * np.linspace(1, 0, xf)[:, None] + seg[:xf] * np.linspace(0, 1, xf)[:, None]
                    out = np.concatenate([out, seg[xf:]])
                y = out
            y = y[:n]
            _notes[key] = fade(y.copy(), att, min(rel, len(y) / SR / 2))
        return _notes[key]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "fetch": fetch()
