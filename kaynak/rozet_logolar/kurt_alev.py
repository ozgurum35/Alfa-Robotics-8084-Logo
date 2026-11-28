# The wolf's eyes and the flame coming out of them (user 2026-11-28): the eye is drawn as clean geometry at the
# source eye's place (almond of two curves, iris, slit pupil, highlight); from its outer corner the source's glow streak,
# in red, runs up to the head's edge and turns into a red circuit track with a pad at its end. Right side defined, left
# side its mirror image. Coordinates are given in source px (x from the wolf's axis, row from the crop top) and
# mapped with the wolf data's meta (kurt_veri.json).
import math

import numpy as np

from rozet_tasarim import N, ccw, cw, circle, poly, xform

RED, WHITE, NAVY = "Türk Bayrağı Kırmızısı", "Beyaz", "ALFA Lacivert"

# eye (source px)
PI, PO = (62.0, 440.0), (160.0, 380.0)                       # inner and outer corner (as slanted as in the source)
IRIS_C = (98.0, 0.0)                                         # iris x as in the source (about 0.37 of the way out from
                                                             # the inner corner: looking ahead, not cross-eyed); y on
                                                             # the opening's mid line
# flame (user: an effect, not a line): the source's glow streak in red, as a soft glow (embedded transparent image,
# glow()): from the eye's outer corner it runs up along the brow to the head's edge (spine measured on the source, px)
# and goes on as a red vector circuit track ending in a pad
STREAK = [(156, 389), (168, 374), (184, 352), (200, 330), (224, 313), (254, 304), (282, 296), (306, 278), (322, 254)]
TW = 5.0                                                     # width at the streak's end (source px)
OPT = dict(eye="E3", flame="yok")                             # eye style (EYES), flame style (samples: kurt_ornek.py)
# eye styles (user: "gözleri beğenmedim, 5 örnek daha"): almond fill, iris colour (None: no iris), pupil (slit/round/
# None), eye glow colour (None: none); traced: the eye traced from the source instead of the drawn one
EYES = {
    "E1": dict(name="Kaynaktaki göz", traced=True, glow=(99, 196, 242)),
    "E2": dict(name="Parlayan mavi", fill="ALFA Açık Mavi", iris=None, pupil="slit", glow=(99, 196, 242)),
    "E3": dict(name="Buz bakış", fill="Beyaz", iris="ALFA Açık Mavi", pupil="round", glow=None),
    "E4": dict(name="Yeşil parlayan (kaynak rengi)", fill="Göz Yeşili", iris=None, pupil="slit", glow=(96, 214, 92)),
    "E5": dict(name="Beyaz parlayan", fill="Beyaz", iris=None, pupil=None, glow=(99, 196, 242)),
}


def mapping(meta):
    u, dy = meta["unit"], meta["dy"]
    return lambda q: (q[0] * u, -q[1] * u + dy)


def mirror_sub(sub):
    m = lambda q: (-q[0], q[1])
    return [{"p": m(n["p"]), "i": m(n["o"]), "o": m(n["i"])} for n in reversed(sub)]


def pair(sub):
    s = ccw(sub); return [s, ccw(mirror_sub(s))]


def catmull(pts, n=60):
    P = [np.array(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2]); return np.array(out)


def circle_pts(c, r, sc=(1.0, 1.0), n=72):
    return [(c[0] + r * sc[0] * math.cos(2 * math.pi * j / n), c[1] + r * sc[1] * math.sin(2 * math.pi * j / n)) for j in range(n)]


def flat_almond(almond, n=48):
    a, b = almond; out = []
    for p0, p1, p2, p3 in ((a["p"], a["o"], b["i"], b["p"]), (b["p"], b["o"], a["i"], a["p"])):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple((1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(p1) + 3 * (1 - t) * t * t * np.array(p2) + t ** 3 * np.array(p3)))
    return out


def clip_convex(P, C):
    """Sutherland-Hodgman: polygon P clipped by the convex polygon C (any orientation)."""
    sgn = 1 if sum(C[i][0] * C[(i + 1) % len(C)][1] - C[(i + 1) % len(C)][0] * C[i][1] for i in range(len(C))) > 0 else -1
    inside = lambda p, a, b: sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= 0
    def cut(p, q, a, b):
        x1, y1 = p; x2, y2 = q; x3, y3 = a; x4, y4 = b
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    out = list(P)
    for i in range(len(C)):
        a, b = C[i], C[(i + 1) % len(C)]; inp = out; out = []
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            if inside(q, a, b):
                if not inside(p, a, b):
                    out.append(cut(p, q, a, b))
                out.append(q)
            elif inside(p, a, b):
                out.append(cut(p, q, a, b))
    # drop points closer than 0.05 (the audit's duplicate-point rule)
    res = []
    for p in out:
        if not res or math.dist(p, res[-1]) > 0.05:
            res.append(p)
    if len(res) > 2 and math.dist(res[0], res[-1]) <= 0.05:
        res.pop()
    return res


