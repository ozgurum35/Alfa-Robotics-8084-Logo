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


def tracks_even(art, sources, hidden, blocked, n, seed, rlim, w=2.8, gap=7.0, pad=(4.8, 2.2), col=SKY, gname="Devre", alt=None):
    """As tracks(), spread evenly (user 2026-11-29): of many candidate tracks the one whose pad lies farthest from
    everything already drawn is laid next."""
    rnd = random.Random(seed)
    g = art.group(gname)
    D8 = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in range(0, 360, 45)]
    def inside(M, P):
        P = np.asarray(P); u = ((P[:, 0] + R0) * RES).astype(int); v = ((R0 - P[:, 1]) * RES).astype(int)
        return M[np.clip(v, 0, n_px - 1), np.clip(u, 0, n_px - 1)]
    cand = []
    for _ in range(n * 600):
        sx, sy = rnd.choice(sources); k = rnd.randrange(8); d1 = D8[k]
        ts = np.arange(0, 400.0); line = np.c_[sx + d1[0] * ts, sy + d1[1] * ts]
        out = np.nonzero(~inside(hidden, line))[0]
        if not len(out):
            continue
        a = out[0] + rnd.uniform(18, 110); b = rnd.uniform(26, 130); d2 = D8[(k + rnd.choice((-1, 1))) % 8]
        p1 = (sx + d1[0] * a, sy + d1[1] * a); p2 = (p1[0] + d2[0] * b, p1[1] + d2[1] * b)
        if math.hypot(*p2) > rlim - pad[0]:
            continue
        S = np.array(devre.sample([(sx, sy), p1, p2], 1.0)); vis = S[int(out[0]):]
        q = np.linspace(0, 2 * math.pi, 24); r = pad[0] + gap
        rng = np.c_[p2[0] + r * np.cos(q), p2[1] + r * np.sin(q)]
        if inside(hidden, vis[3:]).any() or inside(blocked, vis).any() or inside(blocked, rng).any() or inside(hidden, rng).any():
            continue
        if np.hypot(*vis.T).max() > rlim:
            continue
        cand.append(([(sx, sy), p1, p2], vis))
    dpad = np.full(len(cand), 1e9); alive = np.ones(len(cand), bool); count = 0
    length = np.array([0.12 * len(c[1]) for c in cand]); need = pad[0] + gap
    for _ in range(n):
        if not alive.any() or dpad[alive].max() < 16:
            break
        i = int(np.where(alive, np.minimum(dpad, 90) + length, -1).argmax()); pts, vis = cand[i]; p2 = pts[2]
        Art.item(g, "Hat", col, [ccw(poly(devre.thick(devre.trim_end(pts, pad[1] + 0.6), w)))])
        Art.item(g, "Ped", col, [ccw(circle(p2[0], p2[1], pad[0])), cw(circle(p2[0], p2[1], pad[1]))])
        if alt:                                          # the same track, thicker: the badge sheet's version
            aw, ap, ag = alt
            Art.item(ag, "Hat", col, [ccw(poly(devre.thick(devre.trim_end(pts, ap[1] + 0.6), aw)))])
            Art.item(ag, "Ped", col, [ccw(circle(p2[0], p2[1], ap[0])), cw(circle(p2[0], p2[1], ap[1]))])
        count += 1; alive[i] = False; V = np.vstack([vis[::2], vis[-1:]])
        for j in np.nonzero(alive)[0]:
            W = np.vstack([cand[j][1][::2], cand[j][1][-1:]])
            d = np.hypot(W[:, None, 0] - V[None, :, 0], W[:, None, 1] - V[None, :, 1])
            dpad[j] = min(dpad[j], d[-1].min())
            if d.min() < w + gap or d[-1].min() < need + w / 2 or d[:, -1].min() < need + w / 2 or d[-1, -1] < 2 * pad[0] + gap:
                alive[j] = False
    print("    devre: %d aday, %d hat" % (len(cand), count))


