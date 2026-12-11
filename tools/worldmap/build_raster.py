"""Build the world map textures (web/map/relief.webp and web/map/regions.png).

Sources (both public domain, naturalearthdata.com):
- HYP_50M_SR_W: Natural Earth "Cross Blended Hypsometric Tints with Shaded Relief and Water", 1:50m.
- the region outlines written by tools/worldmap/build_regions.js.

Both textures are equirectangular (longitude -180..180 left to right, latitude 90..-90 top to bottom);
the dashboard (web/worldmap.js) projects them on the GPU.
- relief.webp: land relief, a dark ocean with a soft glow along the coasts, and faint country borders.
- regions.png: grayscale, the region id x 32 per pixel (0 = sea or land outside the regions; ids in the
  order build_regions.js lists them, which must match REGION_ORDER in web/worldmap.js).

    python tools/worldmap/build_raster.py HYP_50M_SR_W.tif regions.geo.json web/map
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None

W, H = 8192, 4096
OCEAN = np.array([15, 33, 52], dtype=np.float32)
OCEAN_DEEP = np.array([9, 20, 34], dtype=np.float32)
GLOW = np.array([95, 143, 184], dtype=np.float32)
BORDER = (59, 51, 38, 80)


def px(lon, lat):
    return ((lon + 180) / 360 * W, (90 - lat) / 180 * H)


def unwrapped(ring):
    """The ring with longitudes kept within 180 degrees of the previous point, and the 360-degree shifts
    needed to draw all of it inside the map."""
    out = [ring[0]]
    for lon, lat in ring[1:]:
        prev = out[-1][0]
        out.append([lon + 360 * round((prev - lon) / 360), lat])
    lons = [p[0] for p in out]
    shifts = [0] + ([-360] if max(lons) > 180 else []) + ([360] if min(lons) < -180 else [])
    return out, shifts


def fill(draw, polygons, value):
    for poly in polygons:
        for k, ring in enumerate(poly):
            ring, shifts = unwrapped(ring)
            for s in shifts:
                draw.polygon([px(lon + s, lat) for lon, lat in ring], fill=value if k == 0 else 0)


def main(tif, geo_path, out_dir):
    geo = json.load(open(geo_path))
    ids = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ids)
    for i, r in enumerate(geo["regions"], start=1):
        fill(d, geo["polygons"][r], i * 32)
    land = Image.new("L", (W, H), 0)
    fill(ImageDraw.Draw(land), [p for r in geo["regions"] for p in geo["polygons"][r]] + geo["other_land"], 255)

    relief = np.asarray(Image.open(tif).convert("RGB").resize((W, H), Image.LANCZOS), dtype=np.float32)
    mask = np.asarray(land, dtype=np.float32)[..., None] / 255
    glow = np.asarray(land.filter(ImageFilter.GaussianBlur(18)), dtype=np.float32)[..., None] / 255
    far = np.asarray(land.filter(ImageFilter.GaussianBlur(160)), dtype=np.float32)[..., None] / 255
    ocean = OCEAN_DEEP + (OCEAN - OCEAN_DEEP) * np.clip(far * 3, 0, 1)
    ocean = ocean + (GLOW - ocean) * np.clip(glow, 0, 1) * 0.45
    rgb = Image.fromarray(np.clip(relief * mask + ocean * (1 - mask), 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    lines = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lines)
    for line in geo["borders"]:
        line, shifts = unwrapped(line)
        for s in shifts:
            ld.line([px(lon + s, lat) for lon, lat in line], fill=BORDER, width=2)
    rgb = Image.alpha_composite(rgb, lines).convert("RGB")

    rgb.save(os.path.join(out_dir, "relief.webp"), "WEBP", quality=80, method=6)
    ids.save(os.path.join(out_dir, "regions.png"), optimize=True)
    for f in ("relief.webp", "regions.png"):
        print(f, os.path.getsize(os.path.join(out_dir, f)) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:4])
