import os
"""The score for the SquidSat film. Original music.

Played on CC0 recordings of real instruments (marimba, upright piano, harp, strings, glockenspiel, vibraphone,
hand chimes, claps, shakers, wood block, cajon, frame drum, bass drum, timpani, cymbal: see sampler.py),
with synthesised pads, voices, bass and sub underneath.

  0:00  Assembly     D major, 109.09 bpm. One bar is 2.2 s, so every board's 8.8 s is a four-bar phrase,
                     and each title, the payload seating (1:00:00) and the hero shot (1:06:18) fall on a downbeat.
                     Each board has its own colour: battery a heartbeat, EPS the first sixteenths, OBC wood-block chatter,
                     CONN a call and answer across the speakers, DANT (the radio board) hands, voices and the whole call.
  1:11  Black        silence
  1:12  Release      almost nothing: one bowed note, four slow notes of the theme
  1:29  Orbit        slow chords under Earthrise; the music steps back for the radio call; voices enter only when Earth answers
  1:48  Payloads     B minor, speeding up 120 -> 132 -> 135 bpm; NDANT's field flips are on the beat
  2:25  Ending       D major, 75 bpm. The radio call (A D E F# A) becomes the theme.
"""
import numpy as np
from dsp import *
import inst
from sampler import Inst, Kit, f2m

# ---------------------------------------------------------------- grids
A = Grid([(-4, 0.6 - 2.2), (400, 0.6 + 0.55 * 400)])                 # assembly: beat 0 at 0.6 s
S = Grid([(-16, 115.1 - 8.0), (0, 115.1), (16, 123.1), (18.5, 124.5), (32, 131.22), (46, 137.59), (64, 145.6)])
F = Grid([(0, 145.6), (34, 172.8)])                                    # ending: 0.8 s a beat
B = lambda bar, beat=0.0: bar * 4 + beat                               # bar, beat -> beats

CH = {  # chord tones, low to high; the first is the bass
    "D": ["D3", "A3", "D4", "F#4", "A4", "D5"], "G": ["G2", "G3", "B3", "D4", "G4", "B4"], "A": ["A2", "A3", "C#4", "E4", "A4", "C#5"],
    "Bm": ["B2", "F#3", "B3", "D4", "F#4", "B4"], "F#m": ["F#2", "F#3", "A3", "C#4", "F#4", "A4"], "D/A": ["A2", "A3", "D4", "F#4", "A4", "D5"],
    "Em": ["E3", "G3", "B3", "E4", "G4", "B4"], "Em7": ["E3", "G3", "B3", "D4", "G4", "B4"], "E": ["E3", "G#3", "B3", "E4", "G#4", "B4"],
    "E/B": ["B2", "G#3", "B3", "E4", "G#4", "B4"], "A/C#": ["C#3", "A3", "E4", "A4", "C#5", "E5"], "G/D": ["D3", "G3", "B3", "D4", "G4", "B4"],
    "Asus": ["A2", "A3", "D4", "E4", "A4", "D5"], "F#": ["F#2", "F#3", "A#3", "C#4", "F#4", "A#4"], "F#sus": ["F#2", "F#3", "B3", "C#4", "F#4", "B4"],
    "Bm7": ["B2", "A3", "B3", "D4", "F#4", "A4"], "Gmaj7": ["G2", "G3", "B3", "D4", "F#4", "B4"], "Bm9": ["B2", "F#3", "A3", "D4", "F#4", "C#5"],
    "D/F#": ["F#2", "A3", "D4", "F#4", "A4", "D5"], "Gadd9": ["G2", "G3", "B3", "D4", "A4", "B4"], "Dadd9": ["D3", "A3", "F#4", "A4", "E5", "F#5"],
    "G/A": ["A2", "G3", "B3", "D4", "G4", "B4"], "Cadd9/E": ["E2", "G3", "C4", "D4", "E4", "G4"],
}
def ch(name, octave=0): return [f(x) * 2 ** octave for x in CH[name]]
MOTIF = ["A4", "D5", "E5", "F#5", "A5"]

ROUTE = {  # layer: (dry, plate send, hall send)
    "pad": (0.8, 0.0, 0.45), "choir": (0.55, 0.0, 0.7), "strings": (0.75, 0.0, 0.5), "lead": (0.7, 0.2, 0.45), "glass": (0.6, 0.0, 0.8),
    "arp": (0.9, 0.28, 0.14), "marimba": (0.9, 0.28, 0.08), "piano": (0.8, 0.22, 0.35), "bell": (0.7, 0.2, 0.55), "bass": (1.0, 0.03, 0.0),
    "sub": (1.0, 0.0, 0.05), "kick": (1.0, 0.08, 0.04), "perc": (0.9, 0.25, 0.06), "clap": (0.85, 0.3, 0.1), "boom": (1.0, 0.1, 0.25),
    "riser": (0.8, 0.2, 0.3), "brass": (0.7, 0.0, 0.6), "ost": (0.9, 0.15, 0.25),
}
GAIN = {"pad": 0.8, "choir": 1.3, "strings": 1.2, "lead": 1.0, "glass": 1.0, "arp": 1.5, "marimba": 1.5, "piano": 1.3, "bell": 1.3, "bass": 0.8,
        "sub": 0.45, "kick": 1.0, "perc": 1.6, "clap": 1.5, "boom": 0.42, "riser": 1.0, "brass": 1.3, "ost": 1.5}     # balance found by measuring the mix
LY = {k: np.zeros((N, 2), dtype=np.float32) for k in ROUTE}
KICKS = []

# ---------------------------------------------------------------- the players
_I, _M, _C = "vcsl/Idiophones/Struck Idiophones/", "vcsl/Membranophones/Struck Membranophones/", "vcsl/Chordophones/"
_N = r"_(?P<note>[A-G]#?-?\d)"
MAR = Inst(_I + "Marimba", "Outrigger" + _N + r"_(?P<lay>soft|med|loud)", ["soft", "med", "loud"], longest=2.5)
PNO = Inst(_C + "Zithers/Upright Piano, Knight/Sustains", r"vl(?P<lay>\d)_rr1" + _N + r"\.wav", ["1", "2"], longest=7.0)
HARP = Inst(_C + "Composite Chordophones/Concert Harp", "KSHarp" + _N + r"_(?P<lay>mf|f)\d", ["mf", "f"], longest=4.0, retune=True)
GLOCK = Inst(_I + "Glockenspiel", r"glock_(?P<lay>soft|medium|loud)" + _N, ["soft", "medium", "loud"], longest=5.0, retune=True)
VIBES = Inst(_I + "Vibraphone/Soft Mallets", "soft" + _N + r"_v(?P<lay>\d)", ["1", "2"], longest=6.0)
BOWED = Inst(_I + "Vibraphone/Bowed", "bowed" + _N, sustain=True)
CHIME = Inst(_I + "Hand Chimes", "sus" + _N, longest=6.0)
VLN = Inst("vsco/Strings/Violin Section/susVib", "susVib" + _N + r"_v(?P<lay>\d)", ["1", "2"], sustain=True)
VLA = Inst("vsco/Strings/Viola Section/susvib", "susvib" + _N + r"_v(?P<lay>\d)", ["1", "2"], sustain=True, retune=True)
VCL = Inst("vsco/Strings/Cello Section/susvib", "susvib" + _N + r"_v(?P<lay>\d)", ["1", "3"], sustain=True)
PIZZ = Inst("vsco/Strings/Violin Section/Pizz", "Pizz" + _N + r"_v(?P<lay>\d)", ["1", "2"], longest=1.5)
HORN = Inst("vsco/Brass/F Horn/sus", "sus" + _N + r"_v(?P<lay>\d)", ["1", "2", "3", "4"], sustain=True, retune=True, octave=1)
SPIC = Inst("vsco/Strings/Cello Section/spic", "spic" + _N + r"_v(?P<lay>\d)", ["1", "2"], longest=1.2)
K = Kit("vcsl", {
    "clap": "Idiophones/Struck Idiophones/Claps/Clap_rr*.wav",
    "shk_d": "Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerHighFaster_Down_rr*.wav", "shk_u": "Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerHighFaster_Up_rr*.wav",
    "wood": "Idiophones/Struck Idiophones/Woodblock/wood_click_f_rr*.wav", "wood_s": "Idiophones/Struck Idiophones/Woodblock/wood_click_pp_rr*.wav",
    "wood2": "Idiophones/Struck Idiophones/Woodblock/wood_click3_vl*.wav",
    "stomp": "Idiophones/Struck Idiophones/Cajon/Cajon_hit1_f_rr*.wav", "stomp_s": "Idiophones/Struck Idiophones/Cajon/Cajon_hit1_mp_rr*.wav",
    "slap": "Idiophones/Struck Idiophones/Cajon/Cajon_hit2_f_rr*.wav", "tap": "Idiophones/Struck Idiophones/Cajon/Cajon_hit3_mp_rr*.wav",
    "fd": "Membranophones/Struck Membranophones/Frame Drum/HDrumL_Hit_v3_rr*.wav", "fd_m": "Membranophones/Struck Membranophones/Frame Drum/HDrumL_HitMuted_v3_rr*.wav",
    "fds": "Membranophones/Struck Membranophones/Frame Drum/HDrumS_Hit_v3_rr*.wav", "fds_m": "Membranophones/Struck Membranophones/Frame Drum/HDrumS_HitMuted_v2_rr*.wav",
    "bd": "Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v5_rr*.wav", "bd_s": "Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v3_rr*.wav",
    "bd_big": "Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v7_rr*.wav",
    "timp_d": "Membranophones/Struck Membranophones/Timpani 1/Hit/Timpani3_Hit_v4_rr*.wav", "timp_a": "Membranophones/Struck Membranophones/Timpani 1/Hit/Timpani2_Hit_v4_rr*.wav",
    "cym2": "Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_2s.wav", "cym4": "Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_4s.wav",
    "cym1": "Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_1.5s.wav", "cym_hit": "Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_hit_f1.wav",
    "cym_soft": "Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_hit_mp1.wav", "cym_bell": "Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_hit_bell_mf1.wav",
    "tamb": "Idiophones/Struck Idiophones/Tambourine 1/Tamb1_Hit_v*.wav",
    "tree_up": "Idiophones/Struck Idiophones/Mark Trees/Legacy/windchimes_slowAsc1.wav", "tree_dn": "Idiophones/Struck Idiophones/Mark Trees/Legacy/windchimes_desc1.wav",
})
TIMP = {"D": ("timp_d", 1.0265), "A": ("timp_a", 0.9009), "G": ("timp_a", 0.8026), "B": ("timp_d", 0.8632), "F#": ("timp_a", 0.7577), "E": ("timp_a", 0.6750)}   # drum and how far to retune it


