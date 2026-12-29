"""python -m pytest projects"""
import json
import re

import pytest
import render

GUIDE = (render.HERE.parent / "guides" / "where-to-render.md").read_text(encoding="utf-8")


def test_weights_add_up_and_match_the_guide():
    assert sum(w for w, _ in render.WEIGHTS.values()) == 100
    assert [int(n) for n in re.findall(r"^\| [^|]+ \| (\d+) \|", GUIDE, re.M)] == [w for w, _ in render.WEIGHTS.values()]


@pytest.mark.parametrize("want, args", [
    ("pc", dict(frames=600, seconds=455, stage="final", locked=True, pc="on")),            # the deer film, final
    ("cloud", dict(frames=240, seconds=11, stage="rough", pc="away", now=True)),           # the deer film, rough pass
    ("cloud", dict(frames=3, seconds=600, stage="stills", pc="on", now=True)),             # three stills
    ("pc", dict(frames=600, seconds=455, stage="final", locked=True, pc="off")),           # still the PC's job: it waits
    ("pc", dict(frames=10, seconds=5, stage="rough", now=True, needs_gpu=True)),
    ("cloud", dict(frames=60, seconds=20, stage="final", locked=True, pc="off")),          # a short loop, near tie
])
def test_decide(want, args):
    assert render.decide(**args)[0] == want


def test_near_tie_follows_the_pc():
    a = dict(frames=60, seconds=20, stage="final", locked=True)
    assert "near tie" in render.decide(**a, pc="off")[3]
    assert render.decide(**a, pc="on")[0] == "pc"


def test_more_time_never_moves_it_to_the_cloud():
    points = [render.decide(n, 10, "final")[1] for n in (30, 100, 300, 700)]
    assert points == sorted(points)


def test_handoff_writes_once_and_keeps_edits(tmp_path, monkeypatch):
    monkeypatch.setattr(render, "HERE", tmp_path)
    (tmp_path / "a-film" / "film" / "scene").mkdir(parents=True)
    (tmp_path / "a-film" / "film" / "scene" / "film.py").write_text("")
    (tmp_path / "a-film" / "project.json").write_text(json.dumps({"title": "A Film"}))
    args = ("a-film", 300, "1920x1080", 30, "")
    _, paste = render.handoff(*args, checked="")
    note = tmp_path / "a-film" / "film" / "HANDOFF.md"
    assert "300 frames, 1920x1080, 30 fps, 10 s" in note.read_text(encoding="utf-8")
    assert "A Film" in paste and "{" not in paste + note.read_text(encoding="utf-8")
    assert b"\r\n" in (note.parent / "RENDER.bat").read_bytes()
    note.write_text("mine")
    render.handoff(*args, checked="")
    assert note.read_text() == "mine"
    with pytest.raises(SystemExit):
        render.handoff(*args, checked="No module named scipy")
