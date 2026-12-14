#!/usr/bin/env python3
"""Pixel-asset helpers for rebuilding a UI screenshot as an HTML mock (Pillow only).

Usage as a CLI (all coordinates are in source-image pixels, box = x0,y0,x1,y1):

  crop     python3 extract_helpers.py crop SRC OUT x0,y0,x1,y1 [--circle] [--feather 1.5] [--scale 2]
  zoom     python3 extract_helpers.py zoom SRC OUT x0,y0,x1,y1 [--scale 8]       # to eyeball/trace icons
  wall     python3 extract_helpers.py wall SRC OUT x0,y0,x1,y1 [--size 360x640] [--blur 6]
  orb      python3 extract_helpers.py orb OUT [--size 176]                     # pearlescent 3D orb (YOYO-like)
  webp     python3 extract_helpers.py webp SRC OUT [--quality 90]              # lossless-ish alpha webp

Outputs go to prototypes/tools/yoyo-mock/assets/<name>.webp when you want build.py to pick them up.
"""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


def parse_box(s):
    x0, y0, x1, y1 = (int(float(v)) for v in s.split(","))
    return x0, y0, x1, y1


def crop(src, box, circle=False, feather=1.5, scale=1):
    """Crop a region (RGBA). circle=True applies a feathered circular alpha mask,
    which removes the square corners / stray edge pixels you get when cropping round avatars/FABs."""
    im = Image.open(src).convert("RGBA").crop(box)
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    if circle:
        w, h = im.size
        ss = 4  # supersample the mask for a smooth edge
        m = Image.new("L", (w * ss, h * ss), 0)
        pad = 1.0 * ss
        ImageDraw.Draw(m).ellipse((pad, pad, w * ss - pad, h * ss - pad), fill=255)
        m = m.resize((w, h), Image.LANCZOS)
        if feather:
            m = m.filter(ImageFilter.GaussianBlur(feather / 2))
        from PIL import ImageChops
        im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return im


def zoom(src, box, factor=8):
    """Nearest-neighbour blow-up: look at this before tracing an icon into SVG."""
    im = Image.open(src).convert("RGB").crop(box)
    return im.resize((im.width * factor, im.height * factor), Image.NEAREST)


def wallpaper(src, box, size=(360, 640), blur=6):
    """Take a text-free region of a screenshot, resize and blur it: a cheap, faithful
    stand-in for a frosted-glass wallpaper. Pick a box that contains no glyphs."""
    im = Image.open(src).convert("RGB").crop(box).resize(size, Image.LANCZOS)
    return im.filter(ImageFilter.GaussianBlur(blur))


def orb(size=176, top=(236, 238, 255), bottom=(150, 176, 232)):
    """Pearlescent 3D orb rendered at 4x and downsampled. Tweak colours to match the reference."""
    ss = 4
    N = size * ss
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = im.load()
    cx = cy = N / 2
    r = N * 0.46
    lx, ly = -0.35, -0.45  # light direction
    for y in range(N):
        for x in range(N):
            dx, dy = (x - cx) / r, (y - cy) / r
            d2 = dx * dx + dy * dy
            if d2 > 1:
                continue
            nz = math.sqrt(1 - d2)
            lam = max(0.0, dx * lx + dy * ly + nz * 0.8)
            t = min(1.0, lam)
            col = tuple(int(b + (a - b) * t) for a, b in zip(top, bottom))
            edge = max(0.0, 1 - (1 - nz) * 6) if d2 > 0.8 else 1.0
            px[x, y] = (*col, int(255 * min(1.0, edge + 0.2)))
    return im.resize((size, size), Image.LANCZOS)


def save_webp(im, out, quality=90):
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "WEBP", quality=quality, method=6)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("crop"); c.add_argument("src"); c.add_argument("out"); c.add_argument("box")
    c.add_argument("--circle", action="store_true"); c.add_argument("--feather", type=float, default=1.5)
    c.add_argument("--scale", type=int, default=1)
    z = sub.add_parser("zoom"); z.add_argument("src"); z.add_argument("out"); z.add_argument("box")
    z.add_argument("--scale", type=int, default=8)
    w = sub.add_parser("wall"); w.add_argument("src"); w.add_argument("out"); w.add_argument("box")
    w.add_argument("--size", default="360x640"); w.add_argument("--blur", type=float, default=6)
    o = sub.add_parser("orb"); o.add_argument("out"); o.add_argument("--size", type=int, default=176)
    q = sub.add_parser("webp"); q.add_argument("src"); q.add_argument("out"); q.add_argument("--quality", type=int, default=90)
    a = ap.parse_args()

    if a.cmd == "crop":
        im = crop(a.src, parse_box(a.box), a.circle, a.feather, a.scale)
    elif a.cmd == "zoom":
        im = zoom(a.src, parse_box(a.box), a.scale)
    elif a.cmd == "wall":
        im = wallpaper(a.src, parse_box(a.box), tuple(int(v) for v in a.size.split("x")), a.blur)
    elif a.cmd == "orb":
        im = orb(a.size)
    else:
        im = Image.open(a.src).convert("RGBA")
    out = Path(a.out)
    if out.suffix.lower() == ".webp":
        save_webp(im, out, getattr(a, "quality", 90))
    else:
        im.save(out)
    print("wrote", out, im.size)


if __name__ == "__main__":
    main()
