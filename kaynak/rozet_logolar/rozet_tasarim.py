# Round badge logos of ALFA 8084 drawn from scratch (user 2026-11-28): every shape is defined geometry, nothing is
# traced. Colours are the ALFA logo colours (+ the flag red), the title is Classic Robot Bold Italic (the logo font)
# as outlines, the white field is bounded by arcs concentric with the outer circle, the wolf head is mirror-symmetric
# about its own axis. Units: pt, badge centre at the origin, y up; outer circle radius R0.
#   python rozet_tasarim.py            -> rozet_<key>.json + kaynak/tmp/rozet/<key>_onizleme.png + audit
# rozet_logo.jsx draws the JSON in Illustrator.
import json
import math
import os
import sys

import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "..", "tmp", "rozet")
FONT = "E:/2026 masaüstü/Classic Robot/Classic Robot Bold Italic.otf"   # the ALFA logo font
R0 = 300.0
# ALFA logo colours (RGB for screen, CMYK as in the logo files) + flag red
COL = {
    "ALFA Lacivert": ((0, 58, 111), (100, 82, 36, 23)),
    "ALFA Açık Mavi": ((99, 196, 242), (58, 4, 1, 0)),
    "ALFA Buz": ((208, 233, 232), (22, 2, 12, 0)),
    "Beyaz": ((255, 255, 255), (0, 0, 0, 0)),
    "Türk Bayrağı Kırmızısı": ((227, 10, 23), (0, 99, 96, 0)),
    "Göz Yeşili": ((96, 214, 92), (60, 0, 80, 0)),        # the source wolf's eye green (sample option)
}


def _cmyk(rgb):
    """Plain RGB -> CMYK (percent), for the robots' shading colours (no logo colours among them)."""
    r, g, b = (v / 255 for v in rgb); k = 1 - max(r, g, b)
    if k >= 1:
        return (0, 0, 0, 100)
    return tuple(int(round(100 * v)) for v in ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))


# robot materials (user 2026-11-28: robots redrawn, shaded and detailed as in the sources): three tones each (top, the
# face to the lower left, the face to the lower right) and the contour
for _n, _rgb in {
    "Alüminyum Açık": (234, 236, 239), "Alüminyum": (198, 202, 208), "Alüminyum Koyu": (150, 155, 163),
    "Robot Kontur": (38, 40, 46),
    "Motor Gri": (112, 115, 121), "Motor Siyah": (60, 62, 67), "Motor Koyu": (34, 35, 39),
    "Kauçuk Açık": (104, 106, 111), "Kauçuk": (70, 72, 76), "Kauçuk Koyu": (44, 45, 48),
    "Çerçeve Açık": (162, 217, 241), "Çerçeve Mavi": (96, 166, 212), "Çerçeve Koyu": (56, 116, 171),
    "Robot Kontur Mavi": (18, 40, 72),
    "Tampon Açık": (188, 236, 249), "Tampon": (122, 206, 236), "Tampon Koyu": (72, 160, 206),
    "Kart Yeşil": (74, 152, 82), "Kart Yeşil Koyu": (42, 102, 56),
    "Kart Kırmızı": (204, 72, 56), "Kart Kırmızı Koyu": (142, 46, 40),
    "Kart Mavi": (40, 86, 140), "Kart Mavi Koyu": (24, 56, 98),
    "Kablo": (198, 112, 52), "Kablo Koyu": (140, 72, 34),
    "Pleksi Açık": (226, 240, 246), "Pleksi": (196, 220, 232), "Pleksi Koyu": (156, 186, 204),
    "Panel Beyaz": (243, 245, 248), "Panel Gri": (228, 231, 235), "Panel Koyu": (200, 205, 212),
    "Motor Sarı Açık": (255, 214, 92), "Motor Sarı": (240, 182, 40), "Motor Sarı Koyu": (196, 138, 22),
}.items():
    COL[_n] = (_rgb, _cmyk(_rgb))


# ------------------------------------------------------------------ path primitives
def N(p, i=None, o=None):
    p = (float(p[0]), float(p[1]))
    return {"p": p, "i": tuple(i) if i is not None else p, "o": tuple(o) if o is not None else p}


