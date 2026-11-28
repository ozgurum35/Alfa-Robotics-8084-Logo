# The badge wolf as in the source badge (user 2026-11-28: "kurt aynı olacaktı", then "bunu baz al" with the ALFA 8084
# badge image): the shapes of that source wolf are measured and redrawn as smooth bezier paths in the ALFA colours,
# exactly mirror-symmetric.
#   1. the source's right half is used (the left half has the robot over it) and mirrored about the wolf's axis
#      (found by mirror correlation: source x = 1174, through a pixel centre);
#   2. silhouette = what a flood of the coloured background (blue, green glow, circuits, white) does not reach;
#      tones by brightness, as nested regions drawn on
#      top of each other: navy base, sky (mid fur), ice (light fur), white (highlights), then the eyes;
#   3. every region is smoothed, outlined (marching squares), the right-half chains are fitted with cubic beziers
#      (Schneider) and mirrored, so left and right are the same curves;
#   4. the source's green glow round the head becomes a sky-blue border (ALFA colour), the eyes' green glow sky.
# Output: kurt_veri.json (local units, axis x = 0, y up, height ~ 330) for kurt.py.
#   python kurt_kaynak.py   -> kurt_veri.json + kaynak/tmp/rozet/kurt_kaynak_onizleme.png
import json
import math
import os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "kaynak ALFA 8084 rozet.jpg")
CROP = (860, 480, 1560, 1400)   # source px: wolf region
AXIS = 314                      # crop column of the axis (the right half starts here)
U = 2                           # working upscale
UNIT = 330.0 / 820.0            # local units per source px (head ~ 330 high)
LEVELS = [                      # name, colour, luminance threshold (source 0-255), smoothing radius (work px)
    ("Orta tüy", "ALFA Açık Mavi", 90, 2.2),
    ("Açık tüy", "ALFA Buz", 148, 2.2),
    ("Beyaz tüy", "Beyaz", 195, 2.2),
]
NOSE = dict(x=46, rows=(335, 540), feather=14.0, drop=26)   # nose bridge: a lower "Orta tüy" threshold there, so its
                                # navy stripe is as narrow as the source's dark stripe (user: too thick); source px
BORDER = 6.0                    # glow border, source px
RIM = 1.0                       # width of the edge left out of the tone regions, source px
MIN_AREA = 50.0                 # smallest region kept, source px^2
TOL = 1.1                       # bezier fit tolerance, work px


# ------------------------------------------------------------------ raster
def masks():
    a = np.asarray(Image.open(SRC).convert("RGB")).astype(float)
    x0, y0, x1, y1 = CROP
    R = a[y0:y1, x0 + AXIS:x1]
    r_, g_, b_ = R[..., 0], R[..., 1], R[..., 2]
    # background: blue or green (sky, glow, circuits) or the white field; the wolf's lilac fur is not background
    ok = (b_ - r_ > 45) | (g_ - np.maximum(r_, b_) > 30) | ((R.mean(-1) > 200) & (R.max(-1) - R.min(-1) < 30))
    bg = np.zeros_like(ok); bg[-1] = ok[-1]; bg[:, -1] = ok[:, -1]; bg[0] = ok[0]
    while True:
        n = bg.copy(); n[1:] |= bg[:-1]; n[:-1] |= bg[1:]; n[:, 1:] |= bg[:, :-1]; n[:, :-1] |= bg[:, 1:]; n &= ok
        if (n == bg).all():
            break
        bg = n
    wolf = ~bg
    # keep the head only: the white field / checkerboard corner of the crop is not the wolf
    lum = R.mean(-1)
    g = R[..., 1] - np.maximum(R[..., 0], R[..., 2])
    return R, wolf, lum, g


def up(arr, mode=Image.BILINEAR):
    h, w = arr.shape
    return np.asarray(Image.fromarray(arr.astype(np.float32), "F").resize((w * U, h * U), mode))


def blur(arr, r):
    """Separable Gaussian blur (sigma r), edges extended."""
    k = int(math.ceil(3 * r)); x = np.arange(-k, k + 1); w = np.exp(-x * x / (2 * r * r)); w /= w.sum()
    a = np.asarray(arr, float)
    p = np.pad(a, ((k, k), (0, 0)), mode="edge"); a = sum(w[i] * p[i:i + a.shape[0]] for i in range(2 * k + 1))
    p = np.pad(a, ((0, 0), (k, k)), mode="edge"); a = sum(w[i] * p[:, i:i + a.shape[1]] for i in range(2 * k + 1))
    return a