def almond_half_height(almond, x):
    """Half the almond's height at x (from its two cubic curves; the iris centre lies on their mid line)."""
    a, b = almond
    def ys(p0, p1, p2, p3):
        t = np.linspace(0, 1, 400)[:, None]
        P = (1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(p1) + 3 * (1 - t) * t * t * np.array(p2) + t ** 3 * np.array(p3)
        return P[np.argmin(abs(P[:, 0] - x)), 1]
    y_up = ys(a["p"], a["o"], b["i"], b["p"]); y_lo = ys(b["p"], b["o"], a["i"], a["p"])
    return abs(y_up - y_lo) / 2, (y_up + y_lo) / 2


def noise(h, w, cell, rng):
    """Smooth value noise in [0, 1]: a random grid every `cell` px, bicubic upsampling."""
    from PIL import Image
    g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    im = Image.fromarray(g, "F").resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.clip(np.asarray(im)[:h, :w], 0, 1)


SRC_BOX = (0, 260, 266, 440)   # flame box in source px (x from the axis, y from the crop top), right side
SRC_FADE = 8                   # source px faded out at the box's outer edge


def glow_src(meta, place, png):
    """The flame exactly as in the source (user: "eskisinin aynısı"): the source's green glow streak beside the eye,
    recoloured red, as a transparent RGBA image in badge pt; the eye opening itself left clear. Right side from the
    source, left side its mirror. Returns the image rect."""
    from PIL import Image, ImageDraw
    import kurt_kaynak as KK
    f = mapping(meta); u = meta["unit"]
    x0, y0, x1, y1 = SRC_BOX; cx0, cy0, _, _ = KK.CROP
    a = np.asarray(Image.open(KK.SRC).convert("RGB")).astype(np.float32)
    R = a[cy0 + y0:cy0 + y1, cx0 + KK.AXIS + x0:cx0 + KK.AXIS + x1]
    s = np.clip((R[..., 1] - np.maximum(R[..., 0], R[..., 2]) - 10) / 90, 0, 1)
    core = np.clip((R.mean(-1) - 120) / 90, 0, 1) * s                 # the light inside of the neon streak
    fade = np.clip((x1 - x0 - np.arange(x1 - x0)) / SRC_FADE, 0, 1)[None, :]
    # past the head's edge only the streak's own row band, not the source's green outline glow running up and down
    yy = np.arange(y0, y1)[:, None]; xx = np.arange(x0, x1)[None, :]
    band = np.clip((10 - np.abs(yy - 330)) / 5, 0, 1)
    fade = fade * np.where(xx < 236, 1.0, np.maximum(band, np.clip((246 - xx) / 10, 0, 1)))
    s = s ** 0.7 * fade; core = core * fade
    ax = place((0, 0))[0]; xr = place(f((x1, y0)))[0]
    tp = place(f((x0, y0)))[1]; b = place(f((x0, y1)))[1]
    res = 8.0; Wh = int(round((xr - ax) * res)); Hd = int(round((tp - b) * res))
    up = lambda m: (lambda v: np.hstack([v[:, ::-1], v]))(np.asarray(Image.fromarray(m.astype(np.float32), "F").resize((Wh, Hd), Image.BICUBIC)).clip(0, 1))
    s = up(s); core = up(core)
    l = 2 * ax - xr
    # the eye opening stays clear
    im = Image.new("L", (2 * Wh, Hd), 0); d = ImageDraw.Draw(im)
    E = [place(q) for q in flat_almond(eye_almond(f, u))]
    for sg in (1, -1):
        d.polygon([((ax + sg * (x - ax) - l) * res, (tp - y) * res) for x, y in E], fill=255)
    em = KK.blur(np.asarray(im) / 255.0, 0.6 * res)
    halo = KK.blur(s, 2.5 * res)                                          # the neon's outer glow
    A = np.clip(np.maximum(s * 1.6, halo * 0.9), 0, 0.97) * (1 - em)
    red = np.array((235, 20, 30), np.float32); light = np.array((255, 205, 195), np.float32)
    rgb = red + (light - red) * np.clip(core * 1.4, 0, 1)[..., None]
    img = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), (A * 255).astype(np.uint8)])
    Image.fromarray(img, "RGBA").save(png)
    return [float(l), float(tp), float(xr), float(b)]