def arc_nodes(cx, cy, r, a0, a1):
    """Nodes of a circular arc, degrees, counter-clockwise when a1 > a0 (y up)."""
    n = max(1, math.ceil(abs(a1 - a0) / 90 - 1e-9)); d = (a1 - a0) / n; k = 4 / 3 * math.tan(math.radians(d) / 4)
    out = []
    for j in range(n + 1):
        a = math.radians(a0 + d * j); x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        tx, ty = -math.sin(a) * r * k, math.cos(a) * r * k
        out.append(N((x, y), (x - tx, y - ty), (x + tx, y + ty)))
    return out


class Path:
    """Closed path builder: start, line, arc (continuing from the current point), curve, close."""
    def __init__(self, p): self.n = [N(p)]

    def line(self, p):
        self.n[-1]["o"] = self.n[-1]["p"]; self.n.append(N(p)); return self

    def arc(self, cx, cy, r, a0, a1):
        a = arc_nodes(cx, cy, r, a0, a1)
        assert math.dist(a[0]["p"], self.n[-1]["p"]) < 1e-6, ("arc does not start at the current point", a[0]["p"], self.n[-1]["p"])
        self.n[-1]["o"] = a[0]["o"]; self.n.extend(a[1:]); return self

    def curve(self, c1, c2, p):
        self.n[-1]["o"] = tuple(c1); self.n.append(N(p, c2)); return self

    def close(self):
        n = self.n
        if len(n) > 1 and math.dist(n[-1]["p"], n[0]["p"]) < 1e-6:
            n[0]["i"] = n[-1]["i"]; n.pop()
        return n


def circle(cx, cy, r):
    a = arc_nodes(cx, cy, r, 90, 450); a[0]["i"] = a[-1]["i"]; a.pop(); return a


def poly(pts):
    return [N(p) for p in pts]


def smooth_poly(pts, t=0.0):
    """Closed polygon; t > 0 rounds every corner with a curve whose handles reach t of the way to the neighbours."""
    if t <= 0:
        return poly(pts)
    out = []
    n = len(pts)
    for k in range(n):
        a, b, c = np.array(pts[k - 1]), np.array(pts[k]), np.array(pts[(k + 1) % n])
        p0 = b + (a - b) * t; p1 = b + (c - b) * t
        out.append(N(p0, None, p0 + (b - p0) * 0.55)); out.append(N(p1, p1 + (b - p1) * 0.55, None))
    return out


def mirror(sub, ax=0.0):
    """Mirror image about x = ax, direction kept (reversed order, handles swapped)."""
    m = lambda q: (2 * ax - q[0], q[1])
    return [{"p": m(n["p"]), "i": m(n["o"]), "o": m(n["i"])} for n in reversed(sub)]


def xform(sub, f):
    return [{"p": f(n["p"]), "i": f(n["i"]), "o": f(n["o"])} for n in sub]


def reverse(sub):
    return [{"p": n["p"], "i": n["o"], "o": n["i"]} for n in reversed(sub)]


def area(sub):
    P = flat(sub, 8); x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def ccw(sub):
    return sub if area(sub) > 0 else reverse(sub)


def cw(sub):
    return sub if area(sub) < 0 else reverse(sub)


