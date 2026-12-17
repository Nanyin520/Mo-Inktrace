# -*- coding: utf-8 -*-
"""Generate installer wizard artwork from assets/icon.png (sidebar + small header)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
INST = os.path.join(ROOT, "installer")
os.makedirs(INST, exist_ok=True)
ICON = os.path.join(ROOT, "assets", "icon.png")


def font(size, bold=False):
    for p in (r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
              r"C:\Windows\Fonts\simhei.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# ---- 164x314 sidebar ----
W, H = 164, 314
img = Image.new("RGB", (W, H), (14, 34, 46))
d = ImageDraw.Draw(img)
for y in range(H):
    k = y / (H - 1)
    d.line([(0, y), (W, y)], fill=(int(14 + 6 * k), int(34 + 34 * k), int(46 + 26 * k)))

ic = Image.open(ICON).convert("RGBA").resize((112, 112), Image.LANCZOS)
img.paste(ic, ((W - 112) // 2, 46), ic)

def center(text, y, f, fill):
    box = d.textbbox((0, 0), text, font=f)
    d.text(((W - (box[2] - box[0])) // 2, y), text, font=f, fill=fill)

center("墨隐", 168, font(28, True), (238, 248, 246))
center("Mo-Inktrace", 206, font(16, True), (150, 225, 216))
d.line([(36, 238), (W - 36, 238)], fill=(90, 160, 160), width=1)
center("By Nanyin", 250, font(15, True), (242, 242, 242))
center("github.com/Nanyin520", 280, font(10), (170, 200, 200))
img.save(os.path.join(INST, "wizard.bmp"), "BMP")

# ---- 55x55 small wizard header icon ----
small = Image.new("RGB", (55, 55), (14, 34, 46))
s = Image.open(ICON).convert("RGBA").resize((49, 49), Image.LANCZOS)
small.paste(s, (3, 3), s)
small.save(os.path.join(INST, "wizard_small.bmp"), "BMP")
print("wizard images written")