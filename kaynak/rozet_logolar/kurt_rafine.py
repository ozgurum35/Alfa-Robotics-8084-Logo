# The badge wolf, refined (user 2026-11-29: "kurt kafasını iyice incele daha göze hoş ... ışıma ve 3b derinlik efekti
# formadaki gibi"): specks out, ragged edges smoothed, an even navy rim and white border round the whole head, depth
# (extrusion down-right, light from the top left) and a glow that follows the outline - all opaque vector fills.
import numpy as np
from PIL import Image, ImageDraw

import kurt
import kurt_alev
import kurt_kaynak as KK
import rozet_tasarim as T
from rozet_tasarim import Art, N, ccw, flat, poly

RES = 6                                                  # raster px per pt, frame centred on the wolf's axis
H = 220                                                  # half frame, pt
RIM, EDGE = 1.5, 3.4                                     # navy rim, white border (pt)
DEPTH, GLOW, GLOW_N, GLOW_MAX = 6.0, 20.0, 14, 0.50      # pt, pt, steps, share of light blue next to the border
DARK = "Kurt Derinlik"
T.COL[DARK] = ((0, 30, 62), (100, 88, 48, 60))


def mix(name, a, b, t):
    """A colour between two ALFA colours (no transparency)."""
    f = lambda i: tuple(round(T.COL[a][i][k] * (1 - t) + T.COL[b][i][k] * t) for k in range(len(T.COL[a][i])))
    T.COL[name] = (f(0), f(1)); return name


def raster(subs):
    im = Image.new("L", (2 * H * RES,) * 2, 0); d = ImageDraw.Draw(im)
    for s in subs:
        d.polygon([((x + H) * RES, (H - y) * RES) for x, y in flat(s, 10)], fill=255)
    M = np.asarray(im) > 0
    return M | M[:, ::-1]                                # the head is mirror-symmetric


def sdist(M, r):
    """Euclidean distance (pt) to M, exact up to r: column distance, then the row minimum over offsets up to r."""
    n = M.shape[0]; k = int(r * RES) + 2; big = 1e4
    g = np.where(M, 0.0, big).astype(np.float32)
    for a in (g, g[::-1]):
        for i in range(1, n):
            a[i] = np.minimum(a[i], a[i - 1] + 1)
    g2 = g * g; out = g2.copy()
    for d in range(1, k + 1):
        np.minimum(out[:, d:], g2[:, :-d] + d * d, out=out[:, d:])
        np.minimum(out[:, :-d], g2[:, d:] + d * d, out=out[:, :-d])
    return np.sqrt(out) / RES


def outline(M, smooth, sym=True, tol=0.1):
    """The largest smoothed cubic outline of a raster; sym: exactly mirrored about x = 0."""
    P = max((np.array(q, float) for q in KK.contours(M)), key=lambda q: abs(KK.signed_area(q)))
    P = T.smooth_loop(P, smooth * RES)
    return fit(np.c_[P[:, 0] / RES - H, H - P[:, 1] / RES], sym, tol)


def fit(P, sym, tol):
    import robot_step
    if sym:                                              # the right half between the two axis crossings, mirrored
        s = P[:, 0] >= 0
        i0 = [i for i in range(len(P)) if s[i] and not s[i - 1]][0]
        P = np.roll(P, -i0, 0); s = np.roll(s, -i0)
        R = P[:int(np.argmin(s))].copy()
        R[0, 0] = R[-1, 0] = 0.0
        R = robot_step.rdp(R, tol)
        Q = np.vstack([R, (R[1:-1] * [-1, 1])[::-1]])
    else:
        Q = robot_step.rdp(np.vstack([P, P[:1]]), tol)[:-1]
    return ccw(curve(Q))


def curve(Q):
    """Closed cubic nodes through Q (Catmull-Rom directions, chord-scaled handles; sharp corners stay sharp)."""
    n = len(Q); out = []
    for i in range(n):
        a, b, c = Q[i - 1], Q[i], Q[(i + 1) % n]; t = c - a; L = np.hypot(*t) or 1
        la, lc = np.hypot(*(b - a)), np.hypot(*(c - b))
        k = 0.33 if ((b - a) @ (c - b)) / max(la * lc, 1e-9) > 0.3 else 0.12
        out.append(N(tuple(b), tuple(b - t / L * la * k), tuple(b + t / L * lc * k)))
    return out


