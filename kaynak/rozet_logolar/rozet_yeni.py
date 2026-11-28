# New MEB badge designs from scratch (user 2026-11-29: "bu robotu kullanarak logoyu baştan tasarla ... kurt olsun,
# Alfa 202502 yazısı olsun, elektronik devre olsun, beyaz alanı kaldır, 5 örnek ver"): navy disc, the STEP robot
# (full detail, robot_step.py), the wolf head (kurt.py), the title in the logo font and circuit tracks with round
# pads. Five layouts; every one is vector (fills only). Units pt, centre at the origin, y up.
#   python rozet_yeni.py [1-5 ...]  ->  kaynak/tmp/rozet/yeni_<n>_onizleme.png (+ yeni_secenekler.png)
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

import devre
import kurt
import rozet_tasarim as T
from rozet_tasarim import Art, CubicPen, N, R0, band, ccw, circle, cw, poly, tidy, xform

RES = 2.0                                                    # occupancy raster, px per pt
NAVY, SKY, ICE, WHITE = "ALFA Lacivert", "ALFA Açık Mavi", "ALFA Buz", "Beyaz"
n_px = int(2 * R0 * RES)
_c = (np.arange(n_px) + 0.5) / RES - R0
GX, GY = np.meshgrid(_c, -_c)


def to_px(P):
    return [((x + R0) * RES, (R0 - y) * RES) for x, y in P]


def fill_mask(polys, grow=0.0):
    im = Image.new("L", (n_px, n_px), 0); d = ImageDraw.Draw(im)
    for P in polys:
        Q = to_px(P); d.polygon(Q, fill=255)
        if grow > 0:
            d.line(Q + [Q[0]], fill=255, width=max(1, int(2 * grow * RES)))
    return np.asarray(im) > 0


def glyph_font():
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(T.FONT); gs = f.getGlyphSet(); cm = f.getBestCmap()
    bp = BoundsPen(gs); gs[cm[ord("H")]].draw(bp)
    return f, gs, cm, bp.bounds[3] - bp.bounds[1]


def title_line(text, cap, cx, cy, track_em=0.05):
    """Glyph outlines on a straight baseline, centred at (cx, cy) (cy = middle of the cap height)."""
    f, gs, cm, H = glyph_font(); s = cap / H; upm = f["head"].unitsPerEm
    names = [cm[ord(c)] for c in text]; adv = [gs[g].width * s for g in names]
    total = sum(adv) + track_em * upm * s * (len(names) - 1)
    out, x = [], cx - total / 2
    for ch, g, a in zip(text, names, adv):
        if ch != " ":
            pen = CubicPen(gs); gs[g].draw(pen)
            out.append((ch, [tidy(xform(c, lambda q, x=x: (x + q[0] * s, cy - cap / 2 + q[1] * s))) for c in pen.out]))
        x += a + track_em * upm * s
    return out


def title_bottom(text, cap, rb, track_em=0.05):
    """Glyph outlines upright along the bottom of a circle (read left to right, tops towards the centre); rb =
    radius of the baseline."""
    f, gs, cm, H = glyph_font(); s = cap / H; upm = f["head"].unitsPerEm
    names = [cm[ord(c)] for c in text]; adv = [gs[g].width * s for g in names]
    rm = rb - cap / 2; track = track_em * upm * s
    pos, x = [], 0.0
    for a in adv:
        pos.append(x); x += a + track
    total = x - track; out = []
    for i, g in enumerate(names):
        if text[i] == " ":
            continue
        pen = CubicPen(gs); gs[g].draw(pen)
        th = -math.pi / 2 + (pos[i] + adv[i] / 2 - total / 2) / rm
        u = (-math.cos(th), -math.sin(th)); t = (-math.sin(th), math.cos(th))
        c0 = (rb * math.cos(th), rb * math.sin(th))
        f2 = lambda q, i=i, u=u, t=t, c0=c0: (c0[0] + q[1] * s * u[0] + (q[0] * s - adv[i] / 2) * t[0],
                                              c0[1] + q[1] * s * u[1] + (q[0] * s - adv[i] / 2) * t[1])
        out.append((text[i], [tidy(xform(c, f2)) for c in pen.out]))
    return out