def v1c(art, ws, wx, wy, rw, rx, ry, seed=11, edge=SKY, border=3.0):
    """v1b improved (user 2026-11-29, items 1 3 4 5): balanced layout, even and thicker tracks, one border for the
    wolf and the robot."""
    disc(art)
    ring(art, 291, 4, SKY)
    gl, _ = T.title("ALFA 202502", 34.0, 240.0, 0.05)
    tp = put_title(art, gl)
    wb = kurt.border_polygon(ws, wx, wy); place = robot_place(rw, rx, ry); sil = robot_sil_polys(place)
    wm, rm = T.halo_of(fill_mask([wb]), RES, border)[0], T.halo_of(fill_mask(sil), RES, border)[0]
    hid = wm | rm
    tm = fill_mask(tp, grow=8); ang = np.degrees(np.arctan2(GX, GY)); hr = np.hypot(GX, GY)   # no track between letters
    blocked = tm | rim_mask(282) | ((hr > hr[tm].min()) & (ang > ang[tm].min()) & (ang < ang[tm].max()))
    tracks_even(art, sample_inside(wb, 22) + sample_inside_polys(sil, 22), hid, blocked, 40, seed, rlim=278)
    wolf(art, ws, wx, wy)
    res = 4.0; n = int(2 * R0 * res); im = Image.new("L", (n, n), 0)
    kd = ImageDraw.Draw(im)                              # the whole head: some tufts reach past its border
    for g in art.groups:
        for it in g["items"] if g["name"] == "Kurt" else []:
            for s in it["subs"]:
                kd.polygon([((x + R0) * res, (R0 - y) * res) for x, y in T.flat(s, 12)], fill=255)
    head = np.asarray(im) > 0
    halo = max(T.halo_of(head, res, border, 4)[1], key=len)
    import kurt_kaynak as KK                             # sky again where the silhouette has gaps inside the border
    core = KK.blur(head.astype(float), border * res * 0.7) > 0.88
    core = T.halo_of(core, res, 0.25, 4)[1]
    for g in art.groups:
        for it in g["items"]:
            if g["name"] == "Kurt" and it["name"] == "Kenar":
                it["subs"] = [ccw(poly(halo))]; it["color"] = edge; it["sym"] = None
                if edge != SKY:
                    Art.item(g, "Kurt altı", SKY, [ccw(poly(max(core, key=len)))])
                    g["items"].insert(g["items"].index(it) + 1, g["items"].pop())
                break
    T.step_robot(art, place, 4.0, border, edge, smooth=4)
    if edge != WHITE:                                        # white stays behind the robot's holes
        g = [g for g in art.groups if g["name"] == "Robot"][0]
        Art.item(g, "Robot altı", WHITE, [ccw(poly([tuple(q) for q in P])) for P in sil])
        k = [i for i, it in enumerate(g["items"]) if it["name"] == "Robot kenarı"][0]
        g["items"].insert(k + 1, g["items"].pop())
    move_group_last(art, "Yazı")
    def edgept(M):
        return np.argwhere(M & ~(np.roll(M, 1, 0) & np.roll(M, -1, 0) & np.roll(M, 1, 1) & np.roll(M, -1, 1))) / RES
    def gapmin(A, B):
        return min(float(np.hypot(B[:, None, 0] - A[None, i:i + 200, 0], B[:, None, 1] - A[None, i:i + 200, 1]).min())
                   for i in range(0, len(A), 200))
    ew, er, et = edgept(wm), edgept(rm), edgept(fill_mask(tp))
    far = lambda M: float(np.hypot(GX[M], GY[M]).max())
    c = [(GX[M].mean(), GY[M].mean(), M.sum() / RES ** 2) for M in (wm, rm, hid)]
    print("    bosluk (kontur dahil): kurt-robot %.1f kurt-yazi %.1f robot-yazi %.1f | r kurt %.1f robot %.1f (halka ici 289)"
          % (gapmin(ew, er), gapmin(ew, et), gapmin(er, et), far(wm), far(rm)))
    print("    agirlik merkezi kurt %.0f,%.0f robot %.0f,%.0f ikisi %.0f,%.0f | alan %.0f / %.0f"
          % (*c[0][:2], *c[1][:2], *c[2][:2], c[0][2], c[1][2]))


LAYOUTS_1 = {                                               # (wolf scale, x, y, robot width, x, y)
    "1A Üst-alt": (0.62, 0, 92, 280, 0, -150),
    "1B Büyük kurt üstte": (0.70, 0, 78, 240, 0, -175),
    "1C Çapraz": (0.70, 80, 35, 250, -88, -110),
    "1D Ters çapraz": (0.70, -80, 35, 250, 88, -110),
}


