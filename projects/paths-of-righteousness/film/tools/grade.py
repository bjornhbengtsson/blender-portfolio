"""The last touch of colour, done over the finished frames so it can change without a render: deeper darks, richer earth.

  python grade.py IN OUT          one picture
  python grade.py lut             assets/grade.cube, the same colours for ffmpeg alone (RENDER.bat)
"""
import sys

import numpy as np
from PIL import Image


def _curve(a, rich=1.30, deep=.55):
    y = (a @ np.array([.2126, .7152, .0722], np.float32))[..., None]
    lifted = (y * y * (3 - 2 * y)) ** 1.12 * 1.03                        # an S curve on brightness, so hues hold
    k = (1 - deep) + deep * lifted / np.maximum(y, .02)
    return np.clip(y * k + (a - y) * k ** .5 * rich, 0, 1)


def grade(im):
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    return Image.fromarray((_curve(a) * 255).round().astype(np.uint8))


if __name__ == "__main__":
    if sys.argv[1] == "lut":
        from pathlib import Path
        n = 33
        g = np.linspace(0, 1, n)
        b, gr, r = np.meshgrid(g, g, g, indexing="ij")                    # red runs fastest in a .cube file
        out = _curve(np.stack([r, gr, b], -1).reshape(-1, 3).astype(np.float32))
        path = Path(__file__).resolve().parents[1] / "assets" / "grade.cube"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"LUT_3D_SIZE {n}\n" + "\n".join("%.6f %.6f %.6f" % tuple(c) for c in out) + "\n")
    else:
        grade(Image.open(sys.argv[1])).save(sys.argv[2], quality=93)
