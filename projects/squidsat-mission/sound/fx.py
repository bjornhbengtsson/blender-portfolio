"""Sound effects for the SquidSat film: mechanical, electrical, station and space.

Built on the Squid Debugger film's sounds (film/sound/score.py in the squid-debugger repo): its SFX Kit latches, switches and
locks for every part and mechanism, and its travelling mains hum and fizz for current in the traces. The rest is synthesised here.

Times come from the cue list (minutes:seconds:frames at 30 fps) and from measuring the picture itself:
motion.npy holds how much each frame differs from the one before, so parts land when the picture moves.

Impacts are built from one modal engine (a struck object is a set of damped modes; a harder, faster hit is brighter).
In orbit there is no air: everything there is heard through the spacecraft's own structure.
"""
import os, json
import numpy as np
from dsp import *
import inst

HERE = os.path.dirname(os.path.abspath(__file__))
MOT = np.load(os.path.join(HERE, "motion.npy")).astype(np.float64)       # one value per frame
PARTS = json.load(open(os.path.join(HERE, "parts.json")))                # every part that lands in the film: [seconds, size in mm, left-right], from the scene script
BEAT = 0.55                                                               # the assembly's beat, shared with the score
PENT = [f(x) for x in ("D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6", "A6", "B6", "D7")]
D = lambda d: 10 ** (d / 20.0)                                            # dB to gain

ROUTE = {  # layer: (dry, room send, void send)
    "room": (1.0, 0.0, 0.0), "parts": (1.0, 0.30, 0.0), "moves": (1.0, 0.14, 0.04), "electric": (1.0, 0.16, 0.03), "mech": (1.0, 0.30, 0.0),
    "station": (1.0, 0.0, 0.0), "space": (1.0, 0.0, 0.25), "stars": (0.7, 0.0, 0.9), "deploy": (1.0, 0.0, 0.10), "radio": (1.0, 0.0, 0.40),
    "payload": (1.0, 0.10, 0.20), "zoom": (1.0, 0.05, 0.18),
}
GAIN = {"electric": 2.0, "payload": 0.62, "zoom": 0.8, "mech": 1.1, "deploy": 1.0}                    # balance found by measuring the mix against the score
LY = {k: np.zeros((N, 2), dtype=np.float32) for k in ROUTE}


def add(layer, clip, t, g=1.0, p=None):
    put(LY[layer], clip, t, g, p)


def motion(t):
    return float(np.interp(t * 30.0, np.arange(len(MOT)), MOT))


# ---------------------------------------------------------------- the modal engine
def modal(freqs, amps, t60s, dur, vel=0.7, hard=0.9):
    """Sum of damped modes. Contact hardness times velocity sets a roll-off: harder and faster is brighter."""
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n); fc = 1500 + 16000 * vel * hard
    for fr, a, d in zip(freqs, amps, t60s):
        if fr < 0.45 * SR: y += a * np.exp(-(fr / fc) ** 2) * np.sin(TAU * fr * t + rs.uniform(-0.4, 0.4)) * np.exp(-6.91 * t / d)
    return y


# ---------------------------------------------------------------- recordings: the SFX Kit, as the Squid Debugger film used it
import soundfile as _sf
from scipy.signal import resample_poly as _rsp
from sampler import ROOT as _ROOT
_kit = {}


def kit(name, rate=1.0):
    """One recording from the SFX Kit (CC0), mono, peak 1, played faster or slower by rate."""
    if name not in _kit:
        shared = os.path.join(HERE, "..", "..", "..", "studio", "sound-kit", name + ".wav")      # the portfolio's shared CC0 kit
        x, sr = _sf.read(shared if os.path.exists(shared) else os.path.join(_ROOT, "sfxkit", name + ".wav")); x = x.mean(1) if x.ndim > 1 else x
        g = int(np.gcd(sr, SR)); x = _rsp(x, SR // g, sr // g); _kit[name] = x / np.abs(x).max()
    x = _kit[name]
    if rate == 1.0: return x.copy()
    return np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)


def smd(size=0.2, vel=0.7):
    """A part seating on the board: a soft latch click or a light switch, smaller parts pitched higher (Squid Debugger's rain of parts). Mono."""
    r = rs.uniform(0.86, 1.22) * (1.25 - 0.4 * min(size, 1.0))
    x = kit("click-latch-soft" if rs.uniform() < 0.55 else "mechanical-switch-light", r)
    if vel < 0.45: x = band(x, None, 2500 + 9000 * vel)                  # a gentle landing is duller
    return peak(fade(x, 0.0001, 0.003))


def plate(f0, t60, dur, vel=0.8, n_modes=26):
    """Machined metal: beam modes plus a scatter of others, the high ones dying first. Mono."""
    k = np.arange(8); fr = np.sort(f0 * np.concatenate([((2 * k + 3) / 3.0) ** 2, rs.uniform(1.2, 24, n_modes - 8)]))
    amp = rs.uniform(0.3, 1, n_modes) * (fr / f0) ** 0.4; d = t60 * (f0 / fr) ** 0.7 * rs.uniform(0.7, 1.3, n_modes)
    x = modal(fr, amp, d, dur, vel); c = int(0.002 * SR)
    x[:c] += band(noise(c), 3000, None) * np.linspace(1, 0, c) ** 2 * np.abs(x).max() * 0.5 * vel
    return peak(fade(x, 0.0001, 0.02))


def rail(f0, t60=0.5, vel=0.85, thud=110.0):
    """A rail or plate seating: the strike, one or two bounces, and the thud of what it landed on. Stereo."""
    n = int((t60 * 1.6 + 0.2) * SR); out = np.zeros((n, 2))
    for k in (0, 1):
        x = np.zeros(n); pl = plate(f0 * (1.004 if k else 0.996), t60, n / SR, vel)[:n]; x[:len(pl)] = pl
        for dly, g, v in ((0.028, D(-8), vel * 0.6), (0.047, D(-15), vel * 0.4)):
            i = int(dly * SR * rs.uniform(0.9, 1.15)); b = plate(f0 * (1.004 if k else 0.996), t60 * 0.7, (n - i) / SR - 0.001, v)[:n - i]; x[i:i + len(b)] += b * g
        out[:, k] = x
    t = np.arange(n) / SR
    out += (np.sin(TAU * thud * t * (1 + 0.3 * np.exp(-t / 0.02))) * np.exp(-t / 0.035))[:, None] * 0.12
    return peak(out)


def connector(vel=0.8, tok=220.0):
    """A connector or large part seating: heavy latch with a light switch on top (Squid Debugger's J and P parts). Mono."""
    r = rs.uniform(0.86, 1.22); lead = 0.01
    a = kit("mechanical-latch-heavy", r * 1.15); b = kit("mechanical-switch-light", r)
    x = np.zeros(len(a) + int(lead * SR)); x[:len(a)] += a; i = int(lead * SR); x[i:i + len(b)] += b
    return peak(x), lead


def latch(vel=0.8):
    """A latch closing: the heavy latch recording, or the light one for small mechanisms. Mono."""
    return peak(kit("mechanical-latch-heavy" if vel >= 0.85 else "mechanical-latch-light", rs.uniform(0.92, 1.18)))


def lock(rate=0.8):
    """The heaviest seat: the lock recording slowed, a latch just after (Squid Debugger's Pico). Mono."""
    a = kit("mechanical-lock-heavy", rate); b = kit("mechanical-latch-heavy", 1.0); i = int(0.08 * SR)
    x = np.zeros(max(len(a), i + len(b))); x[:len(a)] += a; x[i:i + len(b)] += 0.55 * b
    return peak(band(x, 120, None))                                      # the click and the body, not the thump under it


def relay():
    """Coil 'thup', then the armature bouncing on its contact. Mono."""
    return peak(kit("mechanical-switch-heavy", rs.uniform(0.95, 1.25)))


