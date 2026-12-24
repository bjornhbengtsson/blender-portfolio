"""Build a mood-board sheet and a palette from a folder of your own images.

  python projects/moodboard_tool.py my_images/ --title "Walk cycle" --out moodboard.png
  python projects/moodboard_tool.py my_images/ --swatches palette.svg

Prints the palette as a Markdown table, ready for moodboard.md.
Needs Pillow 10.1+ and nothing else. Images are never cropped, and the sheet
carries no camera or location data from the originals.

Use images you made or have the right to publish. For anything else, link to it
in moodboard.md instead of putting it on a sheet.
"""
import argparse
import io
import sys
from html import escape
from pathlib import Path

from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps

TYPES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
BG, INK, DIM = (18, 18, 20), (236, 236, 236), (150, 150, 155)


def hexa(rgb):
    return "#%02X%02X%02X" % tuple(rgb)


def open_srgb(path, limit):
    """Load upright, in sRGB, on the sheet's background colour, no larger than limit."""
    im = Image.open(path)
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    im.thumbnail((limit, limit), Image.Resampling.LANCZOS)
    alpha = None
    if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
        im = im.convert("RGBA")
        alpha = im.getchannel("A")
    if im.mode != "CMYK":
        im = im.convert("RGB")
    if icc:
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                           ImageCms.createProfile("sRGB"), outputMode="RGB")
        except ImageCms.PyCMSError:
            pass                                      # unusable profile: treat as sRGB
    im = im.convert("RGB")
    if alpha:
        flat = Image.new("RGB", im.size, BG)
        flat.paste(im, mask=alpha)
        return flat
    return im