def largest(mask):
    """Only the largest 4-connected component (by flood from its seed)."""
    lab = np.zeros(mask.shape, np.int32); best = (0, 0); cur = 0
    H, W = mask.shape
    for y in range(0, H, 3):
        for x in range(0, W, 3):
            if mask[y, x] and not lab[y, x]:
                cur += 1; st = [(y, x)]; lab[y, x] = cur; n = 0
                while st:
                    yy, xx = st.pop(); n += 1
                    for v, u in ((yy + 1, xx), (yy - 1, xx), (yy, xx + 1), (yy, xx - 1)):
                        if 0 <= v < H and 0 <= u < W and mask[v, u] and not lab[v, u]:
                            lab[v, u] = cur; st.append((v, u))
                if n > best[0]:
                    best = (n, cur)
    return lab == best[1]


# ------------------------------------------------------------------ contours
def contours(M):
    """Marching squares on a boolean array (pixel centres at integer coords). Closed loops, region on the left
    (counter-clockwise in y-up coordinates after the y flip)."""
    P = np.pad(M.astype(np.uint8), 1)
    a = P[:-1, :-1]; b = P[:-1, 1:]; c = P[1:, 1:]; d = P[1:, :-1]      # tl, tr, br, bl
    case = a * 8 + b * 4 + c * 2 + d
    ys, xs = np.nonzero((case > 0) & (case < 15))
    nxt = {}
    # edge midpoints (cell at row y, col x of the padded grid; padded index i -> original i - 1)
    def T(y, x): return (x + 0.5 - 1, y - 1)           # top edge
    def Rr(y, x): return (x + 1 - 1, y + 0.5 - 1)
    def B(y, x): return (x + 0.5 - 1, y + 1 - 1)
    def Lf(y, x): return (x - 1, y + 0.5 - 1)
    # segments oriented with the inside on the left when y points down (image) -> after flipping y, inside left too
    table = {1: [(Lf, B)], 2: [(B, Rr)], 3: [(Lf, Rr)], 4: [(Rr, T)], 6: [(B, T)], 7: [(Lf, T)], 8: [(T, Lf)],
             9: [(T, B)], 11: [(T, Rr)], 12: [(Rr, Lf)], 13: [(Rr, B)], 14: [(B, Lf)]}
    for y, x in zip(ys, xs):
        k = int(case[y, x])
        if k in (5, 10):
            centre = (int(a[y, x]) + int(b[y, x]) + int(c[y, x]) + int(d[y, x])) / 4.0
            if k == 5:
                segs = [(Lf, T), (Rr, B)] if centre >= 0.5 else [(Lf, B), (Rr, T)]
            else:
                segs = [(T, Rr), (B, Lf)] if centre >= 0.5 else [(T, Lf), (B, Rr)]
        else:
            segs = table[k]
        for f, g in segs:
            nxt[f(y, x)] = g(y, x)
    loops = []
    while nxt:
        s, _ = nxt.popitem(); cur = _; loop = [s]
        while cur != s:
            loop.append(cur); cur = nxt.pop(cur)
        loops.append(loop)
    return loops


def signed_area(pts):
    p = np.asarray(pts); return 0.5 * float(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)))


# ------------------------------------------------------------------ bezier fitting (Schneider)
def _bez(c, t):
    t = np.asarray(t)[:, None]
    return (1 - t) ** 3 * c[0] + 3 * (1 - t) ** 2 * t * c[1] + 3 * (1 - t) * t ** 2 * c[2] + t ** 3 * c[3]