def flat(sub, n=16):
    pts = []
    for k in range(len(sub)):
        a, b = sub[k], sub[(k + 1) % len(sub)]
        P0, P1, P2, P3 = (np.array(v) for v in (a["p"], a["o"], b["i"], b["p"]))
        straight = np.allclose(P0, P1) and np.allclose(P2, P3)
        for t in (np.linspace(0, 1, 2, endpoint=False) if straight else np.linspace(0, 1, n, endpoint=False)):
            pts.append((1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3)
    return np.array(pts)


# ------------------------------------------------------------------ drawing model
class Art:
    def __init__(self, name):
        self.name = name; self.groups = []

    def group(self, name):
        g = {"name": name, "items": []}; self.groups.append(g); return g

    @staticmethod
    def item(g, name, color, subs, sym=None):
        g["items"].append({"name": name, "color": color, "subs": subs, "sym": sym})


# ------------------------------------------------------------------ title (font outlines on an arc)
class CubicPen(BasePen):
    def __init__(self, gs):
        super().__init__(gs); self.out = []; self.cur = None

    def _moveTo(self, p): self.cur = [N(p)]

    def _lineTo(self, p): self.cur.append(N(p))

    def _curveToOne(self, c1, c2, p):
        self.cur[-1]["o"] = tuple(c1); self.cur.append(N(p, c2))

    def _qCurveToOne(self, q, p):
        p0 = self.cur[-1]["p"]
        self._curveToOne((p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1])),
                         (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1])), p)

    def _closePath(self):
        c = self.cur
        if len(c) > 1 and math.dist(c[-1]["p"], c[0]["p"]) < 1e-9:
            c[0]["i"] = c[-1]["i"]; c.pop()
        self.out.append(c); self.cur = None

    _endPath = _closePath


def tidy(sub, eps=0.05):
    """Merges consecutive nodes closer than eps (font outlines carry a few): the first keeps its in-handle, the
    second's out-handle moves over."""
    out = [dict(n) for n in sub]
    k = 0
    while k < len(out) and len(out) > 3:
        a, b = out[k], out[(k + 1) % len(out)]
        if math.dist(a["p"], b["p"]) < eps:
            a["o"] = b["o"]; out.pop((k + 1) % len(out))
        else:
            k += 1
    return out


def title(text, cap, rb, track_em):
    """Glyph outlines set upright on an arc over the top, centred on the vertical axis (y up), with the font's own
    advance widths + track_em; cap = height of H (the font's OS/2 value is not its real cap height)."""
    f = TTFont(FONT); gs = f.getGlyphSet(); cm = f.getBestCmap()
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs); gs[cm[ord("H")]].draw(bp)
    s = cap / (bp.bounds[3] - bp.bounds[1]); upm = f["head"].unitsPerEm
    names = [cm[ord(c)] for c in text]
    adv = [gs[g].width * s for g in names]
    rm = rb + cap / 2
    track = track_em * upm * s
    pos, x = [], 0.0
    for i in range(len(names)):
        pos.append(x); x += adv[i] + track
    total = x - track
    out = []
    for i, g in enumerate(names):
        if text[i] == " ":
            continue
        pen = CubicPen(gs); gs[g].draw(pen)
        th = math.pi / 2 - (pos[i] + adv[i] / 2 - total / 2) / rm
        u = (math.cos(th), math.sin(th)); t = (math.sin(th), -math.cos(th))
        f2 = lambda q, i=i, u=u, t=t: ((rb + q[1] * s) * u[0] + (q[0] * s - adv[i] / 2) * t[0],
                                       (rb + q[1] * s) * u[1] + (q[0] * s - adv[i] / 2) * t[1])
        out.append((text[i], [tidy(xform(c, f2)) for c in pen.out]))
    return out, math.degrees(total / rm)


# ------------------------------------------------------------------ crescent and star (Türk Bayrağı Tüzüğü)
def crescent_star(cx, cy, G):
    """Round-badge centring as in bayrak_geo.jsx: (cx, cy) is the centre of the visible crescent + star group."""
    xo_, ro_, xi_, ri_, R_ = 0.5, 0.25, 0.5625, 0.2, 0.125
    sx_ = xi_ - ri_ + 1 / 3 + R_
    gc = ((xo_ - ro_) + (sx_ + R_ * math.cos(math.pi / 5))) / 2
    x0 = cx - gc * G
    xo, ro, xi, ri = x0 + xo_ * G, ro_ * G, x0 + xi_ * G, ri_ * G
    xt = (ro * ro - ri * ri + xi * xi - xo * xo) / (2 * (xi - xo)); yt = math.sqrt(ro * ro - (xt - xo) ** 2)
    ao = math.degrees(math.atan2(yt, xt - xo)); ai = math.degrees(math.atan2(yt, xt - xi))
    outer = arc_nodes(xo, cy, ro, ao, 360 - ao); inner = arc_nodes(xi, cy, ri, -ai, -360 + ai)
    outer[-1]["o"] = inner[0]["o"]; inner.pop(0)
    outer[0]["i"] = inner[-1]["i"]; inner.pop()
    cres = outer + inner
    R = R_ * G; r = R * math.cos(math.radians(72)) / math.cos(math.radians(36)); sx = x0 + sx_ * G
    star = [N((sx + (r if k % 2 else R) * math.cos(math.pi + k * math.pi / 5), cy + (r if k % 2 else R) * math.sin(math.pi + k * math.pi / 5))) for k in range(10)]
    return ccw(cres), ccw(star)


