# The FRC 8084 logo's robot (user 2026-11-29: "2024 Assembly - Tchaikovsky.step", the same as the file, its own colours,
# only the bumpers red, the orange
# wheels ALFA navy): the surfaces read by step_renkli_oku.py (kaynak/tmp/step_tch) go through the same isometric
# label raster as the MEB robot (robot_step.py), scaled to the same cache width (700). Every colour is the file's own:
# as written on the faces to the lower left, a little lighter on the top and darker on the lower right faces.
#   python robot_8084.py [raster px per unit]   -> robot_8084.json (cache) + kaynak/tmp/rozet/robot_8084.png
import json
import math
import os
import sys

import numpy as np

import robot
import robot_step as RS
import rozet_tasarim as T

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "tmp", "step_tch")
CACHE = os.path.join(HERE, "robot_8084.json")
WIDTH = 700.0
RED = (214, 32, 39)                                       # the red of the 202502 plate
NUMBER, FONT = "8084", T.FONT                             # Classic Robot, as the title (user 2026-11-29)
HALF, ROUND = 414.0, 60.0                                 # bumper half width, plan radius of its corners, mm
NUM_Z, NUM_H = 9.75, 77.4                                 # number: height of its middle (on screen the middle of the face) and of its digits
NAVY = (0, 58, 111)                                       # ALFA Lacivert
LIME, YELLOW = (206, 255, 0), (255, 208, 0)               # the file's yellow-green parts -> yellow (user 2026-11-29)
BANDS = 30                                                # bumper shades, from the darkest (underside) to the top


def tones(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    return dict(T=c + (255 - c) * 0.18, L=c, R=c * 0.80)


def red(b):
    """Bumper shade b (0 .. BANDS - 1): the red darkened to 0.60 at the underside, lightened by 0.18 on top."""
    v = -0.40 + 0.58 * b / (BANDS - 1); c = np.array(RED, float)
    return "#%02x%02x%02x" % tuple(int(round(q)) for q in (c + (255 - c) * v if v > 0 else c * (1 + v)))


def register(h):
    """Colour h ("#rrggbb") as a robot material with three tones."""
    d = {}
    for t, c in tones(h).items():
        rgb = tuple(int(round(v)) for v in c); n = "Robot #%02x%02x%02x" % rgb
        T.COL[n] = (rgb, T._cmyk(rgb)); d[t] = n
    if h == "#%02x%02x%02x" % YELLOW:
        d = {}
        for t, rgb in (("T", (255, 224, 92)), ("L", YELLOW), ("R", (232, 184, 0))):
            T.COL["Robot Sarı " + t] = (rgb, T._cmyk(rgb)); d[t] = "Robot Sarı " + t
    if h == "#%02x%02x%02x" % NAVY:                          # the logo's own navy ink and its tones
        import kurt_rafine as KR
        d = dict(T=KR.mix("Teker Lacivert Açık", "ALFA Lacivert", "Beyaz", 0.18), L="ALFA Lacivert", R=KR.mix("Teker Lacivert Koyu", "ALFA Lacivert", KR.DARK, 0.5))
    robot.MATS[h] = dict(d, C="Robot Kontur")


def bumper():
    """The bumper's skin as triangles and their shades (see red): the model's own section (quarter rounds of 32.5 mm,
    half width 414, inner edge 331, height -59 .. 69) swept round the robot; the corners rounded in plan too (the model's
    are mitred; user 2026-11-29: the near corner must be curved like the others)."""
    a = np.radians(np.linspace(0, 90, 19)); r = 32.5
    sec = np.vstack([[[330, -59], [330, 69]], np.c_[HALF - r + r * np.sin(a), 69 - r + r * np.cos(a)],
                     np.c_[HALF - r + r * np.cos(a), -59 + r - r * np.sin(a)]])
    th = np.radians(np.concatenate([np.linspace(0, 90, 25) + 90 * q for q in range(4)])); q = np.repeat(np.arange(4), 25)
    cx = np.array([1, -1, -1, 1])[q]; cz = np.array([1, 1, -1, -1])[q]      # corner of each path point, direction th
    def ring(o, y):
        c = min(o, HALF - ROUND); m = max(0.0, o - (HALF - ROUND))
        return np.c_[cx * c + m * np.cos(th), np.full(100, y), cz * c + m * np.sin(th)]
    R = [ring(*p) for p in sec]; V, N = [], []
    for j, (A, B) in enumerate(zip(R, R[1:])):
        e = sec[j + 1] - sec[j]; nr, nz = np.array([-e[1], e[0]]) / np.hypot(*e)     # section normal: outward, up
        for k in range(100):
            l = (k + 1) % 100; w = th[k] + (0.5 * (th[l] - th[k]) if l % 25 else 0)  # direction in plan
            nx, ny = max(nr * np.cos(w), 0), max(nr * np.sin(w), 0)
            v = (0.18 if nz > 0 else -0.40) * nz * nz - 0.20 * nx * nx               # faces: +z (lower left) the red itself, +x darker
            b = int(round((v + 0.40) / 0.58 * (BANDS - 1)))
            for t in ((A[k], A[l], B[l]), (A[k], B[l], B[k])):
                V.append(t); N.append(b)
    return np.array(V), np.array(N, int)


def load():
    M = json.load(open(os.path.join(SRC, "mesh.json"), encoding="utf-8"))
    d = np.load(os.path.join(SRC, "mesh.npz")); V, C, F = d["T"], d["C"].astype(int), d["F"]; keep = np.ones(len(V), bool)
    for m in M:
        s = slice(*m["t"])
        if "Bumper v3" in m["path"]:                                        # redrawn by bumper() (fabric; the rest is inside it)
            keep[s] = False
        if "3in Wheel Intergrated" in m["path"]:                            # the orange wheels (user 2026-11-29)
            w = (C[s] == (236, 101, 46)).all(1); C[s] = np.where(w[:, None], NAVY, C[s])
    C[(C == LIME).all(1)] = YELLOW
    B, tn = bumper()
    n = np.cross(B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]); g = B.mean(1)       # outward: away from the section's middle
    o = np.maximum(np.abs(g[:, 0]), np.abs(g[:, 2])); mid = g * np.c_[365 / o, np.zeros(len(o)), 365 / o] + [0, 5, 0]
    flip = ((g - mid) * n).sum(1) < 0; B[flip] = B[flip][:, ::-1]
    return (np.concatenate([V[keep], B]), np.concatenate([C[keep], np.tile(RED, (len(B), 1))]),
            np.concatenate([F[keep], F.max() + 1 + tn]), np.concatenate([np.full(keep.sum(), -1), tn]))


