# -*- coding: utf-8 -*-
"""Generate assets/icon.png + assets/icon.ico from assets/icon_master.png."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
master = os.path.join(ASSETS, "icon_master.png")

img = Image.open(master).convert("RGBA")
# crop away the transparent outer margin so the glyph fills the icon canvas
alpha = img.getchannel("A")
bbox = alpha.point(lambda a: 255 if a > 8 else 0).getbbox()
if bbox:
    img = img.crop(bbox)
# pad to a square so the rounded tile stays centered
side = max(img.size)
canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
canvas.paste(img, ((side - img.size[0]) // 2, (side - img.size[1]) // 2), img)

icon_png = canvas.resize((512, 512), Image.LANCZOS)
icon_png.save(os.path.join(ASSETS, "icon.png"))
canvas.resize((256, 256), Image.LANCZOS).save(
    os.path.join(ASSETS, "icon.ico"),
    sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
)
print("icon written", canvas.size)