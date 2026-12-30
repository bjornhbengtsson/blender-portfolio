"""There Is a River (Psalm 46:4): every step of the final film, run inside Blender's own Python.

  blender -b --factory-startup --python-exit-code 1 -P scene/film.py -- STEP
    check    the files are all here and readable (needs nothing extra)
    setup    fetches scipy and OpenCV from PyPI into film/pylibs, checked against their published sha256
    water    makes the drops and foam for all 432 frames (about 6 GB, too big for git)
    final    renders every missing frame on the graphics card; stops if there is no card
    finish   despeckles, sets the verse, writes renders/final.mp4 and renders/check.jpg
"""
import hashlib, importlib, os, py_compile, runpy, shutil, subprocess, sys, urllib.request, zipfile
from pathlib import Path

import numpy as np

SCENE = Path(__file__).resolve().parent; FILM = SCENE.parent; LIBS = FILM / "pylibs"; OUT = FILM / "renders" / "final"
W, H, FPS, N, SPP = 1080, 1738, 24, 432, int(os.environ.get("RIVER_SPP", 96))
CODE = ["film.py", "world.py", "sim.py", "simfilm.py", "foam.py", "creatures.py", "plants3.py", "plants4.py"]
PYPI = "https://files.pythonhosted.org/packages/"
WHEELS = [
    ("scipy", PYPI + "93/0e/e0348fbc0dbab65c114cf78957e7dfeb49f8e8b556b4d930cc12ff195e18/scipy-1.18.1-cp313-cp313-win_amd64.whl",
     "559ed65f60c1af5a03f3912605a1b5114f522c7c32fb23c3376ae8f03219fe28"),
    ("cv2", PYPI + "b8/88/763b967f7efd7226b82c9fae16d560cba049b1f0c036647e65c610fd636e/opencv_python_headless-5.0.0.93-cp37-abi3-win_amd64.whl",
     "829717b6a95554f273e49e357cee3b3a2a26b6f4842fbc1bed2b45bdd8f87e0e"),
]


def stop(text, code=2):
    print("STOPPED:", text, flush=True); sys.stdout.flush(); os._exit(code)


def script(name, *args):
    """Run one of the scene scripts as if from its own folder."""
    os.chdir(SCENE); sys.path.insert(0, str(SCENE)); sys.argv = [name, *map(str, args)]
    runpy.run_path(str(SCENE / name), run_name="__main__")


def check():
    for n in CODE: py_compile.compile(str(SCENE / n), doraise=True)
    d = np.load(SCENE / "stream.npz")
    assert {"h", "bed", "vx", "vy", "P", "V", "F", "S", "gx", "gy"} <= set(d.files) and np.isfinite(d["h"]).all()
    v = np.load(SCENE / "verse_layers.npz")
    assert len(v["t"]) == 5 and v["m0"].shape == (H, W) and v["m0"].max() > 200
    for n in ("rooitou_park_1k.hdr", "forest_slope_1k.hdr", "kiara_1_dawn_1k.hdr", "painting.jpg"): assert (SCENE / n).stat().st_size > 1e5, n
    print("check passed")


def setup():
    sys.path.insert(0, str(LIBS))
    try:
        import cv2, scipy.ndimage
        print("libraries ready: scipy", scipy.__version__, "OpenCV", cv2.__version__); return
    except ImportError: pass
    if os.name != "nt" or sys.version_info[:2] != (3, 13):
        stop(f"these libraries are for Windows and Python 3.13 (Blender 5.3); this is {sys.platform}, Python {sys.version.split()[0]}. Use Blender 5.3.1.")
    LIBS.mkdir(exist_ok=True)
    for name, url, sha in WHEELS:
        print("fetching", name, flush=True); f = LIBS / (name + ".whl")
        with urllib.request.urlopen(url, timeout=120) as r, open(f, "wb") as o: shutil.copyfileobj(r, o)
        if hashlib.sha256(f.read_bytes()).hexdigest() != sha: f.unlink(); stop(f"{name} did not match its published checksum")
        zipfile.ZipFile(f).extractall(LIBS); f.unlink()
    importlib.invalidate_caches()      # Python remembers that the folder was not there a moment ago
    import cv2, scipy.ndimage
    print("libraries ready: scipy", scipy.__version__, "OpenCV", cv2.__version__)


