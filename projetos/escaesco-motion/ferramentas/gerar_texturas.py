"""Generate the raster textures used by the EscaEsco spot (1080x1920, 9:16).

Usage: python3 gerar_texturas.py <output_dir>
Outputs:
  papel.png         opaque off-white paper with fibres and soft vignetting
  grao.png          transparent film grain overlay (use at 20-35% opacity)
  scanlines.png     transparent VHS scanlines overlay
  tracking.png      transparent VHS tracking band (animate it vertically)
  halftone-tile.png 64x64 transparent dot tile for halftone fills
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
rng = np.random.default_rng(1998)


def paper(path):
    base = np.array([239, 233, 223], dtype=np.float32)  # #EFE9DF
    img = np.ones((H, W, 3), dtype=np.float32) * base
    # low-frequency blotches
    low = rng.normal(0, 1, (H // 60 + 2, W // 60 + 2)).astype(np.float32)
    low = np.array(Image.fromarray(low).resize((W, H), Image.BICUBIC))
    img += low[..., None] * 3.2
    # fine noise
    img += rng.normal(0, 3.0, (H, W, 1))
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    # fibres
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(900):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        ang = rng.uniform(0, np.pi)
        ln = rng.uniform(6, 28)
        tone = int(rng.uniform(150, 215))
        d.line([(x, y), (x + np.cos(ang) * ln, y + np.sin(ang) * ln)],
               fill=(tone, tone - 6, tone - 14, int(rng.uniform(18, 55))), width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.35))
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = 1 - np.clip(r - 0.75, 0, 1) * 0.12
    arr = np.array(im).astype(np.float32) * vig[..., None]
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(path, optimize=True)


def grain(path):
    n = rng.normal(0, 1, (H, W)).astype(np.float32)
    alpha = np.clip(np.abs(n) * 38, 0, 110).astype(np.uint8)
    tone = np.where(n > 0, 255, 0).astype(np.uint8)
    rgba = np.dstack([tone, tone, tone, alpha])
    Image.fromarray(rgba, "RGBA").save(path, optimize=True)


def scanlines(path):
    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[::4, :, 3] = 34
    rgba[1::4, :, 3] = 14
    Image.fromarray(rgba, "RGBA").save(path, optimize=True)


def tracking(path):
    h = 220
    rgba = np.zeros((h, W, 4), dtype=np.uint8)
    for y in range(h):
        strength = np.exp(-((y - h / 2) / (h / 5)) ** 2)
        row_noise = rng.uniform(0, 1, W)
        a = (strength * (90 + 120 * (row_noise > 0.82))).astype(np.uint8)
        rgba[y, :, 0:3] = 255
        rgba[y, :, 3] = a
    # horizontal tearing streaks
    for _ in range(40):
        y = int(rng.uniform(h * 0.25, h * 0.75))
        x0 = int(rng.uniform(0, W * 0.8))
        rgba[y:y + 2, x0:x0 + int(rng.uniform(80, 400)), 3] = 200
    Image.fromarray(rgba, "RGBA").save(path, optimize=True)


def halftone_tile(path):
    s = 64
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for cx, cy in [(16, 16), (48, 48)]:
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(18, 18, 18, 255))
    im.save(path, optimize=True)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    paper(out / "papel.png")
    grain(out / "grao.png")
    scanlines(out / "scanlines.png")
    tracking(out / "tracking.png")
    halftone_tile(out / "halftone-tile.png")
    print("ok", sorted(p.name for p in out.iterdir()))