def tidy_mid(sub, eps=0.15):
    """Merges neighbouring nodes closer than eps at their midpoint (keeps a mirrored pair mirrored)."""
    out = [dict(n) for n in sub]; k = 0
    while k < len(out) and len(out) > 4:
        a, b = out[k], out[(k + 1) % len(out)]
        if math.dist(a["p"], b["p"]) < eps:
            m = ((a["p"][0] + b["p"][0]) / 2, (a["p"][1] + b["p"][1]) / 2)
            sh = lambda h, p: (h[0] + m[0] - p[0], h[1] + m[1] - p[1])
            out[k] = {"p": m, "i": sh(a["i"], a["p"]), "o": sh(b["o"], b["p"])}
            out.pop((k + 1) % len(out))
        else:
            k += 1
    return out


def v1d(art, ws, wx, wy, rw, rx, ry, seed=11, border=3.0, eye="B", n=14, w=1.3, tint=0.34, cap=34.0,
        track=0.05, rdepth=0.0, title="ALFA 202502", bottom=None, number=None, rim=(291, 4),
        base=(240.0, 277.5)):
    """v1c with the user's 2026-11-29 remarks: fewer, thin, faded tracks kept off the title; the refined wolf with
    glow and depth; the red 202502 plate on the robot. number(art, group, place): drawn on the robot instead of the plate."""
    import kurt_rafine as KR
    import plaka
    art.rozet_devre = {"name": "Devre", "items": []}     # 1.8 pt tracks for the 52 mm badge sheet
    disc(art)
    ring(art, *rim, SKY)
    gl, _ = T.title(title, cap, base[0], track)
    if bottom:
        gl = gl + title_bottom(bottom, cap, base[1], track)
    tp = put_title(art, gl)
    place = robot_place(rw, rx, ry); sil = robot_sil_polys(place)
    items, bm, sw = KR.build(ws, wx, wy, eye)
    g = art.group("Kurt ışıma")
    for nm, col, ss in items:
        if nm.startswith("Işıma"):
            Art.item(g, nm, col, ss, sym=wx)
    wm = KR.to_badge(sw, wx, wy, GX, GY); rm = T.halo_of(fill_mask(sil), RES, border)[0]
    tm = fill_mask(tp, grow=20); ang = np.degrees(np.arctan2(GX, GY)); hr = np.hypot(GX, GY)   # no track in the title
    blocked = tm | rim_mask(278) | ((hr > hr[tm].min()) & (ang > ang[tm & (GY > 0)].min()) & (ang < ang[tm & (GY > 0)].max()))
    wb = kurt.border_polygon(ws, wx, wy)
    mixc = KR.mix("Devre Silik", NAVY, SKY, tint)
    tracks_even(art, sample_inside(wb, 22) + sample_inside_polys(sil, 22), wm | rm, blocked, n, seed, rlim=272,
                w=w, gap=16.0, pad=(3.2, 1.7), col=mixc, alt=(1.8, (3.5, 1.6), art.rozet_devre))
    g = art.group("Kurt")
    for nm, col, ss in items:
        if not nm.startswith("Işıma"):
            Art.item(g, nm, col, ss, sym=None if nm == "Derinlik" else wx)
    _, hr_, _ = T.step_robot(art, place, 4.0, border, WHITE, smooth=4)
    if rdepth:                                           # the robot's depth, as the wolf's but without glow
        core = T.halo_of(~hr_, 4.0, 0.2)[0]; core = ~core & hr_; sw2 = core.copy()
        for q in range(1, int(rdepth * 4) + 1):
            sw2[q:, q:] |= core[:-q, :-q]
        loops = T.halo_of(sw2, 4.0, 0.2, 3)[1]
        g = [x for x in art.groups if x["name"] == "Robot"][0]
        Art.item(g, "Robot derinlik", KR.DARK, [ccw(poly([tuple(q) for q in max(loops, key=len)]))])
        g["items"].insert(0, g["items"].pop())
    (number or plaka.draw)(art, [x for x in art.groups if x["name"] == "Robot"][0], place)
    move_group_last(art, "Yazı")
    for g in art.groups:
        if g["name"] in ("Kurt", "Yazı"):
            for it in g["items"]:
                it["subs"] = [tidy_mid(s) for s in it["subs"]]
    def edgept(M):
        return np.argwhere(M & ~(np.roll(M, 1, 0) & np.roll(M, -1, 0) & np.roll(M, 1, 1) & np.roll(M, -1, 1))) / RES
    def gapmin(A, B):
        return min(float(np.hypot(B[:, None, 0] - A[None, i:i + 200, 0], B[:, None, 1] - A[None, i:i + 200, 1]).min())
                   for i in range(0, len(A), 200))
    ew, er, et = edgept(wm), edgept(rm), edgept(fill_mask(tp))
    print("    bosluk: kurt(derinlik dahil)-robot %.1f kurt-yazi %.1f robot-yazi %.1f | r kurt %.1f robot %.1f"
          % (gapmin(ew, er), gapmin(ew, et), gapmin(er, et), hr[wm].max(), hr[rm].max()))