def build(rot=0.0, px=RS.PX):
    """As robot_step.build: (regions, bbox) and the cache units per mm."""
    import kurt_kaynak as KK
    V0, C, F, tn = load(); code = C[:, 0] * 65536 + C[:, 1] * 256 + C[:, 2]
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def turn(V):
        x, y, z = V[..., 0], V[..., 1], V[..., 2]
        return np.stack([c * x + s * z, -s * x + c * z, y], -1).astype(float)   # robot axes: x lower right, y lower left, z up
    V = turn(V0)
    n = -np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); ln = np.linalg.norm(n, axis=1)
    ok = ln > 1e-9; n[ok] /= ln[ok, None]
    ok &= n @ np.ones(3) > 1e-6
    V = V[ok]; n = n[ok]; code = code[ok]; F = F[ok]; tn = tn[ok]; bp = tn >= 0; code[bp] = -1 - tn[bp]; tn = np.where(bp, 0, RS.tone(n))
    X = (V[..., 0] - V[..., 1]) * math.cos(math.pi / 6); Y = V[..., 2] - 0.5 * (V[..., 0] + V[..., 1])
    k = WIDTH / (X.max() - X.min()); X = X * k; Y = Y * k; depth = V.sum(-1) * k
    x0, x1, y0, y1 = X.min() - 4, X.max() + 4, Y.min() - 4, Y.max() + 4
    W, H = int((x1 - x0) * px) + 1, int((y1 - y0) * px) + 1
    S = np.stack([(X - x0) * px, (y1 - Y) * px], -1).reshape(-1, 2)
    cols, ci = np.unique(code, return_inverse=True)
    lc = 1 + ci.reshape(-1) * 3 + tn            # colour and tone; the raster itself keeps face + tone apart
    ids, first, li = np.unique(F.astype(np.int64) * 3 + tn, return_index=True, return_inverse=True)
    R = RS.zraster(S, depth.reshape(-1), np.arange(len(S)).reshape(-1, 3), (1 + li).reshape(-1).astype(np.int32), W, H)
    L = np.r_[0, lc[first]][R]; G = np.r_[-1, ids // 3][R]
    simp = lambda P: RS.rdp(np.vstack([P, P[:1]]), RS.TOL)[:-1]

    def loops(mask, least, inset):
        r, q = np.nonzero(mask.any(1))[0], np.nonzero(mask.any(0))[0]
        a, b = max(r[0] - 3, 0), max(q[0] - 3, 0); m = np.pad(mask[a:r[-1] + 4, b:q[-1] + 4], 2); g_ = np.pad(G[a:r[-1] + 4, b:q[-1] + 4], 2)
        if inset:                                        # inset: the contour colour shows between faces
            e = m.copy(); e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]
            e[1:] &= g_[1:] == g_[:-1]; e[:, 1:] &= g_[:, 1:] == g_[:, :-1]; m = e   # a thin line between faces of one colour
        out = []
        for g in KK.contours(m):
            P = np.array(g, float)
            if abs(KK.signed_area(P)) >= least:
                P = simp(P)
                if len(P) >= 3:
                    out.append(np.c_[(P[:, 0] + b - 2) / px + x0, y1 - (P[:, 1] + a - 2) / px])
        return out
    reg = [(None, "C", loops(L > 0, 4, False))]
    for i in np.unique(L):
        if i and cols[(i - 1) // 3] >= 0:
            ps = loops(L == i, 3, True)
            if ps:
                reg.append(("#%06x" % cols[(i - 1) // 3], "TLR"[(i - 1) % 3], ps))
    bc = np.r_[0, cols][np.where(L > 0, (L - 1) // 3 + 1, 0)]                # the bumper: shade over shade, no lines between
    bc = np.where(L > 0, bc, 0); bm = bc < 0
    inner = bm.copy(); inner[1:] &= bm[:-1]; inner[:-1] &= bm[1:]; inner[:, 1:] &= bm[:, :-1]; inner[:, :-1] &= bm[:, 1:]
    lev = np.where(inner, -1 - bc, -1)
    for b in range(BANDS):
        if (lev == b).any():
            m = lev >= b
            ps = loops(m, 3, False)
            reg.append((red(b), "L", ps))
    return reg, (x0, y0, x1, y1), k


def number(art, g, place):
    """The team number, white vector outlines where the model has its own (front and side bumper faces)."""
    from fontTools.ttLib import TTFont
    D = json.load(open(CACHE)); S, ox, oy = place; k = D["k"] * S; c30 = math.cos(math.pi / 6)
    f = TTFont(FONT); gs = f.getGlyphSet(); cm = f.getBestCmap()
    tr = 0.05 * f["head"].unitsPerEm; x = 0.0; gl = []
    for ch in NUMBER:
        pen = T.CubicPen(gs); gs[cm[ord(ch)]].draw(pen)
        gl += [T.xform(s, lambda p, x=x: (x + p[0], p[1])) for s in pen.out]; x += gs[cm[ord(ch)]].width + tr
    P = np.vstack([T.flat(s, 8) for s in gl]); lo, hi = P.min(0), P.max(0); h = NUM_H / (hi[1] - lo[1]); out = []
    for face in "LR":
        def B(p):
            u = (p[0] - (lo[0] + hi[0]) / 2) * h; Z = NUM_Z + (p[1] - (lo[1] + hi[1]) / 2) * h
            X, Y = (u, HALF) if face == "L" else (HALF, -u)
            return (ox + k * (X - Y) * c30, oy + k * (Z - 0.5 * (X + Y)))
        out += [T.xform(s, B) for s in gl]
    big = max(out, key=lambda t: abs(T.area(t)))
    T.Art.item(g, "Tampon yazısı", "Beyaz", [T.tidy(t if T.area(big) > 0 else T.reverse(t)) for t in out])


def use():
    """Makes this robot the one robot_step / rozet_tasarim draw."""
    RS.CACHE = CACHE
    for m, _, _ in json.load(open(CACHE))["regions"]:
        if m:
            register(m)


if __name__ == "__main__":
    R, bb, k = build(px=float(sys.argv[1]) if len(sys.argv) > 1 else RS.PX)
    json.dump(dict(bbox=[float(v) for v in bb], k=float(k),
                   regions=[(m, t, [p.round(2).tolist() for p in ps]) for m, t, ps in R]), open(CACHE, "w"))
    print("regions", sum(len(p) for _, _, p in R), "renk", len({m for m, _, _ in R}) - 1, "bbox", [round(float(v), 1) for v in bb], "k %.4f" % k)
    use()
    _d = RS.draw

    def _draw(art, gname, place, g=None):
        g = _d(art, gname, place, g); number(art, g, place)
        return g
    RS.draw = _draw
    RS.preview(os.path.join(HERE, "..", "tmp", "rozet", "robot_8084.png"))
