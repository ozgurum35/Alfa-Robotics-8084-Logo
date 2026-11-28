# Ümraniye Atatürk MTAL badge, redrawn from scratch. The 2024 forma copy was hand-traced (ribbon width 1.93-2.58,
# edges that should be parallel off by up to 3 deg, baseline radius drifting, outer circle 19.975 x 19.898).
# This script fixes the geometry and writes kaynak/okul_logo.jsx (Illustrator draws and saves the files):
#   ribbon: constant width W, left leg || small-A leg, diagonal || lower strand, sharp miters, interlace
#           (diagonal over left leg, left leg over lower strand) shown by the thin orange edge as in 2024;
#   text: Myriad Pro (the font of the original) glyph outlines with GPOS kerning, laid out on true circles;
#   circles: concentric, exact radii.
# Usage: python okul_logo.py        -> writes okul_logo.jsx
#        python okul_logo.py png    -> PNGs (transparent outside the badge) from the saved PDF
import math, sys
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/Umraniye Ataturk MTAL/"
NAME = "Umraniye Ataturk MTAL logo"
FONTS = "C:/Program Files/Adobe/Acrobat DC/Acrobat/WebResources/Resource1/OWP/default/fonts/MyriadPro-"

# ---- measured from the 2024 forma copy (PDF points, y down, badge 39.95 pt) ----
C0 = (23.971, 23.893)                      # badge centre
R_OUT, R_WHITE = 19.975, 12.47             # light-blue disc, white disc
R_LINE, LINE_W = 16.57, 0.35               # thin brown ring (was a 0.35 pt stroke)
W, H = 2.2, 0.075                          # ribbon width (mean of 10 measurements), half of the 0.15 pt orange edge
EDGES = {  # outer / inner edge of each strand (two points each)
    'a': [(15.611, 37.027), (25.204, 10.356), (19.133, 34.346), (25.06, 17.618)],
    'b': [(25.204, 10.356), (32.694, 36.494), (25.06, 17.618), (27.882, 27.947)],
    'c': [(32.694, 36.494), (19.286, 21.297), (27.882, 27.947), (17.992, 16.871)],
    'd': [(17.992, 16.871), (15.299, 25.266), (19.286, 21.297), (17.754, 25.281)],
    'e': [(15.299, 25.266), (20.812, 32.327), (17.754, 25.281), (23.393, 32.365)],
}
# travel directions (deg, y down): a || d and c || e, angles = mean of the measured edges
TH_AD, TH_CE, TH_B = 109.53, 50.08, 74.37
DIRS = {'a': TH_AD - 180, 'b': TH_B, 'c': TH_CE - 180, 'd': TH_AD, 'e': TH_CE}
E1_MID, E2_Y = (17.372, 35.6865), 32.346   # cut ends: E1 perpendicular to c/e, E2 horizontal
ORDER = ['e', 'd', 'b', 'a', 'c']           # z-order, bottom to top (c over a, a over e)

TOP = "ÜMRANİYE ATATÜRK MESLEKİ VE TEKNİK ANADOLU LİSESİ"
BOTTOM = "İSTANBUL"
CAP = 1.93                                 # cap height of the ring text
TOP_SPAN, BOTTOM_SPAN = 271.89, 41.04      # first-to-last glyph centre angle in the original (deg)
YEAR, YEAR_BASE, YEAR_INK_W, YEAR_ONE_H = "1994", 35.46, 6.01, 1.679

G = 400.0                                  # badge diameter in the files (pt), like the flag files
K = G / (2 * R_OUT)


def P(x, y):  # source (y down) -> design (centre origin, y up, file scale)
    return ((x - C0[0]) * K, (C0[1] - y) * K)


def unit(deg):
    r = math.radians(deg); return (math.cos(r), math.sin(r))


def isect(p, u, q, v):
    den = u[0] * v[1] - u[1] * v[0]
    t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
    return (p[0] + u[0] * t, p[1] + u[1] * t)


# ---- ribbon (computed in source space, y down) ----
lines = {}
for k, pts in EDGES.items():
    u = unit(DIRS[k]); n = (-u[1], u[0])          # left normal of travel direction
    off = sum(n[0] * x + n[1] * y for x, y in pts) / 4
    lines[k] = (u, n, off)


