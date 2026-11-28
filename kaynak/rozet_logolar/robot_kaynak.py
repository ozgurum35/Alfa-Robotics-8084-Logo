# The robots of the source badges (user 2026-11-28: "robotlar verdiğim logolardakinin aynısı olsun, aynı konumda ve
# daha büyük"; choice B: the source image itself): each robot is cut out of its source image (inside a hand-drawn
# outline round it and not background: white field, blue/navy, glow) and embedded as a transparent PNG, placed where
# the source has it (source circle -> badge circle) and enlarged by K about the robot's centre; a white vector border
# round it. On the ALFA 8084 robot the bumper's source lettering is painted out (filled from the bumper round it) and
# set again as vector outlines in the ALFA logo font (Classic Robot): upright letters on a baseline parallel to the
# bumper's edges, centred where the source lettering is (user: bumper as in the source, Classic Robot, parallel, centred).
#   python robot_kaynak.py   -> robot_<key>.png + robot_<key>_veri.json (badge pt, y up)
import json
import os
import sys

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

import kurt_kaynak as KK
from rozet_tasarim import FONT, CubicPen, flat, seg_x, tidy, xform

HERE = os.path.dirname(os.path.abspath(__file__))
K = 1.15          # enlargement about the robot's centre
RCLIP = 300.0 - 16   # nothing of the robot beyond this radius (k and shift are chosen so that nothing is cut)
U = 3             # image upscale (source px -> image px)
SRC = {
    "meb": dict(file="kaynak MEB robot yarismasi (ALFA 202502).jpg", crop=(20, 200, 460, 665),
                circle=(367.5, 372.4, 367.3), min_area=12.0, border=2.2,
                k=1.15, shift=(28.0, -12.0),   # robot_yerlesim.py: the whole robot inside the rim (user: nothing cut)
                poly=[(38, 380), (148, 248), (158, 212), (188, 212), (192, 258), (258, 276), (270, 262), (288, 268),
                      (296, 328), (322, 330), (348, 385), (385, 432), (395, 445), (396, 490), (345, 518), (330, 600), (250, 640),
                      (205, 668), (140, 612), (138, 562), (58, 502), (30, 452)],
                # left front wheel (user: wheels opposite each other, "sol teker a"): the front right wheel copied onto
                # the left one's place (its top shows in the source, the rest is behind the rim), behind the robot
                wheel=dict(poly=[(190, 560), (205, 551), (230, 551), (250, 560), (261, 575), (264, 595), (257, 620),
                                 (242, 640), (220, 644), (200, 635), (186, 620), (181, 600), (182, 577)],
                           moves=[(-137, -179, False), (190, -108, True)],
                           # two wheels a side (user): the middle wheel is erased (the rail behind it continued
                           # along the rail), the back one, cut by the wolf panel in the source, is the front one's copy
                           erase=[(95, -54)], rail=(190, -108))),
    "alfa": dict(file="kaynak ALFA 8084 rozet.jpg", crop=(10, 420, 1000, 1430),
                 circle=(799.9, 799.5, 799.1), min_area=70.0, border=4.5,
                 k=0.99, shift=(36.0, -24.0),   # robot_yerlesim.py: whole inside the rim, 3 pt clear of the flag (user)
                 poly=[(105, 705), (160, 675), (240, 690), (345, 450), (480, 445), (610, 500), (625, 560), (700, 770),
                       (780, 870), (880, 866), (898, 900), (905, 975), (992, 1022), (994, 1092), (600, 1316),
                       (486, 1382), (325, 1314), (318, 1210), (178, 1138), (176, 1172), (145, 1184), (120, 1178),
                       (70, 1140), (32, 1070), (30, 970),
                       (115, 905), (150, 800), (115, 795)],
                 # the robot's body (tray and tower): only the light field counts as background there, so the dark
                 # blue bars and the bumper's lower faces stay (user: front/left side still missing)
                 body=[(29, 1012), (159, 940), (342, 828), (350, 455), (607, 447), (629, 729), (814, 890), (880, 866),
                       (898, 900), (905, 975), (992, 1022), (994, 1092), (600, 1316), (486, 1382), (325, 1314),
                       (318, 1210), (178, 1138), (176, 1172), (145, 1184), (120, 1178), (70, 1140), (32, 1070)],
                 bumper=[(318, 1212), (482, 1288), (992, 1012), (994, 1092), (486, 1382), (325, 1312)],
                 # bumper lettering (source px): area to paint out; centre of the source lettering, its baseline slope
                 # (dy/dx, parallel to the bumper's edges), cap height, the most width; letters stand upright on the
                 # face as in the source (isometric face), centred on the source lettering (user: parallel, centred)
                 text=[dict(txt="ALFA", quad=[(318, 1222), (484, 1300), (484, 1378), (318, 1302)],
                            c=(401, 1302), slope=0.56, cap=46.0, wmax=152.0),
                       dict(txt="8084", quad=[(660, 1196), (832, 1110), (832, 1196), (660, 1280)],
                            c=(744, 1200), slope=-0.53, cap=56.0, wmax=195.0)]),
}