# ------------------------------------------------------------------ preview and audit
def svg(art, path):
    def d(sub):
        s = "M%.3f %.3f" % (sub[0]["p"][0], -sub[0]["p"][1])
        for k in range(len(sub)):
            a, b = sub[k], sub[(k + 1) % len(sub)]
            s += "C%.3f %.3f %.3f %.3f %.3f %.3f" % (a["o"][0], -a["o"][1], b["i"][0], -b["i"][1], b["p"][0], -b["p"][1])
        return s + "Z"
    body = []
    for g in art.groups:
        for it in g["items"]:
            rgb = COL[it["color"]][0]
            body.append('<path fill="rgb(%d,%d,%d)" fill-rule="nonzero" d="%s"/>' % (rgb + ("".join(d(s) for s in it["subs"]),)))
        if g.get("image"):
            import base64
            l, t, r, b = g["image"]["rect"]
            uri = "data:image/png;base64," + base64.b64encode(open(g["image"]["file"], "rb").read()).decode()
            body.append('<image x="%.3f" y="%.3f" width="%.3f" height="%.3f" preserveAspectRatio="none" xlink:href="%s"/>'
                        % (l, -t, r - l, t - b, uri))
    open(path, "w", encoding="utf-8").write('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="%g %g %g %g">%s</svg>' % (-R0, -R0, 2 * R0, 2 * R0, "".join(body)))


def render(svg_path, png_path, px):
    import pymupdf
    doc = pymupdf.open(svg_path); pg = doc[0]; z = px / pg.rect.width
    pg.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True).save(png_path)


def save_preview_only(art, key, box):
    """Preview of a part on its own (box = x, y, w, h in its units, y up) with the audit."""
    os.makedirs(TMP, exist_ok=True)
    sp = os.path.join(TMP, key + ".svg")
    svg(art, sp)
    t = open(sp, encoding="utf-8").read()
    x, y, w, h = box
    vb = "%g %g %g %g" % (x, -(y + h), w, h)
    t = t.replace('viewBox="%g %g %g %g">' % (-R0, -R0, 2 * R0, 2 * R0),
                  'viewBox="%s"><rect x="%g" y="%g" width="%g" height="%g" fill="rgb(0,58,111)"/>' % (vb, x, -(y + h), w, h), 1)
    open(sp, "w", encoding="utf-8").write(t)
    render(sp, os.path.join(TMP, key + "_onizleme.png"), 900)
    issues, nsub = audit(art)
    print(key, "alt yol", nsub, "|", "sorun yok" if not issues else "; ".join(issues))


def seg_x(p, q, r, s):
    d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
    if abs(d) < 1e-12:
        return False
    t = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d
    u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
    return 1e-6 < t < 1 - 1e-6 and 1e-6 < u < 1 - 1e-6