def cubic(p0, p1, p2, p3):
    t = np.linspace(0, 1, 41)[:, None]
    return (1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(p1) + 3 * (1 - t) * t * t * np.array(p2) + t ** 3 * np.array(p3)


def upper_lid(D, s):
    """A heavier upper lid, lower toward the nose: a firmer look (eye "B")."""
    a, b = kurt_alev.eye_almond(kurt_alev.mapping(D["meta"]), D["meta"]["unit"])
    up, lo = cubic(a["p"], a["o"], b["i"], b["p"]), cubic(b["p"], b["o"], a["i"], a["p"])[::-1]
    w = np.linspace(0, 1, 41)
    if abs(up[0, 0]) > abs(up[-1, 0]):
        w = 1 - w
    low = up + (lo - up) * (0.36 - 0.12 * w)[:, None]
    P = []
    for p in np.vstack([up + [0, 0.5 / s], low[::-1][1:-1]]) * s:
        if not P or np.hypot(*(p - P[-1])) > 0.08:
            P.append(p)
    sub = ccw(poly([tuple(p) for p in P]))
    return [sub, ccw(kurt_alev.mirror_sub(sub))]


def build(s, dx, dy, eye="B"):
    """The refined head as (name, colour, subs) back to front, and the rasters of its border and of border + depth."""
    kurt.POS.update(s=s, dx=0.0, dy=0.0)
    D = kurt.data(); lay = {}
    for it in D["layers"]:
        lay.setdefault(it["name"], []).append((it["color"], [[kurt.place_node(n) for n in sub] for sub in it["subs"]]))
    head = raster([x for nm, L in lay.items() if nm != "Kenar" for _, ss in L for x in ss])
    grown = sdist(head, 3.2) <= 3.0                      # close notches under 6 pt
    head = head | (sdist(~grown, 3.2) > 3.0)
    d = sdist(head, RIM + EDGE + 1)
    sil = outline(d <= RIM, 1.1); border = outline(d <= RIM + EDGE, 2.2)
    bm = raster([border]); db = sdist(bm, GLOW + 1)
    items = []
    for k in range(GLOW_N, 0, -1):                       # glow: opaque offsets, light blue fading into the navy ground
        t = GLOW_MAX * (1 - (k - 0.5) / GLOW_N) ** 1.8; nm = "Işıma %02d" % k
        items.append((nm, mix(nm, "ALFA Lacivert", "ALFA Açık Mavi", t), [outline(db <= GLOW * k / GLOW_N, 2.0, tol=0.15)]))
    core = sdist(~bm, 1.0) > 0.7                    # inside the border, so no dark line shows on the lit side
    sw = core.copy()
    for q in range(1, int(DEPTH * RES) + 1):             # depth: the border swept down-right
        sw[q:, q:] |= core[:-q, :-q]
    items.append(("Derinlik", DARK, [outline(sw, 0.5, sym=False)])); sw = sw | bm
    items.append(("Kenar", "Beyaz", [border]))
    items.append(("Siluet", "ALFA Lacivert", [sil]))
    drop = 0
    for nm in ("Orta tüy", "Açık tüy", "Beyaz tüy"):
        for col, ss in lay[nm]:
            keep = [x for x in ss if abs(T.area(x)) >= 32.0 * s * s]   # specks out
            drop += len(ss) - len(keep); items.append((nm, col, keep))
    for nm, col, subs in kurt_alev.items(D["meta"]):
        items.append((nm, col, [[kurt.place_node(n) for n in sub] for sub in subs]))
    if eye == "B":
        items.append(("Üst göz kapağı", "ALFA Lacivert", upper_lid(D, s)))
    mv = lambda q: (q[0] + dx, q[1] + dy)
    items = [(nm, col, [T.xform(x, mv) for x in ss]) for nm, col, ss in items]
    print("    kurt: %d benek atildi, siluet %d / kenar %d dugum" % (drop, len(sil), len(border)))
    return items, bm, sw


def to_badge(M, dx, dy, GX, GY):
    """A local raster sampled on the badge grid."""
    u = ((GX - dx + H) * RES).astype(int); v = ((H - (GY - dy)) * RES).astype(int)
    ok = (u >= 0) & (v >= 0) & (u < M.shape[1]) & (v < M.shape[0])
    out = np.zeros(GX.shape, bool); out[ok] = M[v[ok], u[ok]]; return out
