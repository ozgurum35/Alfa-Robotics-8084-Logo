# Checks of the MEB badge design (user 2026-11-29): vector only, symmetry, thin lines, distances, contrast.
#   python denetim_1d.py [svg name]
import os
import re
import sys

import numpy as np

import rozet_tasarim as T
import rozet_yeni as Y
from rozet_tasarim import Art, flat

MM = 52.0 / (2 * T.R0)                                   # mm per pt on the 52 mm badge
sp = os.path.join(T.TMP, (sys.argv[1] if len(sys.argv) > 1 else "meb") + ".svg")
t = open(sp, encoding="utf-8").read()
print("SVG: path %d, image %d, text %d, stroke %d, gradient/filter %d, opacity %d" % (
    t.count("<path"), t.count("<image"), t.count("<text"), t.count("stroke"), len(re.findall("Gradient|<filter", t)), t.count("opacity")))

art = Y.meb_badge()
G = {g["name"]: g for g in art.groups}
print("gruplar:", [(g["name"], len(g["items"])) for g in art.groups])

# symmetry of the wolf: largest distance between a point and the nearest point of the mirrored item
worst = {}
for gn in ("Kurt ışıma", "Kurt"):
    for it in G[gn]["items"]:
        if it["name"] == "Derinlik":
            continue
        P = np.vstack([flat(s, 10) for s in it["subs"]]); Q = P * [-1, 1] + [2 * -78, 0]
        d = max(float(np.hypot(*(P - q).T).min()) for q in Q)
        worst[it["name"]] = max(worst.get(it["name"], 0), d)
print("simetri (pt, en büyük sapma):", {k: round(v, 3) for k, v in worst.items() if not k.startswith("Işıma")},
      "ışıma %.4f" % max(v for k, v in worst.items() if k.startswith("Işıma")))

# circle, ring, title
P = np.vstack([flat(s, 24) for it in G["Zemin"]["items"] for s in it["subs"]]); r = np.hypot(*P.T); print("daire yarıçap %.3f..%.3f" % (r.min(), r.max()))
P = np.vstack([flat(s, 24) for it in G["Halka"]["items"] for s in it["subs"]]); r = np.hypot(*P.T); print("halka yarıçap %.3f..%.3f" % (r.min(), r.max()))
P = np.vstack([flat(s, 12) for it in G["Yazı"]["items"] for s in it["subs"]]); r = np.hypot(*P.T); a = np.degrees(np.arctan2(P[:, 0], P[:, 1]))
print("yazı yarıçap %.1f..%.1f, açı %.2f..%.2f (orta sapması %.2f°), halka ile boşluk %.1f pt" % (r.min(), r.max(), a.min(), a.max(), (a.min() + a.max()) / 2, 289 - r.max()))

# tracks: distance to the title and to each other's neighbours
L = [np.vstack([flat(s, 8) for s in it["subs"]]) for it in G["Devre"]["items"]]
TT = P
def mind(A, B):
    return float(min(np.hypot(*(B - q).T).min() for q in A))
def dense(sub):
    Q = flat(sub, 8); out = []
    for p, q in zip(Q, np.roll(Q, -1, 0)):
        n = max(1, int(np.hypot(*(q - p)) / 2)); out += [p + (q - p) * k / n for k in range(n)]
    return np.array(out)
print("devre-yazı en yakın %.1f pt" % min(mind(np.vstack([dense(s) for s in it["subs"]]), TT) for it in G["Devre"]["items"]))
print("devre hat 1.3 pt = %.3f mm, ped dış 6.4 pt = %.2f mm (52 mm rozet)" % (1.3 * MM, 6.4 * MM))
import plaka
z = np.array([p for q in plaka.glyphs() for s in q for p in flat(s, 8)]); hz = np.ptp(z[:, 1]) * Y.robot_place(280, 0, 0)[0]
print("plaka yazısı yüksekliği %.1f mm model = %.2f pt = %.2f mm; kurt kenarı 3.4 pt = %.2f mm; başlık 38 pt = %.2f mm; rozet devresi 1.8 pt = %.3f mm" % (np.ptp(z[:, 1]), hz, hz * MM, 3.4 * MM, 38 * MM, 1.8 * MM))
iss, nsub = T.audit(art); print("vektör denetimi: %d alt yol, %d sorun" % (nsub, len(iss)), iss[:8])

# short segments and needle corners (under 8 degrees) per item
for g in art.groups:
    for it in g["items"]:
        sh = nd = 0
        for s in it["subs"]:
            Q = np.array([n["p"] for n in s]); d1 = Q - np.roll(Q, 1, 0); d2 = np.roll(Q, -1, 0) - Q
            l1, l2 = np.hypot(*d1.T), np.hypot(*d2.T); sh += int((l2 < 0.15).sum())
            c = -(d1 * d2).sum(1) / np.maximum(l1 * l2, 1e-9); nd += int((c > np.cos(np.radians(8))).sum())
        if (sh or nd) and g["name"] != "Robot":
            print("  %s / %s: kısa parça(<0,15 pt) %d, iğne köşe(<8°) %d" % (g["name"], it["name"], sh, nd))
small = {}
for g in art.groups:
    n = sum(1 for it in g["items"] for s in it["subs"] if abs(T.area(s)) < 1.0)
    if n:
        small[g["name"]] = n
print("1 pt² altı alan sayısı:", small)

# contrast (WCAG)
def lum(c):
    v = [x / 255 for x in T.COL[c][0]]; v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
def cr(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True); return (x + 0.05) / (y + 0.05)
N_ = "ALFA Lacivert"
for n, a, b in (("başlık", "Beyaz", N_), ("halka", "ALFA Açık Mavi", N_), ("silik devre", "Devre Silik", N_), ("plaka yazısı", "Beyaz", "Plaka Kırmızı"),
                ("plaka/zemin", "Plaka Kırmızı", N_), ("plaka/profil", "Plaka Kırmızı", "Alüminyum Koyu"), ("kurt mavi", "ALFA Açık Mavi", N_),
                ("mavi/beyaz tüy", "Beyaz", "ALFA Açık Mavi"), ("buz/beyaz", "Beyaz", "ALFA Buz"), ("derinlik/zemin", N_, "Kurt Derinlik"), ("plaka kenar yazı yanı", "Plaka Yazı Yan", "Plaka Kırmızı")):
    print("kontrast %-22s %.2f:1" % (n, cr(a, b)))
# small sizes
from PIL import Image
o = Image.new("RGB", (560, 270), "white"); x = 5
for w in (256, 128, 64, 48, 32):
    T.render(sp, os.path.join(T.TMP, "b.png"), w); a = Image.open(os.path.join(T.TMP, "b.png")).convert("RGBA"); o.paste(a, (x, 5), a); x += w + 5
o.save(os.path.join(T.TMP, "kucuk.png"))
