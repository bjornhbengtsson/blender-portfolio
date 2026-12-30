"""Plays the CC0 orchestra recordings (VCSL and VSCO 2 CE, Versilian Studios) and holds the shared sound tools.

    python players.py          download the recordings in LIBS into studio/sounds/versilian (git ignores it)

Needs only numpy and scipy. Every recording is measured: its real octave, its tuning and its loudness, because the
libraries do not agree on octave names and not every note is in tune.
"""
import glob, json, os, re, sys, time, urllib.parse, urllib.request, warnings
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR, SEC = 48000, 30.0
N = int(SEC * SR)
rs = np.random.RandomState(1833)
STUDIO = next((p / "studio" for p in Path(__file__).resolve().parents if (p / "studio" / "SOUNDS.md").exists()), Path.home())
ROOT = Path(os.environ.get("SCORE_SAMPLES") or STUDIO / "sounds" / "versilian")
LIBS = [     # only what this film plays: change it for the next one
    ("sgossner/VCSL", "vcsl", ["LICENSE", "Chordophones/Composite Chordophones/Concert Harp/", "Membranophones/Struck Membranophones/Timpani 1/Hit/",
                               "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow/"]),
    ("sgossner/VSCO-2-CE", "vsco", ["LICENSE", "Strings/Cello Section/susvib/", "Strings/Viola Section/susvib/", "Strings/Violin Section/susVib/",
                                    "Strings/Solo Contrabass/SusVib/", "Strings/Solo Violin/Arco Vib/", "Brass/F Horn/sus/"]),
]


def fetch():
    head = {"User-Agent": "sampler"}
    for repo, folder, paths in LIBS:
        api = f"https://api.github.com/repos/{repo}/git/trees/HEAD?recursive=1"
        tree = json.load(urllib.request.urlopen(urllib.request.Request(api, headers=head), timeout=60))["tree"]
        for e in tree:
            out = ROOT / folder / e["path"]
            if e["type"] != "blob" or not any(e["path"].startswith(p) for p in paths) or (out.exists() and out.stat().st_size == e["size"]):
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://raw.githubusercontent.com/{repo}/HEAD/" + urllib.parse.quote(e["path"])
            out.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=180).read())
            print(out.name)


# ---- small tools --------------------------------------------------------------------------------------------------
db = lambda x: 10 ** (x / 20)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def midi(name):
    k = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0]]
    sharp = name.count("#")
    return k + sharp + 12 * (int(name[1 + sharp:]) + 1)


def sm(a, b, t):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def band(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x, axis=0)
    return x


def unit(x): return x / (np.sqrt((x ** 2).mean()) + 1e-12)


def noise(n, ch=2): return rs.normal(size=(n, ch) if ch > 1 else n)


def slow(rate, n=N):
    """A wandering 0..1 curve, for gusts."""
    x = band(rs.normal(size=n + 6 * SR), None, rate)[6 * SR:]
    return (x - x.min()) / (x.max() - x.min())


def pan(m, p):
    a = (p + 1) * np.pi / 4
    return np.stack([m * np.cos(a), m * np.sin(a)], -1)


def put(bus, clip, t):
    i = int(round(t * SR))
    if i < 0: clip, i = clip[-i:], 0
    n = min(len(clip), len(bus) - i)
    if n > 0: bus[i:i + n] += clip[:n]


def space(decay, lo, hi, pre=.02, seed=1):
    """A hall or a hillside: decaying noise whose top dies before its body."""
    r = np.random.RandomState(seed); n = int((decay * 1.5 + pre) * SR); t = np.arange(n) / SR; ir = 0
    for a, b, k in ((lo, 500, 1.), (500, 2200, .8), (2200, hi, .45)):
        ir = ir + band(r.normal(size=(n, 2)) * np.exp(-6.9 * t / (decay * k))[:, None], a, b)
    ir *= sm(0, .03, t)[:, None]
    ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir])[:n]
    return ir / np.sqrt((ir ** 2).sum(0))


def rev(x, ir): return np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], -1)


# ---- the players --------------------------------------------------------------------------------------------------
_wav = {}


def load(path):
    if path not in _wav:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sr, x = wavfile.read(path)
        x = x.astype(np.float64) / (np.iinfo(x.dtype).max if x.dtype.kind == "i" else 1.0)
        x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x[:, :2]
        loud = np.abs(x).max(1); on = max(0, int(np.argmax(loud > .02 * loud.max())) - int(.004 * sr))
        _wav[path] = (x[on:], sr)
    return _wav[path]