def glow(meta, place, png):
    """The flame as red smoke from both eyes (user: "dumansı bir efekt"), a transparent RGBA image in badge pt: wisps
    along the streak that widen as they rise, warped by smooth noise, patchy, fading out; a light glow where they
    leave the eye; and the eye glow of the eye style. Right side drawn, left side its mirror. Returns the image rect."""
    from PIL import Image, ImageDraw
    import kurt_kaynak as KK
    f = mapping(meta); u = meta["unit"]
    S = catmull(STREAK, 40); n = len(S); t = np.linspace(0, 1, n)
    Pb = np.array([place(f(p)) for p in S]); ax = place((0, 0))[0]
    sc = math.hypot(*np.subtract(place(f((1, 0))), place(f((0, 0)))))     # pt per source px
    res = 8.0; m = 34.0
    r = Pb[:, 0].max() + m; l = 2 * ax - r                               # symmetric about the axis
    tp = Pb[:, 1].max() + m; b = min(Pb[:, 1].min(), place(f(PI))[1]) - m
    Wd, Hd = int(round((r - l) * res / 2)) * 2, int((tp - b) * res)
    X = lambda x: (x - l) * res; Y = lambda y: (tp - y) * res
    rng = np.random.default_rng(8084)
    T = np.gradient(Pb, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.c_[-T[:, 1], T[:, 0]]
    dens = np.zeros((Hd, Wd), np.float32)
    for j in range(7):                                               # wisps
        amp = (3.0 + 2.6 * j) * sc; fr = 1.2 + 0.45 * j; ph = j * 1.7
        off = amp * t * np.sin(fr * math.pi * t + ph)
        P = Pb + Nn * off[:, None]
        w = (4.0 + 30.0 * t ** 1.1) * sc * (1.0 - 0.07 * j)                 # widens as it rises
        a = (1 - t) ** 1.3 * (0.42 - 0.035 * j)
        im = Image.new("L", (Wd, Hd), 0); d = ImageDraw.Draw(im)
        for k in range(n):
            rr = w[k] * res
            d.ellipse((X(P[k, 0]) - rr, Y(P[k, 1]) - rr, X(P[k, 0]) + rr, Y(P[k, 1]) + rr), fill=int(255 * a[k]))
        dens += KK.blur(np.asarray(im) / 255.0, (1.5 + 3.5 * j / 6) * res).astype(np.float32)
    # warp by smooth noise (the curls of smoke), re-blurred so no hard edges; density thinned in soft patches
    yy, xx = np.mgrid[0:Hd, 0:Wd]
    dx = (noise(Hd, Wd, int(9 * res), rng) - 0.5) * 10 * res; dy = (noise(Hd, Wd, int(9 * res), rng) - 0.5) * 10 * res
    xi = np.clip(xx + dx, 0, Wd - 1).astype(int); yi = np.clip(yy + dy, 0, Hd - 1).astype(int)
    dens = KK.blur(dens[yi, xi], 2.5 * res).astype(np.float32)
    dens *= 0.6 + 0.4 * noise(Hd, Wd, int(8 * res), rng)
    # light core where the smoke leaves the eye
    im = Image.new("L", (Wd, Hd), 0); d = ImageDraw.Draw(im)
    for k in range(int(n * 0.35)):
        rr = (2.2 * (1 - t[k] / 0.35) + 0.6) * sc * res
        d.ellipse((X(Pb[k, 0]) - rr, Y(Pb[k, 1]) - rr, X(Pb[k, 0]) + rr, Y(Pb[k, 1]) + rr), fill=int(255 * (1 - t[k] / 0.35)))
    core = KK.blur(np.asarray(im) / 255.0, 1.2 * res)
    A = np.clip(dens * 1.25, 0, 0.8) ** 1.15
    # colour: red, lighter in the core, darker where the smoke thins out
    red = np.array((227, 10, 23), np.float32); dark = np.array((150, 12, 30), np.float32)
    light = np.array((255, 190, 180), np.float32)
    thin = np.clip(1 - dens * 1.6, 0, 1)[..., None]
    rgb = red + (dark - red) * thin * 0.7
    rgb = rgb + (light - rgb) * (core ** 1.2)[..., None]
    A = np.maximum(A, core * 0.95)
    # eye glow of the eye style: a soft halo round the opening
    eg = EYES[OPT["eye"]].get("glow")
    if eg:
        im = Image.new("L", (Wd, Hd), 0); d = ImageDraw.Draw(im)
        E = [place(q) for q in flat_almond(eye_almond(f, u))]
        d.polygon([(X(x), Y(y)) for x, y in E], fill=255)
        em = np.asarray(im) / 255.0
        halo = np.clip(KK.blur(em, 2.5 * res) * 1.6, 0, 1) * (1 - em) * 0.85
        cg = np.array(eg, np.float32)
        tot = A + halo * (1 - A)
        rgb = (rgb * A[..., None] + cg * (halo * (1 - A))[..., None]) / np.maximum(tot, 1e-6)[..., None]
        A = tot
    img = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), (np.clip(A, 0, 1) * 255).astype(np.uint8)])
    img = np.maximum(img, img[:, ::-1])                              # left side: the mirror image
    Image.fromarray(img, "RGBA").save(png)
    return [float(l), float(tp), float(r), float(b)]