def _fit_one(P, u, t1, t2):
    A1 = (3 * (1 - u) ** 2 * u)[:, None] * t1; A2 = (3 * (1 - u) * u ** 2)[:, None] * t2
    C = np.array([[np.sum(A1 * A1), np.sum(A1 * A2)], [np.sum(A1 * A2), np.sum(A2 * A2)]])
    base = _bez(np.array([P[0], P[0], P[-1], P[-1]]), u)
    X = np.array([np.sum(A1 * (P - base)), np.sum(A2 * (P - base))])
    det = C[0, 0] * C[1, 1] - C[0, 1] ** 2
    seg = np.linalg.norm(P[-1] - P[0])
    if abs(det) > 1e-12:
        a1 = (X[0] * C[1, 1] - X[1] * C[0, 1]) / det; a2 = (C[0, 0] * X[1] - C[0, 1] * X[0]) / det
    else:
        a1 = a2 = seg / 3
    if a1 < seg * 1e-3 or a2 < seg * 1e-3 or a1 > seg * 2 or a2 > seg * 2:
        a1 = a2 = seg / 3
    return np.array([P[0], P[0] + t1 * a1, P[-1] + t2 * a2, P[-1]])


def _reparam(c, P, u):
    d = _bez(c, u) - P
    t = u[:, None]
    d1 = 3 * ((1 - t) ** 2 * (c[1] - c[0]) + 2 * (1 - t) * t * (c[2] - c[1]) + t ** 2 * (c[3] - c[2]))
    d2 = 6 * ((1 - t) * (c[2] - 2 * c[1] + c[0]) + t * (c[3] - 2 * c[2] + c[1]))
    num = np.sum(d * d1, 1); den = np.sum(d1 * d1 + d * d2, 1)
    out = u - np.where(np.abs(den) > 1e-12, num / np.where(np.abs(den) > 1e-12, den, 1), 0)
    return np.clip(out, 0, 1)


def _unit(v):
    n = np.linalg.norm(v); return v / n if n > 1e-12 else v


def fit(P, t1, t2, tol):
    """Cubic segments [[p0, c1, c2, p3], ...] through the points P with end tangents t1 (out of P[0]) and t2 (into
    P[-1], pointing back)."""
    if len(P) == 2:
        s = np.linalg.norm(P[1] - P[0]) / 3
        return [np.array([P[0], P[0] + t1 * s, P[1] + t2 * s, P[1]])]
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = d / d[-1]
    c = _fit_one(P, u, t1, t2)
    for _ in range(4):
        err = np.linalg.norm(_bez(c, u) - P, axis=1)
        if err.max() <= tol:
            return [c]
        u = _reparam(c, P, u); c = _fit_one(P, u, t1, t2)
    err = np.linalg.norm(_bez(c, u) - P, axis=1)
    if err.max() <= tol:
        return [c]
    k = int(np.argmax(err[1:-1])) + 1
    tc = _unit(P[k - 1] - P[k + 1])
    return fit(P[:k + 1], t1, tc, tol) + fit(P[k:], -tc, t2, tol)


def smooth_open(P, it=2):
    P = P.copy()
    for _ in range(it):
        P[1:-1] = 0.25 * P[:-2] + 0.5 * P[1:-1] + 0.25 * P[2:]
    return P


def smooth_closed(P, it=2):
    for _ in range(it):
        P = 0.25 * np.roll(P, 1, 0) + 0.5 * P + 0.25 * np.roll(P, -1, 0)
    return P


def corners(P, closed, k=4, ang=58):
    n = len(P); out = []
    for i in range(n):
        if not closed and (i < k or i >= n - k):
            continue
        a = P[(i - k) % n]; b = P[i]; c = P[(i + k) % n]
        v1 = _unit(b - a); v2 = _unit(c - b)
        if math.degrees(math.acos(max(-1, min(1, float(v1 @ v2))))) > ang:
            out.append(i)
    # keep the sharpest of each run
    res = []
    for i in out:
        if res and i - res[-1] <= k:
            continue
        res.append(i)
    return res


