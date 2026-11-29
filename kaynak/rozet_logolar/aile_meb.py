# Data and PNGs of the ALFA 202502 (meb) and ALFA FRC 8084 (frc) logo families (user 2026-11-29: "logo orjinal alfa logosu gibi üretilecek"), the same
# set as the ALFA 8084 emblem family: Renkli, Koyu zemin, Tek renk lacivert / beyaz, Kare, Profil, Rozet A4.
#   python aile_meb.py <meb|frc> veri   -> kaynak/tmp/rozet/aile_<key>_data.jsx (then aile_meb.jsx in Illustrator, $.global.AILE = key)
#   python aile_meb.py <meb|frc> png    -> PNGs from the PDFs
import glob
import json
import os
import sys

import numpy as np
import pymupdf
from PIL import Image

import kurt_kaynak as KK
import rozet_tasarim as T

KEY = sys.argv[1]
NAME = {"meb": "ALFA 202502", "frc": "ALFA FRC 8084"}[KEY]
OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/%s surum ailesi/" % NAME
RES = 8                                                  # px per pt of the one-colour raster


def compact(sub):
    if all(n["i"] == n["p"] and n["o"] == n["p"] for n in sub):
        return {"s": 1, "p": [[round(c, 3) for c in n["p"]] for n in sub]}
    return {"p": [[round(c, 3) for c in (*n["p"], *n["i"], *n["o"])] for n in sub]}


def mono(svg):
    """The one-colour versions: dark areas of the badge (navy version) and light areas (white version), outlined from
    a fine rendering split at half luminance."""
    import robot_step
    png = os.path.join(T.TMP, "mono.png"); T.render(svg, png, int(2 * T.R0 * RES))
    A = np.asarray(Image.open(png).convert("RGBA")).astype(float)
    lum = A[..., :3] @ [0.299, 0.587, 0.114]; on = A[..., 3] > 127
    out = {}
    for name, M in (("lacivert", on & (lum < 128)), ("beyaz", on & (lum >= 128))):
        subs = []
        for loop in KK.contours(np.pad(M, 1)):
            P = np.array(loop, float) - 1
            if abs(KK.signed_area(P)) < 0.12 * RES * RES:    # specks under 0.12 pt2
                continue
            Q = robot_step.rdp(np.vstack([P, P[:1]]), 0.45)[:-1]
            if len(Q) >= 3:
                subs.append({"s": 1, "p": [[round(x / RES - T.R0, 3), round(T.R0 - y / RES, 3)] for x, y in Q]})
        out[name] = subs
        print("  tek renk", name, len(subs), "yol", sum(len(s["p"]) for s in subs), "nokta")
    return out


def veri():
    art = T.build(KEY)
    sp = os.path.join(T.TMP, KEY + ".svg"); T.svg(art, sp)
    plain = T.Art(art.name)                              # one colour (user): no glow, depth or faded tracks
    plain.groups = [dict(g, items=[i for i in g["items"] if "erinlik" not in i["name"]]) for g in art.groups
                    if g["name"] not in ("Kurt ışıma", "Devre")]
    msp = os.path.join(T.TMP, KEY + "_sade.svg"); T.svg(plain, msp)
    pack = lambda g: {"name": g["name"], "items": [{"name": i["name"], "color": i["color"], "subs": [compact(s) for s in i["subs"]]}
                                                  for i in g["items"]]}
    used = {it["color"] for g in art.groups for it in g["items"]}
    D = {"name": NAME, "R0": T.R0, "colors": {k: {"rgb": T.COL[k][0], "cmyk": T.COL[k][1]} for k in T.COL if k in used},
         "groups": [pack(g) for g in art.groups], "rozetDevre": pack(art.rozet_devre),
         "mono": mono(msp)}
    f = os.path.join(T.TMP, "aile_%s_data.jsx" % KEY)
    open(f, "w", encoding="utf-8-sig").write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n")
    print("veri %.1f MB" % (os.path.getsize(f) / 1e6))


def png():
    for pdf in sorted(glob.glob(OUT + "*/**/*.pdf", recursive=True)):
        if pdf.endswith("Baski CMYK.pdf"):
            continue
        page = pymupdf.open(pdf)[0]; base = pdf[:-4]
        if "Rozet A4" in pdf:
            # Illustrator's SVG has only a pt viewBox; give it the real A4 size
            t = open(base + ".svg", encoding="utf-8").read()
            if 'width="210mm"' not in t:
                a = t.index('viewBox="0 0 595.2'); t = t[:a] + 'width="210mm" height="297mm" ' + t[a:]
                open(base + ".svg", "w", encoding="utf-8").write(t)
            for dpi in (300, 600):
                px = page.get_pixmap(dpi=dpi, alpha=False); px.set_dpi(dpi, dpi); px.save("%s %ddpi.png" % (base, dpi))
            continue
        for w in (512, 1024, 2048, 4096):
            z = w / page.rect.width
            page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True).save("%s %dpx.png" % (base, w))
    os.makedirs(OUT + "Profil", exist_ok=True)
    for v, c in (("Renkli", "beyaz"), ("Koyu zemin", "lacivert")):
        page = pymupdf.open(OUT + "Logo Kare/%s/%s - Logo Kare - %s.pdf" % (v, NAME, v))[0]
        for w in (400, 1080, 2048, 4096):
            z = w / page.rect.width
            page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=False).save(OUT + "Profil/%s - Profil %s %dpx.png" % (NAME, c, w))


if __name__ == "__main__":
    {"veri": veri, "png": png}[sys.argv[2]]()