def add(layer, clip, t, g=1.0, p=None):
    put(LY[layer], clip, t, g, p)


def bal(clip, p):
    """Lean a stereo clip to one side."""
    if not p: return clip
    return clip * np.array([1 - 0.75 * max(0.0, p), 1 + 0.75 * min(0.0, p)])


def P(layer, I, note, t, dur=None, g=0.1, vel=0.7, p=0.0, rel=0.15, att=0.0, loose=0.006):
    """One note on a sampled instrument. Nobody plays exactly on the grid or twice at the same strength."""
    fr = f(note) if isinstance(note, str) else note
    if loose: t = t + float(np.clip(rs.normal(0, loose), -2 * loose, 2 * loose)); g = g * rs.uniform(0.88, 1.12); vel = float(np.clip(vel + rs.uniform(-0.08, 0.08), 0, 0.99))
    put(LY[layer], bal(I.note(f2m(fr), dur, vel, att, rel), p), t, g)


def H(layer, name, t, g=0.1, p=0.0, tune=1.0, dur=None, loose=0.005, rel=0.05):
    """One hit from the percussion kit."""
    if loose: t = t + float(np.clip(rs.normal(0, loose), -2 * loose, 2 * loose)); g = g * rs.uniform(0.85, 1.15)
    put(LY[layer], bal(K.hit(name, tune * rs.uniform(0.985, 1.015) if loose else tune, dur, rel), p), t, g)


def swell_to(t, name="cym2", g=0.1, ring=1.2, tune=1.0):
    """A cymbal roll that crests exactly at t, then is let ring a moment."""
    c = K.hit(name, tune); e = np.abs(c).max(1); k = int(0.05 * SR); e = np.convolve(e, np.ones(k) / k, "same"); pk = int(np.argmax(e))
    c = c[:pk + int(ring * SR)].copy(); c = fade(c, 0.05, min(ring * 0.9, len(c) / SR / 2))
    put(LY["riser"], c, t - pk / SR, g)


def timp(t, name, g=0.2):
    k, tune = TIMP[name]; H("boom", k, t, g, 0.1, tune, dur=2.5, loose=0, rel=0.8)


def kick(t, g=0.3, kind="bd_s"):
    H("kick", kind, t, g, 0.0, loose=0.003); KICKS.append(t)


def clap(t, g=0.1):
    """A few people clapping: never quite together."""
    for i in range(3):
        H("clap", "clap", t + rs.uniform(-0.004, 0.016), g * rs.uniform(0.5, 0.8), (-0.5, 0.45, 0.05)[i], rs.uniform(0.93, 1.07), loose=0)


def boom(t, g=0.3, fr=52.0, dec=0.9, dur=3.0):
    add("boom", inst.boom(fr, dec, dur), t, g)


# ---------------------------------------------------------------- patterns
ARP_A = [0, 3, 1, 2, 4, 2, 1, 3, 0, 2, 4, 3, 1, 2, 3, 2]; ACC_A = (0, 3, 6, 8, 11, 14)      # 3+3+2+3+3+2 across the bar
ARP_UP = [0, 1, 2, 3, 4, 3, 2, 1]; ARP_DN = [4, 3, 2, 1, 0, 1, 2, 3]
MAR8 = [(0, 1.0), (1.5, 0.7), (3, 0.9), (4, 0.6), (5.5, 0.8), (7, 0.7)]      # in eighths: 3+3+2 feel, across a bar of 8


def arp(G, b0, beats, chord, g=0.1, octave=1, step=0.25, pat=ARP_A, acc=ACC_A, swing=0.012, pizz=0.6, spark=0.25):
    """The current running through the board: harp sixteenths, plucked violins on the accents, a thread of synth."""
    tones = ch(chord, octave)[1:]; k = 0; b = b0
    while b < b0 + beats - 1e-6:
        fr = tones[pat[k % len(pat)] % len(tones)]; strong = (k % 16) in acc if len(pat) == 16 else k % 4 == 0
        v = 1.0 if strong else (0.62 if k % 2 == 0 else 0.5); t = G(b) + (swing if k % 2 else 0); pn = 0.55 * np.sin(k * 0.9 + b0)
        if rs.uniform() > 0.04 or strong:                                  # now and then a note is left out, as a player would
            P("arp", HARP, fr, t, 0.9, g * v, 0.35 + 0.5 * v, pn)
            if strong and pizz: P("arp", PIZZ, fr, t, 0.6, g * pizz, 0.7, -pn)
            if spark: add("arp", inst.pluck(fr * 2, 0.4, 1.0, 7), t, g * v * spark, p=-pn)
        k += 1; b += step


def marimba(G, b0, chord, g=0.12, octave=0, bar=0, vel=0.6, pat=MAR8):
    tones = ch(chord, octave)[2:]
    for i, (e, v) in enumerate(pat):
        fr = tones[([0, 2, 1, 3, 2, 1][i % 6] + bar) % len(tones)]
        P("marimba", MAR, fr, G(b0 + e * 0.5), 0.9, g * v, vel * (0.6 + 0.4 * v), -0.3 + 0.15 * np.sin(i))


def bassline(G, b0, beats, chord, g=0.2, step=0.5, hold=None, cut=1400):
    fr = ch(chord)[0]
    if fr > 110: fr /= 2
    if hold:
        add("bass", inst.bass(fr, G.dur(b0, hold), cut * 0.5), G(b0), g); return
    b = b0; k = 0
    while b < b0 + beats - 1e-6:
        o = 2.0 if (k % 8 == 6) else 1.0
        add("bass", inst.bass(fr * o, G.dur(b, step) * 0.85, cut, 2.0), G(b) + rs.normal(0, 0.003), g * (1.0 if k % 2 == 0 else 0.8) * rs.uniform(0.92, 1.08)); b += step; k += 1
    P("piano", PNO, fr, G(b0), 1.5, g * 0.5, 0.6, 0.0)                     # a piano string on the downbeat gives the bass a body


