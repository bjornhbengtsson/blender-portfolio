"""Shared signal tools for the SquidSat soundtrack. Everything is synthesised: no recordings, nothing to license."""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve

SR = 48000
FRAMES = 5184
SEC = FRAMES / 30.0            # 172.8 s, the picture lock
N = int(round(SEC * SR))       # 8,294,400 samples
rs = np.random.RandomState(2026)
TAU = 2 * np.pi


def tc(m, s, f=0):
    """Cue-sheet timecode (minutes, seconds, frames at 30 fps) to seconds."""
    return m * 60 + s + f / 30.0


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def n2m(name):
    """'F#4' -> 66."""
    p = NOTE[name[0]]; i = 1
    while name[i] in "#b":
        p += 1 if name[i] == "#" else -1; i += 1
    return p + 12 * (int(name[i:]) + 1)


def f(name):
    return hz(n2m(name))


# ---------------------------------------------------------------- envelopes and basics
def sm(a, b, t):
    """Smoothstep from 0 at a to 1 at b."""
    u = np.clip((t - a) / (b - a + 1e-12), 0, 1); return u * u * (3 - 2 * u)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def adsr(n, a, d, s, r, curve=1.0):
    """n samples total; release is the last r seconds."""
    a_, d_, r_ = int(a * SR), int(d * SR), int(r * SR)
    a_ = max(1, min(a_, n)); r_ = max(1, min(r_, n - 1)) if n > 1 else 1
    e = np.full(n, s, dtype=np.float64)
    e[:a_] = np.linspace(0, 1, a_, endpoint=False) ** curve
    d_ = min(d_, max(0, n - a_))
    if d_ > 0: e[a_:a_ + d_] = s + (1 - s) * np.exp(-np.arange(d_) / (d_ / 4.0))
    rel = np.linspace(1, 0, r_) ** 1.5
    e[n - r_:] *= rel
    return e