def put_title(art, gl, col=WHITE, gname="Yazı"):
    g = art.group(gname)
    for ch, subs in gl:
        Art.item(g, ch, col, subs)
    return [[tuple(p) for p in T.flat(s, 12)] for _, subs in gl for s in subs]


def robot_place(width, cx, cy):
    _, (x0, y0, x1, y1), _ = T.step_sil()
    S = width / (x1 - x0)
    return (S, cx - S * (x0 + x1) / 2, cy - S * (y0 + y1) / 2)


def wolf(art, s, dx, dy):
    """The wolf head; returns its border polygon (for occupancy)."""
    kurt.head(art, "Kurt", s=s, dx=dx, dy=dy)
    return kurt.border_polygon(s, dx, dy)


# ------------------------------------------------------------------ circuit tracks
def tracks(art, sources, hidden, blocked, n, seed, rlim=282.0, w=2.0, gap=6.0, pad=(3.8, 1.8), col=SKY,
           dirs=None, legs=((20, 70), (25, 120)), gname="Devre"):
    """PCB tracks that start under the hidden shapes (wolf, robot), leave them in one of 8 directions, turn 45
    degrees once and end in a round pad. A track is kept if its visible part stays inside rlim, off the blocked
    raster and clear of the tracks already laid. Drawn into a group made now (call before the shapes that hide
    the starts)."""
    rnd = random.Random(seed)
    occ = np.zeros_like(blocked)
    g = art.group(gname); laid = 0
    D8 = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 45)]
    clear = int(math.ceil((gap + w / 2) * RES))
    def at(M, x, y):
        u = int((x + R0) * RES); v = int((R0 - y) * RES)
        return 0 <= u < n_px and 0 <= v < n_px and M[v, u]
    for _ in range(n * 400):
        if laid >= n:
            break
        sx, sy = rnd.choice(sources)
        k = rnd.randrange(8) if dirs is None else rnd.choice(dirs)
        d1 = D8[k]
        # walk out of the hidden shape
        t = 0.0
        while at(hidden, sx + d1[0] * t, sy + d1[1] * t) and t < 400:
            t += 1.0
        if t >= 400:
            continue
        a = t + rnd.uniform(*legs[0])
        d2 = D8[(k + rnd.choice((-1, 1))) % 8]
        b = rnd.uniform(*legs[1])
        p1 = (sx + d1[0] * a, sy + d1[1] * a); p2 = (p1[0] + d2[0] * b, p1[1] + d2[1] * b)
        pts = [(sx, sy), p1, p2]
        if math.hypot(*p2) > rlim - pad[0] - 2:
            continue
        S = devre.sample(pts, 1.0)
        vis = [(x, y) for x, y in S if not at(hidden, x, y)]
        if len(vis) < 30 or any(math.hypot(x, y) > rlim - w for x, y in vis):
            continue
        if any(at(blocked, x, y) or at(occ, x, y) for x, y in vis):
            continue
        if at(hidden, *p2):                                  # the pad must be seen
            continue
        # the pad clear of everything too
        ring = [(p2[0] + (pad[0] + gap) * math.cos(q), p2[1] + (pad[0] + gap) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 24)]
        if any(at(blocked, x, y) or at(occ, x, y) for x, y in ring):
            continue
        Art.item(g, "Hat", col, [ccw(poly(devre.thick(devre.trim_end(pts, pad[1] + 0.6), w)))])
        Art.item(g, "Ped", col, [ccw(circle(p2[0], p2[1], pad[0])), cw(circle(p2[0], p2[1], pad[1]))])
        im = Image.fromarray(occ.astype(np.uint8) * 255); dr = ImageDraw.Draw(im)
        Q = to_px(vis); dr.line(Q, fill=255, width=2 * clear)
        u, v = (p2[0] + R0) * RES, (R0 - p2[1]) * RES; r = (pad[0] + gap) * RES
        dr.ellipse((u - r, v - r, u + r, v + r), fill=255)
        occ = np.asarray(im) > 0
        laid += 1
    print("    devre %s: %d / %d hat" % (gname, laid, n))
    return occ