def audit(art):
    issues = []; nsub = 0
    for g in art.groups:
        for it in g["items"]:
            nm = g["name"] + " / " + it["name"]
            for si, sub in enumerate(it["subs"]):
                nsub += 1
                if len(sub) < 3 and not any(not np.allclose(n["p"], n["o"]) for n in sub):
                    issues.append("%s alt yol %d: 3'ten az nokta" % (nm, si))
                for k in range(len(sub)):
                    L = math.dist(sub[k]["p"], sub[(k + 1) % len(sub)]["p"])
                    if L < 0.05:
                        issues.append("%s alt yol %d: ust uste nokta %d (%.4f)" % (nm, si, k, L))
                P = flat(sub, 12); n = len(P); hits = 0
                for i in range(n):
                    for j in range(i + 2, n):
                        if i == 0 and j == n - 1:
                            continue
                        if seg_x(P[i], P[(i + 1) % n], P[j], P[(j + 1) % n]):
                            hits += 1
                if hits:
                    issues.append("%s alt yol %d kendini kesiyor (%d)" % (nm, si, hits))
                if abs(area(sub)) < 0.05:
                    issues.append("%s alt yol %d: alan ~0" % (nm, si))
            if it.get("sym") is not None:   # mirror-symmetric about x = sym: every point has a mirror point on the item
                ax = it["sym"]
                A = np.vstack([flat(s, 24) for s in it["subs"]]); M = A.copy(); M[:, 0] = 2 * ax - M[:, 0]
                dmax = 0.0
                for q in M[:: max(1, len(M) // 400)]:
                    dmax = max(dmax, float(np.min(np.hypot(A[:, 0] - q[0], A[:, 1] - q[1]))))
                if dmax > 0.05:
                    issues.append("%s: simetri sapmasi %.3f pt (eksen x = %.2f)" % (nm, dmax, ax))
    return issues, nsub


def save(art, key):
    os.makedirs(TMP, exist_ok=True)
    data = {"name": art.name, "R0": R0, "colors": {k: {"rgb": v[0], "cmyk": v[1]} for k, v in COL.items()},
            "groups": [{"name": g["name"], "items": [{"name": it["name"], "color": it["color"],
                        "subs": [[{"p": [round(c, 4) for c in n["p"]], "i": [round(c, 4) for c in n["i"]], "o": [round(c, 4) for c in n["o"]]} for n in s] for s in it["subs"]]}
                       for it in g["items"]], "image": g.get("image")} for g in art.groups]}
    with open(os.path.join(HERE, "rozet_%s_data.jsx" % key), "w", encoding="utf-8-sig") as fo:
        fo.write("// generated by rozet_tasarim.py\nvar ROZET_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
    sp = os.path.join(TMP, key + ".svg"); svg(art, sp); render(sp, os.path.join(TMP, key + "_onizleme.png"), 1000)
    issues, nsub = audit(art)
    print(key, "alt yol", nsub, "|", "sorun yok" if not issues else "\n  " + "\n  ".join(issues))


# ------------------------------------------------------------------ badge
# layout (pt, from the source images scaled to R0 = 300, then regularised): title ring inside RIN; white field = the
# disc RIN + the lower-left part out to RW (both concentric with the outer circle) below the line y = YN and left of
# the axis; the wolf's navy medallion is a circle tangent to that line and to the axis
# RIN 226.0 (user 2026-11-28): the white field cut in a smooth arc GAPW below the title (letters from r = 238.0 on)
L = dict(GAPW=12.0, RIN=226.0, RW=271.0, YN=110.6, AR=133.1, cap=36.0, rb=238.6, track=0.05, G=196.4, flagY=137.8, wolfS=0.86, wolfY=-67.0, flagX=100.0)


def background(art, k):
    """Navy disc and the white field. The white field (user): concentric with the title above (inner circle RIN) and,
    round the wolf, parallel to its outline (the convex hull of the head's border offset by GAPW, so the white does
    not reach between the ears); lower left out to RW below the step
    line y = YN, left of the axis x = 0 (navy right of it below the wolf's widest point). Traced from a fine raster
    of these exact shapes and fitted with smooth curves."""
    from PIL import Image, ImageDraw
    import kurt
    import kurt_kaynak as KK
    g = art.group("Zemin")
    Art.item(g, "Lacivert daire", "ALFA Lacivert", [ccw(circle(0, 0, R0))], sym=0.0)
    RIN, RW, YN, AR = L["RIN"], L["RW"], L["YN"], L["AR"]
    ac = (AR, YN - AR)                                    # the wolf's axis is at x = AR (as before)
    res = 5.0; n = int(2 * R0 * res)
    c = (np.arange(n) + 0.5) / res - R0
    X, Y = np.meshgrid(c, -c)
    r = np.hypot(X, Y)
    wb = hull(kurt.border_polygon(L["wolfS"], ac[0], L["wolfY"]))   # convex: no white between the ears (head top as before)
    im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im)
    P = [((x + R0) * res, (R0 - y) * res) for x, y in wb]
    rad = L["GAPW"] * res
    d.polygon(P, fill=255); d.line(P + [P[0]], fill=255, width=int(2 * rad), joint="curve")
    for p in P:
        d.ellipse((p[0] - rad, p[1] - rad, p[0] + rad, p[1] + rad), fill=255)
    wolf = np.asarray(im) > 0
    rows = np.nonzero(wolf.any(1))[0]
    left = np.array([np.argmax(wolf[i]) for i in rows])
    yc = -c[rows[np.argmin(left)]]                       # height of the wolf's widest point (left side)
    navy = wolf | ((X >= 0) & (Y <= yc))
    base = (r < RIN) | ((X < 0) & (Y < YN) & (r < RW))
    navy = KK.blur(navy.astype(float), 3.0 * res) > 0.5     # rounded corners where the parts meet
    white = base & ~navy
    f = lambda q: (q[0] / res - R0, R0 - q[1] / res)
    subs = []
    for loop in KK.contours(white):
        Q = np.array(loop, float)
        if abs(KK.signed_area(Q)) < 100 * res * res:
            continue
        subs.append(ccw([{kk: f(v) for kk, v in nd.items()} for nd in KK.chain_to_nodes(Q, True, 0.6)]))
    Art.item(g, "Beyaz alan", "Beyaz", subs)
    return ac


def hull(pts):
    """Convex hull (monotone chain), counter-clockwise."""
    P = sorted(set(map(tuple, pts)))
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def band(r, w, a0, a1):
    """Arc band of width w on radius r (concentric with the outer circle) from a0 to a1 degrees, round ends."""
    ro, ri = r + w / 2, r - w / 2
    pa = lambda rr, a: (rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)))
    c0, c1 = pa(r, a0), pa(r, a1)
    P = Path(pa(ro, a0)).arc(0, 0, ro, a0, a1)
    P.arc(c1[0], c1[1], w / 2, a1, a1 + 180)
    P.arc(0, 0, ri, a1, a0)
    P.arc(c0[0], c0[1], w / 2, a0 + 180, a0 + 360)
    return ccw(P.close())


