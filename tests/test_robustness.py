# -*- coding: utf-8 -*-
"""Regression: rotation/mirror (8 orientations), brush strokes and mosaic patches."""
import os, sys, tempfile, random
os.environ["INKTRACE_DATA_DIR"] = tempfile.mkdtemp(prefix="inktrace_rob_")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw
from inktrace import core
from sample_utils import make_sample_image

tmp = tempfile.mkdtemp(prefix="rob_")
orig = os.environ.get("INKTRACE_TEST_SAMPLE", "")
if not orig or not os.path.exists(orig):
    orig = make_sample_image(os.path.join(tmp, "orig.jpg"))

res = core.embed_image(orig, recipient="鲁棒性测试", channel="test", out_format="jpeg", out_dir=tmp)
base = Image.open(res.output_path).convert("RGB")
W, H = base.size


def check(name, img, ext="jpg", q=90):
    p = os.path.join(tmp, name + "." + ext)
    if ext in ("jpg", "jpeg"):
        img.save(p, quality=q)
    else:
        img.save(p)
    r = core.trace_image(p)
    h = r.get("hit")
    good = bool(h and h.get("code") == res.code)
    print("%-28s hit=%-9s method=%s" % (name, h.get("code") if h else None, r.get("method")))
    assert good, "failed: " + name


def brush(img, seed, n, width, alpha=255):
    rng = random.Random(seed)
    out = img.copy()
    ov = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cols = [(220, 60, 60), (40, 120, 220), (250, 210, 40), (40, 180, 90), (240, 240, 240), (30, 30, 30)]
    for _ in range(n):
        d.line([(rng.randint(0, W), rng.randint(0, H)), (rng.randint(0, W), rng.randint(0, H))],
               fill=rng.choice(cols) + (alpha,), width=width)
    frac = float((np.asarray(ov.split()[3].resize((270, 350))) > 0).mean())
    out = Image.alpha_composite(out.convert("RGBA"), ov).convert("RGB")
    return out, frac


# 1) brush strokes (opaque / translucent, various coverage)
for i, (n, wd, al) in enumerate([(25, 90, 255), (45, 110, 255), (40, 100, 180)]):
    b, frac = brush(base, 42 + i, n, wd, al)
    print("brush coverage ~%d%%" % int(frac * 100))
    check("brush_%d" % i, b)


# 2) mosaic patch (~20% and ~30% area) then rotation / mirror
def mosaic(img, fx, fy, mx, my, bs=16):
    out = img.copy()
    x0, y0 = int(W * fx), int(H * fy)
    x1, y1 = min(W, x0 + int(W * mx)), min(H, y0 + int(H * my))
    reg = out.crop((x0, y0, x1, y1))
    small = reg.resize((max(1, (x1 - x0) // bs), max(1, (y1 - y0) // bs)), Image.BILINEAR)
    out.paste(small.resize((x1 - x0, y1 - y0), Image.NEAREST), (x0, y0))
    return out


m1 = mosaic(base, 0.05, 0.05, 0.45, 0.45)
m2 = mosaic(base, 0.2, 0.15, 0.55, 0.55)
T = Image.Transpose
check("mosaic20_plain", m1)
for nm, op in [("rot90", T.ROTATE_90), ("rot180", T.ROTATE_180), ("rot270", T.ROTATE_270),
               ("mirror_h", T.FLIP_LEFT_RIGHT), ("mirror_v", T.FLIP_TOP_BOTTOM)]:
    check("mosaic20_" + nm, m1.transpose(op))
check("mosaic30_rot180", m2.transpose(T.ROTATE_180))

# 3) plain 90/180/270 rotations and mirrors
for nm, op in [("rot90", T.ROTATE_90), ("rot180", T.ROTATE_180), ("rot270", T.ROTATE_270),
               ("mirror_h", T.FLIP_LEFT_RIGHT), ("mirror_v", T.FLIP_TOP_BOTTOM),
               ("transpose", T.TRANSPOSE), ("transverse", T.TRANSVERSE)]:
    check("plain_" + nm, base.transpose(op), q=92)

print("ROBUSTNESS TEST OK", res.code)