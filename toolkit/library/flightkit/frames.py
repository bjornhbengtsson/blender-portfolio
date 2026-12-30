"""Opens every rendered frame and reports what is wrong, before the film is put together. Needs Pillow and numpy, not Blender.

    python frames.py FOLDER [FIRST-LAST ...]      the frames that should be there, last one included; without them, lowest to highest

Finds missing frames, files that do not open, mixed sizes, and single frames that look like neither neighbour.
A drive that drops out for a second can lose a write without the render noticing (Hinds' Feet, Behind the Scenes).
"""
import sys
from multiprocessing import Pool
from pathlib import Path


def small(path):
    import numpy as np
    from PIL import Image
    try:
        with Image.open(path) as im:
            im.load()
            return int(path.stem), im.size, np.asarray(im.convert("RGB").resize((96, 96), Image.BOX), "float32")
    except Exception:
        return int(path.stem), None, None


def check(folder, spans=(), workers=6):
    """Returns {"missing", "broken", "sizes", "odd"}. spans: (first, last) pairs."""
    paths = sorted(p for p in Path(folder).glob("*.png") if p.stem.isdigit())
    if workers > 1:
        with Pool(workers) as pool:
            got = pool.map(small, paths, 8)
    else:
        got = [small(p) for p in paths]
    good = {n: a for n, s, a in got if s}
    seen = {n for n, *_ in got}
    want = [n for a, b in (spans or ([(min(seen), max(seen))] if seen else [])) for n in range(a, b + 1)]

    def gap(a, b):
        return float(abs(good[a] - good[b]).mean())
    odd = [n for n in sorted(good) if n - 1 in good and n + 1 in good
           and min(gap(n, n - 1), gap(n, n + 1)) > 2.5 * gap(n - 1, n + 1) + 1]
    return {"missing": [n for n in want if n not in seen], "broken": [n for n, s, _ in got if not s],
            "sizes": sorted({s for _, s, _ in got if s}), "odd": odd}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    r = check(sys.argv[1], [tuple(map(int, a.split("-"))) for a in sys.argv[2:]])
    for k, v in r.items():
        print(f"{k}: {v or 'none'}")
    sys.exit(bool(r["missing"] or r["broken"] or r["odd"] or len(r["sizes"]) != 1))
