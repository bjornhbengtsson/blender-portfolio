"""The frame check: runs without Blender."""
import pytest

pytest.importorskip("PIL")
pytest.importorskip("numpy")
from flightkit.frames import check
from PIL import Image


def film(folder, n=8):
    for i in range(n):
        Image.new("RGB", (64, 64), (40 + 3 * i,) * 3).save(folder / f"{i:05d}.png")


def test_a_clean_run(tmp_path):
    film(tmp_path)
    assert check(tmp_path, workers=1) == {"missing": [], "broken": [], "sizes": [(64, 64)], "odd": []}


def test_a_cut_is_not_odd(tmp_path):
    film(tmp_path)
    for i in range(4, 8):
        Image.new("RGB", (64, 64), (200, 200, 200)).save(tmp_path / f"{i:05d}.png")
    assert check(tmp_path, workers=1)["odd"] == []


def test_damage_is_found(tmp_path):
    film(tmp_path)
    (tmp_path / "00002.png").unlink()
    (tmp_path / "00003.png").write_bytes((tmp_path / "00003.png").read_bytes()[:60])
    Image.new("RGB", (64, 64), (250, 0, 0)).save(tmp_path / "00006.png")
    r = check(tmp_path, [(0, 8)], workers=1)
    assert r["missing"] == [2, 8] and r["broken"] == [3] and r["odd"] == [6]
