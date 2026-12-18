#!/usr/bin/env python3
"""PSP mode background art, drawn from math (no Sony artwork):

  psp_wave_a.png / psp_wave_b.png  white translucent wave ribbons, periodic in x
                                   (the renderer slides two copies side by side)
  psp_bg_01..12.png                monthly backdrop gradients (small, stretched)

Usage: python3 theme/make_psp_wave.py [out_dir]
"""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'particles'
W, H = 2048, 720          # one period of the wave; shown at 2880x720 (PSP_WAVE_W in the host)
SS = 2                    # supersampling for smooth thin lines

# Month colours (top, middle) - approximate PSP-like palette, adjust to taste.
MONTHS = [
    (150, 150, 158),  # 01 silver
    (176, 150, 70),   # 02 gold
    (128, 160, 60),   # 03 lime
    (196, 120, 150),  # 04 pink
    (70, 150, 80),    # 05 green
    (130, 90, 170),   # 06 purple
    (40, 150, 160),   # 07 teal
    (50, 110, 190),   # 08 blue
    (100, 80, 180),   # 09 violet
    (190, 150, 50),   # 10 amber
    (140, 100, 70),   # 11 brown
    (170, 50, 50),    # 12 red
]


def ribbon(lines, freqs, fan, thick, alpha, sheet, seed):
    """A sheet of lines y = c + sum(a sin(k u + phase)) + fan(t) * cos(2u + seed); integer k => seamless in x.
    sheet: alpha of the soft luminous body between the outer lines."""
    w, h = W * SS, H * SS

    def ys(t):
        out = []
        for x in range(0, w + SS * 6, SS * 6):
            u = 2 * math.pi * x / w
            y = h / 2
            for (k, a, ph) in freqs:
                y += a * SS * math.sin(k * u + ph + t * 0.35 * k)
            y += (t - 0.5) * SS * fan * (0.55 + 0.45 * math.cos(2 * u + seed))
            out.append((x, y))
        return out

    lines_img = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(lines_img)
    for i in range(lines):
        d.line(ys(i / max(1, lines - 1)), fill=alpha, width=max(1, int(thick * SS)))
    body = Image.new('L', (w, h), 0)
    top, bot = ys(0.0), ys(1.0)
    ImageDraw.Draw(body).polygon(top + bot[::-1], fill=sheet)
    lines_img = lines_img.resize((W, H), Image.LANCZOS)
    body = body.resize((W // 4, H // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    a = np.clip(np.asarray(lines_img, dtype=np.uint16) + np.asarray(body, dtype=np.uint16), 0, 255).astype(np.uint8)
    out = Image.new('RGBA', (W, H), (255, 255, 255, 0))
    out.putalpha(Image.fromarray(a))
    return out


def backdrop(c):
    top = tuple(int(v * 0.42) for v in c)
    mid = c
    bot = tuple(int(v * 0.30) for v in c)
    h = 108
    im = Image.new('RGB', (1, h))
    for y in range(h):
        t = y / (h - 1)
        if t < 0.55:
            k = t / 0.55; a, b = top, mid
        else:
            k = (t - 0.55) / 0.45; a, b = mid, bot
        k = k * k * (3 - 2 * k)   # smoothstep: no visible seam at the middle
        im.putpixel((0, y), tuple(int(a[j] + (b[j] - a[j]) * k) for j in range(3)))
    return im.resize((16, h))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    ribbon(22, [(1, 120, 0.0), (2, 60, 1.3), (3, 18, 2.1)], 260, 2.0, 46, 34, 0.6).save(OUT / 'psp_wave_a.png')
    ribbon(12, [(1, 90, 2.4), (2, 45, 0.2), (4, 10, 1.0)], 180, 1.6, 34, 20, 2.2).save(OUT / 'psp_wave_b.png')
    for i, c in enumerate(MONTHS, 1):
        backdrop(c).save(OUT / f'psp_bg_{i:02d}.png')
    print('PSP wave + backdrops written to', OUT)