def water():
    done = SCENE / "water.done"; have = lambda d, e: sum((SCENE / d / f"{i:04d}.{e}").exists() for i in range(N))
    if done.exists() and have("drops", "npz") == N and have("foam", "png") == N: print("water ready"); return
    if shutil.disk_usage(FILM).free < 10e9: stop("the water needs 10 GB of free disk space")
    done.unlink(missing_ok=True); print("making the drops, about 10 to 15 minutes", flush=True); script("simfilm.py", N)
    print("making the foam, about 10 minutes", flush=True); script("foam.py", N)
    if have("drops", "npz") < N or have("foam", "png") < N: stop("some water files are missing")
    done.write_text("ok"); print("water ready")


def final():
    if not (SCENE / "water.done").exists(): stop("run the water step first")
    OUT.mkdir(parents=True, exist_ok=True); note = OUT.parent / "settings.txt"; now = f"{W}x{H} {SPP} samples"
    if note.exists() and note.read_text() != now and any(OUT.glob("[0-9]*.png")): stop(f"renders/final holds a different render ({note.read_text()}, now {now})")
    note.write_text(now)
    script("world.py", "full", "wide", OUT, "--film", 0, N, -1, "--gpu", "--png", "--h", H, "--spp", SPP)
    print("all frames rendered")


def ease(a, b, t): x = min(1., max(0., (t - a) / (b - a))); return x * x * (3 - 2 * x)


