# Sample sheet for the wolf's eyes with the smoke flame (user 2026-11-28: "gözleri beğenmedim, 5 örnek daha göster"):
# the eye region for every eye style of kurt_alev.EYES.
#   python kurt_ornek.py   -> kaynak/tmp/rozet/kurt_ornekler.png
import os

import pymupdf
from PIL import Image, ImageDraw, ImageFont

import kurt
import kurt_alev
from rozet_tasarim import Art, TMP, svg

tiles = []
for e, E in kurt_alev.EYES.items():
    kurt_alev.OPT.update(eye=e, flame="duman")
    a = Art("ornek"); kurt.head(a)
    sp = os.path.join(TMP, "ornek.svg"); svg(a, sp)
    p = pymupdf.open(sp)[0]; Wp = p.rect.width; z = 1500 / (300 * Wp / 600)
    clip = pymupdf.Rect(Wp * 0.5 - 150 * Wp / 600, Wp * 0.5 - 95 * Wp / 600, Wp * 0.5 + 150 * Wp / 600, Wp * 0.5 + 30 * Wp / 600)
    fn = os.path.join(TMP, "ornek_%s.png" % e)
    p.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=clip).save(fn)
    tiles.append((e, E["name"], Image.open(fn).convert("RGB")))
tw, th = tiles[0][2].size
cols = 2; rows = (len(tiles) + 1) // 2
sheet = Image.new("RGB", (cols * (tw + 16), rows * (th + 50)), "white"); d = ImageDraw.Draw(sheet)
font = ImageFont.truetype("arial.ttf", 30)
for i, (e, name, im) in enumerate(tiles):
    x = (i % cols) * (tw + 16); y = (i // cols) * (th + 50)
    d.text((x + 8, y + 8), "%s  %s" % (e, name), fill="black", font=font)
    sheet.paste(im, (x, y + 46))
sheet.save(os.path.join(TMP, "kurt_ornekler.png"))
print(sheet.size)