def line(k, s):  # strand k's line at lateral offset s
    u, n, off = lines[k]; o = off + s
    return (n[0] * o, n[1] * o), u


chain = ['a', 'b', 'c', 'd', 'e']
cutE1 = (E1_MID, unit(TH_CE - 90)); cutE2 = ((0.0, E2_Y), (1.0, 0.0))


def corner(k, s, end, cut_shift):
    """point of strand k at lateral offset s at its start (end=0) or finish (end=1)"""
    i = chain.index(k)
    p, u = line(k, s)
    if end == 0 and i == 0 or end == 1 and i == 4:
        q, v = cutE1 if i == 0 else cutE2
        sgn = -1 if end == 0 else 1                        # move the cut along travel by cut_shift outward
        q = (q[0] + u[0] * sgn * cut_shift, q[1] + u[1] * sgn * cut_shift)
        return isect(p, u, q, v)
    other = chain[i - 1] if end == 0 else chain[i + 1]
    q, v = line(other, s)
    return isect(p, u, q, v)


def quad(k, half, cut_shift):
    return [corner(k, -half, 0, cut_shift), corner(k, -half, 1, cut_shift),
            corner(k, half, 1, cut_shift), corner(k, half, 0, cut_shift)]


def lapped(k, half, cut_shift):
    """strand quad; where the neighbouring strand is drawn later, the quad runs on under it for DELTA, so the
    joint is an overlap, not a butt seam (Illustrator's Merge left hairline seams at the miters)"""
    s0, s1, s2, s3 = quad(k, half, cut_shift)          # start(-), end(-), end(+), start(+)
    i = chain.index(k); out = [s0, s1]
    def mv(p, u, d): return (p[0] + u[0] * d, p[1] + u[1] * d)
    if i < 4 and ORDER.index(chain[i + 1]) > ORDER.index(k):
        u = lines[chain[i + 1]][0]; out += [mv(s1, u, DELTA), mv(s2, u, DELTA)]
    out += [s2, s3]
    if i > 0 and ORDER.index(chain[i - 1]) > ORDER.index(k):
        u = lines[chain[i - 1]][0]; out += [mv(s3, u, -DELTA), mv(s0, u, -DELTA)]
    return out


DELTA = W
orange = {k: lapped(k, W / 2 + H, H) for k in chain}
brown = {k: lapped(k, W / 2 - H, -H) for k in chain}
xs = [p[0] for k in chain for p in quad(k, W / 2 + H, H)]
DX = C0[0] - (min(xs) + max(xs)) / 2                       # centre the mark on the badge axis
# draw order: all orange (edge) quads, then all brick quads, then at each crossing the upper strand again
# (orange then brick) over the lower one. Same colours overlap at the joints, so no edge sits on a seam; the
# crossing patches run EPS (orange) / 2 EPS (brick) past the lower strand onto the upper strand's own colours.
EPS = 0.15
CROSS = [('a', 'e'), ('c', 'a')]                # (upper, lower), bottom to top


def patch(t, s_, half_t, half_s):
    pts = []
    for st, ss in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
        p, u = line(t, st * half_t); q, v = line(s_, ss * half_s); pts.append(isect(p, u, q, v))
    return pts


mark = []
for col, src in (('orange', orange), ('brown', brown)):
    for k in ORDER: mark.append((col, k, [P(x + DX, y) for x, y in src[k]]))
for t, s_ in CROSS:
    mark.append(('orange', t + '/' + s_, [P(x + DX, y) for x, y in patch(t, s_, W / 2 + H, W / 2 + H + EPS)]))
    mark.append(('brown', t + '/' + s_, [P(x + DX, y) for x, y in patch(t, s_, W / 2 - H, W / 2 + H + 2 * EPS)]))
centre = [P(x + DX, y) for x, y in (corner('a', 0, 1, 0), corner('b', 0, 1, 0), corner('c', 0, 1, 0),
                                    corner('d', 0, 1, 0), corner('a', 0, 0, 0), corner('e', 0, 1, 0))]