def eye_almond(f, u):
    """The eye opening: two cubic curves between the inner and the outer corner."""
    a = np.subtract(PO, PI); n = np.array((a[1], -a[0])) / np.hypot(*a)       # source px; n points up (y down)
    Q = lambda t, h: f(tuple(np.add(PI, a * t) + n * h))                       # along the corner line, h off it
    pi, po = f(PI), f(PO)
    return [N(pi, Q(0.25, -20.0), Q(0.30, 30.0)),                               # lower lid flatter, upper arched
            N(po, Q(0.75, 22.0), Q(0.70, -18.0))]


LID = dict(w=7.0, up_ext=24.0, lo_ext=20.0)   # lid lines (source px): width, how far past the outer (upper) and the
                                               # inner (lower) corner they run (user: "çizgileri biraz daha uzat")


def lid_line(P, ext, at_end, w):
    """A navy lid line along the curve P (local units), run on past one end by ext along its tangent, tapered at its
    two ends; returns its outline points."""
    P = np.asarray(P, float)
    if at_end:
        d = P[-1] - P[-2]; d /= np.hypot(*d); P = np.vstack([P, [P[-1] + d * ext * t for t in np.linspace(0.1, 1, 8)]])
    else:
        d = P[0] - P[1]; d /= np.hypot(*d); P = np.vstack([[P[0] + d * ext * t for t in np.linspace(1, 0.1, 8)], P])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = s / s[-1]
    W = w * np.clip(np.minimum(t, 1 - t) / 0.18, 0.15, 1.0)                 # tapered tips
    T = np.gradient(P, axis=0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]; Nn = np.c_[-T[:, 1], T[:, 0]]
    return [tuple(q) for q in np.vstack([P + Nn * W[:, None] / 2, (P - Nn * W[:, None] / 2)[::-1]])]


def bez(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(p1) + 3 * (1 - t) * t * t * np.array(p2) + t ** 3 * np.array(p3)


def items(meta):
    """[(name, colour, subs)] in local units, right side + mirror."""
    f = mapping(meta); u = meta["unit"]
    out = []
    E = EYES[OPT["eye"]]
    if E.get("traced"):
        return out                                            # kurt.head draws the source's eye layers instead
    almond = eye_almond(f, u); lids = flat_almond(almond)
    a, b = almond                                            # lid lines first: the eye covers their inner half
    up = bez(a["p"], a["o"], b["i"], b["p"]); lo = bez(b["p"], b["o"], a["i"], a["p"])
    out.append(("Göz kapağı", NAVY, pair(poly(lid_line(up, LID["up_ext"] * u, True, LID["w"] * u)))))
    out.append(("Göz kapağı", NAVY, pair(poly(lid_line(lo, LID["lo_ext"] * u, True, LID["w"] * u)))))
    out.append(("Göz", E["fill"], pair(almond)))
    c = f(IRIS_C); half, mid = almond_half_height(almond, c[0]); c = (c[0], mid)
    if E["iris"]:                                            # larger than the opening, cut by the lids, centred
        r = 1.55 * half
        out.append(("Göz bebeği halkası", E["iris"], pair(poly(clip_convex(circle_pts(c, r), lids)))))
    if E["pupil"] == "round":
        r = 0.7 * half
        out.append(("Göz bebeği", NAVY, pair(poly(clip_convex(circle_pts(c, r), lids)))))
        out.append(("Göz parıltısı", WHITE, pair(circle(c[0], c[1] + 0.45 * r, 0.3 * r))))
    elif E["pupil"] == "slit":
        out.append(("Göz bebeği", NAVY, pair(poly(clip_convex(circle_pts(c, half * 1.2, (0.22, 1.0)), lids)))))
    return out
