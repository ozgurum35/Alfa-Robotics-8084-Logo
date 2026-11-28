# The red 3D-printed number plate on the robot (user 2026-11-29: "iki tekerin arasına profilin üstüne ... kırmızı
# dikdörtgen plastik, üzerine kabartmalı 202502 (beyaz)"): a box on the outer face of the right side channel
# (robot axes mm, x = 180) between the two wheels, with the number raised from it. Pure vector, drawn over the robot;
# visibility() checks on the STEP mesh that nothing on the robot stands before it.
#   python plaka.py   -> the share of the plate seen from the badge's view
import json
import math

import numpy as np
from fontTools.ttLib import TTFont

import rozet_tasarim as T
from rozet_tasarim import Art, CubicPen, ccw, cw, flat, poly, tidy, xform

C30 = math.cos(math.radians(30))
X0, TH = 180.0, 4.0                                      # channel face, plate thickness
YA, YB, ZA, ZB = 50.0, -68.0, -23.0, 23.0                # screen left / right end (y), bottom / top; in the free stretch
                                                         # 59 .. -85 between the wheels, 4 mm left of its first place (user)
RAISE, PAD, SQUASH = 3.0, 6.0, 1.0                       # raised letters: height off the plate, side margin, width factor
FONT = "C:/Windows/Fonts/arialbd.ttf"                    # Classic Robot was not readable at this size (user 2026-11-29)
for _n, _rgb in {"Plaka Kırmızı": (214, 32, 39), "Plaka Kırmızı Açık": (240, 84, 80), "Plaka Kırmızı Koyu": (160, 18, 26),
                 "Plaka Kontur": (84, 8, 14), "Plaka Yazı Yan": (140, 84, 90)}.items():
    T.COL[_n] = (_rgb, T._cmyk(_rgb))


def iso(x, y, z):
    return ((x - y) * C30, z - 0.5 * (x + y))


def visibility():
    import robot_step as R
    M = json.load(open(R.SRC + "/parts.json", encoding="utf-8")); D = np.load(R.SRC + "/parts.npz")
    V = R.to_robot(D["V"].astype(float)); F = D["F"]; n = len(V)
    q = [(X0 + TH, y, z) for y, z in ((YA, ZA), (YB, ZA), (YB, ZB), (YA, ZB))]
    V = np.vstack([V, q]); F = np.vstack([F, [[n, n + 1, n + 2], [n, n + 2, n + 3]]])
    lab = np.ones(len(F), np.int32); lab[-2:] = 2
    P = np.c_[(V[:, 0] - V[:, 1]) * C30, V[:, 2] - 0.5 * (V[:, 0] + V[:, 1])]
    lo = P[-4:].min(0) - 3; hi = P[-4:].max(0) + 3; k = 2.0
    S = np.c_[(P[:, 0] - lo[0]) * k, (hi[1] - P[:, 1]) * k]; W, H = (int(v) for v in (hi - lo) * k + 1)
    near = ((S[F].max(1) > 0) & (S[F].min(1) < [W, H])).all(1)
    L = R.zraster(S, V.sum(1), F[near], lab[near], W, H)
    A = R.zraster(S, V.sum(1), F[-2:], lab[-2:], W, H)
    seen = (L == 2) & (A == 2); hid = (A == 2) & (L != 2)
    cols = np.nonzero(hid.any(0))[0]
    return seen.sum() / (A == 2).sum(), [round(c / k + lo[0], 1) for c in (cols[:1].tolist() + cols[-1:].tolist())], lo, hi