def chain_to_nodes(P, closed, tol, axis_ends=False):
    """Bezier nodes {p, i, o} for a chain. Closed: split at corners (or anywhere). Open (axis to axis): the end
    tangents are horizontal (the mirrored half continues smoothly) unless the end is a sharp point."""
    P = np.asarray(P, float)
    if closed:
        P = smooth_closed(P, 2)
        cs = corners(P, True)
        if not cs:
            cs = [0]
        segs = []
        for j, i0 in enumerate(cs):
            i1 = cs[(j + 1) % len(cs)]
            idx = list(range(i0, i1 + 1)) if i1 > i0 else list(range(i0, len(P))) + list(range(0, i1 + 1))
            Q = P[idx]
            if len(cs) == 1:
                Q = np.vstack([P[i0:], P[:i0 + 1]])
            corner = len(cs) > 1
            t1 = _unit(Q[min(3, len(Q) - 1)] - Q[0]) if corner else _unit(P[(i0 + 1) % len(P)] - P[i0 - 1])
            t2 = _unit(Q[max(-4, -len(Q))] - Q[-1]) if corner else -t1
            segs += fit(Q, t1, t2, tol)
        return segs_to_nodes(segs, closed=True)
    P = smooth_open(P, 2)
    cs = corners(P, False)
    pieces = []; last = 0
    for i in cs + [len(P) - 1]:
        pieces.append(P[last:i + 1]); last = i
    segs = []
    for j, Q in enumerate(pieces):
        if len(Q) < 2:
            continue
        if j == 0 and axis_ends:
            t1 = np.array([1.0, 0.0]) if Q[min(3, len(Q) - 1)][0] >= Q[0][0] else np.array([-1.0, 0.0])
            if abs(_unit(Q[min(4, len(Q) - 1)] - Q[0])[1]) > 0.8:   # leaves the axis steeply: a point
                t1 = _unit(Q[min(3, len(Q) - 1)] - Q[0])
        else:
            t1 = _unit(Q[min(3, len(Q) - 1)] - Q[0])
        if j == len(pieces) - 1 and axis_ends:
            t2 = np.array([1.0, 0.0]) if Q[max(-4, -len(Q))][0] >= Q[-1][0] else np.array([-1.0, 0.0])
            if abs(_unit(Q[max(-5, -len(Q))] - Q[-1])[1]) > 0.8:
                t2 = _unit(Q[max(-4, -len(Q))] - Q[-1])
        else:
            t2 = _unit(Q[max(-4, -len(Q))] - Q[-1])
        segs += fit(Q, t1, t2, tol)
    return segs_to_nodes(segs, closed=False)


def segs_to_nodes(segs, closed):
    nodes = []
    for s in segs:
        if nodes:
            nodes[-1]["o"] = tuple(s[1])
        else:
            nodes.append({"p": tuple(s[0]), "i": tuple(s[0]), "o": tuple(s[1])})
        nodes.append({"p": tuple(s[3]), "i": tuple(s[2]), "o": tuple(s[3])})
    if closed:
        nodes[0]["i"] = nodes[-1]["i"]; nodes.pop()
    return nodes


# ------------------------------------------------------------------ symmetric regions
def region_paths(Mr, tol, min_area=MIN_AREA):
    """Closed bezier subpaths of a region given by its right half Mr (column 0 next to the axis)."""
    full = np.concatenate([Mr[:, ::-1], Mr], axis=1)
    ax = Mr.shape[1] - 0.5                                  # axis between the two copies (pixel-centre coords)
    out = []
    for loop in contours(full):
        P = np.array(loop, float)
        if abs(signed_area(P)) < min_area * U * U:
            continue
        right = P[:, 0] > ax + 1e-9; left = P[:, 0] < ax - 1e-9
        if not left.any():
            out.append(("whole", chain_to_nodes(P, True, tol)))
            continue
        if not right.any():
            continue                                        # the mirror of a right loop
        # split at the axis crossings: rotate so the loop starts on the left side
        s = int(np.argmax(left)); P = np.roll(P, -s, 0)
        side = P[:, 0] - ax
        n = len(P); chains = []; cur = None
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            sa, sb = a[0] - ax, b[0] - ax
            if cur is not None:
                cur.append(a)
            if (sa <= 0 < sb) or (sa < 0 <= sb):            # entering the right side
                t = -sa / (sb - sa); cur = [a + (b - a) * t]
            elif cur is not None and ((sa > 0 >= sb) or (sa >= 0 > sb)):   # leaving it
                t = sa / (sa - sb); cur.append(a + (b - a) * t); chains.append(np.array(cur)); cur = None
        for C in chains:
            C[0][0] = ax; C[-1][0] = ax
            out.append(("half", chain_to_nodes(C, False, tol, axis_ends=True)))
    return out, ax


