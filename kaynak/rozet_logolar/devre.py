# Circuit traces round the wolf, as in the ALFA 8084 source badge (user 2026-11-28, "bunu baz al"), drawn from
# scratch: sky-blue tracks of constant width with one 45-degree jog, coming out from under the wolf (drawn before
# it) and running to the rim, each ending in a round pad (a ring). A track is kept only if its visible part stays
# clear of the white field, the outer edge and the tracks already placed. Fills only.
import math

import numpy as np

from rozet_tasarim import Art, poly, ccw, cw, circle, L, R0

SKY = "ALFA Açık Mavi"
W = 2.0          # track width
PAD_R, PAD_r = 3.8, 1.8
GAP = 7.0        # clearance to the white field


def inside(pl, x, y):
    c = False; n = len(pl)
    for k in range(n):
        (ax, ay), (bx, by) = pl[k], pl[(k + 1) % n]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def poly_dist(pl, p):
    return min(seg_dist(p, pl[k], pl[(k + 1) % len(pl)]) for k in range(len(pl)))


def thick(pts, w):
    """A polyline as a filled outline of width w (miter joins, square ends)."""
    h = w / 2; left, right = [], []
    n = len(pts)
    for k in range(n):
        if k in (0, n - 1):
            a, b = (pts[0], pts[1]) if k == 0 else (pts[k - 1], pts[k])
            dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l; Lm = h
        else:
            d1 = (pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]); l1 = math.hypot(*d1)
            d2 = (pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]); l2 = math.hypot(*d2)
            n1 = (-d1[1] / l1, d1[0] / l1); n2 = (-d2[1] / l2, d2[0] / l2)
            m = (n1[0] + n2[0], n1[1] + n2[1]); lm = math.hypot(*m); nx, ny = m[0] / lm, m[1] / lm
            Lm = h / (nx * n1[0] + ny * n1[1])
        left.append((pts[k][0] + nx * Lm, pts[k][1] + ny * Lm)); right.append((pts[k][0] - nx * Lm, pts[k][1] - ny * Lm))
    return left + right[::-1]


def trim_end(pts, d):
    """The polyline shortened by d at its free end (the track stops inside the pad ring, clear of its hole)."""
    pts = list(pts); (ax, ay), (bx, by) = pts[-1], pts[-2]; l = math.hypot(bx - ax, by - ay)
    pts[-1] = (ax + (bx - ax) * d / l, ay + (by - ay) * d / l)
    return pts


def sample(pts, step=1.5):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / step))
        out += [(ax + (bx - ax) * j / n, ay + (by - ay) * j / n) for j in range(n + 1)]
    return out


def traces(art, wolf_border, white_polys, axis_x, start_y):
    RMAX = R0 - 14 - PAD_R          # pad centres inside the outer ring margin
    found = []

    def clear(pts):
        if not inside(wolf_border, *pts[0]) or poly_dist(wolf_border, pts[0]) < W + 2:   # start hidden under the wolf
            return False
        free = [p for p in sample(pts) if not inside(wolf_border, *p)]
        if len(free) * 1.5 < 14:                                  # too little shows outside the wolf
            return False
        e = pts[-1]
        if inside(wolf_border, *e) or poly_dist(wolf_border, e) < PAD_R + 3:
            return False
        for p in free:
            if math.hypot(*p) > RMAX + 0.01:
                return False
            for wp in white_polys:
                if inside(wp, *p) or poly_dist(wp, p) < GAP + PAD_R:
                    return False
            for q in found:                                       # keep apart from the tracks already placed
                if min(seg_dist(p, a, b) for a, b in zip(q, q[1:])) < W + 3.2 + (PAD_R if p == e else 0):
                    return False
        return True

    pattern = [(18, 1, 8), (30, -1, 8), (10, 1, 16), (40, 0, 0), (22, -1, 12), (6, 1, 8), (34, -1, 16), (14, 1, 6), (26, 0, 0), (12, -1, 10)]
    k = 0
    for y in [84 - 8 * j for j in range(40)]:                   # rightward
        x0 = axis_x + 60
        while x0 < R0 and inside(wolf_border, x0, y):
            x0 += 1
        run, sgn, rise = pattern[k % len(pattern)]; k += 1
        pts = [(axis_x + 60, y), (x0 + run, y)]
        if sgn:
            pts.append((x0 + run + rise, y + sgn * rise))
        lx, ly = pts[-1]
        ex = math.sqrt(max(0.0, RMAX ** 2 - ly * ly))
        if ex - lx >= 4:
            pts.append((ex, ly))
        if clear(pts):
            found.append(pts)
    for x in [axis_x - 124 + 8 * j for j in range(34)]:         # downward
        y0 = start_y
        while y0 > -R0 and inside(wolf_border, x, y0):
            y0 -= 1
        run, sgn, rise = pattern[k % len(pattern)]; k += 1
        pts = [(x, start_y), (x, y0 - run)]
        if sgn:
            pts.append((x + sgn * rise, y0 - run - rise))
        lx, ly = pts[-1]
        ey = -math.sqrt(max(0.0, RMAX ** 2 - lx * lx))
        if ly - ey >= 4:
            pts.append((lx, ey))
        if clear(pts):
            found.append(pts)

    g = art.group("Devre")
    for pts in found:
        Art.item(g, "Hat", SKY, [ccw(poly(thick(trim_end(pts, PAD_r + 0.6), W)))])
        p = pts[-1]
        Art.item(g, "Ped", SKY, [ccw(circle(p[0], p[1], PAD_R)), cw(circle(p[0], p[1], PAD_r))])
    print("  devre: %d hat" % len(found))
    return g