class Finish:
    """The grade and the verse, for one frame. The verse was drawn beforehand, so no Hebrew text engine is needed."""
    def __init__(s, src=OUT):
        import cv2
        s.cv, s.src = cv2, Path(src); v = np.load(SCENE / "verse_layers.npz"); f = lambda k: v[k].astype(np.float32) / 255
        s.rows = [(f(f"m{i}"), f(f"g{i}"), float(t)) for i, t in enumerate(v["t"])]
        y = np.clip((np.mgrid[:H, :W][0] - 1265) / 150., 0, 1).astype(np.float32); s.low = y * y * (3 - 2 * y)

    def __call__(s, i):
        cv = s.cv; t = i / FPS; a = cv.imread(str(s.src / f"{i:05d}.png"))
        if a is None or a.shape != (H, W, 3): stop(f"frame {i} is missing or damaged: delete it and run the final step again")
        m = cv.medianBlur(a, 11); g, gm = a.max(2).astype(int), m.max(2).astype(int)          # stray white glints in the shade go
        hot = ((g - gm > 40) & (g > 95)).astype(np.uint8); hot[:int(.36 * H)] = 0
        _, lab, st, _ = cv.connectedComponentsWithStats(hot); small = st[:, 4] <= 70; small[0] = False
        dark = cv.boxFilter(gm.astype(np.float32), -1, (37, 37)) < 80
        mb = cv.boxFilter(m.astype(np.float32), -1, (37, 37)); blue = (mb[..., 0] > mb[..., 1] * 1.08) & (mb[..., 0] > mb[..., 2] * 1.15)   # on blue water only, never on leaves
        k = cv.GaussianBlur(cv.dilate((small[lab] & dark & blue & (a.min(2) > .6 * g)).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.)[..., None]
        b = a * (1 - k) + m * k; lift = 1 - ease(1.5, 6., t); b = 255 * np.clip(b / 255, 0, 1) ** (1 - .24 * lift)
        b = np.clip(b + (b - cv.GaussianBlur(b, (0, 0), 1.)) * .15, 0, 255)
        d = ease(9.1, 11., t) * s.low[..., None]                                             # the pool quiets under the words
        if d.any(): b = b + (cv.GaussianBlur(b, (0, 0), 5) - b) * .75 * d; b = b * (1 - np.array([.50, .58, .66]) * d)
        for w, glow, t0 in s.rows:
            q = ease(t0, t0 + 1.1, t)
            if q: b = b * (1 - glow[..., None] * .55 * q); b = b * (1 - w[..., None] * q) + np.array([222., 240., 247.]) * w[..., None] * q
        return np.clip(b * (ease(-.1, .7, t) * .999 + .001), 0, 255).astype(np.uint8)


def ffmpeg():
    for p in (os.environ.get("FFMPEG"), shutil.which("ffmpeg"), r"D:\ffmpeg\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"):
        if p and Path(p).exists(): return p


def encode_in_blender(folder, out):
    """No ffmpeg on this computer: Blender writes the same H.264 file itself."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; r = S.render; files = sorted(folder.glob("*.png"))
    ed = S.sequence_editor_create(); st = ed.strips.new_image("film", str(files[0]), 1, 1)
    for f in files[1:]: st.elements.append(f.name)
    st.frame_final_duration = len(files); S.frame_start, S.frame_end = 1, len(files); r.fps = FPS; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    S.view_settings.view_transform = "Standard"; r.use_sequencer = True; im = r.image_settings
    if hasattr(im, "media_type"): im.media_type = "VIDEO"
    im.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"; r.ffmpeg.ffmpeg_preset = "GOOD"; r.ffmpeg.audio_codec = "NONE"
    r.filepath = str(out); r.use_file_extension = False; bpy.ops.render.render(animation=True)


def finish():
    setup(); import cv2
    miss = [i for i in range(N) if not (OUT / f"{i:05d}.png").exists()]
    if miss: stop(f"{len(miss)} frames are not rendered yet, first {miss[0]}")
    f, out, exe = Finish(), FILM / "renders" / "final.mp4", ffmpeg(); part = out.with_name("final.part.mp4"); graded = FILM / "renders" / "graded"
    if exe:
        p = subprocess.Popen([exe, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                              "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-movflags", "+faststart", str(part)], stdin=subprocess.PIPE)
    else: graded.mkdir(exist_ok=True)
    sheet, last, jumps = [], None, []
    for i in range(N):
        b = f(i)
        if exe: p.stdin.write(b.tobytes())
        else: cv2.imwrite(str(graded / f"{i:05d}.png"), b)
        s = cv2.resize(b, (270, 434), interpolation=cv2.INTER_AREA)
        if last is not None: jumps.append(float(np.abs(s.astype(int) - last).mean()))
        last = s.astype(int)
        if i in (12, 72, 132, 192, 240, 288, 348, 420): sheet.append(s)
    if exe:
        p.stdin.close()
        if p.wait(): stop("ffmpeg failed")
    else: encode_in_blender(graded, part)
    os.replace(part, out); cv2.imwrite(str(FILM / "renders" / "check.jpg"), np.vstack([np.hstack(sheet[:4]), np.hstack(sheet[4:])]))
    c = cv2.VideoCapture(str(out)); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); w, h = int(c.get(3)), int(c.get(4)); c.release()
    j = np.array(jumps); near = np.array([np.median(j[max(0, k - 6):k + 7]) for k in range(len(j))]); odd = [int(k) + 1 for k in np.flatnonzero(j > 1.8 * near + .6)]
    print(f"final.mp4: {w}x{h}, {n} frames, {n / FPS:g} s; frames that jump from the one before: {odd or 'none'}")
    if (w, h, n) != (W, H, N): stop("final.mp4 has the wrong size or length")


if __name__ == "__main__":
    step = (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])[0]
    if step in ("water", "final"): setup()
    {"check": check, "setup": setup, "water": water, "final": final, "finish": finish}[step]()