def to_local(nodes, ax, H, kind):
    """Work px -> local units (axis x = 0, y up); a half chain is completed with its mirror image."""
    f = lambda q: ((q[0] - ax) / U * UNIT, -(q[1]) / U * UNIT)
    nd = [{"p": f(n["p"]), "i": f(n["i"]), "o": f(n["o"])} for n in nodes]
    if kind == "whole":
        return [nd], [mirror(nd)]
    # chain from axis A to axis B on the right; the closed loop = chain + mirrored chain back from B to A
    m = mirror(nd)                      # reversed order, from B' (= B) to A' (= A)
    first, last = nd[0], nd[-1]
    loop = [dict(n) for n in nd[:-1]]
    loop.append({"p": (0.0, last["p"][1]), "i": last["i"], "o": m[0]["o"]})
    loop += [dict(n) for n in m[1:-1]]
    loop[0] = {"p": (0.0, first["p"][1]), "i": m[-1]["i"], "o": first["o"]}
    return [loop], []


def mirror(nd):
    mm = lambda q: (-q[0], q[1])
    return [{"p": mm(n["p"]), "i": mm(n["o"]), "o": mm(n["i"])} for n in reversed(nd)]


def build():
    R, wolf, lum, g = masks()
    wolf = largest(wolf)
    H = R.shape[0]
    W0 = up(wolf.astype(float))
    sil = blur(W0, 1.6) > 0.5
    layers = []
    # white border: silhouette grown by BORDER (blur of the mask, low threshold = dilation with round corners)
    grown = blur(W0, BORDER * U * 0.7) > 0.12
    layers.append(("Kenar", "ALFA Açık Mavi", grown))
    layers.append(("Siluet", "ALFA Lacivert", sil))
    L = up(lum)
    inner = blur(W0, 1.6) > 0.5
    inner = blur(inner.astype(float), RIM * U) > 0.93     # the source's light rim is replaced by the white border
    hh, ww = lum.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    r0, r1 = NOSE["rows"]
    dist = np.maximum(np.maximum(xx - NOSE["x"], 0), np.maximum(r0 - yy, yy - r1).clip(0))   # 0 inside the box
    nose = up(np.clip(1 - dist / NOSE["feather"], 0, 1))
    for name, col, th, r in LEVELS:
        TH = th - NOSE["drop"] * nose if name == "Orta tüy" else th
        m = blur(((L > TH) & inner).astype(float), r) > 0.5
        layers.append((name, col, m & inner))
    G = up(g)
    eye = (blur((G > 40).astype(float), 1.5) > 0.5) & sil
    layers.append(("Göz", "ALFA Açık Mavi", eye))
    Gr = up(R[..., 1])
    iris = (blur(((Gr > 205) & (G > 40)).astype(float), 1.5) > 0.5) & eye    # the brightest green: iris, glow core
    layers.append(("Göz parıltısı", "Beyaz", iris))
    fill = blur(eye.astype(float), 2.0) > 0.3                  # the eye with its pupil inside the iris
    pupil = (blur(((L < 70) & fill).astype(float), 1.5) > 0.5) & fill & ~iris
    layers.append(("Göz bebeği", "ALFA Lacivert", pupil))
    out = []
    for name, col, M in layers:
        paths, ax = region_paths(M, TOL, 2.0 if name.startswith("Göz") else MIN_AREA)
        subs = []
        for kind, nodes in paths:
            a, b = to_local(nodes, ax, H, kind); subs += a + b
        assert subs, "bos katman: " + name
        out.append({"name": name, "color": col, "subs": subs})
        print("  %-12s %3d alt yol, %4d dugum" % (name, len(subs), sum(len(s) for s in subs)))
    # shift so the ear tips are at y = 160 like the earlier head (placement in the badge stays comparable)
    top = max(n["p"][1] for it in out for s in it["subs"] for n in s)
    dy = 160 - top
    for it in out:
        it["subs"] = [[{k: (v[0], v[1] + dy) for k, v in n.items()} for n in s] for s in it["subs"]]
    # meta: source px (x from the axis, row from the crop top) -> local units: (x * unit, -row * unit + dy)
    meta = {"unit": UNIT, "dy": dy}
    json.dump({"meta": meta, "layers": out}, open(os.path.join(HERE, "kurt_veri.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return out


if __name__ == "__main__":
    build()