def swoosh(art):
    """Navy arc bands in the white field along its outer edge (as in the ALFA 8084 source badge), concentric with
    the outer circle, ending clear of the step line and of the axis."""
    g = art.group("Yay çizgileri")
    for r, w in ((L["RW"] - 13, 6.0), (L["RW"] - 26, 3.0)):
        m = 12 + w / 2
        a0 = 180 - math.degrees(math.asin((L["YN"] - m) / r))
        a1 = 180 + math.degrees(math.acos(-m / r))
        Art.item(g, "Yay", "ALFA Lacivert", [band(r, w, a0, a1)])


def flag(art):
    g = art.group("Ay-yıldız")
    c, s = crescent_star(0, L["flagY"], L["G"])
    Art.item(g, "Ay", "Türk Bayrağı Kırmızısı", [c]); Art.item(g, "Yıldız", "Türk Bayrağı Kırmızısı", [s])


def heading(art, text):
    g = art.group("Yazı")
    gl, sp = title(text, L["cap"], L["rb"], L["track"])
    # every title point clear of the white field and of the outer edge
    P = np.vstack([flat(sb, 12) for _, subs in gl for sb in subs]); r = np.hypot(P[:, 0], P[:, 1])
    d_in = float(np.min(r - L["RIN"]))
    left = (P[:, 0] < 0); d_step = float(np.min(np.where(left & (r < L["RW"] + 1), P[:, 1] - L["YN"], 1e9)))
    d_out = float(np.min(R0 - r))
    print("  baslik %s: %.1f derece; bosluk ic daire %.1f, basamak %.1f, dis kenar %.1f pt" % (text, sp, d_in, d_step, d_out))
    assert min(d_in, d_step, d_out) > 6, "baslik beyaz alana ya da dis kenara cok yakin"
    for ch, subs in gl:
        Art.item(g, ch, "Beyaz", subs)
    return sp


