"""There Is a River, Behind the Scenes: every step of the final film, run inside Blender's own Python.

  blender -b --factory-startup --python-exit-code 1 -P scene/film.py -- STEP
    check    the files are all here (needs nothing extra)
    setup    fetches scipy, OpenCV and Pillow from PyPI into film/pylibs, checked against their published sha256
    water    the drops and foam of the film itself (kept in its own scene folder), and the first flood
    final    renders the missing frames, 200 at a time; exit code 5 means "start me again", 6 "make the preview, then start me again"
    preview  a whole film from the frames there are, renders/preview.mp4
    finish   lays on the painting, the words and the sound: renders/final.mp4 and renders/check.jpg
"""
import hashlib, importlib, importlib.util, os, py_compile, runpy, shutil, sys, urllib.request, zipfile
from pathlib import Path
import numpy as np

SCENE = Path(__file__).resolve().parent; FILM = SCENE.parent; LIBS = FILM / "pylibs"; sys.path.insert(0, str(SCENE))
import where
W, H, FPS, SPP = 1080, 1920, 24, int(os.environ.get("RIVER_SPP", 40)); RIVER = Path(where.RIVER); CACHE = Path(where.CACHE); OUT = Path(where.OUT)
PYPI = "https://files.pythonhosted.org/packages/"
WHEELS = [
    ("scipy", PYPI + "93/0e/e0348fbc0dbab65c114cf78957e7dfeb49f8e8b556b4d930cc12ff195e18/scipy-1.18.1-cp313-cp313-win_amd64.whl", "559ed65f60c1af5a03f3912605a1b5114f522c7c32fb23c3376ae8f03219fe28"),
    ("cv2", PYPI + "b8/88/763b967f7efd7226b82c9fae16d560cba049b1f0c036647e65c610fd636e/opencv_python_headless-5.0.0.93-cp37-abi3-win_amd64.whl", "829717b6a95554f273e49e357cee3b3a2a26b6f4842fbc1bed2b45bdd8f87e0e"),
    ("PIL", PYPI + "d7/ed/1b16fb66a37e1b9e41370b93b2c614c7da761a5b2a41dc333f7af4639962/pillow-13.0.0-cp313-cp313-win_amd64.whl", "9dda0788a9932776a75d8bcc020076edc308ce2508b51f6739a45e3158b3fc42"),
]


def stop(text, code=2): print("STOPPED:", text, flush=True); sys.stdout.flush(); os._exit(code)


def missing_libs():
    gone = []
    for n in ("scipy.ndimage", "cv2", "PIL.Image"):
        try: importlib.import_module(n)
        except ImportError: gone.append(n.split(".")[0])
    return gone


def check():
    for f in SCENE.glob("*.py"): py_compile.compile(str(f), doraise=True)
    for n in ("world.py", "sim.py", "simfilm.py", "foam.py", "creatures.py", "plants3.py", "plants4.py", "film.py", "stream.npz", "verse_layers.npz", "rooitou_park_1k.hdr"): assert (RIVER / n).is_file(), f"{RIVER / n} is missing: the film's own folder must sit beside this one"
    assert {"h", "bed", "P", "V"} <= set(np.load(RIVER / "stream.npz").files); assert np.load(RIVER / "verse_layers.npz")["m0"].shape == (1738, W)
    for p in (where.ART, where.FONT, str(FILM / "sound" / "mix.m4a")): assert os.path.getsize(p) > 3e4, p
    print("check passed")


def setup():
    sys.path.insert(0, str(LIBS)); gone = missing_libs()
    if gone:
        if os.name != "nt" or sys.version_info[:2] != (3, 13): stop(f"missing {gone}; the pinned copies are for Windows and Python 3.13 (Blender 5.3), this is {sys.platform}, Python {sys.version.split()[0]}. Use Blender 5.3.1.")
        LIBS.mkdir(exist_ok=True)
        for name, url, sha in WHEELS:
            if name not in gone: continue
            print("fetching", name, flush=True); f = LIBS / (name + ".whl")
            with urllib.request.urlopen(url, timeout=120) as r, open(f, "wb") as o: shutil.copyfileobj(r, o)
            if hashlib.sha256(f.read_bytes()).hexdigest() != sha: f.unlink(); stop(f"{name} did not match its published checksum")
            zipfile.ZipFile(f).extractall(LIBS); f.unlink()
        importlib.invalidate_caches(); gone = missing_libs()
        if gone: stop(f"could not load {gone}")
    print("libraries ready", flush=True)


def water():
    spec = importlib.util.spec_from_file_location("river_film", RIVER / "film.py"); river = importlib.util.module_from_spec(spec); spec.loader.exec_module(river); river.water()
    if not (CACHE / "flood.npz").exists(): print("making the first flood, about a minute", flush=True); os.chdir(RIVER); sys.path.insert(0, str(RIVER)); runpy.run_path(str(SCENE / "flood.py"), run_name="__main__")
    print("all water ready")


def final():
    if not (CACHE / "flood.npz").exists() or not (RIVER / "drops" / "0431.npz").exists(): stop("run the water step first")
    OUT.mkdir(parents=True, exist_ok=True); note = OUT.parent / "settings.txt"; now = f"{W}x{H} {SPP} samples"
    if note.exists() and note.read_text() != now and any(OUT.glob("[0-9]*.png")): stop(f"renders/final holds a different render ({note.read_text()}, now {now})")
    note.write_text(now); [p.unlink() for p in OUT.glob("*.part.png")]
    os.environ["H"], os.environ["SPP"] = str(H), str(SPP); sys.argv = ["motion.py"]; import motion
    todo = motion.frames()
    if all((OUT / f"{n:05d}.png").exists() for n in todo): print("all frames rendered"); return
    motion.graphics_card(); motion.S.cycles.use_adaptive_sampling = True; motion.S.cycles.adaptive_threshold = .02
    left = motion.draw(todo, int(os.environ.get("RIVER_BATCH", 200)))
    if left and not (OUT.parent / "preview.mp4").exists() and all((OUT / f"{n:05d}.png").exists() for n in todo if n % 2 == 0): print("every second frame is there: time for a preview", flush=True); os._exit(6)
    if left: print(f"{left} frames left, starting afresh", flush=True); os._exit(5)
    print("all frames rendered")


def film(name, strict):
    setup(); sys.path.insert(0, str(SCENE)); import assemble
    gone = assemble.video(str(FILM / "renders" / name))
    if strict and gone: stop(f"{gone} frames are missing: run the final step again")
    from PIL import Image
    s = Image.new("RGB", (5 * 270, 3 * 480))
    for k, sec in enumerate((3, 6, 11, 16.5, 22, 29, 35, 44, 50, 56, 61, 71, 84.5, 90, 103)): s.paste(assemble.frame(round(sec * FPS))[0].resize((270, 480)), (k % 5 * 270, k // 5 * 480))
    s.save(FILM / "renders" / "check.jpg", quality=90)


if __name__ == "__main__":
    step = (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])[0]
    if step in ("water", "final"): setup()
    {"check": check, "setup": setup, "water": water, "final": final, "preview": lambda: film("preview.mp4", False), "finish": lambda: film("final.mp4", True)}[step]()
