"""Build the world map relief image (web/map/relief.webp).

Source: Natural Earth "Cross Blended Hypsometric Tints with Shaded Relief and
Water" 1:50m (HYP_50M_SR_W, public domain, naturalearthdata.com).

Reprojects the equirectangular raster to the Natural Earth projection, cropped
to the latitudes the map shows, at 2x the SVG width. The projection constants
must match tools/worldmap/build_regions.js.

    python tools/worldmap/build_raster.py path/to/HYP_50M_SR_W.tif web/map/relief.webp
"""
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

W = 1000                      # SVG width
LAT_TOP, LAT_BOTTOM = 84.0, -58.0
SCALE = 2                     # raster pixels per SVG unit


def fx(p):
    p2 = p * p; p4 = p2 * p2
    return 0.870700 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4))


def fy(p):
    p2 = p * p; p4 = p2 * p2
    return p * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4)))


def dfy(p):
    p2 = p * p; p4 = p2 * p2
    return 1.007226 + p2 * (3 * 0.015085 + p4 * (7 * -0.044475 + 9 * 0.028874 * p2 - 11 * 0.005916 * p4))


K = W / (2 * np.pi * fx(0.0))                  # SVG units per projected unit
Y0 = fy(np.radians(LAT_TOP))
H = K * (Y0 - fy(np.radians(LAT_BOTTOM)))


def main(src, dst):
    im = np.asarray(Image.open(src).convert("RGB"))
    sh, sw = im.shape[:2]
    ow, oh = W * SCALE, int(round(H * SCALE))
    xs = (np.arange(ow) + 0.5) / SCALE
    ys = (np.arange(oh) + 0.5) / SCALE
    X = (xs - W / 2) / K
    Y = Y0 - ys / K
    # invert y(p) = Y with Newton
    p = Y.copy()
    for _ in range(25):
        p -= (fy(p) - Y) / dfy(p)
    lat = np.degrees(p)
    lon = np.degrees(X[None, :] / fx(p)[:, None])
    inside = np.abs(lon) <= 180
    col = np.clip(((lon + 180) / 360 * sw).astype(int), 0, sw - 1)
    row = np.clip(((90 - lat) / 180 * sh).astype(int), 0, sh - 1)[:, None].repeat(ow, 1)
    out = im[row, col]
    out[~inside] = 0
    alpha = np.where(inside, 255, 0).astype(np.uint8)
    rgba = np.dstack([out, alpha])
    Image.fromarray(rgba, "RGBA").save(dst, "WEBP", quality=82, method=6)
    print(f"{dst}: {ow}x{oh} (SVG {W}x{H:.1f})")


if __name__ == "__main__":
    main(*sys.argv[1:3])