def background(R, key):
    r, g, b = R[..., 0], R[..., 1], R[..., 2]
    L = R.mean(-1); ch = R.max(-1) - R.min(-1)
    white = (L > 232) & (ch < 22)
    if key == "meb":
        navy = (b - r > 30) & (b - g > 12)       # the navy field (the grey drawing has no blue cast)
        return (L > 240) | navy                   # inside the outline there is no checkerboard; light grey is robot
    deep = (b - r > 60) & (g < 150)            # blue arcs, navy ring, circuits (the robot frame is light cyan)
    glow = (g - np.maximum(r, b) > 30)
    pale = (L > 214) & (ch < 26) & (b >= r)    # the white field's light blue-grey shading
    dark = (b - r > 30) & (L < 115)            # the navy ring and medallion
    return white | deep | glow | pale | dark


def crosses(sub):
    Q = flat(sub, 12); n = len(Q)                         # same test as rozet_tasarim.audit
    return any(seg_x(Q[i], Q[(i + 1) % n], Q[j], Q[(j + 1) % n])
               for i in range(n) for j in range(i + 2, n) if not (i == 0 and j == n - 1))


def quad_mask(shape, quad, x0, y0):
    m = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in quad], fill=1)
    return np.asarray(m) > 0


def paint_out(R, hole, it=600):
    """Fill the hole from the pixels round it (repeated neighbour averaging: a smooth fill that follows the
    bumper's shading)."""
    R = R.copy()
    ys, xs = np.nonzero(hole)
    a, b, c, d = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
    S = R[a:b, c:d]; H = hole[a:b, c:d]
    S[H] = S[~H].mean(0)
    for _ in range(it):
        A = (np.roll(S, 1, 0) + np.roll(S, -1, 0) + np.roll(S, 1, 1) + np.roll(S, -1, 1)) / 4
        S[H] = A[H]
    R[a:b, c:d] = S
    return R


def glyphs(t, f):
    """Classic Robot outlines of t["txt"] on the bumper face (source px), mapped to badge pt by f: letters upright,
    baseline on the face's slant, the word's ink box centred on t["c"]."""
    from fontTools.pens.boundsPen import BoundsPen
    font = TTFont(FONT); gs = font.getGlyphSet(); cm = font.getBestCmap()
    bp = BoundsPen(gs); gs[cm[ord("H")]].draw(bp); hb = bp.bounds
    s = t["cap"] / (hb[3] - hb[1])
    names = [cm[ord(ch)] for ch in t["txt"]]
    xs, x = [], 0.0
    for g in names:                                         # ink extent of the whole word
        p = BoundsPen(gs); gs[g].draw(p); xs += [x + p.bounds[0], x + p.bounds[2]]; x += gs[g].width
    w = (max(xs) - min(xs)) * s
    if w > t["wmax"]:
        s *= t["wmax"] / w; w = t["wmax"]
    hc = (hb[3] - hb[1]) * s; cx, cy = t["c"]; sl = t["slope"]
    out, x = [], 0.0
    for g in names:
        pen = CubicPen(gs); gs[g].draw(pen)
        def m(q, x=x):
            u = (x + q[0] - min(xs)) * s - w / 2; v = (q[1] - hb[1]) * s - hc / 2
            return f((cx + u, cy + sl * u - v))
        out += [tidy(xform(c, m)) for c in pen.out]
        x += gs[g].width
    return out


