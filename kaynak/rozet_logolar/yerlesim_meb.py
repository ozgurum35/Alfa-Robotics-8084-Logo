# Layout search of the MEB badge (user 2026-11-29, balance): the largest wolf + robot of a given size ratio that stay
# clear of each other, the title and the rim, with their common centre of area nearest the axis. Prints the best few.
import numpy as np
import kurt, rozet_tasarim as T, rozet_yeni as Y
from PIL import Image, ImageDraw

Q = 3.0                                                  # pt per px
GAP, TGAP, RLIM = 16.0, 15.0, 270.0                      # wolf-robot, title, rim (halos of 4 pt included)
n = int(2 * T.R0 / Q) // 2 * 2 + 1
c = (np.arange(n) - n // 2) * Q; X, YY = np.meshgrid(c, -c)
def mask(polys):
    im = Image.new("L", (n, n)); d = ImageDraw.Draw(im)
    for P in polys: d.polygon([(x / Q + n // 2, n // 2 - y / Q) for x, y in P], fill=1)
    return np.asarray(im) > 0
N2 = 2 * n
F = lambda M: np.fft.rfft2(M.astype(float), (N2, N2))
def corr(A, B):                                          # B moved by (v, u) - n//2 hits A
    C = np.fft.irfft2(F(A) * F(B[::-1, ::-1]), (N2, N2)) > 0.5
    h = n - 1 - n // 2
    return C[h:h + n, h:h + n]
def grow(M, r):
    D = np.hypot(X, YY) <= r
    return corr(M, D)
art = Y.Art("x"); gl, _ = T.title("ALFA 202502", 34.0, 240.0, 0.05); tp = Y.put_title(art, gl)
bad = grow(mask(tp), TGAP) | (np.hypot(X, YY) > RLIM)
cells = lambda M: (int(M.sum()) * Q * Q)
res = []
for ws in np.arange(0.68, 0.84, 0.02):
    W = mask([kurt.border_polygon(ws, 0, 0)]); wbad = corr(bad, W)
    Wg = grow(W, GAP)
    wa = cells(W); wcx = X[W].mean(); wcy = YY[W].mean()
    for rw in np.arange(240, 311, 10):
        R = mask(Y.robot_sil_polys(Y.robot_place(rw, 0, 0))); rbad = corr(bad, R)
        ra = cells(R); rcx = X[R].mean(); rcy = YY[R].mean()
        WR0 = corr(Wg, R)
        for v in range(n // 2 - 34, n // 2 + 10, 2):
            for u in range(n // 2 - 50, n // 2, 2):
                if wbad[v, u]: continue
                dy, dx = v - n // 2, u - n // 2
                ok = ~(rbad | np.roll(WR0, (dy, dx), (0, 1)))
                ok[:n // 2] = False
                if not ok.any(): continue
                wx, wy = dx * Q, -dy * Q
                vs, us = np.nonzero(ok)
                rx = (us - n // 2) * Q; ry = -(vs - n // 2) * Q
                cx = (wa * (wx + wcx) + ra * (rx + rcx)) / (wa + ra)
                cy = (wa * (wy + wcy) + ra * (ry + rcy)) / (wa + ra)
                off = np.hypot(cx, cy + 22)              # the free field lies lower than the centre (title above)
                k = int(off.argmin())
                res.append((ws, rw, wx, wy, float(rx[k]), float(ry[k]), round(float(off[k]), 1), wa + ra))
import collections
best = {}
for r in res:
    k = (round(r[0], 2), int(r[1]))
    if k not in best or r[6] < best[k][6]: best[k] = r
for k in sorted(best, key=lambda k: -best[k][7])[:25]: print([round(float(x), 2) for x in best[k]])
print("capraz:")
D = [r for r in res if r[2] <= -63 and r[3] >= 36 and r[4] >= 54 and r[5] <= -84 and r[6] < 14]
best = {}
for r in D:
    k = (round(r[0], 2), int(r[1]))
    if k not in best or r[6] < best[k][6]: best[k] = r
for k in sorted(best, key=lambda k: -best[k][7])[:12]: print([round(float(x), 2) for x in best[k]])