def build(key):
    if key == "meb":                                        # redesigned (user 2026-11-29: layout 1D, rozet_yeni.py)
        import rozet_yeni
        return rozet_yeni.meb_badge()
    if key == "frc":
        import rozet_yeni
        return rozet_yeni.frc_badge()
    art = Art({"meb": "MEB Robot Yarismasi - ALFA 202502", "alfa": "ALFA 8084 Rozet"}[key])
    ac = background(art, key)
    flag(art)
    heading(art, {"meb": "ALFA 202502", "alfa": "ALFA 8084"}[key])
    swoosh(art)
    import kurt, devre
    wb = kurt.border_polygon(L["wolfS"], ac[0], L["wolfY"])
    wf = [it for it in art.groups[0]["items"] if it["name"] == "Beyaz alan"][0]
    devre.traces(art, wb, [[tuple(p) for p in flat(s, 24)] for s in wf["subs"]], ac[0], L["wolfY"] + 20)
    robot_src(art, key)
    hid, halo = robot_mask(key, devre.RES)
    devre.more(art, wb, hid, halo)
    gs = art.groups; d2 = gs.pop()                          # the new tracks go under the robot
    gs.insert([g["name"] for g in gs].index("Robot"), d2)
    kurt.head(art, "Kurt", s=L["wolfS"], dx=ac[0], dy=L["wolfY"])
    return art


def robot_mask(key, res):
    """Where the robot image is opaque (bool raster, res px per pt, badge centred) and its white border polygons."""
    from PIL import Image
    D = json.load(open(os.path.join(HERE, "robot_%s_veri.json" % key), encoding="utf-8"))
    A = np.asarray(Image.open(D["image"]["file"]))[..., 3]; H, W = A.shape
    l, t, r, b = D["image"]["rect"]
    n = int(2 * R0 * res); c = (np.arange(n) + 0.5) / res - R0
    X, Y = np.meshgrid(c, -c)
    u = ((X - l) / (r - l) * W).astype(int); v = ((t - Y) / (t - b) * H).astype(int)
    ok = (u >= 0) & (u < W) & (v >= 0) & (v < H)
    m = np.zeros((n, n), bool); m[ok] = A[v[ok], u[ok]] > 128
    halo = [[tuple(p) for p in flat([{k: tuple(x) for k, x in nd.items()} for nd in s], 12)] for s in D["kenar"]]
    return m, halo


def robot_src(art, key):
    """The robot cut out of its source badge (robot_kaynak.py -> robot_<key>.png + robot_<key>_veri.json, badge pt):
    white border (vector), the embedded image over it, then the bumper lettering (vector) on top."""
    D = json.load(open(os.path.join(HERE, "robot_%s_veri.json" % key), encoding="utf-8"))
    tup = lambda S: [[{k: tuple(v) for k, v in n.items()} for n in s] for s in S]
    g = art.group("Robot")
    Art.item(g, "Robot kenarı", "Beyaz", tup(D["kenar"]))
    g["image"] = D["image"]
    if D["text"]:
        Art.item(art.group("Robot yazısı"), "Bumper yazısı", "Beyaz", tup(D["text"]))


def step_sil():
    """The STEP robot's silhouette loops (robot_step.py cache units, y up) and their bounding box."""
    import robot_step
    D = json.load(open(robot_step.CACHE))
    sil = [np.array(P) for m, t, ps in D["regions"] if m is None for P in ps]
    A = np.vstack(sil)
    return sil, (*A.min(0), *A.max(0)), len([1 for _, _, ps in D["regions"] for _ in ps])