# ---------------------------------------------------------------- air and motors
def whoosh(dur, f0=300.0, f1=2500.0, q=1.2, p0=-0.6, p1=0.6, shape=2.0, peak_at=0.6, low=0.3, knee=0.0):
    """Something passing: each ear gets its own air, a comb notch sweeps, and the pitch can drop as it goes by. Stereo."""
    n = int(dur * SR); u = np.arange(n) / n
    e = np.where(u < peak_at, (u / peak_at) ** shape, ((1 - u) / (1 - peak_at)) ** (shape * 0.8))
    fc = f0 * (f1 / f0) ** u * 2 ** (knee * np.tanh((peak_at - u) * 6))
    pn = p0 + (p1 - p0) * u; out = np.zeros((n, 2)); common = noise(n)
    for k in (0, 1):
        src = 0.6 * common + 0.8 * noise(n)
        x = svf(src, fc, q, "bp") + low * svf(noise(n), np.maximum(fc * 0.22, 40), 0.9, "lp")
        x = x + 0.6 * comb(x, 0.0003 + 0.0027 * np.abs(u - peak_at) + (0.0004 * max(0, pn[n // 2] * (1 if k == 0 else -1))), 0.0, 0.0)
        out[:, k] = x * e * np.cos((np.clip(pn, -1, 1) + 1) * np.pi / 4 - (np.pi / 2 if k else 0)) * (1 if k == 0 else -1) if False else x * e * (np.cos((pn + 1) * np.pi / 4) if k == 0 else np.sin((pn + 1) * np.pi / 4))
    return fade(out, 0.01, 0.01) / 2.6


def servo(dur, f0=180.0, f1=260.0, rough=0.4):
    """A small motor or a slide under load. Mono."""
    n = int(dur * SR); u = np.arange(n) / n; fr = f0 + (f1 - f0) * sm(0, 1, u) + 6 * np.sin(TAU * 31 * u * dur)
    x = pulse(fr, pw=0.3) * 0.6 + pulse(fr * 2.01, pw=0.5) * 0.3
    x *= 1 + rough * np.sign(np.sin(TAU * fr / 7.0 * np.arange(n) / SR))
    x = bp(x, 1400, 0.7) + 0.4 * band(noise(n), 2500, 8000) * (0.5 + 0.5 * np.sin(TAU * fr / 3 * np.arange(n) / SR))
    return peak(fade(x * np.minimum(1, np.minimum(u, 1 - u) * 12), 0.01, 0.02))


# ---------------------------------------------------------------- electricity
def grains(dur, f0, f1, count=45, glen=(0.002, 0.004), head=1.5):
    """Electricity as grains: tiny bursts whose pitch follows a path. Returns (times 0..1, clips)."""
    us = np.sort(rs.uniform(0, 1, count) ** (1 / head)); out = []
    for u in us:
        m = int(rs.uniform(*glen) * SR); t = np.arange(m) / SR; fc = f0 * (f1 / f0) ** u * rs.uniform(0.9, 1.1) * (1 - 0.05 * u)
        out.append(np.sin(TAU * fc * t + 1.5 * np.cumsum(rs.normal(size=m)) * 0.2) * np.hanning(m))
    return us, out


def zip_(dur=0.16, f0=500.0, f1=2600.0, p0=-0.5, p1=0.5, count=45, note=None):
    """Current running down a trace: a hard-edged buzz that snaps on and off, a spark where it starts and a tick where it arrives.
    The buzz sits on one of the score's notes and does not slide, so it reads as electricity, not as liquid. Stereo."""
    top = max(f0, f1); m = int(dur * SR); n = m + int(0.05 * SR); t = np.arange(m) / SR
    if note is None: note = min((73.42, 110.0, 146.83, 220.0, 293.66), key=lambda v: abs(np.log(v * 14 / top)))
    x = pulse(note, m, 0.10) + 0.6 * pulse(note * 2, m, 0.16) + 0.3 * pulse(note * 3.0, m, 0.2)
    x = band(x, 350, None)                                               # no hum, only the edges
    x = svf(x, np.full(m, top * 0.8), 1.4, "bp") + 0.35 * x
    x *= 0.8 + 0.2 * np.sign(np.sin(TAU * 2 * note * t))                  # twice-mains flicker
    e = np.minimum(1, t / 0.0012) * np.minimum(1, (dur - t) / 0.004) * (0.75 + 0.25 * np.exp(-t / (dur * 0.4)))
    out = np.zeros((n, 2)); pn = p0 + (p1 - p0) * t / dur
    out[:m] = pan(peak(x) * e, pn)
    k = int(0.0018 * SR); sp = band(noise(k), 5000, None) * np.linspace(1, 0, k) ** 2
    put(out, sp, 0.0, 0.9, p0); put(out, smd(0.05, 0.5), dur, 0.45, p1)
    return peak(out)


def charge(dur=0.5, n0=110.0, n1=220.0, p0=-0.6, p1=0.6, up=True):
    """A supply coming up (or going down): the buzz climbs one octave as the filter opens, and ends on a snap. Stereo."""
    m = int(dur * SR); n = m + int(0.05 * SR); t = np.arange(m) / SR; u = t / dur
    if not up: u = 1 - u
    fr = n0 * (n1 / n0) ** (u ** 2)
    x = band(pulse(fr, pw=0.12) + 0.5 * pulse(fr * 2, pw=0.2), 300, None)
    x = svf(x, 900 + 4500 * u ** 1.5, 1.2, "bp") + 0.2 * x
    e = (0.25 + 0.75 * u ** 1.5) * np.minimum(1, t / 0.004) * np.minimum(1, (dur - t) / 0.004)
    out = np.zeros((n, 2)); out[:m] = pan(peak(x) * e, p0 + (p1 - p0) * t / dur)
    if up: put(out, smd(0.08, 0.8), dur, 0.7, p1)
    return peak(out)


def arc(dur, rate=40.0, hz_=120.0, decay=None):
    """Arcing: sparks with body, breathing at twice the mains. Stereo. rate per second, or a curve."""
    n = int(dur * SR); r = np.full(n, float(rate)) if np.isscalar(rate) else np.resize(rate, n); t = np.arange(n) / SR
    out = np.zeros((n, 2)); gate = 0.35 + 0.65 * np.abs(np.sin(np.pi * hz_ * t))
    ker = np.exp(-np.arange(90) / 12.0) * np.sin(np.arange(90) * 0.9); pop = np.exp(-np.arange(400) / 60.0) * np.sin(np.arange(400) * 0.09)
    for k in (0, 1):
        imp = (rs.uniform(size=n) < r / SR) * rs.uniform(0.2, 1.0, n) * rs.choice([-1, 1], n)
        low = (rs.uniform(size=n) < r / SR / 6) * rs.uniform(0.3, 1.0, n)
        out[:, k] = (band(np.convolve(imp, ker, "same"), 1500, None) + 0.8 * np.convolve(low, pop, "same")) * gate
        out[:, k] += 0.05 * band(noise(n), 800, 4000) * gate ** 3 * np.minimum(1, r / 60)
    if decay: out *= np.exp(-t / decay)[:, None]
    return out


def chirp(fc, dur=0.003, sweep=0.5):
    """A data bit: two or three milliseconds, band-limited."""
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(TAU * fc * (t + sweep * t * t / dur)) * np.hanning(n)


def bitnoise(dur, fc=2400.0, bit=0.0006):
    """A bus talking: random bits through a band. Mono."""
    n = int(dur * SR); k = max(2, int(bit * SR)); bits = np.repeat(rs.choice([-1.0, 1.0], n // k + 1), k)[:n]
    return fade(bp(bits, fc, 1.5), 0.002, 0.002)


def afsk(dur, baud=300.0, f_a=1200.0, f_b=2200.0):
    """Packet-radio burst: two tones switching with the bits. Mono."""
    n = int(dur * SR); bits = rs.randint(0, 2, int(dur * baud) + 2); idx = (np.arange(n) / SR * baud).astype(int)
    fr = np.where(bits[idx] > 0, f_b, f_a).astype(np.float64)
    fr = sosfilt(butter(1, 3000, "low", fs=SR, output="sos"), fr - f_a) + f_a
    return fade(np.sin(TAU * np.cumsum(fr) / SR), 0.004, 0.006)


def radio_voice(x, lo=700.0, hi=2800.0, hiss=0.05, flutter=0.0):
    """Squeeze a signal through a narrow radio channel. Mono in, mono out."""
    n = len(x); t = np.arange(n) / SR
    y = band(soft(x * 1.5, 1.5), lo, hi, 3) + hiss * band(noise(n), lo, hi)
    if flutter: y *= 1 - flutter * (0.5 + 0.5 * np.sin(TAU * 7.3 * t + 2 * np.sin(TAU * 1.1 * t)))
    return y


def call(notes, step=0.2, length=0.17, pre=0.22):
    """SquidSat's radio call: a packet burst, then the five-note theme in tones. Mono."""
    n = int((pre + step * len(notes) + 0.15) * SR); x = np.zeros(n)
    if pre > 0.06:
        b = afsk(pre - 0.03) * 0.5; x[:len(b)] += b
    for i, fr in enumerate(notes):
        m = int(length * SR); t = np.arange(m) / SR
        tone = (np.sin(TAU * fr * t) + 0.3 * np.sin(TAU * fr * 2 * t) + 0.15 * np.sin(TAU * fr * 3 * t)) * adsr(m, 0.006, 0.03, 0.8, 0.04)
        j = int((pre + i * step) * SR); x[j:j + m] += tone * 0.7
    return x


def resonators(n, freqs, q=40.0, drift=0.01):
    """Noise ringing through a few sharp resonators that wander: glass singing. Stereo."""
    out = np.zeros((n, 2)); t = np.arange(n) / SR
    for fr in freqs:
        fc = fr * (1 + drift * np.sin(TAU * rs.uniform(0.1, 0.4) * t + rs.uniform(0, 6)))
        out += pan(svf(noise(n), fc, q, "bp") * (0.4 + 0.6 * slow(0.5, n)), rs.uniform(-0.8, 0.8))
    return out


# =================================================================================================== ASSEMBLY
BOARDS = [("BATTERY", 2.2, 5.0), ("EPS", 11.0, tc(0, 13, 24)), ("OBC", tc(0, 19, 24), tc(0, 22, 18)),
          ("CONN", tc(0, 28, 18), tc(0, 31, 12)), ("DANT", tc(0, 37, 12), tc(0, 40, 6))]
# measured from the picture, frame by frame: when parts rain down on each board, and when its big parts seat
LAND = {"BATTERY": (3.70, 4.40, (4.07, 4.37)), "EPS": (12.40, 13.45, (13.20, 13.35)), "OBC": (21.10, 22.45, (21.70, 22.23, 22.40)),
        "CONN": (29.70, 31.20, (30.07, 30.20, 30.67, 30.87, 31.13)), "DANT": (38.70, 39.36, ())}
STACK_FLAM = (53.80, 53.84, 53.88, 53.92); STACK_LOCK = 53.95
RAILS = (58.94, 58.99, 59.03, 59.07); PAYLOAD_SEAT = 60.0
DROPS = (59.70, 60.33, 61.30, 61.60)
PANEL_CLOSE = (62.90, 63.77, 64.00, 64.85, 65.03)


def land_parts(name, t0, t1, bigs):
    """Every part the picture shows landing gets its own sound, placed where it lands and sized like the part.
    The scene script knows each part's order, size and position; t0..t1 is when the picture shows that board's parts arriving."""
    ev = np.array(PARTS[{"BATTERY": "BATT", "EPS": "EPS05", "OBC": "OBC2"}.get(name, name)])
    t = t0 + (ev[:, 0] - ev[:, 0].min()) / np.ptp(ev[:, 0]) * (t1 - t0)
    for k in range(len(ev)):
        mm, p = ev[k, 1], float(np.clip(ev[k, 2], -0.9, 0.9)); crowd = np.sum(np.abs(t - t[k]) < 0.04)
        size = float(np.clip(mm / 22.0, 0.04, 0.95)); vel = rs.uniform(0.4, 0.95)
        g = D(-21 + 8 * min(mm / 12.0, 1.0) + rs.uniform(-2, 2)) / np.sqrt(max(1.0, crowd / 4.0))    # quieter where many fall together
        add("parts", smd(size, vel), t[k], g, p)
        if mm >= 6 and rs.uniform() < 0.5:                                # the larger ones are heard coming
            d = rs.uniform(0.10, 0.2); add("moves", whoosh(d, 1200, 5200, 1.5, p * 0.3, p, 2.5, 0.8, 0.0), t[k] - d * 0.85, 1.5 * g)
    for tb in bigs:                                                       # connectors, holders, the processor: seen seating, frame by frame
        p = rs.uniform(-0.5, 0.5)
        add("moves", whoosh(0.24, 500, 2400, 1.2, -p, p, 2.5, 0.8, 0.3), tb - 0.22, 0.30)
        c, lead = connector(0.8, rs.uniform(180, 260)); add("parts", c, tb - lead, D(-5), p)


def title_on(T, k):
    """A title writes on: its rule draws across, the letters tick in."""
    T = T + 0.13                                                          # the text starts writing four frames after the cut
    add("electric", whoosh(0.38, 2500, 7000, 2.0, -0.8, -0.1, 1.2, 0.5, 0.0), T - 0.02, 0.22)
    for i in range(14):
        add("electric", kit("data-tick", rs.uniform(0.9, 1.3)), T + 0.03 + i * 0.034 + rs.uniform(-0.004, 0.004), 0.09, -0.65 + i * 0.02)


def power_up(name, T, k, dur=6.0):
    """Current starts to pulse through the traces for six seconds, then the board flies off. Each board has its own voice."""
    n = int(0.7 * SR); t = np.arange(n) / SR
    thump = soft(np.sin(TAU * np.cumsum(52 + 70 * np.exp(-t / 0.05)) / SR) * np.exp(-t / 0.16), 2.5)
    add("electric", thump, T, 0.19)
    add("electric", band(kit("digital-power-up"), 150, None), T - 0.05, 0.16); add("electric", charge(0.42, 110.0, 220.0, -0.6, 0.6), T - 0.02, 0.06)                  # the energise sweep
    zrange = {"BATTERY": (250, 1400), "EPS": (400, 2600), "OBC": (900, 5200), "CONN": (500, 3000), "DANT": (700, 4200)}[name]
    b = 0
    st = {"BATTERY": 1.0, "OBC": 0.25}.get(name, 0.5)                    # battery in quarters, the computer in sixteenths, the rest in eighths
    while b * BEAT * st < dur - 0.3:                                       # pulses running along the traces, on the score's eighth notes
        tb = T + b * BEAT * st
        if b % 2 == 0 or rs.uniform() < 0.6:
            up = rs.uniform() < 0.7; p0 = rs.uniform(-0.9, 0.9); p1 = -p0 * rs.uniform(0.3, 1)
            lo, hi = zrange[0] * rs.uniform(0.8, 1.3), zrange[1] * rs.uniform(0.7, 1.2)
            zd = {"BATTERY": (0.16, 0.30), "EPS": (0.09, 0.16), "OBC": (0.025, 0.055), "CONN": (0.07, 0.13), "DANT": (0.05, 0.11)}[name]
            zn = rs.choice({"BATTERY": (73.42, 110.0), "EPS": (110.0, 146.83), "OBC": (293.66, 440.0, 587.33), "CONN": (146.83, 220.0), "DANT": (220.0, 329.63)}[name])
            add("electric", zip_(rs.uniform(*zd), lo, hi, p0, p1, note=zn), tb, 0.045 * (1.0 if b % 2 == 0 else 0.6))
        b += 1
    m = int((dur + 0.4) * SR); tm = np.arange(m) / SR; env = sm(0, 0.5, tm) * (1 - sm(dur - 0.5, dur + 0.3, tm))
    breathe = 0.75 + 0.25 * np.sin(TAU * (1 / BEAT) * tm - np.pi / 2)
    add("electric", arc(dur, 5 + 2 * k, 2 * f("D2")) * env[:int(dur * SR), None], T, 0.03)
    add("moves", whoosh(1.5, 200, 1500, 0.8, 0.0, rs.choice([-0.8, 0.8]), 2.2, 0.75, 0.9, knee=0.5)[:, :] * 1.0, T + dur - 1.45, 0.20)   # the board leaves
    add("electric", band(kit("digital-power-down"), 150, None), T + dur - 0.75, 0.07)                    # power down

    wave = 4 * BEAT; w = 0
    while w * wave < dur - 0.2:
        wn = int(min(wave, dur - w * wave) * SR); q = np.arange(wn) / SR; base = (73.42, 73.42, 110.0, 73.42, 110.0)[k]
        swell = sm(0, 0.7, q) * np.exp(-q / 1.5) * (1 - sm(wn / SR - 0.15, wn / SR, q))
        hum = sum(np.sin(TAU * base * h * q + h) / h ** 1.1 for h in (1, 2, 3, 4, 6, 8))
        fizz = band(noise(wn), 2600, 8000) * (0.5 + 0.5 * np.sign(np.sin(TAU * base * q)))
        d = 1 if w % 2 == 0 else -1
        add("electric", pan((hum * 0.055 + band(fizz, None, 5200) * 0.045) * swell, np.linspace(0.85 * d, -0.85 * d, wn)), T + w * wave, 1.7)
        w += 1
    if name == "BATTERY":                                               # cells: a deep slow throb, a charge whine climbing, six cells balancing
        x = soft(np.sin(TAU * 55 * tm) * 1.6, 2.0) * breathe * env
        add("electric", x, T, 0.055)
        wh = svf(noise(m), 900 * (2.6 ** sm(0, dur, tm)), 30, "bp") * env * 0.6
        add("electric", wh, T, 0.07, -0.3)
        for i in range(6):
            add("electric", relay(), T + 0.9 + i * BEAT, D(-17), -0.6 + 0.24 * i)
            add("electric", zip_(0.10, 600, 1500 + 200 * i, -0.6 + 0.24 * i, -0.5 + 0.24 * i, 20), T + 0.9 + i * BEAT + 0.02, 0.10)
    elif name == "EPS":                                                 # switching regulators: transformer buzz, coil whine on each rail
        drive = np.abs(np.sin(TAU * f("D2") * tm)) ** 3
        bz = svf(drive - drive.mean() + 0.1 * noise(m), 600 + 900 * (0.5 + 0.5 * np.sin(TAU * 0.5 / BEAT * tm)), 3, "bp")
        add("electric", bz * env * breathe, T, 0.20, 0.25)
        for i in range(4):                                              # 12 V, 5 V, 3.3 V, 5 V RF: four rails come up
            tr = T + 1.1 + i * 2 * BEAT
            add("electric", relay(), tr, D(-15), -0.5 + 0.33 * i)
            add("electric", zip_(0.22, 300, 1800 + 400 * i, -0.5 + 0.33 * i, -0.3 + 0.33 * i, 40), tr + 0.03, 0.18)
            w = int(0.9 * SR); tw = np.arange(w) / SR
            wn = svf(noise(w), (6200 + 600 * i) * (1 + 0.03 * np.sin(TAU * 6 * tw)), 30, "bp") * np.exp(-tw / 0.3) * sm(0, 0.02, tw)
            add("electric", wn, tr + 0.03, 0.022, -0.5 + 0.33 * i)
    elif name == "OBC":                                                 # the computer boots and talks: no hum, only clock and bus
        for i, fr in enumerate((f("A5"), f("D6"))): add("electric", chirp(fr * 2, 0.05, 0.0), T + 0.25 + i * 0.11, 0.08, 0.2)
        kk = 0; tb = T + 0.6
        while tb < T + 5.6:
            if rs.uniform() < 0.75:
                add("electric", kit("data-tick", rs.uniform(0.8, 1.6)), tb, 0.085 * rs.uniform(0.5, 1), rs.uniform(-0.8, 0.8))
            if kk % 4 == 0: add("electric", smd(0.05, 0.5), tb, D(-22), 0.5)                         # the clock
            if kk % 16 == 8: add("electric", bitnoise(0.12, 3400), tb, 0.05, -0.4)
            tb += BEAT / 8; kk += 1
        add("electric", band(noise(m), 9000, 13000) * env, T, 0.004, 0.0)
    elif name == "CONN":                                                # load switches clack shut; the CAN bus chatters
        for i, bb in enumerate((1, 2.5, 4, 5, 6.5, 8, 9)):
            add("electric", relay(), T + bb * BEAT, D(-7), rs.uniform(-0.7, 0.7))
        tb = T + 0.8
        while tb < T + 5.5:
            d = rs.uniform(0.08, 0.2); add("electric", bitnoise(d, 1800, 0.002), tb, 0.12, rs.uniform(-0.5, 0.5)); tb += d + rs.uniform(0.15, 0.5)
    elif name == "DANT":                                                # the radio board: hiss, a carrier tuning in, packets, the burn wire
        st = band(noise(m), 900, 5000) * env * (0.6 + 0.4 * slow(3, m))
        add("electric", pan(st, 0.3 * np.sin(TAU * 0.2 * tm)), T, 0.035)
        w = np.sin(TAU * np.cumsum(f("A5") * 2 ** (1.2 * np.exp(-tm / 0.6) * np.cos(TAU * 0.8 * tm))) / SR) * sm(0, 0.3, tm) * np.exp(-tm / 1.6)
        add("electric", radio_voice(w, 600, 4000, 0.0), T + 0.3, 0.07, -0.3)
        for bb in (2, 6):
            add("electric", radio_voice(afsk(0.42), 800, 3000, 0.03), T + bb * BEAT, 0.10, 0.4)
        z = arc(0.9, np.linspace(20, 260, int(0.9 * SR))) * np.linspace(0.2, 1, int(0.9 * SR))[:, None]
        add("electric", z, T + 4.4, 0.12)


def assembly():
    t = np.arange(N) / SR
    room = np.stack([pink(N), pink(N)], -1); room = band(room, 60, 500) * 0.8
    LY["room"] += (room * (sm(0.0, 1.5, t) * (1 - sm(70.0, 71.2, t)))[:, None] * 0.03).astype(np.float32)

    # --- 0:00 the logo lights, the camera pulls back
    n = int(2.4 * SR); tt_ = np.arange(n) / SR
    add("electric", soft(np.sin(TAU * f("D2") * tt_) * 1.5, 2) * sm(0.0, 1.4, tt_) * (1 - sm(1.6, 2.4, tt_)), 0.2, 0.06, 0.0)
    add("electric", arc(1.6, 14, 2 * f("D2")) * (sm(0, 0.2, tt_[:int(1.6 * SR)]) * (1 - sm(0.9, 1.6, tt_[:int(1.6 * SR)])))[:, None], 0.25, 0.10)
    for i in range(5):                                                  # a lamp catching
        add("electric", smd(0.08, 0.6), 0.24 + [0, 0.07, 0.11, 0.21, 0.38][i], D(-20), rs.uniform(-0.4, 0.4))
    add("electric", resonators(n, [f("A6"), f("D7"), f("E7")], 30) * (sm(0.2, 1.3, tt_) * (1 - sm(1.5, 2.3, tt_)))[:, None], 0.15, 0.04)   # the logo's glow
    add("moves", whoosh(1.9, 160, 1400, 0.9, -0.2, 0.2, 2.0, 0.55, 1.2, knee=0.4), 1.55, 0.30)

    for k, (name, t0, T) in enumerate(BOARDS):
        a, b, bigs = LAND[name]; land_parts(name, a, b, bigs)
        if k:                                                           # the next bare board swings in: the debugger film's reverse whoosh into a slow one
            sd = rs.choice([-0.7, 0.7]); rv = kit("reverse-whoosh-long-soft")
            add("moves", rv, t0 + 0.95 - len(rv) / SR, 0.10, sd); add("moves", kit("whoosh-slow-soft"), t0 + 0.55, 0.16, sd * 0.3)
        if name == "DANT":                                              # two board-size plates meet, then the board keeps turning
            add("parts", lock(1.0), 39.36 - 0.03, D(-7), 0.0); add("moves", whoosh(0.8, 250, 1200, 1.0, -0.4, 0.4, 1.5, 0.5, 0.6), 39.4, 0.35)
        title_on(T, k); power_up(name, T, k)

    # --- 0:46 the long pull-back: all five boards
    add("moves", whoosh(4.4, 1400, 140, 0.8, 0.0, 0.0, 1.4, 0.3, 1.6), 45.9, 0.6)
    for i in range(5):
        add("moves", whoosh(0.6, 300, 1300, 1.5, 0, (-0.7, 0.5, -0.3, 0.7, 0.0)[i], 2, 0.6, 0.8, knee=0.5), 46.9 + i * 0.45, 0.45)
    # --- 0:50 the boards slide together into one stack
    add("moves", whoosh(3.3, 200, 900, 1.0, -0.3, 0.3, 1.5, 0.8, 0.8), 50.3, 0.12)
    for i in range(4): add("mech", band(kit("mechanical-slider-light", 0.55), None, 5000), 52.3 + 0.38 * i, D(-24 + 2 * i), -0.3 + 0.2 * i)
    for tm in np.sort(rs.uniform(52.6, 53.7, 7)):                        # pins finding their sockets as the gaps close
        add("mech", smd(0.15, 0.4), tm, D(-27 + 4 * (tm - 52.0) / 1.7), rs.uniform(-0.4, 0.4))
    for i, tm in enumerate(STACK_FLAM):                                   # four connectors seat almost together
        c, lead = connector(0.85, 190 + 20 * i); add("mech", c, tm - lead, D(-10 + 0.7 * i), -0.2 + 0.13 * i)
    add("mech", lock(0.9), STACK_LOCK - 0.03, D(-5), 0.0)
    # --- 0:54 wires climb, without stopping, to 1:05: a wire drawn through a grommet, one red (left), one white (right)
    for wi, pp in enumerate((-0.45, 0.45)):                               # a soft sleeve sliding: breath-like, rising, never ratcheting
        dur = 10.9; n = int(dur * SR); u = np.arange(n) / n
        w = svf(pink(n), (700 + 300 * wi) * (3.2 ** u) * (1 + 0.08 * (slow(3.0, n) - 0.5)), 0.9, "bp") * (0.55 + 0.45 * slow(5.0, n))
        w += 0.25 * band(noise(n), 4000, 9000) * slow(7.0, n) ** 2
        env = sm(0, 0.06, u) * (1 - sm(0.93, 1, u)) * (1.0 - 0.5 * sm(0.28, 0.4, u))                   # steps back once the frame arrives
        add("mech", pan(peak(w) * env, pp), 54.3, D(-19))
        for tm in 54.5 + np.cumsum(rs.uniform(0.5, 1.3, 9)):                # now and then the insulation ticks against a board edge
            add("mech", smd(0.1, 0.3), tm, D(-27), pp)
    # --- 0:58 four rails fly in and seat; rods run through; plates and payloads drop in; the black payload seats on 1:00:00
    for i in range(4):
        p = (-0.8, 0.8, -0.4, 0.4)[i]; add("moves", whoosh(0.85, 1500, 5200, 3.0, p, p * 0.3, 2.0, 0.8, 0.3, knee=0.4), 58.03 + 0.05 * i, 0.34)
    for i, tm in enumerate(RAILS):
        add("mech", lock(1.0 + 0.06 * i), tm, D(-8), (-0.6, 0.6, -0.3, 0.3)[i])
    for tm in (59.08, 59.22):                                             # the rods run home
        add("mech", whoosh(0.22, 2500, 6000, 2.0, -0.3, 0.3, 2.0, 0.8, 0.0), tm, 0.10); add("mech", smd(0.3, 0.6), tm + 0.22, D(-16), 0)
    add("mech", lock(0.8), PAYLOAD_SEAT - 0.03, D(-5), 0.0)
    for i, tm in enumerate(DROPS):
        p = (-0.4, 0.3, -0.2, 0.4)[i]
        c, lead = connector(0.6, 150 + 15 * i); add("mech", c, tm - lead, D(-11), p)
    # --- 1:02 solar panels slide in from the sides and close, one after another
    for i, tcl in enumerate(PANEL_CLOSE):
        p = (-0.9, 0.9, -0.6, 0.6, 0.0)[i]
        add("moves", whoosh(1.0, 300, 1800, 1.0, p, p * 0.15, 1.6, 0.85, 0.4, knee=0.3), tcl - 0.95, 0.24)
        add("mech", latch(0.9), tcl, D(-6 + 0.3 * i), p * 0.4); add("mech", kit("mechanical-switch-light", rs.uniform(0.9, 1.1)), tcl + 0.012, D(-10), p * 0.4)
    # --- 1:06 hero: light gleams across the cells
    add("electric", resonators(int(0.6 * SR), [f("A7"), f("D8")], 25, 0.02) * (np.hanning(int(0.6 * SR)) ** 2)[:, None], 66.33, 0.07)   # the flare
    n = int(4.2 * SR); u = np.arange(n) / n
    gl = resonators(n, [f("A6"), f("D7"), f("F#7"), f("A7"), f("E7")], 25, 0.02) * (np.sin(np.pi * u) ** 1.5)[:, None]
    add("electric", gl * np.stack([1 - 0.7 * u, 0.3 + 0.7 * u], -1), 66.8, 0.028)
    warm = svf(np.stack([pink(n), pink(n)], -1), 90 + 110 * np.sin(np.pi * u), 1.0, "bp") * (np.sin(np.pi * u) ** 1.2)[:, None]
    add("moves", warm, 66.7, 1.2)
    for i in range(22):
        tm = 66.9 + 3.9 * (i / 22) + rs.uniform(-0.05, 0.05)
        add("stars", inst.bell(rs.choice(PENT[5:]) * 2, 1.2, "glass", 0.6), tm, 0.018 + 0.018 * np.sin(np.pi * i / 22), None)


# =================================================================================================== RELEASE AND ORBIT
POD_DOOR, POD_CLEAR = tc(1, 16, 27), tc(1, 17, 15)
ANT, PANEL_SWING, PANEL_STOP = 94.633, 97.267, tc(1, 37, 21)
RADIO_OUT, RADIO_BACK, RADIO_LAST = 103.70, 107.45, 148.90


def station():
    """Inside the station, looking out of a window: fans, pumps, air, the camera in someone's hands."""
    a, b = 72.6, 87.0; n = int((b - a) * SR); t = np.arange(n) / SR
    air = band(np.stack([pink(n), pink(n)], -1), 70, 1100) + band(noise(n, 2), 2000, 8000) * 0.035      # body, and the diffusers' hiss
    tone = np.zeros((n, 2))
    for fr, g in ((117.3, 1.0), (118.1, 0.7), (234.6, 0.5), (236.9, 0.35), (289.0, 0.3), (351.9, 0.3), (586.5, 0.12), (1173.0, 0.04)):
        tone += pan(g * np.sin(TAU * fr * t * (1 + 0.0004 * np.sin(TAU * 0.17 * t)) + rs.uniform(0, TAU)) * (0.7 + 0.3 * slow(0.5, n)), rs.uniform(-0.6, 0.6))
    pump = soft(np.sin(TAU * 48 * t) * 1.5, 2) * np.clip(np.sin(TAU * t / 4.1 - 1.0), 0, 1) ** 2 + 0.3 * band(noise(n), 300, 900) * np.clip(np.sin(TAU * t / 4.1 - 1.0), 0, 1) ** 2
    x = air * 0.22 + tone * 0.045 + pan(pump, -0.4) * 0.05
    mv = np.array([motion(a + s) for s in np.arange(0, b - a, 1 / 30.0)]); mv = np.interp(np.arange(n) / SR * 30, np.arange(len(mv)), mv)
    hand = np.clip(mv / 9.0, 0, 1) ** 1.2 * (0.5 + 0.5 * slow(6, n))                                    # the camera being handled
    x += band(noise(n, 2), 90, 700) * hand[:, None] * 0.12 + band(noise(n, 2), 1500, 6000) * (hand * slow(9, n) ** 3)[:, None] * 0.05
    env = sm(0.15, 1.1, t) * (1 - sm(85.6 - a, 86.75 - a, t))
    close = 11000 * (1 - sm(85.4 - a, 86.7 - a, t)) + 150               # the window closes over the sound as the picture sinks
    LY["station"][int(a * SR):int(a * SR) + n] += (svf(x, close, 0.7) * env[:, None]).astype(np.float32)
    for tm, g in ((74.3, -30), (75.7, -33), (81.2, -34)):               # the structure ticking as it warms
        add("station", band(plate(rs.uniform(400, 700), 0.2, 0.3, 0.3), None, 1800), tm, D(g), rs.uniform(-0.6, 0.6))
    add("station", smd(0.3, 0.5), 77.95, D(-24), 0.5)                    # a hand shifts on the camera
    # the pod door and the release, heard through the hull: dull, far, real
    add("station", band(servo(0.5, 90, 130, 0.5), None, 500), POD_DOOR - 0.5, D(-22), -0.3)
    add("station", band(pan(plate(160, 0.5, 0.8, 0.5), -0.3), None, 900), POD_DOOR, D(-13))
    add("station", band(pan(inst.boom(62, 0.2, 0.7), -0.3), None, 300), POD_DOOR, D(-15))
    add("station", band(pan(plate(130, 0.35, 0.6, 0.4), -0.2), None, 380), POD_CLEAR, D(-13))
    add("station", band(whoosh(0.6, 200, 500, 1.0, -0.3, -0.1, 1.5, 0.3, 0.8), None, 600), POD_CLEAR, 0.35)


def orbit():
    """Orbit. There is no air, so what we hear is the craft itself and the radio sky."""
    def bed(a, b, last=False, lvl=0.09):
        n = int((b - a) * SR); t = np.arange(n) / SR; ta = t + a
        low = soft((np.sin(TAU * 36.71 * t) * (0.6 + 0.4 * slow(0.15, n)) + 0.7 * np.sin(TAU * 55.0 * t + 1) * (0.5 + 0.5 * slow(0.11, n))) * 2.0, 2.5)
        x = pan(low, 0) * 0.30
        dr = 1 + 0.03 * (slow(0.05, n) - 0.5)                           # a reaction wheel: two near-unison tones, beating
        wheel = np.sin(TAU * np.cumsum(207.0 * dr) / SR) + np.sin(TAU * np.cumsum(207.6 * dr * (1 + 0.002 * slow(0.2, n))) / SR) + 0.3 * np.sin(TAU * np.cumsum(414.5 * dr) / SR)
        x += pan(wheel * (0.5 + 0.5 * slow(0.2, n)), 0.2 * np.sin(TAU * 0.05 * t)) * 0.10
        wind = svf(np.stack([pink(n), pink(n)], -1), 400 + 800 * slow(0.07, n), 1.2, "bp") * (0.4 + 0.6 * slow(0.12, n))[:, None]
        x += wind * 3.5
        env = sm(0, 3.0, t) * (1 - sm(b - a - 3.5, b - a, t))
        LY["space"][int(a * SR):int(a * SR) + n] += (x * env[:, None] * lvl).astype(np.float32)
        tm = a + 2.0
        while tm < b - (9 if last else 3):                               # the frame ticking as the sun warms it
            add("space", band(plate(rs.uniform(300, 700), 0.3, 0.5, 0.3), None, 900), tm, D(-27), rs.uniform(-0.7, 0.7)); tm += rs.uniform(2.0, 5.0)
        tm = a + 4.0
        while tm < b - (12 if last else 4):                              # dawn chorus: rising chirps from the radio sky, in clusters
            for j in range(rs.randint(4, 10)):
                m = int(rs.uniform(0.08, 0.15) * SR); u = np.arange(m) / m
                ch = np.sin(TAU * np.cumsum(rs.uniform(1400, 2000) * (2.2 ** u)) / SR + 0.5 * np.cumsum(rs.normal(size=m)) * 0.2) * np.hanning(m)
                add("space", ch, tm + j * rs.uniform(0.07, 0.16), 0.035 * rs.uniform(0.4, 1), rs.uniform(-0.8, 0.8))
            tm += rs.uniform(4.5, 8.0)
        tm = a + 6.0
        while tm < b - (14 if last else 5):                              # whistlers: lightning far below
            d = rs.uniform(1.5, 3.0); m = int(d * SR); u = np.arange(m) / m
            wsl = svf(noise(m), 6000 * (800 / 6000) ** (u ** 0.6), 25, "bp") * np.sin(np.pi * u) ** 1.2
            add("space", wsl, tm, 0.05 * rs.uniform(0.5, 1), rs.uniform(-0.8, 0.8)); tm += rs.uniform(6.0, 10.0)
    bed(87.0, 109.6); bed(146.3, 172.8, last=True, lvl=0.14)

    # 1:27 stars appear one by one
    ts = 87.15 + 1.7 * np.sort(rs.uniform(0, 1, 9))
    for i, tm in enumerate(ts):
        add("stars", inst.bell(rs.choice(PENT[3:]) * 2, 2.2, "glass", 0.55), tm, 0.018 * rs.uniform(0.5, 1.0))
    # 1:29:27 SquidSat glides in from the left: a presence passing, felt more than heard
    n = int(3.6 * SR); u = np.arange(n) / n
    pres = soft(svf(noise(n), 70 + 150 * np.sin(np.pi * u), 1.0, "bp") * 3, 2) * np.sin(np.pi * u) ** 1.5
    add("deploy", pan(pres, -0.9 + 0.8 * u), 89.4, 0.10)
    add("space", svf(noise(n + SR, 2), 1800 + 2500 * np.arange(n + SR) / (n + SR), 1.5, "bp") * (np.sin(np.pi * np.arange(n + SR) / (n + SR)) ** 2)[:, None], 92.0, 0.035)
    for tm in list(np.arange(96.9, 102.5, 2.75)) + list(np.arange(152.0, 167.5, 3.2)):                 # a beacon: SquidSat is alive
        c = radio_voice(np.concatenate([chirp(f("A6"), 0.05, 0.0), chirp(f("E7"), 0.07, 0.0)]), 900, 5000, 0.0)
        add("radio", c, tm, 0.055 * (1 - 0.6 * sm(158, 167, tm)), -0.2)

    # 1:34:18 four tape-spring antennas: the burn wire fizzes, they snap out, flutter and settle
    T = ANT
    fz = arc(0.07, np.linspace(100, 900, int(0.07 * SR)))[:, 0] * np.linspace(0.2, 1, int(0.07 * SR)); add("deploy", fz, T - 0.07, 0.25, 0.0)
    for i in range(4):
        tm = T + (0.0, 0.05, 0.11, 0.17)[i]; p = (-0.7, 0.5, -0.3, 0.8)[i]; f0 = (640, 720, 810, 905)[i]; dur = 1.2
        n = int(dur * SR); t = np.arange(n) / SR
        rate = 22 - 13 * sm(0, 2.0, t); ph = TAU * np.cumsum(rate) / SR
        x = plate(f0, 0.45, dur, 0.8)
        stretch = 1 + 0.03 * np.sin(ph) * np.exp(-t / 0.9)              # pitch wobbling with the flutter
        idx = np.clip(np.cumsum(stretch), 0, n - 1); x = np.interp(idx, np.arange(n), x)
        x *= (1 - 0.55 * np.exp(-t / 1.0) * (0.5 + 0.5 * np.sin(ph)))
        for dly in (0.12, 0.31, 0.55):                                  # the tape buckling back: 'pock'
            c = smd(0.6, 0.4); j = int(dly * SR); x[j:j + len(c)] += c * 0.3
        add("deploy", x, tm, D(-20), p); add("deploy", latch(0.8), tm, D(-8), p)
    # 1:37:06 four solar panels swing open on spring hinges; 1:37:21 they hit their stops and the body kicks
    n = int((PANEL_STOP - PANEL_SWING + 0.05) * SR); u = np.arange(n) / n
    crk = svf(noise(n), 300 + 500 * u + 80 * np.sin(TAU * 9 * u), 14, "bp") * (0.3 + 0.7 * u)
    add("deploy", smd(0.6, 0.6), PANEL_SWING, D(-14), 0.0); add("deploy", peak(crk), PANEL_SWING, D(-20), 0.0)
    for i in range(4):
        tm = PANEL_STOP + (-0.03, 0.0, 0.025, 0.05)[i]; p = (-0.7, 0.7, -0.35, 0.35)[i]; f0 = 950 + 110 * i
        add("deploy", plate(f0, 0.22, 0.5, 0.9), tm, D(-18), p); add("deploy", latch(0.9), tm, D(-6), p)
        add("deploy", plate(f0, 0.15, 0.3, 0.5), tm + 0.06, D(-19), p)                                 # bounce
        tr = tm + 0.11; gap = 0.07
        for j in range(rs.randint(5, 9)):                                # rattle, quickening as it dies
            add("deploy", plate(f0 * 1.5, 0.12, 0.2, 0.35), tr, D(-22 - 2.2 * j), p); tr += gap; gap *= 0.8

    # 1:43:18 the radio pulse leaves for Earth; 1:46:18 one faint pulse comes back
    T = RADIO_OUT; notes = [f(x) * 2 for x in ("A4", "D5", "E5", "F#5", "A5")]
    c = radio_voice(call(notes), 700, 3600, 0.03)
    add("radio", pan(band(noise(int(0.03 * SR)), 1000, 6000), 0) * 0.5, T - 0.03, 0.09)                # key down
    add("radio", echo(pan(c, -0.15), 0.42, 0.5, 0.45, 2600, True, 7), T, 0.22)
    add("radio", whoosh(1.6, 2500, 500, 2.0, -0.1, 0.5, 1.2, 0.2, 0.0), T + 0.1, 0.10)                 # the signal falling away toward Earth
    T = RADIO_BACK; ans = [f(x) * 2 for x in ("F#5", "E5", "D5", "A4", "D5")]
    n = int(2.1 * SR); tt_ = np.arange(n) / SR
    add("radio", pan(band(noise(n), 800, 2600) * np.sin(np.pi * tt_ / 2.1) ** 1.2, 0.25), T - 0.15, 0.05)
    r = radio_voice(call(ans, 0.2, 0.17, 0.15), 900, 2300, 0.10, 0.55)   # first note 107.6, last 108.4, as the pulse reaches the antenna
    add("radio", echo(pan(r, 0.3), 0.33, 0.35, 0.3, 2000, True, 4), T, 0.20)
    # 2:28:24 the last radio pulse, in step with the score: one note every half beat
    T = RADIO_LAST                                                        # five notes, the last one on the score's downbeat at 2:30:12
    add("radio", pan(band(noise(int(0.03 * SR)), 1000, 6000), 0) * 0.5, T - 0.03, 0.07)
    c = radio_voice(call(notes, 0.375, 0.3, 0.0001), 700, 3600, 0.02)
    add("radio", echo(pan(c, -0.15), 0.8, 0.45, 0.4, 2600, True, 5), T, 0.15)


# =================================================================================================== PAYLOADS
GLASS = tc(1, 48, 24); BEAM, BEAM_BACK = 117.47, 118.30; STRIKE = 124.50; PARTICLE = 141.133
FLIPS = [131.22, 132.13, 133.03, 133.95, 134.88, 135.77, 136.68, 137.59]
ZOOMS = {"lum": 114.85, "peec": 123.05, "ndant": 131.0, "nextage": 138.47, "out": 145.45}


def zoom(t_arrive, dur=1.3, out=False, g=1.0, tone=110.0, p=(0.0, 0.0), thump=44.0):
    """The camera dives through to a payload (or backs out). Each one has its own pitch, direction and landing."""
    n = int(dur * SR); u = np.arange(n) / n
    if out: u = u[::-1]
    x = np.stack([svf(noise(n), 250 * (22.0 ** u), 2.2, "bp") for _ in (0, 1)], -1) * (u ** 1.8)[:, None]
    x += np.stack([svf(noise(n), 60 + 140 * u, 1.0, "lp") for _ in (0, 1)], -1) * (u ** 1.5)[:, None] * 1.5
    tn = comb(noise(n) * 0.5 + saw(tone * 2 ** (1.6 * u)), 1.0 / (tone * 2 * 2 ** (1.6 * u)), 0.85, 0.2) * u ** 2.5
    pn = p[0] + (p[1] - p[0]) * (u if not out else 1 - u)
    x = x * 0.5 * np.stack([np.cos((pn + 1) * np.pi / 4), np.sin((pn + 1) * np.pi / 4)], -1) * 1.4 + pan(band(tn, 200, 6000), pn) * 0.05
    add("zoom", fade(x, 0.02, 0.03), t_arrive - (dur if not out else 0.15), 0.50 * g)
    if not out: add("zoom", pan(soft(inst.boom(thump, 0.35, 1.2) * 2, 2), 0), t_arrive, D(-21) * g)


def payloads():
    # --- 1:48:24 the satellite turns to glass
    T = GLASS
    for i in range(46):
        tm = T + rs.uniform(0, 1.5); fr = rs.choice(PENT[4:]) * rs.choice([2, 4])
        add("payload", inst.bell(fr, 0.9, "glass", 0.5), tm, 0.02 * (0.4 + (tm - T) / 1.5))
    n = int(1.7 * SR); u = np.arange(n) / n
    add("payload", svf(noise(n, 2), 2500 + 7000 * u, 4, "bp") * (np.sin(np.pi * u) ** 1.3)[:, None], T - 0.1, 0.03)
    add("payload", arc(1.4, np.linspace(150, 10, int(1.4 * SR)), 300), T + 0.1, 0.03)                    # like ice forming
    # the camera circles and pushes into the glass satellite: the glass sings, things tick inside
    a, b = 109.6, 114.9; n = int((b - a) * SR); t = np.arange(n) / SR; env = sm(0, 1.2, t) * (1 - sm(b - a - 0.8, b - a, t))
    add("payload", resonators(n, [f("B5"), f("E6"), f("F#6"), f("B6"), f("C#7")], 20, 0.012) * env[:, None], a, 0.02)
    add("payload", soft(svf(np.stack([pink(n), pink(n)], -1), 80 + 160 * (t / (b - a)) ** 2, 1.0, "bp") * 3, 2) * (env * (0.3 + 0.7 * t / (b - a)))[:, None], a, 0.025)
    for tm in np.arange(110.3, 113.6, 0.37):
        add("payload", band(smd(0.3, 0.4), None, 3000), tm + rs.uniform(-0.08, 0.08), D(-25), rs.uniform(-0.5, 0.5))

    # --- 1:54:15 Luminosity: the board slides out on two springs; the power beam crosses and returns
    zoom(ZOOMS["lum"], 1.45, tone=110.0, p=(-0.4, 0.0), thump=46)
    add("payload", servo(1.95, 170, 250, 0.3), 115.07, D(-15), -0.2); add("payload", whoosh(1.95, 300, 1200, 1.2, -0.5, 0.1, 1.5, 0.7, 0.6), 115.07, 0.40)
    for i in range(2):                                                  # the two springs take up and ring
        n = int(1.0 * SR); t = np.arange(n) / SR; x = plate(205 + 37 * i, 0.7, 1.0, 0.6) * (1 - 0.5 * np.exp(-t / 0.4) * (0.5 + 0.5 * np.sin(TAU * (14 - 5 * t) * t)))
        add("payload", x, 117.0 + 0.03 * i, D(-9), -0.3 + 0.4 * i)
    c, lead = connector(0.6, 150); add("payload", c, 117.0 - lead, D(-13), 0.0)

    def beam(T, p0, p1, fr, dur, g):
        n = int(dur * SR); t = np.arange(n) / SR
        e = sm(0, 0.08, t) * (0.5 + 0.5 * np.exp(-t / 0.9)) * (1 - sm(dur - 0.7, dur, t))
        x = np.zeros(n)
        for h, a in ((1, 1.0), (2, 0.6), (3, 0.45), (5, 0.25)):         # a narrow band that sings, not a chord of saws
            x += a * svf(noise(n), fr * h * (1 + 0.004 * np.sin(TAU * 5.1 * t + h)), 60, "bp")
        x = peak(x) + 0.25 * band(noise(n), 5000, 11000) * (0.6 + 0.4 * np.sin(TAU * 13 * t))
        add("payload", pan(x * e, p0 + (p1 - p0) * sm(0, 0.35, t)), T, g)
        add("payload", arc(0.25, np.linspace(40, 500, int(0.25 * SR))) * np.linspace(0.1, 1, int(0.25 * SR))[:, None], T - 0.25, g * 0.4)
        add("payload", zip_(0.14, 300, 4000, p0, p1, note=fr / 2), T - 0.02, g * 0.6)
    beam(BEAM, -0.8, 0.3, f("E4"), 5.5, 0.17)
    beam(BEAM_BACK, 0.6, -0.5, f("B4"), 4.4, 0.10)
    n = int(4.6 * SR); t = np.arange(n) / SR; ms = np.zeros((n, 2))       # the metasurface answers: many cells falling into step
    for i in range(40):
        fr = rs.uniform(2200, 5200); dt = rs.uniform(-0.04, 0.04)
        ms += pan(np.sin(TAU * np.cumsum(fr * (1 + dt * np.exp(-t / 0.9))) / SR + rs.uniform(0, TAU)), rs.uniform(-0.2, 0.9))
    add("payload", ms / 40 * (sm(0, 1.2, t) * (1 - sm(3.6, 4.6, t)) * (0.7 + 0.3 * np.sin(TAU * 2 * t)))[:, None], BEAM + 0.2, 0.14)
    for i in range(50):
        add("payload", chirp(rs.uniform(4000, 9000), 0.003), 117.45 + rs.uniform(0, 4.7), 0.09, rs.uniform(0.0, 0.7))

    # --- 2:02:24 PEEC: a crystal lattice; 2:04:12 radiation strikes through it and the track stays glowing
    zoom(ZOOMS["peec"], 1.2, tone=146.8, p=(0.3, 0.0), thump=52)
    a, b = 123.0, 130.4; T = STRIKE; tm = a + 0.2; ratios = np.array([1, 1.5, 2.25, 3.375])
    while tm < b:                                                       # the lattice: tiny pings in fixed ratios, like atoms ringing
        base = rs.choice([f("B5"), f("F#6"), f("E6"), f("C#7")])
        add("payload", modal(base * ratios, [1, .5, .3, .2], [0.25, 0.18, 0.12, 0.08], 0.3, 0.35), tm, D(-27), rs.uniform(-0.8, 0.8))
        tm += rs.uniform(0.03, 0.11)
    m = int(0.07 * SR); u = np.arange(m) / m                             # the particle arriving from above
    add("payload", pan(svf(noise(m), 9000 * (0.12 ** u), 12, "bp") * (0.3 + 0.7 * u), np.linspace(0.5, 0.1, m)), T - 0.08, 0.2)
    add("payload", arc(0.05, 4000), T, 1.2); add("payload", plate(310, 0.3, 0.5, 1.0), T, D(-6), 0.1)
    add("payload", pan(soft(inst.boom(50, 0.4, 1.4) * 2.5, 2.5), 0), T, D(-20))
    for i in range(200):                                                # a cascade running down the track
        u_ = i / 200.0; base = 9000 * (0.25 ** u_) * rs.uniform(0.9, 1.1)
        add("payload", modal(base * ratios[:3], [1, .5, .3], [0.05, 0.035, 0.02], 0.07, 0.6), T + 0.01 + 0.28 * u_ + rs.uniform(0, 0.02), D(-17), 0.4 - 0.5 * u_)
    n = int((b - T) * SR); t = np.arange(n) / SR
    idx = np.nonzero(rs.uniform(size=n) < (2.0 + 45 * np.exp(-t / 0.9)) / SR)[0]
    for i in idx: add("payload", smd(0.1, rs.uniform(0.4, 0.9)), T + i / SR, D(-11) * rs.uniform(0.4, 1), rs.uniform(-0.8, 0.8))   # counter clicks
    glow = svf(np.stack([pink(n), pink(n)], -1), 900 + 300 * np.sin(TAU * 0.4 * t), 3, "bp") * ((0.7 + 0.3 * np.sin(TAU * 7 * t)) * (0.35 + 0.65 * np.exp(-t / 2.5)) * (1 - sm(n / SR - 0.8, n / SR, t)))[:, None]
    add("payload", glow, T, 0.8)

    # --- 2:10:18 NDANT: the antenna's field swaps ends about every second
    zoom(ZOOMS["ndant"], 1.25, tone=123.5, p=(0.0, 0.0), thump=58)
    for k, tm in enumerate(FLIPS):
        d = (FLIPS[k + 1] if k + 1 < len(FLIPS) else 138.3) - tm; n = int((d + 0.08) * SR); t = np.arange(n) / SR
        up = k % 2 == 0; fr = f(("B2", "C#3", "B2", "C#3", "B2", "D3", "A2", "D3")[k]); p = -0.55 if up else 0.55   # the score's bass notes, so the two never beat
        x = saw(fr, n) * 0.7 + pulse(fr * 2.003, n, 0.3) * 0.3
        x = svf(x, 500 + 1500 * np.exp(-t / 0.18), 2.0) * (0.7 + 0.3 * np.sin(TAU * 17 * t))
        e = sm(0, 0.02, t) * (1 - sm(d - 0.05, d + 0.07, t)) * (0.6 + 0.4 * np.exp(-t / 0.3))
        add("payload", pan(x * e, p), tm, 0.12)
        add("payload", resonators(n, [fr * 8, fr * 12], 30, 0.006) * e[:, None], tm, 0.05)
        add("payload", whoosh(0.5, 500 if up else 2600, 2600 if up else 500, 2.0, -p, p, 1.5, 0.35, 0.3), tm - 0.16, 0.42)   # the field's breath crossing over
        add("payload", pan(soft(inst.boom(58, 0.22, 0.7) * 2, 2), 0), tm, D(-22))

    # --- 2:18:03 Nextage: light moving across a chip; 2:21:03 a particle hits, and it keeps running
    zoom(ZOOMS["nextage"], 1.3, tone=164.8, p=(-0.3, 0.0), thump=64)
    T = PARTICLE; step = 0.445 / 4; tm = 138.5; k = 0
    sag = lambda x: 1 - 0.45 * np.exp(-max(x - T, 0) / 0.22) * (x >= T)
    while tm < 145.3:
        hitz = T <= tm < T + 0.42
        if not hitz and rs.uniform() < 0.85:
            u = ((tm - 138.3) % 1.78) / 1.78                            # light crossing the die, left to right, again and again
            add("payload", chirp((2500 + 4500 * u) * rs.uniform(0.9, 1.1) * sag(tm), rs.uniform(0.003, 0.005)), tm, 0.095, -0.7 + 1.4 * u)
        if k % 8 == 4: add("payload", bitnoise(0.09, 3000 * sag(tm)), tm, 0.035, 0.5)
        tm += step * (1 + 0.6 * (1 - sag(tm))); k += 1
    n = int(7.0 * SR); t = np.arange(n) / SR; ta = t + 138.3
    dip = 1 - 0.35 * np.exp(-np.maximum(ta - T, 0) / 0.18) * (ta >= T)                               # the supply sags, and recovers
    hm = soft((np.sin(TAU * np.cumsum(f("D3") * dip) / SR) + 0.4 * np.sin(TAU * np.cumsum(f("D3") * 3 * dip) / SR)) * 1.5, 2)
    add("payload", hm * sm(0, 0.5, t) * (1 - sm(6.3, 7.0, t)), 138.3, 0.05, 0.0)
    m = int(0.14 * SR); u = np.arange(m) / m
    add("payload", pan(svf(noise(m), 10000 * (0.12 ** u), 12, "bp") * (0.3 + 0.7 * u), np.linspace(-0.6, 0.0, m)), T - 0.14, 0.2)
    add("payload", arc(0.05, 4000), T, 1.2); add("payload", pan(soft(inst.boom(52, 0.3, 1.0) * 2.5, 2.5), 0), T, D(-18))
    add("payload", smd(0.5, 1.0), T, D(-3), 0.0)
    m = int(0.40 * SR); held = np.repeat(rs.uniform(-1, 1, m // 24 + 1), 24)[:m]                    # the glitch: crushed, stuttering
    gate = (np.sin(TAU * 11 * np.arange(m) / SR) > -0.2) * np.exp(-np.arange(m) / SR / 0.25)
    add("payload", pan(band(held, 300, 6000) * gate, np.sign(np.sin(TAU * 7 * np.arange(m) / SR)) * 0.7), T + 0.02, 0.20)
    for i, fr in enumerate((f("A5"), f("D6"), f("F#6"))):               # recovered
        add("payload", chirp(fr * 2, 0.05, 0.0), T + 0.50 + i * 0.07, 0.09, 0.0)

    # --- 2:25:18 back out to the glass satellite, and the dissolve to orbit
    zoom(ZOOMS["out"], 1.9, out=True, g=0.9, tone=110.0, p=(0.0, 0.3))
    n = int(1.8 * SR); u = np.arange(n) / n
    add("payload", svf(noise(n, 2), 6000 - 4500 * u, 3, "bp") * (np.sin(np.pi * u) ** 1.5)[:, None], 147.6, 0.05)


# =================================================================================================== render
def render():
    assembly(); station(); orbit(); payloads()
    t = np.arange(N) / SR
    stats = {k: float(np.sqrt((v.astype(np.float64) ** 2).mean())) for k, v in LY.items()}
    # in vacuum, deployments reach us only through the frame: dull, with the body's own ring
    dep = band(LY["deploy"].astype(np.float64), 180, 7000)             # light springs and hinges: clicks and a short ring, never a thud
    body = np.stack([plate(520, 0.3, 0.5, 0.5), plate(585, 0.3, 0.5, 0.5)], -1); body /= np.sqrt((body ** 2).sum(0)).mean()
    LY["deploy"][:] = (dep + 0.12 * rev(dep, body, 1.0, 0.0, tail=False)).astype(np.float32)
    for k in ("mech", "deploy", "payload", "parts"):                      # big hits keep their weight but gain harmonics a phone can play
        x = LY[k].astype(np.float64); LY[k][:] = (soft(x * 1.5, 1.5) / 1.5 + 0.25 * band(soft(x * 4, 3) / 4, 150, 2500)).astype(np.float32)
    dry = np.zeros((N, 2)); room_in = np.zeros((N, 2)); void_in = np.zeros((N, 2))
    for k, (d, r, v) in ROUTE.items():
        x = LY[k] * GAIN.get(k, 1.0); dry += x * d; room_in += x * r; void_in += x * v
    room = space(0.45, 250, 9000, 0.004, 0.7, seed=21, early=0.5)
    void = space(5.5, 120, 5500, 0.035, 0.4, seed=22)
    cutg = (1 - sm(71.17, 71.23, t))[:, None]; first = (t < 72.0)[:, None]   # nothing from the lab may ring across the cut to black
    wet = lambda a, b: rev(a, room, 1.0, 0.0, tail=False) + rev(b, void, 1.0, 0.0, tail=False)
    out = dry + wet(room_in * first, void_in * first) * cutg + wet(room_in * ~first, void_in * ~first)
    out = band(band(out, 28, None), None, 17000)
    lo = band(out, None, 120, 4).mean(1, keepdims=True); out = out - band(out, None, 120, 4) + lo      # bass in the middle
    g = 1 - sm(71.17, 71.23, t) * (1 - sm(72.55, 72.62, t))             # the cut to black, then silence until the station
    g *= 1 - sm(169.0, 172.65, t); g *= sm(0.0, 0.02, t)
    out *= g[:, None]
    return out, stats


if __name__ == "__main__":
    import soundfile as sf, sys, time
    t0 = time.time(); out, stats = render()
    print("effects rendered in %.0f s, peak %.3f" % (time.time() - t0, np.abs(out).max()))
    for k, v in sorted(stats.items(), key=lambda kv: -kv[1]): print("  %-8s rms %.4f" % (k, v))
    sf.write(sys.argv[1] if len(sys.argv) > 1 else "effects_raw.wav", out, SR, subtype="PCM_24")