# ------------------------------------------------------------------ more tracks (user 2026-11-28: "eski logoda kurdun
# üst tarafında ve robotun etrafında da devreler var, aynı şekilde yap"): tracks of the same style coming out from
# under the wolf's upper half into the navy above it, and from under the robot into the white field round it. Each
# starts hidden under its shape, runs out in one of the 8 PCB directions, takes one 45-degree jog and ends in a pad;
# kept only if its visible part stays in its zone (clear of title, flag, arc bands, rim, the other zone and the
# tracks already placed). Checked on a raster of the badge (RES px per pt).
RES = 4.0


def _raster(polys, n):
    from PIL import Image, ImageDraw
    im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im)
    for P in polys:
        d.polygon([((x + R0) * RES, (R0 - y) * RES) for x, y in P], fill=255)
    return np.asarray(im) > 0


def _grow(M, pt):
    """Dilation by pt (square window; separable shifts)."""
    r = int(round(pt * RES)); out = M.copy()
    for ax in (0, 1):
        A = out.copy()
        for k in range(1, r + 1):
            if ax == 0:
                A[k:] |= out[:-k]; A[:-k] |= out[k:]
            else:
                A[:, k:] |= out[:, :-k]; A[:, :-k] |= out[:, k:]
        out = A
    return out


def _draw_track(occ, pts, w):
    """Mark a track with its clearance (round joins and ends) in the occupancy raster."""
    from PIL import Image, ImageDraw
    P = [((x + R0) * RES, (R0 - y) * RES) for x, y in pts]
    im = Image.new("L", (occ.shape[1], occ.shape[0]), 0); d = ImageDraw.Draw(im)
    d.line(P, fill=255, width=int(w * RES), joint="curve")
    for p in (P[0], P[-1]):
        rr = w * RES / 2; d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), fill=255)
    return occ | (np.asarray(im) > 0)


def _flat_group(art, name, n=12):
    from rozet_tasarim import flat
    out = []
    for g in art.groups:
        if g["name"] == name:
            for it in g["items"]:
                out += [[tuple(p) for p in flat(s, n)] for s in it["subs"]]
    return out


ROBOT_ARCS = 0   # arcs round the robot (user 2026-11-28: none, "robot üstündeki devreleri kaldır")


