# PNGs of the round badges (transparent outside the circle) from the RGB PDFs made by rozet_logo.jsx, 512-4096 px.
#   python rozet_png.py
import glob
import os
import pymupdf

D = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Rozet Logolar/"
for pdf in sorted(glob.glob(D + "*.pdf")):
    if pdf.endswith("Baski CMYK.pdf"):
        continue
    page = pymupdf.open(pdf)[0]
    base = os.path.splitext(pdf)[0]
    for w in (512, 1024, 2048, 4096):
        z = w / page.rect.width
        page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True).save(f"{base} {w}px.png")
    print(os.path.basename(base), "PNG 512-4096 px")