def disc(art, col=NAVY):
    g = art.group("Zemin"); Art.item(g, "Daire", col, [ccw(circle(0, 0, R0))], sym=0.0)


def ring(art, r, w, col, name="Halka"):
    g = art.group(name)
    Art.item(g, name, col, [ccw(circle(0, 0, r + w / 2)), cw(circle(0, 0, r - w / 2))])


def rim_mask(r):
    return np.hypot(GX, GY) > r


# ------------------------------------------------------------------ the five layouts
def v1(art):
    """Merkez: wolf at the top centre, the robot big in front of it, tracks fanning out to both sides."""
    disc(art)
    ring(art, 291, 4, SKY)
    gl, _ = T.title("ALFA 202502", 34.0, 240.0, 0.05)
    tp = put_title(art, gl)
    wb = kurt.border_polygon(0.58, 0, 52)
    place = robot_place(390, 0, -118)
    sil = robot_sil_polys(place)
    hidden = fill_mask([wb]) | fill_mask(sil)
    blocked = fill_mask(tp, grow=8) | rim_mask(282)
    tracks(art, sample_inside(wb, 30) + sample_inside_polys(sil, 30), hidden, blocked, 26, 11, rlim=280)
    wolf(art, 0.58, 0, 52)
    T.step_robot(art, place, 4.0, 3.0, WHITE)
    move_group_last(art, "Yazı")


def v1b(art, ws, wx, wy, rw, rx, ry, seed=11):
    """Design 1 with the wolf and the robot apart (user 2026-11-29: "kurt robotun arkasında kalmasın, kurt biraz
    daha büyük robot biraz daha küçük"): wolf scale ws at (wx, wy), robot width rw centred at (rx, ry)."""
    disc(art)
    ring(art, 291, 4, SKY)
    gl, _ = T.title("ALFA 202502", 34.0, 240.0, 0.05)
    tp = put_title(art, gl)
    wb = kurt.border_polygon(ws, wx, wy)
    place = robot_place(rw, rx, ry)
    sil = robot_sil_polys(place)
    wm, rm = fill_mask([wb]), fill_mask(sil, grow=8)
    over = int((wm & rm).sum()); rmax = float(np.max(np.hypot(*np.array([q for P in sil for q in P]).T)))
    tm = fill_mask(tp, grow=4)
    print("    kurt-robot cakisma %d px, robot en uzak %.1f pt, kurt-yazi %d px, robot-yazi %d px"
          % (over, rmax, int((wm & tm).sum()), int((rm & tm).sum())))
    hidden = wm | fill_mask(sil)
    blocked = fill_mask(tp, grow=8) | rim_mask(282)
    tracks(art, sample_inside(wb, 30) + sample_inside_polys(sil, 30), hidden, blocked, 28, seed, rlim=280)
    wolf(art, ws, wx, wy)
    T.step_robot(art, place, 4.0, 3.0, WHITE)
    move_group_last(art, "Yazı")


LAYOUTS_1 = {                                               # (wolf scale, x, y, robot width, x, y)
    "1A Üst-alt": (0.62, 0, 92, 280, 0, -150),
    "1B Büyük kurt üstte": (0.70, 0, 78, 240, 0, -175),
    "1C Çapraz": (0.70, 80, 35, 250, -88, -110),
    "1D Ters çapraz": (0.70, -80, 35, 250, 88, -110),
}


def meb_badge():
    """The chosen MEB badge (user 2026-11-29: "logo 1d olsun")."""
    art = Art("MEB Robot Yarismasi - ALFA 202502")
    v1b(art, *LAYOUTS_1["1D Ters çapraz"])
    return art