# ---- fonts ----
class Font:
    def __init__(self, style):
        self.t = TTFont(FONTS + style + ".otf"); self.gs = self.t.getGlyphSet(); self.cmap = self.t.getBestCmap()
        self.kern = {}; self.cls = []
        gpos = self.t['GPOS'].table
        idx = [i for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag == 'kern' for i in fr.Feature.LookupListIndex]
        for li in sorted(set(idx)):
            for st in gpos.LookupList.Lookup[li].SubTable:
                if st.LookupType == 9: st = st.ExtSubTable
                if st.Format == 1:
                    for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                        for r in ps.PairValueRecord:
                            v = r.Value1.XAdvance if r.Value1 and hasattr(r.Value1, 'XAdvance') else 0
                            self.kern.setdefault((g, r.SecondGlyph), v or 0)
                else:
                    self.cls.append(st)

    def glyph(self, ch): return self.cmap[ord(ch)]

    def pair(self, a, b):
        if (a, b) in self.kern: return self.kern[(a, b)]
        for st in self.cls:
            if a not in st.Coverage.glyphs: continue
            c1 = st.ClassDef1.classDefs.get(a, 0); c2 = st.ClassDef2.classDefs.get(b, 0)
            v = st.Class1Record[c1].Class2Record[c2].Value1
            x = getattr(v, 'XAdvance', 0) if v else 0
            if x: return x
            return 0
        return 0

    def contours(self, g):
        pen = RecordingPen(); self.gs[g].draw(pen)
        out, cur = [], None
        for op, args in pen.value:
            if op == 'moveTo': cur = [[args[0], None, None]]
            elif op == 'lineTo': cur.append([args[0], None, None])
            elif op == 'curveTo':
                assert len(args) == 3, 'multi-segment curve'
                cur[-1][2] = args[0]; cur.append([args[2], args[1], None])
            elif op in ('closePath', 'endPath'):
                if len(cur) > 1 and cur[-1][0] == cur[0][0]:        # explicit close: merge duplicate end point
                    cur[0][1] = cur[-1][1]; cur.pop()
                out.append(cur); cur = None
        return out


def layout(font, text, size, track):
    gl = [font.glyph(c) for c in text]
    adv = [font.gs[g].width * size / 1000 for g in gl]
    pos, x = [], 0.0
    for i, g in enumerate(gl):
        pos.append(x)
        x += adv[i] + track + (font.pair(g, gl[i + 1]) * size / 1000 if i + 1 < len(gl) else 0)
    return gl, adv, pos


def ring_text(font, text, size, radius, span, top):
    # solve tracking so that the first-to-last glyph centre angle equals span
    def centres(track):
        gl, adv, pos = layout(font, text, size, track)
        return gl, adv, [p + a / 2 for p, a in zip(pos, adv)]
    lo, hi = -2.0, 2.0
    for _ in range(80):
        m = (lo + hi) / 2; c = centres(m)[2]
        if (c[-1] - c[0]) / radius * 180 / math.pi < span: lo = m
        else: hi = m
    gl, adv, cs = centres((lo + hi) / 2)
    mid = (cs[0] + cs[-1]) / 2
    glyphs = []
    for g, a, c in zip(gl, adv, cs):
        if g == 'space': continue
        if top:   # reading clockwise over the top, glyph up = outward
            phi = math.pi / 2 - (c - mid) / radius
            t = (math.sin(phi), -math.cos(phi)); u = (math.cos(phi), math.sin(phi))
        else:     # reading counter-clockwise along the bottom, glyph up = toward the centre
            phi = -math.pi / 2 + (c - mid) / radius
            t = (-math.sin(phi), math.cos(phi)); u = (-math.cos(phi), -math.sin(phi))
        base = (radius * math.cos(phi), radius * math.sin(phi))
        s = size / 1000

        def tr(p, base=base, t=t, u=u, a=a):
            x, y = p[0] * s - a / 2, p[1] * s
            return ((base[0] + t[0] * x + u[0] * y) * K, (base[1] + t[1] * x + u[1] * y) * K)
        glyphs.append((g, [[[tr(p) if p else None for p in pt] for pt in ct] for ct in font.contours(g)]))
    return glyphs, (lo + hi) / 2 / size * 1000