def smooth_loop(P, sigma):
    """A closed point loop, resampled at unit steps and gaussian smoothed along its length."""
    C = np.vstack([P, P[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
    n = max(16, int(s[-1])); u = np.arange(n) * s[-1] / n
    R = np.c_[np.interp(u, s, C[:, 0]), np.interp(u, s, C[:, 1])]
    f = np.exp(-0.5 * (2 * np.pi * np.fft.fftfreq(n) * sigma) ** 2)
    return np.real(np.fft.ifft(np.fft.fft(R, axis=0) * f[:, None], axis=0))


def halo_of(fill, res, border, smooth=0):
    """The border raster and its polygons (pt) round a filled shape raster (res px per pt, badge centred).
    smooth: sigma in contour steps that takes the pixel stairs out of the outline."""
    import kurt_kaynak as KK
    import robot_step
    halo_r = KK.blur(fill.astype(float), border * res * 0.7) > 0.12
    halo = []
    for loop in KK.contours(halo_r):
        P = np.array(loop, float)
        if abs(KK.signed_area(P)) < 12 * res * res:
            continue
        if smooth:
            P = smooth_loop(P, smooth)
        Q = robot_step.rdp(np.vstack([P, P[:1]]), 0.15 if smooth else 0.5)[:-1]
        halo.append([(x / res - R0, R0 - y / res) for x, y in Q])
    return halo_r, halo


def step_robot(art, place, res, border=2.5, halo_col="Beyaz", gname="Robot", smooth=0):
    """The STEP robot drawing (full detail) at place = (S, ox, oy) with a border of halo_col round its filled
    silhouette under it. Returns (filled silhouette raster, border raster, border polygons); rasters res px per pt,
    badge centred."""
    import robot_step
    import kurt_kaynak as KK
    from PIL import Image, ImageDraw
    sil, _, _ = step_sil()
    n = int(2 * R0 * res)
    px = lambda P: [((place[1] + place[0] * x + R0) * res, (R0 - place[2] - place[0] * y) * res) for x, y in P]
    im = Image.new("L", (n, n), 0); dr = ImageDraw.Draw(im)
    for P in sil:                                           # outlines only: the robot as one filled shape
        if area(poly([tuple(q) for q in P])) < 0:
            dr.polygon(px(P), fill=255)
    fill = np.asarray(im) > 0
    halo_r, halo = halo_of(fill, res, border, smooth)
    g = art.group(gname)
    Art.item(g, "Robot kenarı", halo_col, [ccw(poly(h)) if KK.signed_area(np.array(h)) < 0 else cw(poly(h)) for h in halo])
    robot_step.draw(art, gname, place, g)
    return fill, halo_r, halo


def white_margin(x, y):
    """How far the points (x, y) lie inside the white field's left part (negative: outside): below the step it is
    bounded by the arc RW and the axis, above it by the arc RIN and a line left of the flag. Arrays or numbers."""
    x = np.asarray(x, float); y = np.asarray(y, float); r = np.hypot(x, y)
    below = np.minimum(L["RW"] - r, -x)
    above = np.minimum(L["RIN"] - r, -L["flagX"] - x)
    return np.where(y <= L["YN"], below, above)


def robot_fit(art, key, margin=10.0):
    """The largest robot that fits the white field with the margin (scale, then position by grid search)."""
    import robot
    build = {"meb": robot.meb_robot, "alfa": robot.alfa_robot}[key]
    best = None
    OX, OY = np.meshgrid(np.arange(-260, 0, 2.0), np.arange(-220, 150, 2.0))
    OX = OX.ravel(); OY = OY.ravel()
    for S in [2.0 - 0.02 * k for k in range(70)]:
        R = robot.Robot(robot.Iso(S, 0.0, 0.0)); build(R); P = np.array(R.points())
        m = np.full(OX.shape, np.inf)
        for x, y in P:
            m = np.minimum(m, white_margin(x + OX, y + OY))
        k = int(np.argmax(m))
        if m[k] >= margin:
            best = (m[k], OX[k], OY[k]); break
    m, ox, oy = best
    R = robot.Robot(robot.Iso(S, ox, oy)); build(R)
    m = float(np.min(white_margin(*np.array(R.points()).T)))
    assert m >= margin - 0.5, m
    R.draw(art, "Robot")
    print("  robot %s: olcek %.2f, beyaz alan payi %.1f pt" % (key, S, m))


if __name__ == "__main__":
    for key in (sys.argv[1:] or ["meb", "alfa"]):
        save(build(key), key)