def v2(art):
    """Yan yana: the robot large on the left, the wolf on the right, tracks out of the wolf to the right rim and
    up, a thin sky ring."""
    disc(art)
    ring(art, 290, 3, SKY); ring(art, 281, 1.5, SKY, "Halka 2")
    gl, _ = T.title("ALFA 202502", 36.0, 236.0, 0.05)
    tp = put_title(art, gl)
    wb = kurt.border_polygon(0.66, 118, -40)
    place = robot_place(330, -88, -78)
    sil = robot_sil_polys(place)
    hidden = fill_mask([wb]) | fill_mask(sil)
    blocked = fill_mask(tp, grow=8) | rim_mask(272)
    tracks(art, sample_inside(wb, 30), hidden, blocked, 24, 5, rlim=272)
    tracks(art, sample_inside_polys(sil, 30), hidden, blocked, 8, 6, rlim=272, gname="Devre 2")
    wolf(art, 0.66, 118, -40)
    T.step_robot(art, place, 4.0, 3.0, WHITE)
    move_group_last(art, "Yazı")


def v3(art):
    """Devre halkası: a sky ring band carrying the title in navy, inside it the wolf large in the middle and the
    robot in front at the bottom; tracks run from them to the ring and end in pads on it."""
    disc(art)
    Art.item(art.group("Halka"), "Halka", SKY, [ccw(circle(0, 0, 296)), cw(circle(0, 0, 238))])
    ring(art, 232, 2.5, SKY, "Halka iç çizgi")
    gl, _ = T.title("ALFA 202502", 34.0, 250.0, 0.06)
    put_title(art, gl, NAVY)
    # small pads round the bottom of the band
    g = art.group("Halka pedleri")
    for a in range(200, 341, 10):
        x, y = 267 * math.cos(math.radians(a)), 267 * math.sin(math.radians(a))
        Art.item(g, "Ped", NAVY, [ccw(circle(x, y, 5)), cw(circle(x, y, 2.4))])
    wb = kurt.border_polygon(0.62, 0, 40)
    place = robot_place(300, 0, -128)
    sil = robot_sil_polys(place)
    hidden = fill_mask([wb]) | fill_mask(sil)
    blocked = rim_mask(224)
    tracks(art, sample_inside(wb, 30) + sample_inside_polys(sil, 20), hidden, blocked, 26, 3, rlim=224)
    wolf(art, 0.62, 0, 40)
    T.step_robot(art, place, 4.0, 2.5, SKY)


def v4(art):
    """Büyük kurt: the wolf fills the badge behind, the robot big in front of its lower part, the title along the
    bottom, tracks on the sides."""
    disc(art)
    ring(art, 292, 3, SKY)
    gl = title_bottom("ALFA 202502", 34.0, 278.0, 0.05)
    tp = put_title(art, gl)
    s = 0.86; wy = 52
    wb = kurt.border_polygon(s, 0, wy)
    place = robot_place(320, 0, -78)
    sil = robot_sil_polys(place)
    hidden = fill_mask([wb]) | fill_mask(sil)
    blocked = fill_mask(tp, grow=8) | rim_mask(283)
    tracks(art, sample_inside(wb, 40), hidden, blocked, 30, 9, rlim=283)
    wolf(art, s, 0, wy)
    T.step_robot(art, place, 4.0, 3.0, WHITE)
    move_group_last(art, "Yazı")


def v5(art):
    """Şerit: wolf at the top, the robot in the middle, the title straight on a sky ribbon across the bottom, a
    fine circuit pattern round them."""
    disc(art)
    ring(art, 293, 3, SKY)
    wb = kurt.border_polygon(0.5, 0, 125)
    place = robot_place(330, 0, -10)
    sil = robot_sil_polys(place)
    ry0, ry1 = -217, -169                                       # the ribbon
    rib = ribbon(ry0, ry1)
    hidden = fill_mask([wb]) | fill_mask(sil)
    blocked = rim_mask(284) | fill_mask([rib], grow=6)
    tracks(art, sample_inside(wb, 30) + sample_inside_polys(sil, 40), hidden, blocked, 34, 21, rlim=284, w=1.6,
           pad=(3.2, 1.5), gap=5)
    wolf(art, 0.5, 0, 125)
    T.step_robot(art, place, 4.0, 3.0, WHITE)
    g = art.group("Şerit"); Art.item(g, "Şerit", SKY, [ccw(poly(rib))])
    put_title(art, title_line("ALFA 202502", 26.0, 0, (ry0 + ry1) / 2), NAVY)


