# -*- coding: utf-8 -*-
"""Deterministic synthetic photo used by regression tests (no personal sample needed)."""
import numpy as np
from PIL import Image, ImageDraw


def make_sample_image(path: str, w: int = 1080, h: int = 1398) -> str:
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = (88 + 55 * np.sin(x / 85.0) + 70 * (x / w) + 28 * np.cos(y / 47.0))
    g = (105 + 45 * np.cos(y / 70.0) + 55 * (y / h) + 25 * np.sin(x / 39.0))
    b = (118 + 40 * np.sin((x + y) / 120.0) + 45 * np.cos((x - y) / 95.0) + 30 * (1 - y / h))
    arr = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(img)
    rng = np.random.RandomState(2026)
    palette = [(226, 92, 84), (62, 132, 196), (244, 191, 76), (72, 170, 126),
               (248, 246, 240), (54, 62, 78), (142, 96, 172)]
    for i in range(28):
        x0 = int(rng.randint(0, w - 120))
        y0 = int(rng.randint(0, h - 120))
        ww = int(rng.randint(70, 300))
        hh = int(rng.randint(60, 260))
        col = palette[i % len(palette)]
        if i % 3 == 0:
            d.ellipse([x0, y0, x0 + ww, y0 + hh], fill=col)
        elif i % 3 == 1:
            d.rectangle([x0, y0, min(w - 1, x0 + ww), min(h - 1, y0 + hh)], fill=col)
        else:
            d.line([x0, y0, min(w - 1, x0 + ww * 2), min(h - 1, y0 + hh * 2)],
                   fill=col, width=int(rng.randint(8, 24)))
    for i in range(180):
        cx = int(rng.randint(0, w))
        cy = int(rng.randint(0, h))
        d.ellipse([cx, cy, cx + 5, cy + 5], fill=palette[i % len(palette)])
    img.save(path, "JPEG", quality=92)
    return path