def f0(path, guess):
    """The recording's real pitch near one of the octaves of guess, in Hz, by autocorrelation."""
    x, sr = load(path); m = x.mean(1); a = int(.25 * sr); m = m[a:a + int(1.2 * sr)]
    m = m - m.mean(); n = 2 ** int(np.ceil(np.log2(2 * len(m))))
    ac = np.fft.irfft(np.abs(np.fft.rfft(m, n)) ** 2)[:len(m)]; ac /= ac[0]; ac /= 1 - np.arange(len(m)) / len(m) * .98
    best = []
    for o in (-1, 0, 1, 2):
        lag = sr / (guess * 2 ** o); lo, hi = int(lag * .965), int(np.ceil(lag * 1.036)) + 1
        if lo < 8: continue
        i = lo + int(np.argmax(ac[lo:hi])); y = ac[i - 1:i + 2]
        d = .5 * (y[0] - y[2]) / (y[0] - 2 * y[1] + y[2] + 1e-15)
        best.append((ac[i], sr / (i + np.clip(d, -1, 1)), o))
    top = max(b[0] for b in best)
    return max((b for b in best if b[0] > .86 * top), key=lambda b: b[1])      # the shortest period that explains it


class Inst:
    def __init__(self, folder, pattern, struck=False, octave=None):
        rx = re.compile(pattern); found = []; self.struck = struck
        for p in sorted(glob.glob(str(ROOT / glob.escape(folder) / "*.wav"))):
            m = rx.search(os.path.basename(p))
            if m: found.append((midi(m["note"]), int(m["lay"]) if (m["lay"] or "").isdigit() else {"p": 0, "mp": 0, "mf": 1, "f": 2}.get(m["lay"], 1), p))
        if not found: raise FileNotFoundError(f"nothing in {ROOT / folder}: run python players.py")
        self.octave = octave if octave is not None else int(np.median([f0(p, hz(k))[2] for k, _, p in found]))
        self.notes = {}
        for k, lay, p in found: self.notes.setdefault(k + 12 * self.octave, []).append((lay, p))
        self.name = folder

    def clip(self, note, dur, loud=.5, rel=.4, speak=False):
        """A stereo clip dur + rel long at the exact pitch, and at one loudness for every recording.
        speak keeps the player's own attack; otherwise the clip starts once the note has bloomed, since soft bows take 1 to 2 s."""
        want = midi(note) if isinstance(note, str) else note
        k = min(self.notes, key=lambda q: abs(q - want) + (.4 if q > want else 0)); lays = sorted(self.notes[k])
        path = lays[min(int(loud * len(lays)), len(lays) - 1)][1]
        x, sr = load(path); r, f, o = f0(path, hz(k)); cents = 1200 * np.log2(f / hz(k))
        cents = cents if o == 0 and abs(cents) < 50 and r > .5 else 0.
        ratio = 2 ** ((want - k - cents / 100) / 12) * sr / SR
        need = int((dur + rel) * SR * ratio) + 256
        if not (self.struck or speak):
            w = sr // 20; e = np.sqrt(np.convolve((x[:4 * sr] ** 2).mean(1), np.ones(w) / w, "same")); x = x[int(np.argmax(e > .7 * e.max())):]
        if not self.struck and len(x) < need:                                     # hold on: cross-fade a loop of its middle
            a, b = int(len(x) * .35), int(len(x) * .80); seg = x[a:b]; xf = len(seg) // 3; w = np.linspace(0, np.pi / 2, xf)[:, None]; y = x[:b].copy()
            while len(y) < need:
                y[-xf:] = y[-xf:] * np.cos(w) + seg[:xf] * np.sin(w); y = np.concatenate([y, seg[xf:]])
            x = y
        fr = Fraction(1 / ratio).limit_denominator(600)
        y = resample_poly(x[:need], fr.numerator, fr.denominator, axis=0)[:int((dur + rel) * SR)]
        if self.struck: return y / np.abs(y).max()
        body = y[int(.15 * SR):max(int(dur * SR), int(.4 * SR))]
        return y / (np.sqrt((body ** 2).mean()) + 1e-9) * .12


if __name__ == "__main__":
    fetch()
