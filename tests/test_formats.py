import os, sys, tempfile
os.environ["INKTRACE_DATA_DIR"] = tempfile.mkdtemp(prefix="inktrace_fmt_")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw
from inktrace import core

tmp = tempfile.mkdtemp()


def make_img(w, h, mode="RGB"):
    yy, xx = np.mgrid[0:h, 0:w]
    a = np.zeros((h, w, 3), dtype=np.float64)
    a[..., 0] = 100 + 100 * xx / w
    a[..., 1] = 80 + 120 * yy / h
    a[..., 2] = 140 - 70 * xx / w + 50 * yy / h
    rng = np.random.default_rng(5)
    a += rng.normal(0, 10, (h, w, 3))
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    if mode == "RGBA":
        im = im.convert("RGBA")
        im.putalpha(Image.linear_gradient("L").resize((w, h)))
    return im

# 1) JPEG in -> JPEG out
p1 = os.path.join(tmp, "photo.jpg")
im = make_img(1600, 1000)
d = ImageDraw.Draw(im); d.ellipse([200, 200, 600, 600], fill=(230, 60, 60)); d.rectangle([900, 100, 1300, 500], fill=(60, 180, 240))
im.save(p1, "JPEG", quality=88)
r1 = core.embed_image(p1, recipient="A", out_format="same", out_dir=os.path.join(tmp, "out"))
print("1 jpeg->jpeg: src=%d out=%d ratio=%.2f q=%s warn=%s" % (r1.source_size, r1.output_size, r1.output_size / r1.source_size, r1.quality, r1.warning))
t = core.trace_image(r1.output_path); assert t["hit"] and t["hit"]["code"] == r1.code
# 2) JPEG -> PNG
r2 = core.embed_image(p1, recipient="A", out_format="png", out_dir=os.path.join(tmp, "out"))
print("2 jpeg->png : src=%d out=%d ratio=%.2f warn=%s" % (r2.source_size, r2.output_size, r2.output_size / r2.source_size, r2.warning))
t = core.trace_image(r2.output_path); assert t["hit"] and t["hit"]["code"] == r2.code
# 3) PNG -> JPEG
p2 = os.path.join(tmp, "art.png")
im2 = make_img(1200, 900); im2.save(p2, "PNG")
r3 = core.embed_image(p2, recipient="B", out_format="jpeg", out_dir=os.path.join(tmp, "out"))
print("3 png->jpeg : src=%d out=%d ratio=%.2f q=%s warn=%s" % (r3.source_size, r3.output_size, r3.output_size / r3.source_size, r3.quality, r3.warning))
t = core.trace_image(r3.output_path); assert t["hit"] and t["hit"]["code"] == r3.code
# 4) RGBA PNG, alpha preserved
p3 = os.path.join(tmp, "alpha.png")
im3 = make_img(900, 700, "RGBA"); im3.save(p3, "PNG")
r4 = core.embed_image(p3, recipient="C", out_format="same", out_dir=os.path.join(tmp, "out"))
o4 = Image.open(r4.output_path)
print("4 rgba->png : mode=%s size=%s ratio=%.2f" % (o4.mode, o4.size, r4.output_size / r4.source_size))
assert o4.mode == "RGBA" and o4.getchannel("A").getextrema() != (255, 255)
t = core.trace_image(r4.output_path); assert t["hit"] and t["hit"]["code"] == r4.code
# 5) EXIF orientation 6
p4 = os.path.join(tmp, "rotated.jpg")
im4 = make_img(800, 500)
ex = Image.Exif(); ex[0x0112] = 6
im4.save(p4, "JPEG", quality=90, exif=ex.tobytes())
r5 = core.embed_image(p4, recipient="D", out_format="same", out_dir=os.path.join(tmp, "out"))
o5 = Image.open(r5.output_path)
oex = o5.getexif()
print("5 exif orient: out size=%s orientation_after=%s" % (o5.size, oex.get(0x0112)))
assert o5.size == (500, 800), "orientation not applied"
assert oex.get(0x0112) in (None, 1), "stale orientation tag kept"
t = core.trace_image(r5.output_path); assert t["hit"] and t["hit"]["code"] == r5.code
# 6) ledger verification
v = core.verify_ledger(); print("6 ledger:", v); assert v["ok"]
print("FORMATS TEST OK")