def groove(G, b0, beats, lvl=1, g=1.0):
    """People, not a drum machine.
    1: wood block on the off-beats, soft bass drum on 1 and 3.   2: stomps on 1, the 'and' of 2, and the 'and' of 3; claps on 2 and 4; shaker eighths.
    3: the same with shaker sixteenths, a tambourine, and ghost taps."""
    for i in range(int(round(beats * 4))):
        b = b0 + i * 0.25; t = G(b); q = i % 4; beat = (i // 4) % 4; pos = i % 16
        if lvl == 1:
            if pos in (0, 8): kick(t, 0.20 * g)
            if q == 2: H("perc", "wood_s", t, 0.10 * g, 0.3, 1.0 if beat % 2 else 0.9)
            if pos in (7, 15): H("perc", "wood_s", t, 0.05 * g, -0.3, 1.2)
        else:
            if pos in (0, 6, 10): H("kick", "stomp", t, (0.34 if pos == 0 else 0.26) * g, 0.0); KICKS.append(t)
            if pos == 0: kick(t, 0.24 * g, "bd")
            if pos in (4, 12): clap(t, 0.15 * g)
            if q in (0, 2): H("perc", "shk_d" if q == 0 else "shk_u", t - 0.02, 0.085 * g * (1.0 if q == 0 else 0.75), 0.45)
            if lvl >= 3:
                if q in (1, 3): H("perc", "shk_u" if q == 1 else "shk_d", t - 0.02, 0.05 * g, 0.45)
                if pos in (4, 12): H("perc", "tamb", t, 0.07 * g, -0.4)
                if pos in (3, 9, 15) and rs.uniform() < 0.7: H("perc", "tap", t, 0.06 * g, -0.25)      # ghost notes


def pickup(G, b0, beats=1.5, g=0.14, step=0.25, swell=0.0):
    """Hands on a frame drum leading into the next downbeat, instead of a machine riser."""
    n = int(round(beats / step))
    for i in range(n):
        u = (i + 1) / n
        H("perc", "fd" if i % 2 == 0 else "fd_m", G(b0 + i * step), g * (0.35 + 0.65 * u ** 1.5), -0.4 + 0.8 * u, 0.9 + 0.2 * u)
    if swell: swell_to(G(b0 + beats), "cym1", swell, 0.6)


def title_hit(t, chord, g=1.0, bm=0.5, bright=True):
    """A title lands: low bloom, a hand chime and a glockenspiel on a chord tone."""
    if bm: boom(t, 0.30 * g * bm)
    fr = ch(chord, 1)[4]
    P("bell", CHIME, fr, t, 3.5, 0.06 * g, 0.7, -0.2, rel=1.0, loose=0)
    horns([ch(chord)[1]], t, 1.8, 0.05 * g, 0.5, 0.08, 0.9)
    if bright: P("piano", PNO, fr, t, 3.0, 0.08 * g, 0.7, 0.2, rel=1.0, loose=0); P("piano", PNO, fr / 2, t, 3.0, 0.06 * g, 0.7, -0.1, rel=1.0, loose=0)


def chord_pad(name, t, dur, g=0.2, cut=1500, att=0.6, rel=1.5, octave=0, voices=4, tones=(0, 1, 2, 3, 4)):
    add("pad", inst.pad([ch(name, octave)[i] for i in tones], dur, att, rel, cut, voices), t, g)


def strs(freqs, t, dur, g=0.1, att=0.4, rel=0.9, vel=0.5, synth=0.45, cut=3600):
    """A string section: celli, violas and violins by register, with a synthesised section behind for width."""
    for fr in freqs:
        m = f2m(fr); I, pn = (VCL, 0.4) if m < 55 else ((VLA, 0.15) if m < 67 else (VLN, -0.35))
        P("strings", I, fr, t + rs.uniform(0, 0.03), dur, g, vel, pn, rel=rel, att=att, loose=0)
    if synth: add("strings", inst.strings(freqs, dur, att, rel, cut), t, g * synth * 1.6)


def horns(freqs, t, dur, g=0.1, vel=0.7, att=0.07, rel=0.35):
    """French horns, kept inside the range they were recorded in."""
    for i, fr in enumerate(freqs):
        while f2m(fr) > 77: fr /= 2
        P("brass", HORN, fr, t + rs.uniform(0, 0.02), dur, g, vel, -0.25 + 0.15 * i, rel=rel, att=att, loose=0)


def ostinato(G, b0, beats, chord, g=0.1, step=0.5):
    """Celli off the string, 3+3+2 on the root and its octave: the engine under a mission score."""
    r = ch(chord)[0]
    while r > 131: r /= 2
    k = 0; b = b0
    while b < b0 + beats - 1e-6:
        q = k % 8; acc = q in (0, 3, 6); fr = r * (2 if q in (2, 5, 7) else 1)
        P("ost", SPIC, fr, G(b), 0.5, g * (1.0 if acc else 0.6), 0.9 if acc else 0.4, 0.35, rel=0.1, loose=0.004)
        if acc: P("ost", SPIC, fr * 2, G(b), 0.5, g * 0.45, 0.7, -0.2, rel=0.1, loose=0.004)
        k += 1; b += step


def voices(freqs, t, dur, vowel="oo", to=None, att=0.9, rel=1.5, g=0.1, men=()):
    """Women on the chord, and men an octave or more below on the root and fifth when asked."""
    add("choir", inst.choir(freqs, dur, vowel, to, att, rel), t, g)
    if len(men): add("choir", inst.choir(list(men), dur, vowel, to, att * 1.1, rel, voices=3), t, g * 0.6)


def tune(notes, G, layer_g=0.12, piano=1.0, violins=0.0, glock=0.0, lead=0.0, chime=0.0, vibes=0.0, octave=0, legato=0.95):
    """A melody: (beat, note, length in beats)."""
    for (b, nme, d) in notes:
        fr = f(nme) * 2 ** octave; t = G(b); dur = G.dur(b, d) * legato
        if piano:
            P("piano", PNO, fr, t, max(dur, 1.2), layer_g * piano, 0.75, -0.1, rel=0.6); P("piano", PNO, fr / 2, t, max(dur, 1.2), layer_g * piano * 0.5, 0.6, 0.1, rel=0.6)
        if violins:
            P("strings", VLN, fr, t, dur, layer_g * violins, 0.8, -0.3, rel=0.35, att=0.06, loose=0.004)
            if f2m(fr * 2) <= 90: P("strings", VLN, fr * 2, t, dur, layer_g * violins * 0.5, 0.6, -0.4, rel=0.35, att=0.08, loose=0.004)   # no higher than the violins were recorded
        if glock: P("bell", GLOCK, fr * 2, t, 2.5, layer_g * glock, 0.6, 0.3, rel=0.8)
        if vibes: P("bell", VIBES, fr * 2, t, 2.5, layer_g * vibes, 0.6, 0.3, rel=0.8)
        if chime: P("bell", CHIME, fr, t, 3.0, layer_g * chime, 0.7, -0.3, rel=0.8)
        if lead: add("lead", inst.lead(fr, dur, 0.05, 0.3, None), t, layer_g * lead)


# =================================================================================================== THE BUILD 0:49 - 1:11
BUILD_V = os.environ.get("SQUIDSAT_BUILD", "3")
def pulse(tq, c, g=1.0, k=0.0):
    """The film's slow heartbeat: a low bass note and soft drum, two celli answering. It starts under the pull-back from the last board,
    carries the build, and comes back in orbit, so the three parts of the film share one sound."""
    r = ch(c)[0]
    while r > 100: r /= 2
    add("bass", inst.bass(r, 0.9, 600, 1.3), tq, 0.15 * g); kick(tq, 0.10 * g + k)
    P("ost", SPIC, r * 2, tq + 0.55, 0.5, 0.05 * g, 0.5, 0.35, rel=0.1); P("ost", SPIC, r * 3, tq + 0.825, 0.5, 0.03 * g, 0.4, -0.3, rel=0.1)
def build_part(V):
    """Stack, wires, frame, panels and the finished satellite. Unhurried: one slow bar is 4.4 s (two bars of the boards' beat),
    so the downbeats fall at 0:49.0, 0:53.4, 0:57.8, 1:02.2 and 1:06.6, where the finished satellite appears. No hit, no climax."""
    T = [A(B(22 + 2 * i)) for i in range(6)]; W = 4.4                    # 49.0 53.4 57.8 62.2 66.6 71.0
    if V == "1":   # --- piano and strings. The film's five-note theme, one note to a bar, arriving on the satellite.
        for i, c in enumerate(["D", "G", "Bm", "G", "D"]):
            t = T[i]; last = i == 4
            chord_pad(c, t, W, 0.11, 1100 + 150 * i, 1.2, 1.6); strs(ch(c)[0:4], t, W * 0.98, 0.050 + 0.006 * i, 1.4, 1.4, 0.4, 0.3, 3000)
            P("piano", PNO, ch(c)[0] / 2, t, 4.0, 0.10, 0.6, 0.0, rel=1.0, loose=0); P("piano", PNO, ch(c)[0], t, 4.0, 0.07, 0.55, 0.1, rel=1.0, loose=0)
            if not last:
                for q in range(1, 4): P("piano", PNO, ch(c)[(2, 3, 4)[q - 1]], t + q * 1.1, 2.5, 0.055, 0.45, (-0.2, 0.2, 0.0)[q - 1], rel=0.8)       # one quiet note a beat
                kick(t, 0.13); kick(t + 2.2, 0.09)
            P("piano", PNO, MOTIF[i], t, 4.0, 0.12, 0.7, -0.1, rel=1.2, loose=0); P("strings", VLN, MOTIF[i], t, W * 0.95, 0.045, 0.6, -0.3, rel=1.0, att=0.5)
        horns([f("D3"), f("A3")], T[4], 3.6, 0.05, 0.5, 1.0, 1.5); P("piano", PNO, "D5", T[4] + 1.1, 3.0, 0.07, 0.5, 0.2, rel=1.2); P("piano", PNO, "F#5", T[4] + 2.2, 3.0, 0.06, 0.45, -0.2, rel=1.2)
    elif V == "2":  # --- weightless: no beat at all. One chord of air and voices that slowly opens; a single piano note where things seat.
        add("pad", inst.pad([f("D2"), f("A2"), f("D3"), f("A3")], 21.5, 3.0, 2.5, 900, 5), 49.2, 0.20); add("sub", inst.sub(f("D2"), 20.5, 3.0, 2.5), 49.6, 0.10)
        voices([f("A3"), f("D4")], 53.6, 8.0, "oo", None, 2.5, 2.5, 0.09)
        add("pad", inst.pad([f("G3"), f("B3"), f("D4")], 5.2, 2.0, 2.2, 1400, 4), 57.6, 0.13); strs([f("D3"), f("G3"), f("B3")], 57.8, 4.6, 0.045, 2.0, 2.0, 0.35, 0.3, 2600)
        add("pad", inst.pad([f("A3"), f("D4"), f("E4")], 5.0, 2.0, 2.2, 1500, 4), 62.0, 0.13); strs([f("D3"), f("A3"), f("E4")], 62.2, 4.6, 0.05, 2.0, 2.0, 0.35, 0.3, 2800)
        voices([f("A3"), f("D4"), f("F#4"), f("A4")], 66.2, 4.4, "oo", "ah", 1.6, 2.2, 0.11, men=[f("D3"), f("A3")])
        add("pad", inst.pad(ch("Dadd9")[0:5], 4.6, 1.6, 2.4, 2200, 5), 66.3, 0.17); strs(ch("D")[0:5], 66.4, 4.2, 0.06, 1.6, 2.2, 0.4, 0.3, 3200)
        for t, nme, g in ((54.0, "D5", 0.09), (60.0, "A4", 0.08), (63.8, "E5", 0.07), (66.6, "F#5", 0.10), (68.2, "A5", 0.07)):
            P("piano", PNO, nme, t, 4.0, g, 0.5, 0.0, rel=1.5, loose=0); P("piano", PNO, f(nme) / 2, t, 4.0, g * 0.5, 0.4, 0.1, rel=1.5, loose=0)
    else:          # --- 3: mission control (the one Bjorn chose). A patient low pulse, celli answering, horns in long notes climbing a step a bar.
        # As each solar panel comes in the pulse and the line rise with it; home arrives as the light crosses the cells at 1:06.6.
        for i, c in enumerate(["D", "Bm7", "Gmaj7", "A"]):
            t = T[i]
            chord_pad(c, t, W, 0.10, 1000 + 200 * i, 1.0, 1.6); strs(ch(c)[1:4], t, W * 0.98, 0.04 + 0.006 * i, 1.2, 1.4, 0.4, 0.3, 2800)
            for q in range(4): pulse(t + q * 1.1, c, 1.0 + 0.08 * i)
            if i < 3:
                nme = ("A3", "D4", "E4")[i]; horns([f(nme)], t, W * 0.97, 0.06 + 0.006 * i, 0.55, 0.5, 1.2)
                if i: horns([f(nme) / 2], t, W * 0.9, 0.035, 0.5, 0.6, 1.2)
        horns([f("A2"), f("E3")], T[3], W * 0.97, 0.05, 0.55, 0.6, 0.5)
        # This part belongs to the boards before it and hands over to space after it. So it starts with the boards' own band at the boards'
        # speed, full and exciting, and over the frame the band thins until only the slow pulse is left for the panels, the light and orbit.
        for k in range(6):                                                   # six bars of the boards' beat: 0:49.0 to 1:02.2
            bb = B(22 + k); c = ("D", "D", "Bm7", "Bm7", "Gmaj7", "Gmaj7")[k]; lv = (1.0, 1.0, 1.0, 0.95, 0.75, 0.5)[k]
            bassline(A, bb, 4, c, 0.19 * lv); ostinato(A, bb, 4, c, 0.085 * lv); arp(A, bb, 4, c, 0.09 * lv)
            if k < 4: groove(A, bb, 4, 3 if k < 2 else 2, 0.95 if k < 2 else 0.9); marimba(A, bb, c, 0.09 * lv, bar=k)
            else: groove(A, bb, 4, 1, 0.95 if k == 4 else 0.7)
        tune([(B(22) + i * 0.5, nme, 0.5) for i, nme in enumerate(MOTIF)], A, 0.10, piano=1.0, octave=1)        # the call from the radio board, once, as the stack begins
        ostinato(A, B(28), 8, "A", 0.07)                                     # under the panels the celli keep moving; the drums have gone
        # more happening as it is built, each thing where the picture shows it:
        for j, nme in enumerate(("D5", "A4", "F#4", "D4")):                 # the four boards settling: four plucked notes stepping down
            P("arp", PIZZ, nme, 50.95 + 0.68 * j, 1.2, 0.07, 0.6, -0.3 + 0.2 * j); P("piano", PNO, f(nme) / 2, 50.95 + 0.68 * j, 2.5, 0.05, 0.5, 0.3 - 0.2 * j, rel=0.8)
        pulse(53.95, "Bm7", 1.1, 0.05); timp(53.95, "B", 0.07)                # the stack closes
        for j in range(14):                                                 # the wires climbing: one plucked note every half second, always upward
            c = "Bm7" if j < 7 else "Gmaj7"; tones = sorted(set(ch(c)[1:6] + ch(c, 1)[1:6])); u = j / 13
            P("arp", PIZZ, tones[min(len(tones) - 1, 1 + int(u * (len(tones) - 2)))], 54.5 + 0.55 * j, 1.0, 0.045 + 0.03 * u, 0.5 + 0.2 * u, -0.5 + u)
        for q in range(8): kick(T[2] + 0.55 + q * 1.1, 0.05 + 0.006 * q, "bd_s")      # from the frame on, a soft second beat between the pulses
        pulse(58.98, "Gmaj7", 1.2, 0.06); timp(58.98, "G", 0.09); horns([f("G2"), f("D3")], 58.98, 2.6, 0.055, 0.6, 0.1, 1.0)     # the rails seat
        for nme, g in (("G2", 0.10), ("G3", 0.07)): P("piano", PNO, nme, 60.0, 3.0, g, 0.7, 0.0, rel=1.0, loose=0)                  # the payload seats
        kick(60.0, 0.14)
        for j, (tp, nme) in enumerate(zip((59.70, 60.33, 61.30, 61.60), ("B3", "D4", "F#4", "A4"))):                             # plates and payloads dropping in
            P("piano", PNO, nme, tp, 2.0, 0.07, 0.6, -0.3 + 0.2 * j, rel=0.6); P("arp", PIZZ, f(nme) * 2, tp, 1.0, 0.05, 0.6, 0.3 - 0.2 * j)
        strs(ch("Gmaj7")[2:6], T[2], W * 0.98, 0.035, 1.5, 1.2, 0.5, 0.2, 3400); strs(ch("A")[2:6], T[3], W * 0.98, 0.045, 1.2, 0.4, 0.55, 0.2, 3600)   # upper strings join for the frame
        PAN = (62.90, 63.77, 64.00, 64.85, 65.03); RISE = ("E4", "F#4", "G4", "A4", "C#5")              # the five panels: one step up for each
        for j, (tp, nme) in enumerate(zip(PAN, RISE)):
            d = (PAN[j + 1] if j < 4 else T[4]) - tp + 0.12; g = 1 + 0.18 * j
            horns([f(nme)], tp, d, 0.055 * g, 0.65, 0.05, 0.25); P("strings", VLN, f(nme) * 2, tp, d, 0.04 * g, 0.7, -0.3, rel=0.25, att=0.05)
            P("piano", PNO, f(nme), tp, 2.0, 0.07 * g, 0.65, 0.1, rel=0.6, loose=0); P("piano", PNO, f(nme) / 2, tp, 2.0, 0.04 * g, 0.55, -0.1, rel=0.6, loose=0)
            pulse(tp, "A", 0.9 + 0.12 * j, 0.03 + 0.01 * j); timp(tp, "A", 0.04 + 0.018 * j)
        strs([f("A3"), f("C#4"), f("E4"), f("G4")], 64.4, 2.25, 0.05, 1.6, 0.25, 0.5, 0.3, 3200)          # the dominant leaning toward home
        for q, tq in enumerate((65.50, 65.78, 66.05, 66.33)): kick(tq, 0.10 + 0.03 * q); P("ost", SPIC, f("A2"), tq, 0.4, 0.06 + 0.012 * q, 0.6, 0.2, rel=0.1)
        # The light crosses the cells. The line lands on its D, but the chord under it is G, not home: a lift, not an ending.
        # Then the dominant, the call left unfinished, and the pulse still beating and quickening into the cut. Home only comes in orbit.
        t = T[4]; chord_pad("Gadd9", t, 2.3, 0.13, 1900, 0.15, 0.8); strs(ch("Gadd9")[0:6], t, 2.25, 0.07, 0.12, 0.5, 0.6, 0.3, 3600)
        horns([f("D4"), f("G4"), f("B4")], t, 2.2, 0.06, 0.7, 0.06, 0.4); horns([f("G2"), f("D3")], t, 2.2, 0.05, 0.6, 0.08, 0.4)
        for nme, g in (("G2", 0.11), ("G3", 0.08), ("D5", 0.10)): P("piano", PNO, nme, t, 3.0, g, 0.75, 0.0, rel=1.0, loose=0)
        P("strings", VLN, "D5", t, 2.2, 0.05, 0.7, -0.3, rel=0.4, att=0.05); timp(t, "G", 0.12); kick(t, 0.20, "bd")
        pulse(t, "G", 1.2); pulse(t + 1.1, "G", 1.1)
        t = A(B(31)); chord_pad("Asus", t, 2.5, 0.13, 2200, 0.6, 0.3); strs(ch("Asus")[0:6], t, 2.4, 0.075, 1.7, 0.2, 0.65, 0.3, 3800)          # 1:08.8: it swells, it does not settle
        horns([f("A2"), f("E3"), f("A3")], t, 2.35, 0.06, 0.65, 1.2, 0.2); horns([f("E4")], t + 1.1, 1.25, 0.06, 0.7, 0.6, 0.2)
        for k_, nme in enumerate(("A4", "D5", "F#5", "E5")):                                                                                       # the call, without its last note
            P("piano", PNO, nme, t + 0.55 * k_, 2.0, 0.09 + 0.01 * k_, 0.7, -0.1, rel=0.6); P("strings", VLN, nme, t + 0.55 * k_, 0.6 if k_ < 3 else 0.8, 0.045 + 0.008 * k_, 0.7, -0.3, rel=0.2, att=0.04)
        pulse(t, "A", 1.2, 0.04); pulse(t + 1.1, "A", 1.35, 0.06); timp(t, "A", 0.08)
        for q, tq in enumerate((70.45, 70.72, 70.92, 71.06)): kick(tq, 0.12 + 0.04 * q); P("ost", SPIC, f("A2"), tq, 0.4, 0.07 + 0.015 * q, 0.7, 0.2, rel=0.1)   # the heartbeat quickens
        # The picture cuts to black; the music does not. The band lets go and rings out in the hall, one held A hangs in the dark,
        # the heartbeat slows back down under it, and the same A is the note the orbit music opens on.
        chord_pad("Asus", 70.9, 3.9, 0.07, 1300, 0.5, 2.2, tones=(0, 2)); strs([f("A4"), f("A5")], 70.9, 3.6, 0.04, 0.4, 2.0, 0.4, 0.5, 3000)
        for q, (tq, gq) in enumerate(((71.75, 0.8), (72.85, 0.6), (73.95, 0.45), (75.05, 0.4))): pulse(tq, "A", gq)


# =================================================================================================== ASSEMBLY 0:00 - 1:11
def assembly():
    # --- the logo lights, the camera pulls back (0.0 - 5.0)
    # one deep hit as the logo lights, low strings and horns rising under it, the first two notes of the call
    boom(0.22, 0.42, 46, 1.6, 4.0); H("kick", "bd_big", 0.22, 0.32, loose=0)
    P("piano", PNO, "D2", 0.22, 5.0, 0.11, 0.85, loose=0); P("piano", PNO, "D3", 0.22, 5.0, 0.08, 0.8, loose=0)
    add("pad", inst.pad([f("D2"), f("A2"), f("D3")], 4.6, 1.0, 1.0, 900, 4), 0.2, 0.20)
    strs([f("D2"), f("A2"), f("D3"), f("A3")], 0.3, 4.5, 0.065, 2.8, 0.5, 0.55, 0.4, 3000)
    horns([f("A3")], A(0), 1.3, 0.08, 0.5, 0.2, 0.5); horns([f("D4")], A(2), 3.0, 0.10, 0.65, 0.2, 0.6); horns([f("D3")], A(2), 3.0, 0.07, 0.5, 0.4, 0.6)
    P("piano", PNO, "A4", A(0), 3.5, 0.10, 0.6, loose=0); P("piano", PNO, "D5", A(2), 3.5, 0.11, 0.65, loose=0)
    ostinato(A, B(1), 4, "D", 0.07)
    for i, tt_ in enumerate((4.2, 4.5, 4.7, 4.85)): timp(tt_, "D", 0.06 + 0.03 * i)
    for i in range(4):                                                  # bar 1: a heartbeat starts
        kick(A(B(1, i)), 0.10 + 0.04 * i); H("kick", "bd_s", A(B(1, i + 0.5)), 0.05 + 0.02 * i, tune=1.1)
    pickup(A, B(1, 2.5), 1.5, 0.10)

    phrases = [  # first bar, chords
        (2, ["D", "D", "G", "A"]), (6, ["Bm", "Bm", "G", "Em7"]), (10, ["D", "F#m", "G", "D/F#"]), (14, ["Bm", "D/A", "Em7", "Asus"]), (18, ["G", "A", "Bm"])]
    for pi, (b0, chords) in enumerate(phrases):
        t0 = A(B(b0)); hold = 1.0 if pi < 2 else 0.82                  # the music leaves more room for the effects as it thickens
        title_hit(t0, chords[0], 0.7 + 0.08 * pi, 0.6 + 0.1 * pi, bright=pi > 0)
        if pi >= 2: H("riser", "cym_soft", t0, 0.05 + 0.015 * pi, loose=0)
        for k, c in enumerate(chords):
            bb = B(b0 + k); t = A(bb); beats = 4 if k < 3 else 0                   # all four beats of bar 3: no hole before the transition
            chord_pad(c, t, 2.2, 0.12 + 0.015 * pi, 1100 + 250 * pi, 0.25, 0.9)
            if not beats:                                               # bar 4: the next board swings in. The beat does not stop: the same
                lvl = (1, 1, 2, 2, 3)[pi]                                # players as the board that just left keep driving through the change
                bassline(A, bb, 4, c, 0.17 + 0.008 * pi)
                strs(ch(c)[1:4], t, 2.3, 0.05, 0.3, 0.8, 0.4, 0.3); ostinato(A, bb, 4, c, 0.085 + 0.008 * pi)
                if pi == 0:
                    for q in (0, 2): kick(A(bb + q), 0.26); H("kick", "bd_s", A(bb + q + 0.5), 0.14, tune=1.1); KICKS.append(A(bb + q + 0.5))
                    for q in range(4): P("marimba", MAR, ch(c)[(0, 1, 2, 1)[q]], A(bb + q), 1.2, 0.11, 0.45, -0.2)
                else:
                    arp(A, bb, 4, c, 0.07 + 0.006 * pi, pizz=0.3); groove(A, bb, 4, lvl, 0.9)
                    if lvl == 1:
                        for q in (0, 1.5, 2.5): H("kick", "stomp_s", A(bb + q), 0.20); KICKS.append(A(bb + q))
                for q in range(4): H("kick", "bd_s", A(bb + q), 0.10 + 0.03 * q, tune=0.9)                # four on the floor, growing into the next title
                P("piano", PNO, ch(c)[3], t, 2.0, 0.07, 0.5, -0.2); P("piano", PNO, ch(c)[4], A(bb + 1.5), 2.0, 0.06, 0.5, 0.2)
                pickup(A, bb + 2.5, 1.5, 0.13 + 0.02 * pi, swell=0.0)
                continue
            if pi == 0:                                                 # BATTERY: a heartbeat and low wood. No sixteenths yet.
                for q in (0, 2):
                    if bb + q < bb + beats: kick(A(bb + q), 0.26); H("kick", "bd_s", A(bb + q + 0.5), 0.14, tune=1.1); KICKS.append(A(bb + q + 0.5))
                for q in range(beats):
                    P("marimba", MAR, ch(c)[(0, 1, 2, 1)[q]], A(bb + q), 1.2, 0.11, 0.45, -0.2)
                bassline(A, bb, beats, c, 0.15, hold=beats)
                ostinato(A, bb, beats, c, 0.085); strs(ch(c)[1:4], t, 2.1, 0.045, 0.3, 0.6, 0.4, 0.3); horns([ch(c)[2]], t, 2.0, 0.045, 0.5, 0.3, 0.6)
                P("piano", PNO, ch(c, 1)[2 + k], A(bb + 2.5), 2.0, 0.06, 0.4, 0.3); P("piano", PNO, ch(c, 1)[3], A(bb + 3), 2.0, 0.05, 0.4, 0.3)
            if pi >= 1: ostinato(A, bb, beats, c, 0.06)
            if pi == 0: pass
            elif pi == 1:                                               # EPS: the rails come up, and the sixteenths with them
                arp(A, bb, beats, c, 0.09 + 0.012 * k); marimba(A, bb, c, 0.10, bar=k) if beats == 4 else None
                bassline(A, bb, beats, c, 0.17); groove(A, bb, beats, 1)
                for q in (0, 1.5, 2.5):
                    if q < beats: H("kick", "stomp_s", A(bb + q), 0.20); KICKS.append(A(bb + q))
            elif pi == 2:                                               # OBC: the computer chatters in wood, left and right
                hock = [1, 0, .5, 1, 0, .6, 0, .5, 1, 0, .5, 0, .7, 1, 0, .6]
                for i in range(beats * 4):
                    if hock[i % 16]: H("perc", "wood" if i % 3 == 0 else "wood2", A(bb + i * 0.25), 0.18 * hock[i % 16], -0.6 if i % 2 == 0 else 0.6, 1.0 + 0.12 * (i % 3))
                for i in range(int(beats / 0.75) + 1):                  # marimba in dotted eighths, against the grain
                    if i * 0.75 < beats: P("marimba", MAR, ch(c)[2 + (i * 2 + k) % 4], A(bb + i * 0.75), 0.9, 0.11 * hold, 0.6, -0.3)
                arp(A, bb, beats, c, 0.085 * hold); bassline(A, bb, beats, c, 0.18); groove(A, bb, beats, 2, 0.8)
                for e in (0, 1.5):
                    for fr in ch(c)[2:5]: P("piano", PNO, fr, A(bb + e), 1.0, 0.035, 0.5, 0.2)
            elif pi == 3:                                               # CONN: one side calls, the other answers
                call = [("A4", "D5", "E5"), ("D5", "E5", "F#5"), ("A4", "D5", "E5")][k]; side = (-0.7, 0.7, -0.7)[k]
                for i, nme in enumerate(call):
                    P("piano", PNO, f(nme) * 2, A(bb + i * 0.5), 1.5, 0.10, 0.75, side); P("bell", GLOCK, f(nme) * 2, A(bb + i * 0.5), 2.0, 0.05, 0.6, side)
                for i, nme in enumerate(call[::-1] if k < 2 else ("D5", "E5", "F#5")):
                    P("marimba", MAR, f(nme), A(bb + 2 + i * 0.5), 1.0, 0.12, 0.8, -side); P("bell", VIBES, f(nme), A(bb + 2 + i * 0.5), 2.0, 0.07, 0.6, -side)
                arp(A, bb, beats, c, 0.09 * hold); marimba(A, bb, c, 0.09 * hold, bar=k) if beats == 4 else None
                bassline(A, bb, beats, c, 0.19); groove(A, bb, beats, 2)
            else:                                                       # DANT, the radio board: hands, voices, and the whole call
                arp(A, bb, beats, c, 0.095 * hold); marimba(A, bb, c, 0.10 * hold, bar=k) if beats == 4 else None
                bassline(A, bb, beats, c, 0.20); groove(A, bb, beats, 3)
                if k == 0: voices(ch("G")[2:5], t, 4.2, "oo", None, 0.8, 1.0, 0.10, men=[f("G2"), f("D3")])
                if k == 1:
                    tune([(bb + i * 0.5, nme, 0.5) for i, nme in enumerate(MOTIF)], A, 0.11, piano=1.0, octave=1)
                if k == 2: voices(ch("Bm")[2:5], t, 1.45, "oo", "oh", 0.4, 0.4, 0.11, men=[f("B2"), f("F#3")])

    # --- 0:46 the long pull-back. Everything opens out on A.
    add("pad", inst.pad(ch("A")[0:5], 2.6, 0.9, 1.6, 2400, 5), 46.2, 0.19)
    strs(ch("A")[0:5], 46.25, 2.4, 0.075, 0.8, 1.4, 0.4)
    boom(46.2, 0.30, 50, 1.0); horns([f("A3"), f("E4")], 46.25, 2.4, 0.06, 0.5, 0.5, 1.2)
    for i, nme in enumerate(["E5", "A5", "E6"]): P("piano", PNO, nme, 46.9 + i * 0.55, 3.0, 0.10, 0.6, -0.3 + 0.3 * i)
    # the band does not stop here: the radio board's groove thins out over this bar while the slow pulse of the build starts under it
    b21 = B(21); bassline(A, b21, 4, "A", 0.18); ostinato(A, b21, 4, "A", 0.09); arp(A, b21, 2, "A", 0.07, pizz=0.3)
    groove(A, b21, 4, 3, 0.9); arp(A, b21 + 2, 2, "A", 0.07, pizz=0.3)                               # the radio board's groove keeps going, whole
    pulse(A(b21), "A", 0.9); pulse(A(b21 + 2), "A", 1.0)

    if BUILD_V: return build_part(BUILD_V)
    # --- bars 22-25: the boards stack and the wires climb. The pulse rebuilds from hands and feet.
    for k, c in enumerate(["G", "G", "Bm", "A"]):
        bb = B(22 + k); t = A(bb)
        chord_pad(c, t, 2.2, 0.13 + 0.012 * k, 1300 + 350 * k, 0.3, 0.9)
        strs(ch(c)[0:4], t, 2.15, 0.045 + 0.012 * k, 0.5, 0.5, 0.45 + 0.1 * k, 0.3)
        bassline(A, bb, 4, c, 0.17 + 0.012 * k, cut=1000 + 250 * k)
        ostinato(A, bb, 4, c, 0.07 + 0.02 * k, 0.5 if k < 3 else 0.25)
        kick(t, 0.24 + 0.03 * k, "bd"); timp(t, c[0], 0.08 + 0.03 * k)
        if k >= 2: horns(ch(c)[1:3], t, 2.1, 0.05 + 0.02 * (k - 2), 0.6, 0.4, 0.4)
    line = [(B(25, 0), "E4", 1), (B(25, 1), "A4", 1), (B(25, 2), "C#5", 1), (B(25, 3), "E5", 1)]     # bar 25: the wires climb, and violins and horns rise through the chord
    for (b, nme, d) in line:
        P("strings", VLN, nme, A(b), A.dur(b, d) * 0.98, 0.10, 0.8, -0.3, rel=0.3, att=0.08); horns([f(nme) / 2], A(b), A.dur(b, d) * 0.98, 0.07, 0.7, 0.08, 0.3)
    for i, tt_ in enumerate(np.linspace(A(B(25, 2)), A(B(26)) - 0.12, 7)): timp(tt_, "A", 0.05 + 0.02 * i)
    swell_to(A(B(26)), "cym4", 0.09, 1.0)

    # --- bars 26-29: frame, payloads, panels. The theme, low, on piano and violas: there is further to go.
    theme = [(B(26, 0), "A3", 1), (B(26, 1), "D4", 1), (B(26, 2), "E4", 1), (B(26, 3), "F#4", 1), (B(27, 0), "A4", 2.5), (B(27, 2.5), "F#4", 0.5), (B(27, 3), "E4", 1),
             (B(28, 0), "D4", 1), (B(28, 1), "G4", 1), (B(28, 2), "A4", 1), (B(28, 3), "B4", 1), (B(29, 0), "A4", 1.5), (B(29, 1.5), "B4", 1.5), (B(29, 3), "C#5", 1)]
    for k, c in enumerate(["D", "Bm", "G", "A"]):
        bb = B(26 + k); t = A(bb)
        title_hit(t, c, 0.8, 1.0 if k < 2 else 0.5, bright=False)
        kick(t, 0.4 if k == 1 else 0.3, "bd_big" if k == 1 else "bd")   # 1:00:00, the payload seats
        timp(t, c[0], 0.14)
        chord_pad(c, t, 2.2, 0.12, 1900, 0.15, 0.9)
        strs(ch(c)[0:4], t, 2.15, 0.06, 0.2, 0.5, 0.55, 0.3)
        ostinato(A, bb, 4, c, 0.11 + 0.01 * k); arp(A, bb, 4, c, 0.045, pizz=0.3, spark=0.0)
        bassline(A, bb, 4, c, 0.20)
        for q in (1.5, 2.5): H("kick", "stomp", A(bb + q), 0.20); KICKS.append(A(bb + q))
        for q in (1, 3): H("perc", "fd", A(bb + q), 0.10, 0.3)
    tune(theme, A, 0.13, piano=1.0, octave=0)
    for (b, nme, d) in theme:
        P("strings", VLA, nme, A(b), A.dur(b, d) * 0.95, 0.085, 0.6, 0.15, rel=0.3, att=0.05)
        horns([f(nme)], A(b), A.dur(b, d) * 0.95, 0.085, 0.7, 0.05, 0.25)
    pickup(A, B(29, 2), 2.0, 0.2)
    add("riser", inst.riser(2.2, 500, 11000, 2.0), 66.6 - 2.2, 0.09); swell_to(66.6, "cym2", 0.12, 0.8)

    # --- 1:06:18 the hero shot. Everyone. The theme climbs to its top note as the light crosses the cells, and the picture cuts.
    t = 66.6
    boom(t, 0.5, 50, 1.4, 4.0); kick(t, 0.5, "bd_big"); timp(t, "D", 0.26); H("riser", "cym_hit", t, 0.16, loose=0, dur=4.0, rel=0.6)
    for i, (c, tt_, d, bo, nb) in enumerate([("D", 66.6, 1.1, 0, 2), ("Bm", 67.7, 1.1, 2, 2), ("G", 68.8, 0.55, 4, 1), ("A", 69.35, 1.85, 5, 3.36)]):
        add("pad", inst.pad(ch(c)[0:6], d, 0.05, 0.25, 3200, 6), tt_, 0.20)
        strs(ch(c)[0:6] + [ch(c, 1)[3]], tt_, d, 0.075, 0.08, 0.3, 0.8, 0.5, 4500)
        voices(ch(c)[2:6], tt_, d, "ah", None, 0.10, 0.3, 0.13, men=[ch(c)[0], ch(c)[1]])
        horns(ch(c)[1:4], tt_, d, 0.055, 0.7, 0.05, 0.3)
        add("sub", inst.sub(ch(c)[0] / 2 if ch(c)[0] > 100 else ch(c)[0], d, 0.03, 0.15), tt_, 0.16)
        bassline(A, B(30) + bo, nb, c, 0.22); ostinato(A, B(30) + bo, nb, c, 0.11, 0.25)
        if i: kick(tt_, 0.34, "bd"); timp(tt_, c[0], 0.18)
        arp(A, B(30) + bo, nb, c, 0.05, 2, pat=ARP_UP, pizz=0.0)
    hero = [(66.6, "A5", 1.1), (67.7, "F#5", 0.55), (68.25, "B5", 0.55), (68.8, "A5", 0.55), (69.35, "C#6", 0.9), (70.25, "E6", 0.95)]
    for (tt_, nme, d) in hero:
        fr = f(nme)
        P("strings", VLN, fr, tt_, d, 0.15, 0.9, -0.3, rel=0.25, att=0.04, loose=0.003)
        P("strings", VLN, fr / 2, tt_, d, 0.07, 0.8, -0.2, rel=0.25, att=0.05, loose=0.003)
        P("piano", PNO, fr, tt_, 2.0, 0.12, 0.9, 0.0, rel=0.5); P("piano", PNO, fr / 2, tt_, 2.0, 0.08, 0.8, 0.1, rel=0.5)
        horns([fr / 2], tt_, d, 0.12, 0.9, 0.04, 0.25); add("lead", inst.lead(fr, d, 0.03, 0.2, None), tt_, 0.08)
        add("choir", inst.choir([fr / 2], d, "ah", None, 0.06, 0.25, voices=5), tt_, 0.09)
    # the dominant holds and grows; the last chord lands on the very frame the picture cuts to black, and rings out in the dark
    for i, tt_ in enumerate((69.9, 70.2, 70.45, 70.65, 70.82, 70.95, 71.05, 71.13)): timp(tt_, "A", 0.08 + 0.025 * i)
    swell_to(71.2, "cym2", 0.15, 0.3)
    T = 71.2
    boom(T, 0.5, 46, 1.4, 2.5); H("kick", "bd_big", T, 0.5, loose=0); timp(T, "D", 0.3)
    for nme, g in (("D2", 0.14), ("D3", 0.12), ("A3", 0.08), ("D4", 0.10), ("F#4", 0.07), ("A4", 0.08), ("D5", 0.10)): P("piano", PNO, nme, T, 2.5, g, 0.95, loose=0, rel=1.0)
    horns([f("D3"), f("A3"), f("D4")], T, 0.45, 0.11, 0.9, 0.02, 0.5)
    strs(ch("D")[0:6], T, 0.4, 0.09, 0.02, 0.5, 0.9, 0.5, 4500)
    voices(ch("D")[2:5], T, 0.4, "ah", None, 0.03, 0.5, 0.10, men=[f("D3"), f("A3")])

# =================================================================================================== RELEASE AND ORBIT 1:12 - 1:48
def orbit():
    P("glass", BOWED, "A5", 74.3, 10.0, 0.06, att=3.0, rel=2.5, loose=0)
    P("glass", BOWED, "E5", 78.6, 6.0, 0.03, att=3.0, rel=2.5, p=0.4, loose=0)
    add("sub", inst.sub(f("D2"), 6.5, 2.5, 2.0), 77.6, 0.10)
    add("pad", inst.pad([f("D3"), f("A3")], 6.0, 3.0, 2.2, 700, 4), 77.8, 0.08)
    for nme, t in (("A4", 78.3), ("D5", 80.0), ("E5", 81.8), ("F#5", 83.5)):   # the theme, very slowly, left unfinished
        P("piano", PNO, nme, t, 4.0, 0.12, 0.35, rel=1.5, loose=0.012)
    # the build's pulse comes back in orbit, far quieter, and follows the chords until the radio call
    tq = 76.2; k = 0
    while tq < 103.2:
        c = "D" if tq < 88.7 else "Bm" if tq < 94.5 else "Gmaj7" if tq < 97.6 else "D/F#" if tq < 100.4 else "A"
        pulse(tq, c, 0.5 * min(1.0, 0.3 + 0.18 * k) * (1.25 if tq > 94.5 else 1.0)); tq += 1.1; k += 1
    horns([f("A3")], 78.2, 4.2, 0.035, 0.5, 0.8, 1.5); horns([f("D4")], 82.6, 4.0, 0.035, 0.5, 0.8, 1.5)   # and its long horn notes
    for nme, t in (("A5", 85.3), ("F#5", 87.0), ("E5", 88.5), ("D5", 89.9)):    # and it keeps going as the stars come out
        P("piano", PNO, nme, t, 4.5, 0.12, 0.35, rel=1.8, loose=0.012)

    # Earthrise. The chord starts as a bare fifth and fills in as the planet comes up.
    add("pad", inst.pad([f("B2"), f("F#3")], 5.3, 1.8, 2.2, 1000, 5), 88.8, 0.12)
    add("pad", inst.pad([f("A3"), f("D4"), f("F#4"), f("C#5")], 2.9, 1.6, 2.2, 1500, 4), 91.7, 0.09)
    seq = [("Gmaj7", 94.6, 97.7, 0.15, 1700), ("D/F#", 97.7, 100.5, 0.18, 2200), ("Asus", 100.5, 102.2, 0.16, 1900), ("A", 102.2, 103.7, 0.14, 1700),
           ("Bm7", 103.7, 106.9, 0.07, 900)]                            # the last one is almost nothing: the radio call has the room
    for (c, a, b, g, cut) in seq:
        add("pad", inst.pad(ch(c)[0:5], b - a, 1.0, 2.2, cut, 5), a - 0.5, g)
        if 94 < a < 103: strs(ch(c)[0:5], a - 0.3, b - a, 0.045 if a < 97 else 0.065, 1.2, 1.8, 0.3, 0.35, 2600)
    add("sub", inst.sub(f("B1"), 4.5, 2.0, 1.5), 89.6, 0.10); add("sub", inst.sub(f("G1"), 2.6, 0.8, 1.0), 94.6, 0.10)
    add("sub", inst.sub(f("F#1"), 2.4, 0.5, 1.0), 97.7, 0.12); add("sub", inst.sub(f("A1"), 2.8, 0.6, 1.2), 100.5, 0.10)
    P("glass", BOWED, "F#5", 90.2, 11.0, 0.035, att=3.5, rel=3.0, p=-0.3, loose=0)
    mel = [("F#4", 91.0), ("B4", 92.2), ("C#5", 93.4), ("D5", 95.0), ("F#5", 96.2), ("A4", 97.7), ("F#5", 99.3), ("E5", 100.5), ("C#5", 102.2)]   # the call's shape, in the minor
    for nme, t in mel:
        P("piano", PNO, nme, t, 4.0, 0.12, 0.45, rel=1.5, loose=0.012); P("bell", VIBES, nme, t, 4.0, 0.035, 0.4, 0.3, rel=1.5)
    # 1:47 Earth answers, and only now do voices come in
    voices([f("B3"), f("D4"), f("A4")], 106.9, 1.4, "oo", "ah", 0.7, 1.0, 0.065, men=[f("G2"), f("D3")])
    voices([f("D4"), f("F#4"), f("A4")], 108.3, 1.3, "ah", "oo", 0.5, 1.6, 0.075, men=[f("F#2"), f("A3")])
    add("pad", inst.pad(ch("Gadd9")[0:5], 2.7, 1.0, 2.0, 1500, 5), 106.4, 0.12)
    add("sub", inst.sub(f("G1"), 2.0, 0.6, 1.2), 106.9, 0.08)
    for i, nme in enumerate(["F#5", "E5", "D5"]): P("piano", PNO, nme, 108.7 + i * 0.45, 3.0, 0.10, 0.45, rel=1.5)   # after the reply has been heard


# =================================================================================================== PAYLOADS 1:48 - 2:25
def payloads():
    # --- the satellite turns to glass: a held breath, then a pulse starts on one note
    add("pad", inst.pad([f("B3"), f("E4"), f("F#4"), f("B4")], 5.2, 1.5, 1.2, 2200, 5), 109.3, 0.12)
    for i, nme in enumerate(["B5", "F#6", "E6", "B6", "F#6", "C#7"]): P("bell", GLOCK, nme, 108.9 + i * 0.19, 2.5, 0.06, 0.4, -0.5 + 0.2 * i)
    H("riser", "tree_dn", 108.85, 0.05, loose=0, dur=3.0, rel=1.0)
    for i in range(16):                                                 # eighths from beat -8
        P("marimba", MAR, f("B3") * (2 if i % 4 == 3 else 1), S(-8 + i * 0.5), 0.6, 0.04 + 0.08 * i / 15, 0.4, -0.3)
        if i >= 8 and i % 2 == 0: H("perc", "wood_s", S(-8 + i * 0.5), 0.05 + 0.06 * (i - 8) / 8, 0.3)
    pickup(S, -1.5, 1.5, 0.12, swell=0.05)

    def section(b0, chords, lvl, ag, mar=0.10, bg=0.18, pat=ARP_A):
        for k, (c, nb) in enumerate(chords):
            bb = b0 + sum(x[1] for x in chords[:k])
            chord_pad(c, S(bb), S.dur(bb, nb), 0.13, 1700, 0.2, 0.8)
            arp(S, bb, nb, c, ag, pat=pat)
            if mar and nb >= 4: marimba(S, bb, c, mar, bar=k)
            bassline(S, bb, nb, c, bg); groove(S, bb, nb, lvl)
    # --- Luminosity (beats 0-16): curious, light on its feet. The beam crosses on beat 5, on a bright E major.
    title_hit(S(0), "Bm", 0.8, 0.8)
    section(0, [("Bm", 4), ("E/B", 4), ("G", 4), ("A", 4)], 1, 0.075)
    P("bell", CHIME, "G#5", 117.47, 3.0, 0.14, loose=0); P("bell", GLOCK, "E6", 117.47, 3.0, 0.07, 0.6, 0.3, loose=0); P("bell", GLOCK, "B6", S(6.375), 3.0, 0.05, 0.5, -0.3, loose=0)
    P("piano", PNO, "G#5", 117.47, 2.0, 0.10, 0.6, 0.15)
    for b, nme in ((6.375, "B5"), (8, "D6"), (10, "B5"), (12, "C#6"), (14, "E6")): P("piano", PNO, nme, S(b), 2.0, 0.10, 0.6, 0.15)
    for b in (9, 11, 13, 15): clap(S(b), 0.09)
    pickup(S, 14.5, 1.5, 0.14, swell=0.05)

    # --- PEEC (16-32): the lattice. The strike lands on 18.5 and the band holds its breath.
    title_hit(S(16), "G", 0.8, 0.8)
    for k, (c, bb, nb) in enumerate([("G", 16, 2.5), ("G", 20, 2), ("Em", 22, 4), ("Bm", 26, 2), ("F#sus", 28, 2), ("F#", 30, 2)]):
        chord_pad(c, S(bb), S.dur(bb, nb), 0.13, 1500 + 150 * k, 0.2, 0.8)
        arp(S, bb, nb, c, 0.075, pat=ARP_UP)
        bassline(S, bb, nb, c, 0.18); groove(S, bb, nb, 1 if k < 3 else 2, 0.9)
        if k >= 1:
            if nb >= 4: marimba(S, bb, c, 0.09, bar=k)
            else:
                for i in range(int(nb * 2)): P("marimba", MAR, ch(c)[3 + (i % 2)], S(bb + i * 0.5), 0.8, 0.09, 0.6, -0.3)
    add("pad", inst.pad([f("G3"), f("D4"), f("A4")], S.dur(18.5, 1.5), 0.05, 0.6, 900, 4), S(18.5), 0.11)
    P("bell", CHIME, "D5", S(18.5), 3.0, 0.14, loose=0); P("bell", GLOCK, "A6", S(18.5) + 0.06, 2.5, 0.06, 0.7, 0.3, loose=0)
    lat = [(20, "B5"), (21, "D6"), (22.5, "F#6"), (23, "E6"), (24, "D6"), (25.5, "B5"), (26, "A5"), (27, "F#5"), (28.5, "B5"), (30, "A#5")]
    for b, nme in lat:
        P("piano", PNO, nme, S(b), 2.0, 0.09, 0.55, 0.15); P("bell", VIBES, f(nme) / 2, S(b), 2.0, 0.05, 0.6, -0.3)
    for b in (23, 25, 27, 29, 31): clap(S(b), 0.10)
    pickup(S, 30, 2.0, 0.17, swell=0.07)

    # --- NDANT (32-46): the field swaps ends every two beats, and harmony, register and side swap with it.
    for k, c in enumerate(["Bm", "A/C#", "Bm", "A/C#", "Bm", "G", "A"]):
        bb = 32 + k * 2; t = S(bb); d = S.dur(bb, 2); up = k % 2 == 0
        kick(t, 0.36, "bd"); H("kick", "stomp", S(bb + 1), 0.26); KICKS.append(S(bb + 1))
        if up: boom(t, 0.20, 55, 0.35, 1.2)
        chord_pad(c, t, d, 0.15, 2000 + 200 * k, 0.03, 0.35, voices=5)
        voices(ch(c)[2:5], t, d * 0.8, "ah" if up else "oh", None, 0.04, 0.3, 0.09 + 0.006 * k)
        bassline(S, bb, 2, c, 0.21)
        arp(S, bb, 2, c, 0.08 + 0.005 * k, 1 if up else 2, pat=ARP_UP if up else ARP_DN, pizz=0.8)
        clap(S(bb + 1), 0.13)
        for i in range(8): H("perc", "shk_d" if i % 2 == 0 else "shk_u", S(bb + i * 0.25) - 0.02, 0.07 * (1 if i % 2 == 0 else 0.6), -0.4 if up else 0.4)
        P("bell", CHIME, ch(c, 1)[4 if up else 3], t, 1.5, 0.10, p=-0.4 if up else 0.4, loose=0)
    pickup(S, 44.5, 1.5, 0.2, swell=0.07)

    # --- Nextage (46-64): the chip computes. A particle hits on 54; one beat of glitch; it keeps running, stronger.
    title_hit(S(46), "D", 0.9, 0.9)
    for k, (c, bb, nb) in enumerate([("D", 46, 4), ("A/C#", 50, 4), ("Bm", 55, 3), ("G", 58, 4), ("A", 62, 2)]):
        up = k >= 2
        chord_pad(c, S(bb), S.dur(bb, nb), 0.14 + (0.03 if up else 0), 2000 + (500 if up else 0), 0.1, 0.6, voices=5)
        arp(S, bb, nb, c, 0.085 + (0.015 if up else 0)); arp(S, bb, nb, c, 0.04 + (0.015 if up else 0), 2, pat=ARP_DN, pizz=0, spark=0.5)
        bassline(S, bb, nb, c, 0.21); groove(S, bb, nb, 3 if up else 2)
        if up:
            voices(ch(c)[2:5], S(bb), S.dur(bb, nb) * 0.9, "oh", "ah", 0.25, 0.6, 0.10)
            strs(ch(c)[1:5], S(bb), S.dur(bb, nb) * 0.9, 0.05, 0.3, 0.6, 0.6, 0.4)
    chord_pad("Bm", S(54), S.dur(54, 1), 0.11, 700, 0.02, 0.3)          # the glitch: the chord arrives but the line stumbles
    tones = ch("Bm", 1)[1:] + ch("Bm", 2)[1:4]
    for i in range(8):
        add("arp", inst.pluck(tones[rs.randint(len(tones))] * rs.choice([1, 1, 1.0595, 0.5]), 0.2, 1.6, 9), S(54 + i * 0.125) + rs.uniform(-0.012, 0.012),
            0.10 * (1 - i / 14), p=rs.choice([-0.9, 0.9]))
    clap(S(55) - 0.04, 0.10); boom(S(55), 0.3, 52, 0.8, 2.0)
    tune([(55, "F#5", 1), (56, "A5", 1), (57, "B5", 1), (58, "D6", 2.5), (60.5, "B5", 0.5), (61, "A5", 1), (62, "A5", 1), (63, "C#6", 1)], S, 0.12, piano=1.0, violins=0.7)
    pickup(S, 62, 2.0, 0.2)
    add("riser", inst.riser(2.6, 500, 11000, 2.2), S(64) - 2.6, 0.08); swell_to(S(64), "cym2", 0.12, 1.0)


# =================================================================================================== ENDING 2:25 - 2:52
def ending():
    # --- back out to the glass satellite, then to orbit: three quiet chords that have not come home yet
    boom(F(0), 0.45, 50, 1.4, 4.0); H("riser", "cym_soft", F(0), 0.08, loose=0)
    for (c, b, nb) in (("Gadd9", 0, 2), ("D/F#", 2, 2), ("G/A", 4, 2)):
        add("pad", inst.pad(ch(c)[0:5], F.dur(b, nb), 0.5 if b else 0.05, 1.6, 2000, 5), F(b), 0.15)
        voices(ch(c)[2:5], F(b), F.dur(b, nb), "oo", None, 0.5, 1.6, 0.07)
        tones = ch(c, 1)[1:5]
        for i in range(4): P("arp", HARP, tones[[0, 2, 1, 3][i]], F(b + i * 0.5), 2.0, 0.085, 0.5, -0.3 + 0.2 * i)
    for i, nme in enumerate(MOTIF):                                     # the last radio call, doubled; its top note is the theme's first
        P("piano", PNO, f(nme), 148.9 + i * 0.375, 3.0, 0.08, 0.6, 0.0, loose=0)
    pickup(F, 5.0, 1.0, 0.16); swell_to(F(6), "cym2", 0.12, 1.2)
    add("riser", inst.swell(ch("A")[1:5], 1.6, 3000), F(6) - 1.6, 0.10); horns([f("A3"), f("E4")], F(6) - 1.7, 1.65, 0.07, 0.6, 1.2, 0.15)

    # --- the theme, full. The loudest and brightest place in the film.
    prog = [("D", 6, 4), ("Bm7", 10, 4), ("Gadd9", 14, 4), ("D/F#", 18, 2), ("Cadd9/E", 20, 2), ("Asus", 22, 1), ("A", 23, 1)]
    H("riser", "cym_hit", F(6), 0.17, loose=0, dur=5.0, rel=1.0)
    for k, (c, b, nb) in enumerate(prog):
        t = F(b); d = F.dur(b, nb); root = ch(c)[0] if ch(c)[0] < 100 else ch(c)[0] / 2
        if nb >= 2:
            boom(t, 0.40 if k == 0 else 0.26, 50 if k % 2 == 0 else 55, 1.3, 3.5); kick(t, 0.42 if k == 0 else 0.30, "bd_big" if k == 0 else "bd")
            timp(t, c[0] if c[1:2] != "#" else "F#", 0.24 if k == 0 else 0.16) if c[0] in "DGBA" else None
        add("pad", inst.pad(ch(c)[0:6], d, 0.2, 1.2, 3500, 6), t, 0.12)
        strs(ch(c)[0:6] + [ch(c, 1)[3]], t, d, 0.07, 0.3, 1.0, 0.75, 0.5, 7500)
        voices(ch(c)[2:5], t, d, "ah", None, 0.3, 1.0, 0.085, men=[ch(c)[0], ch(c)[1]])
        add("sub", inst.sub(root, d, 0.1, 0.6), t, 0.15)
        add("bass", inst.bass(root, d * 0.95, 900, 1.6), t, 0.15)
        tones = ch(c, 1)[1:5]
        for i in range(int(nb * 2)):                                    # the current still pulsing: harp eighths, glints above
            P("arp", HARP, tones[[0, 2, 1, 3][i % 4]], F(b + i * 0.5), 1.6, 0.11, 0.7, 0.5 * np.sin(i * 1.3))
            if i % 2 == 0: H("kick", "fd", F(b + i * 0.5), 0.12 if i % 4 == 0 else 0.07, 0.2, 0.8)
        ostinato(F, b, nb, c, 0.13); horns(ch(c)[1:4], t, d, 0.055, 0.6, 0.15, 0.6)
        if nb >= 4:
            for q in (1.5, 2.5): H("kick", "stomp", F(b + q), 0.22); KICKS.append(F(b + q))
    timp(F(22), "A", 0.18); timp(F(23), "A", 0.22); pickup(F, 23, 1.0, 0.18); swell_to(F(24), "cym2", 0.10, 1.5)
    mel = [(6, "A5", 2.5), (8.5, "F#5", 0.5), (9, "E5", 1), (10, "D5", 1), (11, "F#5", 1), (12, "A5", 1), (13, "B5", 1), (14, "D6", 2.5), (16.5, "B5", 0.5), (17, "A5", 1),
           (18, "F#5", 1), (19, "A5", 1), (20, "G5", 1.5), (21.5, "E5", 0.5), (22, "E5", 2), (24, "F#5", 4)]
    tune(mel, F, 0.15, piano=1.0, violins=1.2, lead=0.4)
    for (b, nme, d) in mel: horns([f(nme) / 2], F(b), F.dur(b, d) * 0.97, 0.12, 0.85, 0.05, 0.3)
    swell_to(F(14), "cym2", 0.08, 1.2); swell_to(F(18), "cym2", 0.08, 1.2)
    for (b, nme, d) in mel:                                             # the voices sing it too, an octave down
        add("choir", inst.choir([f(nme) / 2], F.dur(b, d) * 0.97, "ah", None, 0.10, 0.4, voices=5), F(b), 0.06)

    # --- home: SquidSat alone against the stars
    t = F(24)
    boom(t, 0.36, 50, 1.8, 5.0); kick(t, 0.36, "bd_big"); timp(t, "D", 0.2)
    add("pad", inst.pad(ch("Dadd9")[0:6], 6.5, 0.2, 3.0, 2600, 6), t, 0.18)
    strs(ch("D")[0:6] + [f("F#5"), f("A5")], t, 6.0, 0.065, 0.3, 2.8, 0.6, 0.5, 4000)
    voices(ch("D")[2:6], t, 5.5, "ah", "oo", 0.3, 3.0, 0.10, men=[f("D3"), f("A3")])
    add("sub", inst.sub(f("D2"), 5.5, 0.1, 2.5), t, 0.15)
    P("piano", PNO, "D2", t, 6.0, 0.12, 0.8, loose=0); P("piano", PNO, "D3", t, 6.0, 0.09, 0.8, loose=0); horns([f("D3"), f("A3"), f("D4")], t, 5.0, 0.06, 0.5, 0.3, 2.5)
    for i, nme in enumerate(MOTIF):                                     # the call once more, slowly, like a reply. It ends on its open top note.
        P("piano", PNO, nme, F(24.5 + i), 5.0, 0.13 - 0.01 * i, 0.4, rel=2.0, loose=0.012)
    P("glass", BOWED, "A5", F(26), 5.0, 0.035, att=2.0, rel=2.0, loose=0)


# =================================================================================================== render
HOLD = 2.2      # seconds the picture now rests on the lab's logo before the film proper: one bar. build.py puts the prelude in front.


def prelude():
    """The lab's logo comes up out of the dark and is held. One deep hit as it lights, an open fifth in the low brass and strings that
    grows for a whole bar, timpani rolling up under it, and it lands on the film's first downbeat (HOLD + 0.22 s), where the band comes in.
    Times here are seconds from the very start of the film."""
    T1 = HOLD + 0.22
    boom(0.22, 0.46, 44, 1.8, 4.5); H("kick", "bd_big", 0.22, 0.34, loose=0); timp(0.22, "D", 0.16)
    P("piano", PNO, "D1", 0.22, 6.0, 0.12, 0.9, loose=0); P("piano", PNO, "D2", 0.22, 6.0, 0.10, 0.85, loose=0)
    add("pad", inst.pad([f("D2"), f("A2"), f("D3")], HOLD + 0.6, 1.4, 1.2, 800, 4), 0.2, 0.20)
    strs([f("D2"), f("A2"), f("D3"), f("A3")], 0.3, HOLD + 0.2, 0.075, 1.9, 0.5, 0.6, 0.4, 3000)                  # low strings growing the whole bar
    strs([f("D4"), f("A4")], 1.1, HOLD - 0.7, 0.05, 1.2, 0.4, 0.65, 0.3, 3600)                                    # violins join on the same fifth
    horns([f("D2"), f("A2")], 0.3, HOLD + 0.1, 0.085, 0.6, 1.6, 0.4); horns([f("D3"), f("A3")], 1.0, HOLD - 0.65, 0.085, 0.7, 1.2, 0.3)   # the open fifth, low brass then horns
    kick(1.32, 0.16)                                                                                             # the heartbeat, once, half way
    for i, tq in enumerate((1.50, 1.72, 1.90, 2.04, 2.15, 2.24, 2.31, 2.37)): timp(tq, "D", 0.035 + 0.016 * i)   # timpani rolling up into the downbeat
    # the downbeat itself, on top of what the film already plays there: timpani, low brass and the full chord
    timp(T1, "D", 0.20); timp(T1, "A", 0.10); horns([f("D2"), f("A2"), f("D3"), f("F#3")], T1, 2.6, 0.085, 0.85, 0.05, 1.0)
    strs([f("D3"), f("A3"), f("D4"), f("F#4"), f("A4")], T1, 2.8, 0.06, 0.06, 1.2, 0.75, 0.3, 3800)
    P("piano", PNO, "D1", T1, 6.0, 0.11, 0.9, loose=0)


def render(only_prelude=False):
    if only_prelude:
        for k in LY: LY[k][:] = 0
        KICKS.clear(); prelude()
    else: assembly(); orbit(); payloads(); ending()
    t = np.arange(N) / SR
    duck = np.ones(N)                                                   # pads and bass breathe with the drum
    for tk in KICKS:
        i = int(tk * SR); n = int(0.30 * SR); j = min(N, i + n)
        duck[i:j] = np.minimum(duck[i:j], 1 - 0.25 * np.exp(-np.arange(j - i) / (0.09 * SR)))
    duck = np.convolve(duck, np.ones(144) / 144, "same")                # 3 ms, so the dip never clicks
    for k in ("pad", "bass", "strings", "choir", "brass"): LY[k] *= duck[:, None].astype(np.float32)

    stats = {k: float(np.sqrt((v.astype(np.float64) ** 2).mean())) for k, v in LY.items()}
    dry = np.zeros((N, 2)); plate_in = np.zeros((N, 2)); hall_in = np.zeros((N, 2))
    for k, (d, p, h) in ROUTE.items():
        x = LY[k] * GAIN[k]; dry += x * d; plate_in += x * p; hall_in += x * h
    # nothing from before the cut to black may ring into it: the assembly has its own rooms, which are shut at the cut
    cutg = (1 - (0.0 if BUILD_V else 1.0) * sm(71.17, 71.23, t))[:, None]; first = (t < 72.0)[:, None]
    plate = space(1.5, 200, 9000, 0.010, 0.6, seed=11, early=0.3)
    hall = space(4.2, 150, 10000, 0.028, 0.5, seed=12)
    wet = lambda a, b: rev(a, plate, 1.0, 0.0, tail=False) + rev(b, hall, 1.0, 0.0, tail=False)
    out = dry + wet(plate_in * first, hall_in * first) * cutg + wet(plate_in * ~first, hall_in * ~first)
    out = band(out, 30, None)
    out = out + 0.25 * band(out, 2000, 5000, 1) + 0.30 * band(out, 5000, None, 1)     # presence and air
    lo = band(out, None, 110, 4); out = out - lo + lo.mean(1, keepdims=True)           # bass in the middle

    g = np.ones(N)
    if not BUILD_V: g *= 1 - 0.16 * sm(54.0, 55.0, t) * (1 - sm(66.2, 66.6, t))         # the frame build sits a little under the hero that follows
    g *= 1 + 0.35 * sm(150.0, 150.4, t) + 0.10 * sm(156.8, 163.0, t)                                 # and the ending is the biggest thing in the film
    g *= 1 + 0.4 * sm(86.0, 88.0, t) * (1 - sm(109.0, 110.0, t))        # in orbit the score carries the picture
    g *= 1 + 0.25 * sm(109.0, 110.0, t) * (1 - sm(145.6, 146.4, t))
    if not BUILD_V: g *= 1 - sm(49.3, 51.3, t) * (1 - sm(71.3, 71.4, t))   # 0:50 to 1:11 belongs to the build section (below)
    if BUILD_V: g *= 1 + {"1": 0.45, "2": 0.12}.get(BUILD_V, 0.0) * sm(48.8, 50.0, t) * (1 - sm(71.3, 71.4, t))   # each version at the same loudness
    if BUILD_V: g *= (1 + 0.15 * sm(68.8, 70.9, t)) * 1 / (1 + 0.15 * sm(71.3, 73.5, t))   # still growing when the picture cuts to black
    if False: pass        # the last chord is let go before the cut to black
    if not BUILD_V: g *= 1 - sm(71.17, 71.23, t) * (1 - sm(73.9, 74.3, t))              # the cut to black: silence until the station
    g *= 1 - sm(169.0, 172.65, t)                                       # the fade to black
    g *= 1 - 0.25 * (sm(85.6, 86.7, t) * (1 - sm(87.0, 88.6, t)))      # the picture sinks to black before the stars
    g *= sm(0.0, 0.02, t)
    out *= g[:, None]
    # stack, wires, frame, panels and the finished satellite: Bjorn's build short, at the film's speed, with an ending (build_section.py)
    import soundfile as _sf
    sec, _ = _sf.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "section_build.wav")); i = int(50.7 * SR)
    if not BUILD_V: out[i:i + len(sec)] += sec * (t[i:i + len(sec)] < 71.2)[:, None]
    return out, stats


if __name__ == "__main__":
    import soundfile as sf, sys, time
    t0 = time.time(); out, stats = render()
    print("music rendered in %.0f s, peak %.3f" % (time.time() - t0, np.abs(out).max()))
    for k, v in sorted(stats.items(), key=lambda kv: -kv[1]): print("  %-8s rms %.4f" % (k, v))
    sf.write(sys.argv[1] if len(sys.argv) > 1 else "music_raw.wav", out, SR, subtype="PCM_24")
