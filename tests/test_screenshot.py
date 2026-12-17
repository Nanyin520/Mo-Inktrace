# -*- coding: utf-8 -*-
"""Regression: watermark survives half / enlarged / cropped screenshots (new v2 engine + locate)."""
import os, sys, tempfile, time
os.environ["INKTRACE_DATA_DIR"] = tempfile.mkdtemp(prefix="inktrace_shot_")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from inktrace import core
from sample_utils import make_sample_image

tmp = tempfile.mkdtemp(prefix="shot_")
orig = os.environ.get("INKTRACE_TEST_SAMPLE", "")
if not orig or not os.path.exists(orig):
    orig = make_sample_image(os.path.join(tmp, "orig.jpg"))

res = core.embed_image(orig, recipient="回归测试-截图", channel="test", out_format="jpeg", out_dir=tmp)
im = Image.open(res.output_path).convert("RGB")
W, H = im.size
s = int(W * 0.49)
small = im.resize((s, max(1, int(H * s / W))), Image.LANCZOS)

cases = {}
# 1) viewer border + enlarged screenshot style: paste resized viewer onto larger canvas with border
canvas = Image.new("RGB", (int(small.width * 1.07), int(small.height * 1.19)), (240, 240, 240))
canvas.paste(small, (int(small.width * 0.025), int(small.height * 0.15)))
cases["viewer_enlarged"] = canvas
# 2) bottom half of viewer
cases["bottom_half"] = small.crop((0, int(small.height * 0.45), small.width, small.height))
# 3) right half
cases["right_half"] = small.crop((int(small.width * 0.46), 0, small.width, small.height))
# 4) cropped & scaled smaller
c = small.crop((int(small.width * 0.11), int(small.height * 0.12), int(small.width * 0.89), int(small.height * 0.87)))
cases["cropped_small"] = c

ok = True
for name, img in cases.items():
    p = os.path.join(tmp, name + ".png")
    img.save(p)
    t0 = time.time()
    r = core.trace_image(p)
    hit = r.get("hit")
    dt = time.time() - t0
    good = bool(hit and hit.get("code") == res.code)
    ok = ok and good
    print("%-16s hit=%s method=%s %.1fs" % (name, hit.get("code") if hit else None, r.get("method"), dt))
assert ok, "screenshot trace regression failed"
print("SCREENSHOT TEST OK", res.code)