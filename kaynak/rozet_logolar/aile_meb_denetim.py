# Checks of the ALFA 202502 (meb) / ALFA FRC 8084 (frc) logo family: formats, PNG sizes, vector only (no images / fonts), CMYK only in the print
# files, colour render against the Python design, badge diameter and centring on the A4 sheets. + one contact sheet.
#   python aile_meb_denetim.py <meb|frc>
import glob
import os
import re

import numpy as np
import pymupdf
from PIL import Image

import rozet_tasarim as T
from aile_meb import KEY, NAME, OUT

files = [f.replace("\\", "/") for f in glob.glob(OUT + "**/*.*", recursive=True)]
print(len(files), "dosya, %.0f MB" % (sum(os.path.getsize(f) for f in files) / 1e6), "| en buyuk %.1f MB" % (max(map(os.path.getsize, files)) / 1e6))
bad = []
for d in sorted({os.path.dirname(f) for f in files}):
    ext = {}
    for f in files:
        if os.path.dirname(f) == d:
            k = "CMYK" if "CMYK" in f else os.path.splitext(f)[1]; ext[k] = ext.get(k, 0) + 1
    print("  ", d[len(OUT):], ext)
for f in files:
    if f.endswith((".pdf", ".ai")) and "Kilavuz" not in f:  # the guide is a document with text
        doc = pymupdf.open(f); pg = doc[0]
        if pg.get_images() or pg.get_fonts():
            bad.append("gorsel/font: " + f[len(OUT):])
        if "CMYK" in f:
            txt = b"".join(doc.xref_stream(x) or b"" for x in range(1, doc.xref_length()) if doc.xref_is_stream(x) and (doc.xref_get_key(x, "Subtype")[1] == "/Form" or x in pg.get_contents()))
            if re.search(rb"\s(rg|RG)\s", txt):
                bad.append("CMYK dosyada RGB: " + f[len(OUT):])
    if f.endswith(".svg"):
        t = open(f, encoding="utf-8").read()
        if re.search("<image|<text|<tspan|font-family|@font-face", t):
            bad.append("svg gorsel/yazi: " + f[len(OUT):])
    m = re.search(r" (\d+)px\.png$", f)
    if m and Image.open(f).size != (int(m.group(1)),) * 2:
        bad.append("png olcu: %s %s" % (f[len(OUT):], Image.open(f).size))
# colour logo against the design preview
sp = os.path.join(T.TMP, KEY + ".svg"); rp = os.path.join(T.TMP, KEY + "_2048.png"); T.render(sp, rp, 2048)
a = np.asarray(Image.open(rp).convert("RGBA")).astype(int); b = np.asarray(Image.open(OUT + "Logo/Renkli/%s - Logo - Renkli 2048px.png" % NAME).convert("RGBA")).astype(int)
dif = np.abs(a - b).max(2)
print("tasarim-Illustrator farki: ortalama %.2f, >60 olan piksel %%%.3f" % (dif.mean(), 100 * (dif > 60).mean()))
# one-colour files: only one ink, and the two complement each other inside the disc
for n, c in (("lacivert", (0, 58, 111)), ("beyaz", (255, 255, 255))):
    q = np.asarray(Image.open(OUT + "Logo/Tek renk %s/%s - Logo - Tek renk %s 1024px.png" % (n, NAME, n)).convert("RGBA")).astype(int)
    s = q[q[..., 3] == 255][:, :3]
    print("tek renk", n, "en buyuk renk sapmasi", np.abs(s - c).max(), "kaplama %%%.1f" % (100 * (q[..., 3] > 127).mean()))
# sheets
px = 600 / 25.4
for n, bg in (("Beyaz zemin", (255, 255, 255)), ("Lacivert zemin", (0, 58, 111))):
    im = np.asarray(Image.open(OUT + "Rozet A4/%s - Rozet A4 70 mm - %s 600dpi.png" % (NAME, n)).convert("RGB")).astype(int)
    r = []
    for cy in (56.75, 148.5, 240.25):
        for cx in (70 / 3 + 35, 210 - 70 / 3 - 35):
            x0, y0 = round((cx - 30) * px), round((cy - 30) * px); sub = im[y0:y0 + round(60 * px), x0:x0 + round(60 * px)]
            ys, xs = np.nonzero(np.abs(sub - bg).sum(2) > 60); X = (xs + x0 + .5) / px - cx; Y = (ys + y0 + .5) / px - cy
            k = np.hypot(X, Y) < 33; r.append((2 * np.hypot(X, Y)[k].max(), X[k].min() + X[k].max(), Y[k].min() + Y[k].max()))
    r = np.array(r); print("A4", n, im.shape[1::-1], "cap %.2f-%.2f mm, ortadan sapma en cok %.3f mm" % (r[:, 0].min(), r[:, 0].max(), np.abs(r[:, 1:]).max() / 2))
print("SORUN:" if bad else "sorun yok", *bad, sep="\n  " if bad else " ")
# contact sheet
P = ["Logo/Renkli/ALFA 202502 - Logo - Renkli", "Logo/Koyu zemin/ALFA 202502 - Logo - Koyu zemin", "Logo/Tek renk lacivert/ALFA 202502 - Logo - Tek renk lacivert",
     "Logo/Tek renk beyaz/ALFA 202502 - Logo - Tek renk beyaz", "Logo Kare/Renkli/ALFA 202502 - Logo Kare - Renkli", "Logo Kare/Koyu zemin/ALFA 202502 - Logo Kare - Koyu zemin"]
o = Image.new("RGB", (1000, 760), (120, 125, 132))
for i, p in enumerate(P):
    q = Image.open(OUT + p.replace("ALFA 202502", NAME) + " 512px.png").convert("RGBA").resize((240, 240), Image.LANCZOS)
    o.paste(q, (6 + i % 4 * 249, 6 + i // 4 * 375), q)
for i, n in enumerate(("Beyaz zemin", "Lacivert zemin")):
    q = Image.open(OUT + "Rozet A4/%s - Rozet A4 70 mm - %s 300dpi.png" % (NAME, n)).resize((240, 339), Image.LANCZOS); o.paste(q, (6 + (2 + i) * 249, 381))
o.save(os.path.join(T.TMP, "aile_%s_kontrol.png" % KEY))