def fade(x, a=0.004, r=0.004):
    n = len(x); a_ = min(int(a * SR), n // 2); r_ = min(int(r * SR), n // 2)
    w = np.ones(n)
    if a_ > 0: w[:a_] = np.linspace(0, 1, a_)
    if r_ > 0: w[n - r_:] = np.linspace(1, 0, r_)
    return x * (w if x.ndim == 1 else w[:, None])


def noise(n, ch=1):
    return rs.normal(size=(n, ch)) if ch > 1 else rs.normal(size=n)


def pink(n):
    """Pink noise by shaping white noise in the frequency domain."""
    X = np.fft.rfft(rs.normal(size=n)); k = np.arange(len(X)); k[0] = 1
    x = np.fft.irfft(X / np.sqrt(k), n); return x / (np.abs(x).max() + 1e-12)


def unit(x):
    return x / (np.sqrt((x ** 2).mean()) + 1e-12)


def peak(x, lvl=1.0):
    return x * (lvl / (np.abs(x).max() + 1e-12))


def band(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi: x = sosfilt(butter(o, min(hi, SR * 0.49), "low", fs=SR, output="sos"), x, axis=0)
    return x


def bp(x, fc, q=4.0):
    lo, hi = fc / (1 + 0.5 / q), min(fc * (1 + 0.5 / q), SR * 0.49)
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def slow(rate, n, lo=0.0, hi=1.0):
    """A wandering curve between lo and hi, for swells and drift."""
    pad = int(2 * SR / max(rate, 0.05))
    x = sosfilt(butter(2, rate, "low", fs=SR, output="sos"), rs.normal(size=n + pad))[pad:]
    x = (x - x.min()) / (x.max() - x.min() + 1e-12); return lo + (hi - lo) * x


def pan(m, p):
    """Mono to stereo, constant power. p in -1..1, a number or a curve."""
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.stack([m * np.cos(a), m * np.sin(a)], -1)


def width(x, w):
    """Scale the side signal of a stereo clip."""
    m, s = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2 * w
    return np.stack([m + s, m - s], -1)


def put(bus, clip, t, g=1.0, p=None):
    """Add a clip to a stereo bus at time t (seconds). Mono clips are panned by p."""
    c = pan(clip, 0.0 if p is None else p) if clip.ndim == 1 else clip
    i = int(round(t * SR))
    if i < 0: c = c[-i:]; i = 0
    n = min(len(c), len(bus) - i)
    if n > 0: bus[i:i + n] += c[:n] * g


def bus():
    return np.zeros((N, 2))


# ---------------------------------------------------------------- oscillators
@njit(cache=True)
def _saw(freq, ph0):
    n = len(freq); out = np.empty(n); ph = ph0
    for i in range(n):
        dt = freq[i] / 48000.0
        v = 2.0 * ph - 1.0
        if ph < dt:
            x = ph / dt; v -= x + x - x * x - 1.0
        elif ph > 1.0 - dt:
            x = (ph - 1.0) / dt; v -= x * x + x + x + 1.0
        out[i] = v
        ph += dt
        if ph >= 1.0: ph -= 1.0
    return out


def saw(freq, n=None, ph=None):
    """Band-limited sawtooth (polyBLEP). freq is a number or a per-sample curve."""
    if np.isscalar(freq): freq = np.full(n, float(freq))
    return _saw(np.ascontiguousarray(freq, dtype=np.float64), rs.uniform() if ph is None else ph)


@njit(cache=True)
def _pulse(freq, pw, ph0):
    n = len(freq); out = np.empty(n); ph = ph0
    for i in range(n):
        dt = freq[i] / 48000.0
        w = pw[i]
        v = 1.0 if ph < w else -1.0
        # rising edge at 0
        if ph < dt:
            x = ph / dt; v += x + x - x * x - 1.0
        elif ph > 1.0 - dt:
            x = (ph - 1.0) / dt; v += x * x + x + x + 1.0
        # falling edge at w
        p2 = ph - w
        if p2 < 0.0: p2 += 1.0
        if p2 < dt:
            x = p2 / dt; v -= x + x - x * x - 1.0
        elif p2 > 1.0 - dt:
            x = (p2 - 1.0) / dt; v -= x * x + x + x + 1.0
        out[i] = v
        ph += dt
        if ph >= 1.0: ph -= 1.0
    return out


def pulse(freq, n=None, pw=0.5, ph=None):
    if np.isscalar(freq): freq = np.full(n, float(freq))
    if np.isscalar(pw): pw = np.full(len(freq), float(pw))
    return _pulse(np.ascontiguousarray(freq, dtype=np.float64), np.ascontiguousarray(pw, dtype=np.float64),
                  rs.uniform() if ph is None else ph)


def sine(freq, n=None, ph=0.0):
    if np.isscalar(freq): return np.sin(TAU * freq * np.arange(n) / SR + ph)
    return np.sin(TAU * np.cumsum(freq) / SR + ph)


# ---------------------------------------------------------------- time-varying filter (TPT state variable)
@njit(cache=True)
def _svf(x, fc, q, mode):
    n = len(x); out = np.empty(n); s1 = 0.0; s2 = 0.0
    for i in range(n):
        g = np.tan(np.pi * min(fc[i], 22000.0) / 48000.0)
        k = 1.0 / q[i]
        a1 = 1.0 / (1.0 + g * (g + k)); a2 = g * a1; a3 = g * a2
        v3 = x[i] - s2
        v1 = a1 * s1 + a2 * v3
        v2 = s2 + a2 * s1 + a3 * v3
        s1 = 2.0 * v1 - s1; s2 = 2.0 * v2 - s2
        if mode == 0: out[i] = v2                      # low
        elif mode == 1: out[i] = v1                    # band
        else: out[i] = x[i] - k * v1 - v2              # high
    return out


def svf(x, fc, q=0.707, mode="lp"):
    """Filter whose cutoff can move every sample. Works on mono or stereo."""
    n = len(x)
    fc = np.full(n, float(fc)) if np.isscalar(fc) else np.ascontiguousarray(fc, dtype=np.float64)
    q = np.full(n, float(q)) if np.isscalar(q) else np.ascontiguousarray(q, dtype=np.float64)
    m = {"lp": 0, "bp": 1, "hp": 2}[mode]
    if x.ndim == 1: return _svf(np.ascontiguousarray(x, dtype=np.float64), fc, q, m)
    return np.stack([_svf(np.ascontiguousarray(x[:, k], dtype=np.float64), fc, q, m) for k in (0, 1)], -1)


@njit(cache=True)
def _comb(x, delay, fb, damp):
    n = len(x); out = np.empty(n); L = 1 << 16; buf = np.zeros(L); w = 0; lp = 0.0
    for i in range(n):
        d = delay[i]; r = w - d
        i0 = int(np.floor(r)); fr = r - i0
        y = buf[i0 & (L - 1)] * (1 - fr) + buf[(i0 + 1) & (L - 1)] * fr
        lp = y + damp * (lp - y)
        v = x[i] + fb * lp
        buf[w & (L - 1)] = v; out[i] = y; w += 1
    return out


def comb(x, delay_s, fb=0.6, damp=0.3):
    """Feedback comb / modulated delay (flanger, tuned resonator, doppler). delay_s number or curve, in seconds."""
    d = np.full(len(x), float(delay_s)) if np.isscalar(delay_s) else np.asarray(delay_s, dtype=np.float64)
    return _comb(np.ascontiguousarray(x, dtype=np.float64), np.ascontiguousarray(np.maximum(d * SR, 1.0)), fb, damp)


def chorus(x, depth=0.004, rate=0.35, mix=0.5, base=0.012):
    """Mono or stereo in, stereo out."""
    if x.ndim == 1: x = np.stack([x, x], -1)
    n = len(x); t = np.arange(n) / SR; out = np.empty_like(x)
    for k in (0, 1):
        d = base + depth * (0.5 + 0.5 * np.sin(TAU * rate * (1 + 0.13 * k) * t + k * 2.1))
        out[:, k] = x[:, k] * (1 - mix) + mix * comb(x[:, k], d, 0.0, 0.0)
    return out


def echo(x, time, fb=0.4, mix=0.35, hi=3500, cross=True, taps=6):
    """Stereo ping-pong echo, darkening as it repeats."""
    if x.ndim == 1: x = np.stack([x, x], -1)
    d = int(time * SR); out = np.zeros((len(x) + d * taps, 2)); out[:len(x)] += x
    wet = x.copy(); g = mix
    for k in range(taps):
        wet = band(wet, 180, hi)
        if cross: wet = wet[:, ::-1]
        s = d * (k + 1); out[s:s + len(wet)] += wet * g; g *= fb
    return out


def soft(x, drive=1.0):
    return np.tanh(x * drive) / np.tanh(drive) if drive > 0 else x


# ---------------------------------------------------------------- spaces (convolution reverbs)
def space(decay, lo=120, hi=7000, pre=0.012, bright=0.5, seed=1, early=0.0):
    """Stereo impulse response: decaying noise whose top end dies sooner than its body."""
    r = np.random.RandomState(seed); n = int((decay * 1.6 + pre) * SR); t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for (blo, bhi, k) in ((lo, 500, 1.0), (500, 2000, 0.85), (2000, hi, bright)):
        if blo >= bhi: continue
        x = r.normal(size=(n, 2)) * np.exp(-t / (decay * k / 6.9))[:, None]
        ir += sosfilt(butter(2, [blo, min(bhi, SR * 0.49)], "band", fs=SR, output="sos"), x, axis=0)
    ir *= sm(0, 0.010 + decay * 0.01, t)[:, None]
    if early > 0:
        for k in range(9):
            i = int(r.uniform(0.004, 0.06) * SR); ir[i, r.randint(2)] += early * r.uniform(0.3, 1.0) * r.choice([-1, 1]) * 40
    p = int(pre * SR)
    if p: ir = np.concatenate([np.zeros((p, 2)), ir])[:n]
    return ir / np.sqrt((ir ** 2).sum(0)).mean()


def rev(x, ir, wet=0.3, dry=1.0, tail=True):
    """Convolve stereo x with ir; returns same length as x (tail kept only inside the clip)."""
    w = np.stack([fftconvolve(x[:, k], ir[:, k]) for k in (0, 1)], -1)
    if tail:
        out = np.zeros((len(w), 2)); out[:len(x)] = x * dry; out += w * wet; return out
    return x * dry + w[:len(x)] * wet


# ---------------------------------------------------------------- tempo map
class Grid:
    """Beats to seconds through anchor points: [(beat, seconds), ...], straight lines between."""
    def __init__(self, anchors):
        self.b = np.array([a[0] for a in anchors], float); self.s = np.array([a[1] for a in anchors], float)

    def __call__(self, beat):
        return float(np.interp(beat, self.b, self.s))

    def dur(self, beat, beats):
        return self(beat + beats) - self(beat)