def glyphs():
    """Number outlines on the plate: (y, z) per point, reading along -y (left to right on screen), as wide as the plate
    less the margins and centred on it by their real extent."""
    f = TTFont(FONT); gs = f.getGlyphSet(); cm = f.getBestCmap(); x = 0.0; out = []
    tr = 0.02 * f["head"].unitsPerEm
    for c in "202502":
        pen = CubicPen(gs); gs[cm[ord(c)]].draw(pen)
        out.append([xform(s, lambda q, x=x: (x + q[0], q[1])) for s in pen.out]); x += gs[cm[ord(c)]].width + tr
    P = np.vstack([flat(s, 12) for g in out for s in g]); lo, hi = P.min(0), P.max(0); m = (lo + hi) / 2
    k = (YA - YB - 2 * PAD) / (hi[0] - lo[0]); kz = k / SQUASH; cy, cz = (YA + YB + RAISE) / 2, (ZA + ZB + RAISE) / 2   # raised letters lean right-down on screen: half of it taken back
    return [[tidy(xform(s, lambda q: (cy - (q[0] - m[0]) * k, cz + (q[1] - m[1]) * kz))) for s in g] for g in out]


def draw(art, g, place):
    import rozet_yeni
    S, ox, oy = place
    B = lambda x, y, z: (ox + S * iso(x, y, z)[0], oy + S * iso(x, y, z)[1])
    X1 = X0 + TH; e = 0.5
    face = lambda pts: ccw(poly([B(*p) for p in pts]))
    outl = [(X1, YB, ZA), (X1, YB, ZB), (X0, YB, ZB), (X0, YA, ZB), (X0, YA, ZA), (X1, YA, ZA)]
    c = np.mean([B(*p) for p in outl], 0); grow = []        # contour: the plate's outline grown by e mm
    P = np.array([B(*p) for p in outl]); P = P if T.area(poly([tuple(q) for q in P])) > 0 else P[::-1]
    for i in range(len(P)):
        d1 = P[i] - P[i - 1]; d2 = P[(i + 1) % len(P)] - P[i]
        n1 = np.array([d1[1], -d1[0]]) / np.hypot(*d1); n2 = np.array([d2[1], -d2[0]]) / np.hypot(*d2)
        grow.append(tuple(P[i] + (n1 + n2) * e * S / (1 + n1 @ n2)))
    Art.item(g, "Plaka kontur", "Plaka Kontur", [ccw(poly(grow))])
    Art.item(g, "Plaka üst", "Plaka Kırmızı Açık", [face([(X1, YA, ZB), (X1, YB, ZB), (X0, YB, ZB), (X0, YA, ZB)])])
    Art.item(g, "Plaka yan", "Plaka Kırmızı Koyu", [face([(X1, YA, ZA), (X1, YA, ZB), (X0, YA, ZB), (X0, YA, ZA)])])
    Art.item(g, "Plaka yüz", "Plaka Kırmızı", [face([(X1, YA, ZA), (X1, YB, ZA), (X1, YB, ZB), (X1, YA, ZB)])])
    # raised number: side walls (one quad per outline step that faces the viewer), then the white faces
    top = X1 + RAISE; walls, tops = [], []
    for gl in glyphs():
        for sub in gl:
            Q = flat(sub, 6)
            for a, b in zip(Q, np.roll(Q, -1, 0)):
                q = [B(X1, *a), B(X1, *b), B(top, *b), B(top, *a)]
                if abs(T.area(poly(q))) > 0.06:
                    walls.append(ccw(poly(q)))
            m = xform(sub, lambda p: B(top, *p)); tops.append(m)
    Art.item(g, "Plaka yazı yan", "Plaka Yazı Yan", walls)
    big = max(range(len(tops)), key=lambda i: abs(T.area(tops[i])))
    sg = T.area(tops[big]) > 0                               # outlines ccw, counters the other way
    Art.item(g, "Plaka yazı", "Beyaz", [rozet_yeni.tidy_mid(t if sg else T.reverse(t)) for t in tops])


if __name__ == "__main__":
    v, cols, lo, hi = visibility()
    w = [p[0] for gl in glyphs() for s in gl for p in flat(s, 4)]
    print("görünen %.1f%%, örtülen sütunlar %s (plaka %.1f..%.1f); yazı %.1f mm" % (100 * v, cols, lo[0] + 3, hi[0] - 3, max(w) - min(w)))