def straight_text(font, text, size, cx, base_y, ink_w):
    gl, adv, pos = layout(font, text, size, 0)
    from fontTools.pens.boundsPen import BoundsPen
    def ink(track):
        gl, adv, pos = layout(font, text, size, track)
        b0 = BoundsPen(font.gs); font.gs[gl[0]].draw(b0); b1 = BoundsPen(font.gs); font.gs[gl[-1]].draw(b1)
        return pos[0] + b0.bounds[0] * size / 1000, pos[-1] + b1.bounds[2] * size / 1000, pos
    lo, hi = -1.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2; a, b, _ = ink(m)
        if b - a < ink_w: lo = m
        else: hi = m
    a, b, pos = ink((lo + hi) / 2)
    x0 = cx - (a + b) / 2; s = size / 1000
    out = []
    for g, px in zip(gl, pos):
        out.append((g, [[[((x0 + px + p[0] * s) * K, (base_y + p[1] * s) * K) if p else None for p in pt]
                         for pt in ct] for ct in font.contours(g)]))
    return out, (lo + hi) / 2 / size * 1000


reg, bold = Font("Regular"), Font("Bold")
size = CAP / 0.674
band_mid = (R_WHITE + R_LINE - LINE_W / 2) / 2
r_top, r_bot = band_mid - CAP / 2, band_mid + CAP / 2      # baselines: top text outward, bottom text inward
top, tr_top = ring_text(reg, TOP, size, r_top, TOP_SPAN, True)
bot, tr_bot = ring_text(reg, BOTTOM, size, r_bot, BOTTOM_SPAN, False)
yr, tr_yr = straight_text(bold, YEAR, YEAR_ONE_H / 0.650, 0.0, C0[1] - YEAR_BASE, YEAR_INK_W)


def js(v):
    if isinstance(v, str): return "\"" + v + "\""
    if isinstance(v, float): return ("%.4f" % v).rstrip('0').rstrip('.')
    if v is None: return "null"
    if isinstance(v, (list, tuple)): return "[" + ",".join(js(x) for x in v) + "]"
    return str(v)


def glyph_js(gs): return js([[c for c in ct] for g, cts in gs for ct in [cts]])


if len(sys.argv) > 1 and sys.argv[1] == 'png':
    import pymupdf
    page = pymupdf.open(OUT + NAME + ".pdf")[0]
    for w in (512, 1024, 2048, 4096):
        z = w / page.rect.width
        page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True).save(f"{OUT}{NAME} {w}px.png")
    print("png ok"); sys.exit()

info = ("serit genisligi %.3f pt (kaynak %.2f), kenar %.3f pt, yazi %.3f pt, ust iz %.1f/1000, alt iz %.1f/1000, "
        "1994 iz %.1f/1000, taban yaricaplari ust %.3f alt %.3f, amblem kaydirma %.3f" %
        (W * K, W, 2 * H * K, size * K, tr_top, tr_bot, tr_yr, r_top * K, r_bot * K, DX * K))
jsx = open(__file__.replace('okul_logo.py', 'okul_logo_tpl.jsx'), encoding='utf-8-sig').read()
data = "\n".join([
    "var G = %s, R_OUT = %s, R_WHITE = %s, R_LINE = %s, LINE_W = %s;" % (js(G), js(R_OUT * K), js(R_WHITE * K), js(R_LINE * K), js(LINE_W * K)),
    "var MARK = %s;" % js([[m[0], m[1], m[2]] for m in mark]),
    "var MARK_CENTRE = %s;" % js(centre),
    "var TOP = %s;" % js([cts for g, cts in top]),
    "var BOTTOM = %s;" % js([cts for g, cts in bot]),
    "var YEAR = %s;" % js([cts for g, cts in yr]),
    "var INFO = \"%s\";" % info,
])
src = jsx.replace("//@@DATA@@", data)
open(__file__.replace('okul_logo.py', 'okul_logo.jsx'), 'w', encoding='utf-8-sig').write(src)
print(info)
