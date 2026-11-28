# The MEB robot from the goBILDA StarterBot (Mecanum) STEP model (user 2026-11-28: "step dosyasını al onu kullan"):
# the cached tessellation (kaynak/tmp/step_starterbot/parts.npz + parts.json, made by step_oku.py with OCP) is
# projected with the badge's isometric view, flat shaded with the robot palette (top / left / right tones per
# material), painted back to front into a label raster, and each label region is traced back to vector polygons
# (inset a little so the dark contour colour shows between faces, as in robot.py).
#   python robot_step.py   -> kaynak/tmp/rozet/robot_meb_step.png (preview) + robot_meb_step.json (cache)
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "tmp", "step_starterbot")
CACHE = os.path.join(HERE, "robot_meb_step.json")

# STEP model axes -> robot axes (x lower right, y lower left, z up); set after looking at the model
AXES = dict(x=(0, 1), y=(1, -1), z=(2, 1))             # robot axis = (STEP axis index, sign); STEP z is up
PX = 5.0                                                # raster px per model mm (tracing resolution)
TOL = 0.9                                               # polygon simplification tolerance, px


def material(rgb, name):
    """The robot palette material for a STEP part (its colour, then its name for the parts goBILDA colours alike)."""
    if "Label" in name and "5203" in name:
        return "yellow"                                 # the yellow wrap of the Yellow Jacket motors
    if "encoder cap" in name or "PATCH" in name:
        return "black"
    if "ROLLER" in name:
        return "rubber"
    if rgb is None:
        return "alu"
    r, g, b = rgb
    if r > 0.55 and g > 0.42 and b < 0.3:
        return "yellow"
    if r > 0.5 and g < 0.3 and b < 0.3:
        return "pcbr"
    if max(rgb) < 0.28:
        return "black"
    if max(rgb) - min(rgb) < 0.12 and max(rgb) < 0.5:
        return "rubber"
    return "alu"