def more(art, wolf_border, robot_hidden, robot_halo):
    """wolf_border: polygon (badge pt); robot_hidden: bool raster (RES) where the robot image is opaque;
    robot_halo: polygons of the robot's white border."""
    n = int(2 * R0 * RES)
    c = (np.arange(n) + 0.5) / RES - R0
    X, Y = np.meshgrid(c, -c)
    rr = np.hypot(X, Y)
    white = _raster(_flat_group(art, "Zemin")[1:], n)                    # [0] is the navy disc
    title = _grow(_raster(_flat_group(art, "Yazı"), n), 7)
    from rozet_tasarim import hull
    flagm = _grow(_raster([hull([q for P in _flat_group(art, "Ay-yıldız") for q in P])], n), 7)   # incl. the crescent's hollow
    bands = _grow(_raster(_flat_group(art, "Yay çizgileri"), n), 4)
    wolf = _raster([wolf_border], n)
    halo = _raster(robot_halo, n) | robot_hidden
    occ = np.zeros((n, n), bool)                                       # tracks already placed (with clearance)
    for g in art.groups:
        if g["name"] == "Devre":
            for it in g["items"]:
                occ |= _raster(_flat_group_item(it), n)
    occ = _grow(occ, W + 3.2)
    rim = rr < R0 - 14
    zone_navy = rim & ~_grow(white, GAP) & ~title & ~flagm & ~wolf
    zone_white = rim & _shrink(white, 4.0) & ~title & ~flagm & ~bands & ~halo
    idx = lambda p: (int((R0 - p[1]) * RES), int((p[0] + R0) * RES))

    def ok(pts, hidden, zone):
        a = pts[0]; i, j = idx(a)
        if not hidden[i, j]:
            return False
        vis = [p for p in sample(pts, 0.5) if not hidden[idx(p)]]
        if len(vis) * 0.5 < 12:
            return False
        e = pts[-1]
        if hidden[idx(e)]:
            return False
        for p in vis:
            i, j = idx(p)
            if not zone[i, j] or occ[i, j]:
                return False
        for t in range(16):                                            # the pad ring inside the zone too
            q = (e[0] + (PAD_R + 1.5) * math.cos(t * math.pi / 8), e[1] + (PAD_R + 1.5) * math.sin(t * math.pi / 8))
            i, j = idx(q)
            if not zone[i, j] or occ[i, j]:
                return False
        return True

    dirs = [(math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)) for k in range(8)]
    runs = [(8, 1, 10, 22), (14, -1, 8, 16), (6, 1, 14, 30), (18, 0, 0, 20), (10, -1, 12, 26), (12, 1, 6, 14)]

    def grow_from(border, hidden, zone, out_dirs):
        nonlocal occ
        placed = []
        P = np.array(border, float); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        k = 0
        for s in np.arange(0, L_[-1], 9.0):
            q = P[np.searchsorted(L_, s).clip(1, len(P) - 1) - 1]
            for dk in out_dirs(q):
                d = np.array(dirs[dk]); k += 1
                a = q - d * 4.0                                        # start hidden under the shape
                l1, sg, rise, l2 = runs[k % len(runs)]
                done = False
                for sc in (1.0, 0.6, 0.35):                            # shorter where there is little room
                    # leave the shape, run l1, jog 45 degrees (rise), run l2 in the first direction
                    b = a.copy()
                    while np.hypot(*b) < R0 - 2 and hidden[idx(b)]:
                        b = b + d * 0.5
                    b = b + d * l1 * sc
                    pts = [tuple(a), tuple(b)]
                    if sg:
                        d2 = np.array(dirs[(dk + sg) % 8]); b = b + d2 * rise * sc * math.sqrt(2); pts.append(tuple(b))
                    for L2 in (l2 * sc, 0.0):
                        pp = pts + ([tuple(b + d * L2)] if L2 else [])
                        if ok(pp, hidden, zone):
                            placed.append(pp); occ = _draw_track(occ, pp, W + 2 * (W + 3.2) + 2 * PAD_R)
                            done = True
                            break
                    if done:
                        break
                if done:
                    break
        return placed

    def outward(cx, cy, allowed):
        def f(q):
            a = math.degrees(math.atan2(q[1] - cy, q[0] - cx)) % 360
            k = int(round(a / 45)) % 8
            return [kk for kk in (k, (k + 1) % 8, (k - 1) % 8) if kk in allowed]
        return f

    wb = np.array(wolf_border); wc = wb.mean(0)
    upper = [p for p in wolf_border if p[1] > wc[1] + 20]
    t_w = grow_from(upper, wolf, zone_navy, outward(wc[0], wc[1], {0, 1, 2, 3}))
    # and into the white strip above the head (between it and the title): out of the navy band round the wolf
    band = _grow(wolf, L["GAPW"] + 2) & ~white
    t_w += grow_from(upper, band, zone_white & ~band, outward(wc[0], wc[1], {0, 1, 2, 3, 4}))
    g = art.group("Devre 2")
    for pts in t_w:
        Art.item(g, "Hat", SKY, [ccw(poly(thick(trim_end(pts, PAD_r + 0.6), W)))])
        p = pts[-1]
        Art.item(g, "Ped", SKY, [ccw(circle(p[0], p[1], PAD_R)), cw(circle(p[0], p[1], PAD_r))])
    # round the robot, as in the source: tracks concentric with the arc bands (parallel to them) in the white field,
    # one end in a pad on the arc, the other turning 45 degrees inwards to a pad
    from rozet_tasarim import band
    free = zone_white & ~occ
    def at(x, y):
        i, j = idx((x, y)); return free[i, j]
    arcs = []
    for r in np.arange(236.0, 140.0, -6.0):
        step = math.degrees(0.5 / r); th = np.arange(0, 360, step)
        good = np.array([all(at((r + dr) * math.cos(math.radians(a)), (r + dr) * math.sin(math.radians(a)))
                             for dr in (-W / 2 - 1.5, 0, W / 2 + 1.5)) for a in th])
        k = 0
        while k < len(th):                                     # runs of free angles
            if not good[k]:
                k += 1; continue
            e = k
            while e + 1 < len(th) and good[e + 1]:
                e += 1
            a0, a1 = th[k], th[e]; k = e + 1
            cut = math.degrees((PAD_R + 3.0) / r)
            a0 += cut; a1 -= cut
            if math.radians(a1 - a0) * r < 16:
                continue
            arcs.append((r, a0, a1))
    arcs.sort(key=lambda q: -(q[2] - q[1]) * q[0])
    placed = 0
    for n_, (r, a0, a1) in enumerate(arcs):
        if placed >= ROBOT_ARCS:
            break
        pa = lambda rr, a: (rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)))
        # jog end: at a1 (or a0 for every other track), 45 degrees inwards, 9 pt, then a pad
        ja = a1 if n_ % 2 == 0 else a0
        tdir = np.array((-math.sin(math.radians(ja)), math.cos(math.radians(ja)))) * (1 if ja == a1 else -1)
        inn = -np.array(pa(1, ja))
        jd = (tdir + inn) / np.linalg.norm(tdir + inn)
        p0 = np.array(pa(r, ja)); p1 = p0 + jd * 9.0
        seg = [tuple(p0), tuple(p1)]
        pad_on_arc = pa(r, a0 if ja == a1 else a1)
        chk = [pa(r, a) for a in np.linspace(a0, a1, 60)] + [tuple(p0 + jd * t) for t in np.linspace(0, 9, 10)]
        if not all(at(*q) for q in chk):
            continue
        ring = lambda c: [(c[0] + (PAD_R + 1.5) * math.cos(t), c[1] + (PAD_R + 1.5) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16)]
        if not all(at(*q) for q in ring(tuple(p1)) + ring(pad_on_arc)):
            continue
        Art.item(g, "Hat", SKY, [band(r, W, a0, a1)])
        Art.item(g, "Hat", SKY, [ccw(poly(thick(trim_end(seg, PAD_r + 0.6), W)))])
        for c in (tuple(p1), pad_on_arc):
            Art.item(g, "Ped", SKY, [ccw(circle(c[0], c[1], PAD_R)), cw(circle(c[0], c[1], PAD_r))])
        occ = _draw_track(occ, [pa(r, a) for a in np.linspace(a0, a1, 60)] + [tuple(p1)], W + 2 * (W + 3.2) + 2 * PAD_R)
        free = zone_white & ~occ
        placed += 1
    print("  devre 2: kurt ustu %d, robot cevresi %d yay" % (len(t_w), placed))


def _flat_group_item(it):
    from rozet_tasarim import flat
    return [[tuple(p) for p in flat(s, 12)] for s in it["subs"]]


def _shrink(M, pt):
    return ~_grow(~M, pt)
