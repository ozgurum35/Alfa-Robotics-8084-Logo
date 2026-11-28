# Finds each robot's largest enlargement k (<= robot_kaynak.K) and the smallest shift (pt) so that the whole robot
# (user: "iki robotun da ön tarafı yarım çıkmış, tamamla") lies inside the rim margin, clear of the title and the flag
# by 3 pt, and (8084) its bumper lettering is not under the wolf.
#   python robot_yerlesim.py   -> prints k and shift for robot_kaynak.SRC
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import robot_kaynak as R
from rozet_tasarim import Art, L, flag, flat, heading

HERE = os.path.dirname(os.path.abspath(__file__))
RES = 2.0; RMAX = 280.0; CLEAR = 3.0


def mask(polys, grow):
    n = int(600 * RES); im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im)
    for P in polys:
        Q = [((x + 300) * RES, (300 - y) * RES) for x, y in P]
        d.polygon(Q, fill=255); d.line(Q + [Q[0]], fill=255, width=int(2 * grow * RES))
    return np.asarray(im) > 0


def fit(key, title_text):
    R.RCLIP = 1e9; R.SRC[key]["k"] = 1.0; R.SRC[key]["shift"] = (0.0, 0.0)
    R.build(key)
    D = json.load(open(os.path.join(HERE, "robot_%s_veri.json" % key), encoding="utf-8"))
    A = np.asarray(Image.open(D["image"]["file"]))[..., 3]; H, W = A.shape
    l, t, r, b = D["image"]["rect"]
    ys, xs = np.nonzero(A[::3, ::3] > 30); ys = ys * 3; xs = xs * 3
    P = np.c_[l + (xs + 0.5) / W * (r - l), t - (ys + 0.5) / H * (t - b)]
    m = P.mean(0)
    T = np.array([q for s in D["text"] for q in flat([{k: tuple(v) for k, v in n.items()} for n in s], 4)]) if D["text"] else None
    a = Art("t"); flag(a); heading(a, title_text)
    obst = mask([[tuple(p) for p in flat(s, 12)] for g in a.groups for it in g["items"] for s in it["subs"]], CLEAR)
    import kurt
    wolf = mask([kurt.border_polygon(L["wolfS"], L["AR"], L["wolfY"])], 0)
    n = obst.shape[0]
    def ok(k, sx, sy):
        Q = m + (P - m) * k + (sx, sy)
        if np.hypot(Q[:, 0], Q[:, 1]).max() > RMAX:
            return False
        i = ((300 - Q[:, 1]) * RES).astype(int); j = ((Q[:, 0] + 300) * RES).astype(int)
        if obst[i, j].any():
            return False
        if T is not None:
            Z = m + (T - m) * k + (sx, sy)
            i = ((300 - Z[:, 1]) * RES).astype(int); j = ((Z[:, 0] + 300) * RES).astype(int)
            if wolf[i, j].any():
                return False
        return True
    for k in np.arange(R.K, 0.7, -0.01):
        best = None
        for sx in range(-30, 41, 2):
            for sy in range(-40, 41, 2):
                if ok(k, sx, sy) and (best is None or math.hypot(sx, sy) < math.hypot(*best)):
                    best = (sx, sy)
        if best:
            # back to the robot's own placement: build() scales about its centre m0 at k, shift relative to that
            print("%s: k=%.2f shift=(%d, %d)" % (key, k, best[0], best[1]))
            return round(float(k), 2), best


if __name__ == "__main__":
    for key, txt in (("meb", "ALFA 202502"), ("alfa", "ALFA 8084")):
        if len(sys.argv) < 2 or key in sys.argv[1:]:
            fit(key, txt)