def lab(rgb):
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (v / 255 for v in rgb))
    xyz = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b,
           (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    x, y, z = (v ** (1 / 3) if v > 0.008856 else 7.787 * v + 16 / 116 for v in xyz)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def palette(images, n):
    """n colours as (rgb, share). Every image counts the same.

    The most common colour comes first. Each next pick favours colours far from
    those already picked, so a small bright accent is not lost in a dark set.
    Share is the part of all pixels that lie closest to that pick.
    """
    side = 128
    cands = {}
    for im in images:                                 # per image, so one picture cannot swallow another's accents
        q = im.resize((side, side), Image.Resampling.NEAREST).quantize(48, Image.Quantize.FASTOCTREE)
        pal = q.getpalette()
        for count, i in q.getcolors():
            rgb = tuple(pal[i * 3:i * 3 + 3])
            cands[rgb] = cands.get(rgb, 0) + count / (side * side * len(images))
    cands = {c: w for c, w in cands.items() if w > 0.0002} or cands
    labs = {c: lab(c) for c in cands}

    def dist(a, b):
        return sum((p - q_) ** 2 for p, q_ in zip(labs[a], labs[b])) ** 0.5

    picks = [max(cands, key=cands.get)]
    while len(picks) < n:
        rest = [c for c in cands if min(dist(c, p) for p in picks) > 6]
        if not rest:
            break
        picks.append(max(rest, key=lambda c: min(dist(c, p) for p in picks) * cands[c] ** 0.2))
    share = dict.fromkeys(picks, 0.0)
    for c, w in cands.items():
        share[min(picks, key=lambda p: dist(c, p))] += w
    return sorted(share.items(), key=lambda kv: -kv[1])


def rows(images, width, height, gap):
    """Justified rows: full width, no cropping. The last row keeps its natural size."""
    out, row, ratio = [], [], 0.0
    for im in images:
        row.append(im)
        ratio += im.width / im.height
        if ratio * height + gap * (len(row) - 1) >= width:
            out.append((row, (width - gap * (len(row) - 1)) / ratio))
            row, ratio = [], 0.0
    if row:
        out.append((row, height))
    return out


def sheet(images, colours, title, width):
    pad, gap = round(width * 0.03), round(width * 0.008)
    inner = width - 2 * pad
    big, small = ImageFont.load_default(round(width * 0.024)), ImageFont.load_default(round(width * 0.011))
    grid = rows(images, inner, round(width * 0.19), gap)
    title_h = round(width * 0.045) if title else 0
    sw_h = round(width * 0.07)
    height = round(2 * pad + title_h + sum(h + gap for _, h in grid) + sw_h + width * 0.03)
    out = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(out)
    y = pad
    if title:
        d.text((pad, y), title, font=big, fill=INK)
        y += title_h
    for row, h in grid:
        x = pad
        for im in row:
            w = round(im.width / im.height * h)
            out.paste(im.resize((w, round(h)), Image.Resampling.LANCZOS), (round(x), round(y)))
            x += im.width / im.height * h + gap
        y += h + gap
    step = inner / len(colours)
    for i, (rgb, share) in enumerate(colours):
        x = pad + i * step
        d.rectangle((x, y, x + step - gap, y + sw_h), fill=rgb, outline=(70, 70, 74))
        d.text((x, y + sw_h + gap * 0.6), hexa(rgb), font=small, fill=INK)
        d.text((x + step - gap, y + sw_h + gap * 0.6), f"{share:.0%}", font=small, fill=DIM, anchor="ra")
    return out


def write_swatches(path, items):
    """Small SVG strip. items = (hex, label) pairs."""
    w, h = 120, 104
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * len(items)}" height="{h}" '
             f'font-family="sans-serif" font-size="12">',
             f'<rect width="100%" height="100%" fill="{hexa(BG)}"/>']
    for i, (colour, label) in enumerate(items):
        x = i * w + 6
        parts.append(f'<rect x="{x}" y="6" width="{w - 12}" height="56" fill="{colour}" stroke="#46464A"/>'
                     f'<text x="{x}" y="79" fill="#ECECEC">{colour}</text>'
                     f'<text x="{x}" y="95" fill="#96969B">{escape(label)}</text>')
    Path(path).write_text("\n".join(parts + ["</svg>"]) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description="Mood-board sheet and palette from your own images.")
    p.add_argument("folder", type=Path)
    p.add_argument("--out", type=Path, help="sheet to write, .png or .jpg")
    p.add_argument("--swatches", type=Path, help="also write the palette as an SVG strip")
    p.add_argument("--title", default="")
    p.add_argument("--colors", type=int, default=8, help="palette size, 2 to 12 (default 8)")
    p.add_argument("--width", type=int, default=2000, help="sheet width in pixels (default 2000)")
    a = p.parse_args()
    if not 2 <= a.colors <= 12:
        p.error("--colors must be 2 to 12")
    if not 600 <= a.width <= 8000:
        p.error("--width must be 600 to 8000")
    if not a.folder.is_dir():
        p.error(f"not a folder: {a.folder}")
    if a.out and a.out.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        p.error("--out must end in .png or .jpg")

    images = []
    skip = a.out.resolve() if a.out else None         # do not read an old sheet back in
    for f in sorted(a.folder.iterdir()):
        if f.suffix.lower() in TYPES and f.resolve() != skip:
            try:
                images.append(open_srgb(f, a.width))
            except (OSError, ValueError) as e:
                print(f"skipped {f.name}: {e}", file=sys.stderr)
    if not images:
        sys.exit(f"No readable images in {a.folder}")

    colours = palette(images, a.colors)
    print("| Hex | Share | Role |\n|---|---:|---|")
    for rgb, share in colours:
        print(f"| `{hexa(rgb)}` | {share:.0%} | |")
    if a.out:
        out = sheet(images, colours, a.title, a.width)
        out.save(a.out, quality=92) if a.out.suffix.lower() != ".png" else out.save(a.out)
        print(f"\nWrote {a.out} ({out.width}x{out.height}, {len(images)} images)", file=sys.stderr)
    if a.swatches:
        write_swatches(a.swatches, [(hexa(c), f"{s:.0%}") for c, s in colours])


if __name__ == "__main__":
    main()