def ribbon(y0, y1, notch=14):
    """A straight band across the disc with notched ends, its corners on r 296 (over the sky ring)."""
    xa = math.sqrt(296 ** 2 - y0 ** 2); xb = math.sqrt(296 ** 2 - y1 ** 2); xe = min(xa, xb)
    ym = (y0 + y1) / 2
    return [(-xe, y0), (xe, y0), (xe - notch, ym), (xe, y1), (-xe, y1), (-xe + notch, ym)]


# ------------------------------------------------------------------ helpers
def robot_sil_polys(place):
    sil, _, _ = T.step_sil(); S, ox, oy = place
    return [[(ox + S * x, oy + S * y) for x, y in P] for P in sil if T.area(poly([tuple(q) for q in P])) < 0]


def sample_inside(pl, inset):
    """Points well inside a polygon (grid), used as hidden track starts."""
    P = np.array(pl); x0, y0 = P.min(0); x1, y1 = P.max(0); out = []
    M = fill_mask([pl])
    for x in np.arange(x0, x1, 8.0):
        for y in np.arange(y0, y1, 8.0):
            ok = True
            for dx, dy in ((inset, 0), (-inset, 0), (0, inset), (0, -inset), (0, 0)):
                u = int((x + dx + R0) * RES); v = int((R0 - y - dy) * RES)
                if not (0 <= u < n_px and 0 <= v < n_px and M[v, u]):
                    ok = False; break
            if ok:
                out.append((float(x), float(y)))
    return out


def sample_inside_polys(pls, inset):
    out = []
    for P in pls:
        if abs(T.area(poly(P))) > 2000:
            out += sample_inside(P, inset)
    return out


def move_group_last(art, name):
    gs = art.groups
    for i, g in enumerate(gs):
        if g["name"] == name:
            gs.append(gs.pop(i)); return


VARIANTS = {1: ("Merkez", v1), 2: ("Yan yana", v2), 3: ("Devre halkası", v3), 4: ("Büyük kurt", v4), 5: ("Şerit", v5)}


if __name__ == "__main__":
    import os
    if sys.argv[1:2] == ["1b"]:
        for i, (name, a) in enumerate(LAYOUTS_1.items()):
            if sys.argv[2:] and name.split()[0] not in sys.argv[2:]:
                continue
            art = Art("ALFA 202502 - " + name); print(name); v1b(art, *a)
            sp = os.path.join(T.TMP, "yeni_%s.svg" % name.split()[0]); T.svg(art, sp)
            T.render(sp, os.path.join(T.TMP, "yeni_%s_onizleme.png" % name.split()[0]), 1000)
            issues, nsub = T.audit(art)
            print("  alt yol %d | %s" % (nsub, "sorun yok" if not issues else "%d sorun: %s" % (len(issues), "; ".join(issues[:5]))))
        sys.exit()
    keys = [int(a) for a in sys.argv[1:]] or list(VARIANTS)
    for k in keys:
        name, f = VARIANTS[k]
        art = Art("ALFA 202502 - yeni %d %s" % (k, name)); f(art)
        sp = os.path.join(T.TMP, "yeni_%d.svg" % k); T.svg(art, sp)
        T.render(sp, os.path.join(T.TMP, "yeni_%d_onizleme.png" % k), 1000)
        issues, nsub = T.audit(art)
        print("yeni %d %s: alt yol %d | %s" % (k, name, nsub, "sorun yok" if not issues else "%d sorun: %s" % (len(issues), "; ".join(issues[:5]))))
