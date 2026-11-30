#!/usr/bin/env python3
"""Draw the Morning Brief icons (rising sun with a play button) into site/.

Run after build_brief.py. Needs Pillow (pip install pillow).
"""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "site"
BG, SUN, WHITE = (31, 111, 235), (255, 184, 77), (255, 255, 255)


def draw(size: int) -> Image.Image:
    s = size * 4  # draw big, then shrink for smooth edges
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=BG)
    cx, horizon, r = s / 2, s * 0.70, s * 0.30
    d.pieslice([cx - r, horizon - r, cx + r, horizon + r], 180, 360, fill=SUN)
    d.rectangle([s * 0.14, horizon, s * 0.86, horizon + s * 0.045], fill=WHITE)
    t, ty = s * 0.13, horizon - r * 0.45
    d.polygon([(cx - t * 0.55, ty - t * 0.6), (cx - t * 0.55, ty + t * 0.6), (cx + t * 0.65, ty)], fill=BG)
    return im.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for size in (32, 180, 192, 512):
        draw(size).save(OUT / f"icon-{size}.png", optimize=True)
    (OUT / "manifest.webmanifest").write_text(
        '{"name":"Morning Brief","short_name":"Brief","start_url":"./","display":"standalone",'
        '"background_color":"#121212","theme_color":"#1f6feb","icons":['
        '{"src":"icon-192.png","sizes":"192x192","type":"image/png"},'
        '{"src":"icon-512.png","sizes":"512x512","type":"image/png"}]}\n',
        encoding="utf-8",
    )
    print("Wrote icons and manifest to", OUT)