def build(key):
    c = SRC[key]
    a = np.asarray(Image.open(os.path.join(HERE, c["file"])).convert("RGB")).astype(float)
    x0, y0, x1, y1 = c["crop"]
    R = a[y0:y1, x0:x1]
    bg = background(R, key)
    if "body" in c:
        L_ = R.mean(-1); ch_ = R.max(-1) - R.min(-1)
        light = ((L_ > 232) & (ch_ < 22)) | ((L_ > 214) & (ch_ < 26) & (R[..., 2] >= R[..., 0]))
        bm = quad_mask(R.shape, c["body"], x0, y0)
        bg = np.where(bm, light, bg)
    robot = quad_mask(R.shape, c["poly"], x0, y0) & ~bg
    if "wheel" in c:                                        # a copied wheel, only where the robot is not
        R = R.copy()
        ys0, xs0 = np.nonzero(quad_mask(R.shape, c["wheel"]["poly"], x0, y0) & robot)
        u = np.array(c["wheel"]["rail"], float); u /= np.linalg.norm(u)
        for ex, ey in c["wheel"].get("erase", []):
            E = quad_mask(R.shape, [(x + ex, y + ey) for x, y in c["wheel"]["poly"]], x0, y0)
            E = KK.blur(E.astype(float), 2.5) > 0.02                 # a little wider than the wheel
            ys, xs = np.nonzero(E)
            sh = np.zeros(len(ys), int)                              # the first pixel behind the wheel along the
            for i, (yy_, xx_) in enumerate(zip(ys, xs)):             # rail (towards the back: clean rail there)
                s_ = 1
                while E[min(int(round(yy_ + s_ * u[1])), R.shape[0] - 1), min(int(round(xx_ + s_ * u[0])), R.shape[1] - 1)]:
                    s_ += 1
                sh[i] = s_
            sh = sh + 2                                              # lines along the rail stay whole
            qy = np.clip(np.round(ys + sh * u[1]).astype(int), 0, R.shape[0] - 1)
            qx = np.clip(np.round(xs + sh * u[0]).astype(int), 0, R.shape[1] - 1)
            R[ys, xs] = R[qy, qx]; robot[ys, xs] = robot[qy, qx]
        for mx_, my_, over in c["wheel"]["moves"]:
            yt, xt = ys0 + my_, xs0 + mx_
            ok = (yt >= 0) & (xt >= 0) & (yt < R.shape[0]) & (xt < R.shape[1])
            ys, xs, yt, xt = ys0[ok], xs0[ok], yt[ok], xt[ok]
            free = np.ones(len(yt), bool) if over else ~robot[yt, xt]
            R[yt[free], xt[free]] = R[ys[free], xs[free]]; robot[yt[free], xt[free]] = True
    if "bumper" in c:                                       # the whole bumper (its darker lower face too)
        robot |= quad_mask(R.shape, c["bumper"], x0, y0)
    for t in c.get("text", []):                             # source lettering -> painted out
        q = quad_mask(R.shape, t["quad"], x0, y0)
        robot |= q
        L = R.mean(-1); hole = q & (L > 175)
        hole = KK.blur(hole.astype(float), 1.5) > 0.05      # a little wider than the letters
        R = paint_out(R, hole)
    # source px -> badge pt: circle centre to the origin, radius to 300, y up; then K about the robot's centre
    cx, cy, cr = c["circle"]; s = 300.0 / cr
    ys, xs = np.nonzero(robot); mx = (xs.mean() + x0 - cx) * s; my = (cy - (ys.mean() + y0)) * s
    k = c.get("k", K); sx, sy = c.get("shift", (0.0, 0.0))
    def f(q):                                               # source px (pixel centres at integers)
        X = (q[0] - cx) * s; Y = (cy - q[1]) * s
        return (mx + (X - mx) * k + sx, my + (Y - my) * k + sy)
    KK.U = U
    W0 = KK.up(robot.astype(float))
    def fw(q):                                              # work px -> badge pt
        return f(((q[0] + 0.5) / U - 0.5 + x0, (q[1] + 0.5) / U - 0.5 + y0))
    hh, ww = W0.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    BX, BY = fw((xx, yy))
    inside = np.hypot(BX, BY) < RCLIP
    # clean silhouette: smooth, then only the pieces of real size (specks of background left out)
    sil = KK.blur(W0, 1.2 * U) > 0.5
    keep = Image.new("L", (ww, hh), 0); dr = ImageDraw.Draw(keep)
    loops = [np.array(l, float) for l in KK.contours(sil)]
    big = [P for P in loops if abs(KK.signed_area(P)) >= c["min_area"] * U * U]
    sgn = [np.sign(KK.signed_area(P)) for P in big]
    outer = sgn[int(np.argmax([abs(KK.signed_area(P)) for P in big]))]   # the largest loop is an outer one
    for P, sg in zip(big, sgn):
        if sg == outer:
            dr.polygon([tuple(p) for p in P], fill=255)
    for P, sg in zip(big, sgn):
        if sg != outer:
            dr.polygon([tuple(p) for p in P], fill=0)
    alpha = KK.blur(np.asarray(keep) / 255.0, 0.8) * inside
    rgb = np.asarray(Image.fromarray(R.astype(np.uint8)).resize((ww, hh), Image.LANCZOS))
    img = np.dstack([rgb, (np.clip(alpha, 0, 1) * 255).astype(np.uint8)])
    png = os.path.join(HERE, "robot_%s.png" % key)
    Image.fromarray(img, "RGBA").save(png)
    l, t_ = fw((-0.5, -0.5)); r, b = fw((ww - 0.5, hh - 0.5))
    # white border round the robot (vector)
    halo = (KK.blur(np.asarray(keep) / 255.0, c["border"] * U * 0.7) > 0.12) & inside
    subs = []
    for loop in KK.contours(halo):
        P = np.array(loop, float)
        if abs(KK.signed_area(P)) < c["min_area"] * U * U:
            continue
        for tol in (KK.TOL, KK.TOL / 2, KK.TOL / 4):          # a looser fit can cross itself: refit tighter
            sub = [{k: fw(v) for k, v in n.items()} for n in KK.chain_to_nodes(P, True, tol)]
            if not crosses(sub):
                break
        subs.append(sub)
    text = []
    for t in c.get("text", []):
        text += glyphs(t, f)
    out = {"kenar": subs, "image": {"file": png.replace("\\", "/"), "rect": [l, t_, r, b]}, "text": text}
    json.dump(out, open(os.path.join(HERE, "robot_%s_veri.json" % key), "w", encoding="utf-8"), ensure_ascii=False)
    print("  %s: kenar %d alt yol, gorsel %dx%d px, yazi %d alt yol" % (key, len(subs), ww, hh, len(text)))


if __name__ == "__main__":
    for k in (sys.argv[1:] or ["meb", "alfa"]):
        build(k)