LAYOUTS_1C = [("1Da", (0.76, -72, 48, 280, 81, -96), SKY), ("1Db", (0.76, -72, 48, 280, 81, -96), WHITE)]


ORBITRON = "C:/Program Files/SOLIDWORKS Corp/SOLIDWORKS/spiop/files/resources/fonts/TrueType/Orbitron-Bold.ttf"   # SIL OFL
TRACK = 0.49584768                                           # ALFA ROBOTICS spans exactly -90 .. +90 degrees


def title_font():
    """Orbitron Bold with the slash of its zero removed (the O's counter inside the zero's outline; user 2026-11-29).
    Local copy: the logo files hold outlines only."""
    import os
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.ttLib import TTFont
    f = TTFont(ORBITRON); gs = f.getGlyphSet(); cm = f.getBestCmap(); pen = TTGlyphPen(None)
    for g, keep in (("0", 0), ("O", 1)):                     # both: contour 0 outer, 1 counter; same middle, 129 unit stems
        rec = DecomposingRecordingPen(gs); gs[cm[ord(g)]].draw(rec); k = -1
        for op, args in rec.value:
            k += op == "moveTo"
            if k == keep:
                getattr(pen, op)(*args)
    f["glyf"][cm[ord("0")]] = pen.glyph(); out = os.path.join(T.TMP, "Orbitron-Bold sifir.ttf"); f.save(out)
    return out


def badge(name, bottom, robot, number=None):
    """The badge both logos share (user 2026-11-29: ALFA ROBOTICS over the upper half circle, the team number below)."""
    art = Art(name); old = T.FONT; T.FONT = title_font()
    try:
        v1d(art, 0.76, -78, 50, *robot, cap=38.0, rdepth=3.5, title="ALFA ROBOTICS", bottom=bottom, number=number, rim=(290, 8),
            base=(238.0, 275.5), track=TRACK)
    finally:
        T.FONT = old
    return art


def meb_badge():
    return badge("MEB Robot Yarismasi - ALFA 202502", "202502", (264, 126, -55))


def frc_badge():
    import robot_8084
    robot_8084.use()
    return badge("FRC - ALFA 8084", "8084", (276, 117, -55), robot_8084.number)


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
    if sys.argv[1:2] == ["1d"]:                          # 1d A|B: the plain / the recommended options
        import plaka
        name = "1D3" + sys.argv[2]; kw = {}
        if sys.argv[2] == "B":
            plaka.SQUASH = 0.72; kw = dict(cap=38.0, track=0.03, rdepth=3.5)
        art = Art("ALFA 202502 - " + name); v1d(art, 0.76, -78, 50, 280, 86, -102, **kw)
        sp = os.path.join(T.TMP, "yeni_%s.svg" % name); T.svg(art, sp)
        T.render(sp, os.path.join(T.TMP, "yeni_%s.png" % name), 4000)
        sys.exit()
    if sys.argv[1:2] == ["1c"]:
        for name, a, e in LAYOUTS_1C:
            art = Art("ALFA 202502 - " + name); print(name); v1c(art, *a, edge=e)
            sp = os.path.join(T.TMP, "yeni_%s.svg" % name); T.svg(art, sp)
            T.render(sp, os.path.join(T.TMP, "yeni_%s_onizleme.png" % name), 1000)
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
