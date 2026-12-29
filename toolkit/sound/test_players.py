"""The player must find a recording's real octave and tuning, whatever its file name says. No downloads needed."""
import sys
from pathlib import Path
import numpy as np
import pytest
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).parent))
import players as P


def tone(path, f, sec=3.0, sr=44100):
    t = np.arange(int(sec * sr)) / sr
    x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 6)) * np.minimum(t / .02, 1) * .2
    wavfile.write(path, sr, (x * 32767).astype(np.int16))


def pitch(x):
    s = np.abs(np.fft.rfft(x[:, 0] * np.hanning(len(x)), 2 ** 20)); return np.argmax(s) * P.SR / 2 ** 20


@pytest.fixture
def horn(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "ROOT", tmp_path); P._wav.clear()
    tone(tmp_path / "sus_A3_v1.wav", 440 * 2 ** (-25 / 1200))                    # named an octave low, and 25 cents flat
    return P.Inst("", r"sus_(?P<note>[A-G]#?-?\d)_v(?P<lay>\d)")


def test_octave_is_measured(horn): assert horn.octave == 1


@pytest.mark.parametrize("note, f", [("A4", 440.0), ("B4", 493.883), ("G4", 391.995)])
def test_plays_in_tune(horn, note, f): assert abs(1200 * np.log2(pitch(horn.clip(note, 1.5)) / f)) < 3


def test_a_long_note_keeps_sounding(horn):
    x = horn.clip("A4", 8.0); assert len(x) == int(8.4 * P.SR)
    r = [np.sqrt((x[i:i + 4800] ** 2).mean()) for i in range(4800, 8 * P.SR - 4800, 4800)]; assert min(r) > .4 * np.median(r)


def test_missing_recordings_say_what_to_do(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "ROOT", tmp_path)
    with pytest.raises(FileNotFoundError, match="players.py"): P.Inst("none", r"(?P<note>A\d)(?P<lay>)")