def zraster(S, depth, F, lab, W, H):
    """Label raster by a z-buffer (each pixel takes the nearest face's label; larger depth = nearer). Painting
    whole triangles back to front by their centre depth hid the mecanum hubs seen through the wheel plates."""
    Z = np.full(W * H, -np.inf); L = np.zeros(W * H, np.int32)
    P = S[F]                                                       # (n, 3, 2)
    lo = np.floor(P.min(1)).astype(int); hi = np.ceil(P.max(1)).astype(int)
    size = np.maximum(hi[:, 0] - lo[:, 0], hi[:, 1] - lo[:, 1]) + 1
    a, b, c = P[:, 0], P[:, 1], P[:, 2]
    den = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    dz = depth[F]
    k = 1
    while True:
        grp = np.nonzero((size <= k) & (size > k // 2) & (np.abs(den) > 1e-12))[0]    # bbox side in (k/2, k]
        oy, ox = np.mgrid[0:k, 0:k]; ox = ox.ravel(); oy = oy.ravel()
        step = max(1, 4_000_000 // (k * k))
        for i0 in range(0, len(grp), step):
            g = grp[i0:i0 + step]
            xs = lo[g, 0, None] + ox; ys = lo[g, 1, None] + oy
            px, py = xs + 0.5, ys + 0.5
            A, B, C = a[g], b[g], c[g]; d = den[g][:, None]
            w1 = ((px - A[:, 0, None]) * (C[:, 1, None] - A[:, 1, None]) - (C[:, 0, None] - A[:, 0, None]) * (py - A[:, 1, None])) / d
            w2 = ((B[:, 0, None] - A[:, 0, None]) * (py - A[:, 1, None]) - (px - A[:, 0, None]) * (B[:, 1, None] - A[:, 1, None])) / d
            w0 = 1 - w1 - w2
            ok = (w0 >= 0) & (w1 >= 0) & (w2 >= 0) & (xs >= 0) & (ys >= 0) & (xs < W) & (ys < H)
            z = (w0 * dz[g, 0, None] + w1 * dz[g, 1, None] + w2 * dz[g, 2, None])[ok]
            pix = (ys * W + xs)[ok]; lb = np.broadcast_to(lab[g][:, None], ok.shape)[ok]
            if not len(pix):
                continue
            o = np.lexsort((z, pix)); pix, z, lb = pix[o], z[o], lb[o]
            last = np.r_[pix[1:] != pix[:-1], True]
            pix, z, lb = pix[last], z[last], lb[last]
            win = z > Z[pix]
            Z[pix[win]] = z[win]; L[pix[win]] = lb[win]
        if k >= size.max():
            break
        k *= 2
    return L.reshape(H, W)



def to_robot(V):
    out = np.empty_like(V)
    for k, ax in enumerate("xyz"):
        i, s = AXES[ax]; out[:, k] = s * V[:, i]
    return out


def tone(n):
    """Face tone from the outward normal (robot axes): the largest of up / +y / +x wins, as robot.tone."""
    return np.select([(n[:, 2] >= n[:, 1]) & (n[:, 2] >= n[:, 0]), n[:, 1] >= n[:, 0]], [0, 1], 2)   # 0 T, 1 L, 2 R


def rdp(P, eps):
    if len(P) < 3:
        return P
    a, b = P[0], P[-1]; d = b - a; L = math.hypot(*d)
    if L < 1e-9:
        dist = np.hypot(*(P - a).T)
    else:
        dist = np.abs(d[0] * (P[:, 1] - a[1]) - d[1] * (P[:, 0] - a[0])) / L
    i = int(np.argmax(dist))
    if dist[i] > eps:
        return np.vstack([rdp(P[:i + 1], eps)[:-1], rdp(P[i:], eps)])
    return np.array([a, b])


def build(view_rot=0):
    """Returns (regions, bbox): regions = [(material, tone, [polygon (badge-unit mm, y up), ...]), ...] in drawing
    order, plus the silhouette polygons [(None, 'C', [...])] first."""
    import kurt_kaynak as KK
    M = json.load(open(os.path.join(SRC, "parts.json"), encoding="utf-8"))
    D = np.load(os.path.join(SRC, "parts.npz")); V0 = D["V"].astype(float); F = D["F"]
    V = to_robot(V0)
    if view_rot:
        c, s = math.cos(math.radians(view_rot)), math.sin(math.radians(view_rot))
        V[:, :2] = V[:, :2] @ np.array([[c, s], [-s, c]])
    mat_of_v = np.empty(len(V), object)
    mats = []
    for m in M:
        mt = material(m["colour"], m["name"]); mats.append(mt)
        mat_of_v[m["v"][0]:m["v"][1]] = mt
    # projection (robot.Iso with S = 1, y up)
    c30 = math.cos(math.radians(30))
    X = (V[:, 0] - V[:, 1]) * c30; Y = V[:, 2] - 0.5 * (V[:, 0] + V[:, 1])
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    det = np.prod([AXES[a][1] for a in "xyz"])          # a mirrored mapping flips the winding
    nrm = det * np.cross(B - A, C - A); ln = np.linalg.norm(nrm, axis=1); ok = ln > 1e-12
    nrm[ok] /= ln[ok, None]
    front = (nrm @ np.array([1.0, 1.0, 1.0])) > 1e-6     # faces toward the viewer only
    keep = ok & front
    F = F[keep]; nrm = nrm[keep]
    tn = tone(nrm)
    mt = mat_of_v[F[:, 0]]
    depth = V @ np.array([1.0, 1.0, 1.0])                          # larger = nearer the viewer
    keys = sorted(set(zip(mt, tn)))
    kid = {k: i + 1 for i, k in enumerate(keys)}
    lab = np.array([kid[(a, b)] for a, b in zip(mt, tn)], np.int32)
    x0, x1, y0, y1 = X.min() - 4, X.max() + 4, Y.min() - 4, Y.max() + 4
    W, H = int((x1 - x0) * PX) + 1, int((y1 - y0) * PX) + 1
    PXY = np.c_[(X - x0) * PX, (y1 - Y) * PX]
    L = zraster(PXY, depth, F, lab, W, H)
    regions = []
    to_mm = lambda P: np.c_[P[:, 0] / PX + x0, y1 - P[:, 1] / PX]
    sil = []
    for loop in KK.contours(L > 0):
        P = np.array(loop, float)
        if abs(KK.signed_area(P)) > 4:
            sil.append(to_mm(rdp(np.vstack([P, P[:1]]), TOL)[:-1]))
    regions.append((None, "C", sil))
    names = "TLR"
    for (m_, t_), i in sorted(kid.items(), key=lambda kv: kv[1]):
        mask = L == i
        # inset: erode by one pixel so the contour colour shows between regions
        er = mask.copy()
        er[1:, :] &= mask[:-1, :]; er[:-1, :] &= mask[1:, :]; er[:, 1:] &= mask[:, :-1]; er[:, :-1] &= mask[:, 1:]
        polys = []
        for loop in KK.contours(er):
            P = np.array(loop, float)
            if abs(KK.signed_area(P)) < 3:
                continue
            Q = rdp(np.vstack([P, P[:1]]), TOL)[:-1]
            if len(Q) >= 3:
                polys.append(to_mm(Q))
        regions.append((m_, names[t_], polys))
    return regions, (x0, y0, x1, y1)


def draw(art, gname, place, g=None):
    """The cached regions into an Art group; place = (S, ox, oy): badge point = (ox + S x, oy + S y)."""
    import robot
    from rozet_tasarim import Art, area, ccw, cw, poly
    D = json.load(open(CACHE))
    S, ox, oy = place
    g = g or art.group(gname)
    # the contours come clockwise for outlines and counter-clockwise for holes (y up): turn outlines ccw and holes
    # cw, so the holes stay open (making every loop ccw filled the openings in the wheel plates)
    side = lambda s: ccw(s) if area(s) < 0 else cw(s)
    for m, t, ps in D["regions"]:
        col = "Robot Kontur" if m is None else robot.MATS[m][t]
        subs = [side(poly([(ox + S * x, oy + S * y) for x, y in P])) for P in ps if len(P) >= 3]
        subs = [s for s in subs if abs(area(s)) >= 0.05]  # specks under 0.05 pt2 cannot be seen or printed
        if subs:
            Art.item(g, "STEP " + (m or "kontur") + " " + t, col, subs)
    return g


def preview(png, S=0.6):
    from rozet_tasarim import Art, TMP, svg
    import pymupdf
    D = json.load(open(CACHE)); x0, y0, x1, y1 = D["bbox"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    a = Art("step"); draw(a, "Robot", (S, -S * cx, -S * cy))
    sp = os.path.join(TMP, "robot_meb_step.svg"); svg(a, sp)
    p = pymupdf.open(sp)[0]; W = p.rect.width; k = W / 600
    hw, hh = S * (x1 - x0) / 2 + 4, S * (y1 - y0) / 2 + 4
    p.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(W / 2 - hw * k, W / 2 - hh * k, W / 2 + hw * k,
                                                               W / 2 + hh * k)).save(png)


if __name__ == "__main__":
    import sys
    rot = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    R, bb = build(rot)
    json.dump(dict(bbox=bb, regions=[(m, t, [p.round(2).tolist() for p in ps]) for m, t, ps in R]),
              open(CACHE, "w"))
    print("regions", sum(len(p) for _, _, p in R), "bbox", [round(v, 1) for v in bb])
    preview(os.path.join(HERE, "..", "tmp", "rozet", "robot_meb_step.png"))
