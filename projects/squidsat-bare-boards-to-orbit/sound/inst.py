"""Instruments for the score. Each returns a clip (mono, or stereo where noted) at peak about 1."""
import numpy as np
from dsp import *

# ---------------------------------------------------------------- sustained
def pad(freqs, dur, att=1.5, rel=2.5, cut=1800.0, voices=5, det=0.10, wid=1.0, q=0.8, move=0.35):
    """Warm detuned-saw pad, stereo. cut may be a number or a per-sample curve of the clip's length."""
    n = int((dur + rel) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for fr in freqs:
        for v in range(voices):
            d = 2 ** (rs.uniform(-det, det) / 12)
            drift = 1 + 0.0012 * np.sin(TAU * rs.uniform(0.08, 0.35) * t + rs.uniform(0, TAU))
            out += pan(saw(fr * d * drift), rs.uniform(-1, 1) * wid)
    env = adsr(n, att, 0, 1, rel)
    c = cut * (1 - move + move * env) if np.isscalar(cut) else np.resize(cut, n) * (1 - move + move * env)
    return unit(svf(out, c, q)) * 0.25 * env[:, None]


VOWELS = {  # (formant Hz, gain) for higher and lower voices
    "ah": (((800, 1.0), (1150, 0.5), (2900, 0.10), (3900, 0.05)), ((620, 1.0), (1050, 0.45), (2400, 0.10), (3300, 0.04))),
    "oo": (((340, 1.0), (720, 0.22), (2700, 0.03)), ((320, 1.0), (620, 0.25), (2400, 0.03))),
    "oh": (((470, 1.0), (820, 0.35), (2830, 0.07)), ((420, 1.0), (760, 0.35), (2500, 0.06))),
}


def choir(freqs, dur, vowel="oo", to=None, att=0.9, rel=2.0, voices=4, wid=0.9, breath=0.02):
    """Wordless voices, stereo: sung saws through vowel formants. 'to' morphs to a second vowel over the note.
    Every singer has their own vibrato and comes in a little apart from the others."""
    n = int((dur + rel) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); env = adsr(n, att, 0, 1, rel)
    morph = sm(0.15 * dur, 0.85 * dur, t) if to else None
    for fr in freqs:
        low = fr < 250
        for v in range(voices):
            late = rs.uniform(0, 0.09); on = sm(late, late + 0.12, t)
            vib = 1 + (0.010 * rs.uniform(0.6, 1.2) * sm(0.25 + late, 1.3 + late, t)) * np.sin(TAU * rs.uniform(4.8, 6.0) * t + rs.uniform(0, TAU))
            jit = 1 + 0.004 * (slow(3.0, n) - 0.5)
            src = saw(fr * 2 ** (rs.uniform(-0.10, 0.10) / 12) * vib * jit)
            src = band(src, None, 3800 if not low else 2800) + breath * noise(n) * 3
            def shape(vw):
                y = 0
                for i, (fc, g) in enumerate(VOWELS[vw][1 if low else 0]):
                    fc = fc * rs.uniform(0.96, 1.04)
                    if i == 0: fc = max(fc, 1.05 * fr)                # the first formant never sits under the note
                    y = y + bp(src, fc, 3.5) * g
                return y
            y = shape(vowel)
            if to: y = y * (1 - morph) + shape(to) * morph
            out += pan(y * on, rs.uniform(-1, 1) * wid)
    return unit(out) * 0.25 * env[:, None]


def strings(freqs, dur, att=0.5, rel=1.6, cut=3200.0, voices=6, wid=0.9):
    """String section, stereo."""
    n = int((dur + rel) * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); env = adsr(n, att, 0, 1, rel, curve=1.4)
    for fr in freqs:
        for v in range(voices):
            vib = 1 + 0.0035 * sm(0.3, 1.0, t) * np.sin(TAU * rs.uniform(5.0, 6.2) * t + rs.uniform(0, TAU))
            x = saw(fr * 2 ** (rs.uniform(-0.12, 0.12) / 12) * vib)
            out += pan(x, rs.uniform(-1, 1) * wid)
    out = svf(out, cut * (0.55 + 0.45 * env), 0.7)
    out = out + 0.5 * band(out, 250, 900)                       # a little body
    return unit(out) * 0.25 * env[:, None]


def lead(fr, dur, att=0.08, rel=0.5, cut=1500.0, vib=0.004):
    """Round horn-like voice for the theme, mono."""
    n = int((dur + rel) * SR); t = np.arange(n) / SR; env = adsr(n, att, 0.3, 0.8, rel)
    v = 1 + vib * sm(0.2, 0.7, t) * np.sin(TAU * 5.3 * t)
    x = saw(fr * v) + saw(fr * 1.004 * v) + 0.5 * pulse(fr * 0.5 * v, pw=0.35)
    c = fr * (2.5 + 4.0 * env) if cut is None else cut * (0.4 + 0.6 * env)   # with no cut given, the filter follows the note
    return svf(x, c, 1.0) * env / 2.2


def glass(fr, dur, att=0.6, rel=1.5):
    """Bowed-glass tone: pure, slightly beating, stereo."""
    n = int((dur + rel) * SR); t = np.arange(n) / SR; env = adsr(n, att, 0, 1, rel)
    def one(d):
        return (np.sin(TAU * fr * d * t) + 0.22 * np.sin(TAU * fr * 2 * d * t + 1) + 0.07 * np.sin(TAU * fr * 3.01 * d * t)
                ) * (1 + 0.08 * np.sin(TAU * rs.uniform(0.2, 0.6) * t))
    return np.stack([one(1.0007), one(0.9993)], -1) * env[:, None] / 1.3


def sub(fr, dur, att=0.3, rel=1.0):
    n = int((dur + rel) * SR); t = np.arange(n) / SR
    return (np.sin(TAU * fr * t) + 0.15 * np.sin(TAU * 2 * fr * t)) * adsr(n, att, 0, 1, rel)


# ---------------------------------------------------------------- struck and plucked
def pluck(fr, dur=0.7, bright=1.0, dec=5.0):
    """Synth pluck whose top dies first, mono."""
    n = int(dur * SR); t = np.arange(n) / SR; K = max(1, min(22, int(0.42 * SR / fr))); x = np.zeros(n)
    for k in range(1, K + 1):
        x += np.sin(TAU * fr * k * t + rs.uniform(0, 0.3)) * np.exp(-t * dec * (1 + 0.55 * (k - 1) / bright)) / k ** (1.25 - 0.3 * bright)
    return fade(x, 0.0015, 0.02) / 1.6


def marimba(fr, dur=0.6, hard=0.5):
    n = int(dur * SR); t = np.arange(n) / SR; tau = 0.22 * (330 / fr) ** 0.45
    x = np.sin(TAU * fr * t) * np.exp(-t / tau) + (0.25 + 0.3 * hard) * np.sin(TAU * fr * 3.97 * t) * np.exp(-t / (tau / 4.5)) \
        + 0.12 * hard * np.sin(TAU * fr * 9.6 * t) * np.exp(-t / (tau / 12))
    k = int(0.005 * SR); x[:k] += band(noise(k), 600, 4000) * np.linspace(1, 0, k) * 0.12 * (0.5 + hard)
    return fade(x, 0.001, 0.02) / 1.3


def wood(fr=900.0, dur=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(TAU * fr * t) * np.exp(-t / 0.018) + 0.5 * np.sin(TAU * fr * 2.42 * t) * np.exp(-t / 0.009)
    x[:96] += noise(96) * np.linspace(0.3, 0, 96)
    return fade(x, 0.0005, 0.01)


def bell(fr, dur=3.0, kind="glass", bright=1.0):
    """Bell or celesta, stereo with a slow beat between the sides."""
    ratios = {"glass": ((1, 1.0, 1.0), (2.0, 0.45, 0.7), (3.01, 0.22, 0.45), (4.1, 0.16, 0.3), (5.43, 0.1, 0.2), (6.8, 0.05, 0.15)),
              "bar": ((1, 1.0, 1.0), (2.756, 0.5, 0.55), (5.404, 0.28, 0.3), (8.933, 0.12, 0.16), (13.34, 0.05, 0.09))}[kind]
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros((n, 2)); tau = dur / 5.0
    for (r, a, d) in ratios:
        if fr * r > 0.45 * SR: continue
        a = a * bright ** (np.log2(max(r, 1)))
        for k, eps in ((0, 1.0006), (1, 0.9994)):
            out[:, k] += a * np.sin(TAU * fr * r * eps * t + rs.uniform(0, TAU)) * np.exp(-t / (tau * d))
    return fade(out, 0.002, 0.03) / 1.6


def epiano(fr, dur=2.0, vel=0.7):
    """FM electric piano, stereo with a gentle tremolo across the sides."""
    n = int(dur * SR); t = np.arange(n) / SR
    idx = (0.25 + 2.0 * vel * np.exp(-t / 0.30))
    x = np.sin(TAU * fr * t + idx * np.sin(TAU * fr * t)) * np.exp(-t / (1.6 * (220 / fr) ** 0.3 + 0.6))
    x += 0.10 * vel * np.sin(TAU * fr * 14.0 * t + 0.4 * np.sin(TAU * fr * t)) * np.exp(-t / 0.045)
    x = fade(x, 0.002, min(0.25, dur * 0.3)); trem = 0.18 * np.sin(TAU * 4.3 * t + rs.uniform(0, TAU))
    return np.stack([x * (1 + trem), x * (1 - trem)], -1) / 1.3


def bass(fr, dur, cut=700.0, drive=1.5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = saw(fr, n) * 0.6 + pulse(fr, n, pw=0.4) * 0.3
    x = svf(x, 120 + cut * np.exp(-t / 0.14), 1.3) + 0.9 * np.sin(TAU * fr * t)
    return soft(x * adsr(n, 0.004, 0.12, 0.75, min(0.05, dur * 0.3)) * 0.8, drive)


# ---------------------------------------------------------------- drums and noise
def kick(tune=48.0, punch=110.0, dec=0.17):
    n = int(0.5 * SR); t = np.arange(n) / SR
    x = np.sin(TAU * np.cumsum(tune + punch * np.exp(-t / 0.032)) / SR) * np.exp(-t / dec)
    k = int(0.004 * SR); x[:k] += band(noise(k), 1500, None) * np.linspace(0.25, 0, k)
    return fade(soft(x, 1.6), 0.0005, 0.05)


def boom(fr=36.0, dec=1.1, dur=3.0):
    """Deep soft impact, mono."""
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(TAU * np.cumsum(fr + 55 * np.exp(-t / 0.07)) / SR) * np.exp(-t / dec)
    x += band(noise(n), 30, 180) * np.exp(-t / 0.25) * 0.5
    x += 0.45 * np.sin(TAU * 2 * fr * t) * np.exp(-t / (dec * 0.5)) + 0.3 * np.sin(TAU * 3 * fr * t) * np.exp(-t / (dec * 0.3))   # heard on small speakers too
    x += band(noise(n), 200, 800) * np.exp(-t / 0.035) * 0.5
    return fade(soft(x, 1.6), 0.001, 0.3)


def tom(fr=90.0, dec=0.28):
    n = int(0.9 * SR); t = np.arange(n) / SR
    x = np.sin(TAU * np.cumsum(fr * (1 + 0.6 * np.exp(-t / 0.03))) / SR) * np.exp(-t / dec)
    x += band(noise(n), 200, 2500) * np.exp(-t / 0.02) * 0.2
    return fade(x, 0.0005, 0.05)


def clap(tail=0.08):
    """Hand clap, stereo."""
    n = int(0.35 * SR); t = np.arange(n) / SR; e = np.exp(-t / tail) * 0.5
    for d in (0.0, 0.011, 0.023, 0.034):
        e += np.where(t >= d, np.exp(-(t - d) / 0.005), 0)
    x = noise(n, 2); x = bp(x, 1300, 1.0) + 0.6 * bp(x, 2600, 1.5)
    return peak(fade(x * e[:, None], 0.0003, 0.05))


def hat(dec=0.02, tone=8000.0):
    n = int((dec * 6 + 0.01) * SR); t = np.arange(n) / SR
    return peak(fade(band(noise(n), tone, None, 3) * np.exp(-t / dec), 0.0003, 0.005))


def shaker(dur=0.09):
    n = int(dur * SR); t = np.arange(n) / SR
    return peak(bp(noise(n), 5200, 1.2) * np.sin(np.pi * np.minimum(t / dur, 1)) ** 2)


def riser(dur, lo=300.0, hi=9000.0, shape=2.5):
    """Noise sweep that grows into a downbeat, stereo."""
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    x = svf(noise(n, 2), lo * (hi / lo) ** u, 2.5, "bp")
    return fade(x * (u ** shape)[:, None], 0.01, 0.012) / 2.0


def swell(freqs, dur, cut=2500.0):
    """Reversed-feeling tonal swell into a hit, stereo."""
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur; out = np.zeros((n, 2))
    for fr in freqs:
        for v in range(3):
            out += pan(saw(fr * 2 ** (rs.uniform(-0.1, 0.1) / 12), n), rs.uniform(-1, 1))
    out = svf(out / (3 * np.sqrt(len(freqs))), 200 + cut * u ** 2, 1.0)
    return fade(out * (u ** 2.2)[:, None], 0.01, 0.01)
