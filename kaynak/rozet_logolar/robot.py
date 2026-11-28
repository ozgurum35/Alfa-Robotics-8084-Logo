# The two competition robots, drawn from scratch as shaded vectors (user 2026-11-28: "simetrik bir şekilde baştan
# çiz", isometric, close to the source images, the source parts simplified). Every part is a convex prism (box,
# slanted bar) or a cylinder (wheel, motor, roller) in 3D model units, projected isometrically and drawn back to
# front in the order given: a contour a little larger than the part, then its visible faces inset in three tones of
# its material (top light, the face to the lower left mid, the face to the lower right dark), so a thin contour line
# shows between faces; extrusion slots, mecanum rollers and hubs as details. Wheels stand opposite each other on
# both sides. Fills only.
#   model: x to the lower right, y to the lower left, z up; the viewer looks along -(1, 1, 1)
import math

from rozet_tasarim import Art, N, poly, ccw, circle, arc_nodes, xform

C30 = math.cos(math.radians(30))
OUT = 1.0     # contour round each part
JOINT = 0.45  # inset of the faces (contour line between them)
VIEW = (1.0, 1.0, 1.0)

# materials: T top, L face to the lower left (+y), R face to the lower right (+x), C contour
MATS = {
    "alu": dict(T="Alüminyum Açık", L="Alüminyum", R="Alüminyum Koyu", C="Robot Kontur"),
    "black": dict(T="Motor Gri", L="Motor Siyah", R="Motor Koyu", C="Robot Kontur"),
    "rubber": dict(T="Kauçuk Açık", L="Kauçuk", R="Kauçuk Koyu", C="Robot Kontur"),
    "blue": dict(T="Çerçeve Açık", L="Çerçeve Mavi", R="Çerçeve Koyu", C="Robot Kontur Mavi"),
    "cyan": dict(T="Tampon Açık", L="Tampon", R="Tampon Koyu", C="Robot Kontur Mavi"),
    "pcb": dict(T="Kart Yeşil", L="Kart Yeşil Koyu", R="Kart Yeşil Koyu", C="Robot Kontur"),
    "pcbr": dict(T="Kart Kırmızı", L="Kart Kırmızı Koyu", R="Kart Kırmızı Koyu", C="Robot Kontur"),
    "pcbb": dict(T="Kart Mavi", L="Kart Mavi Koyu", R="Kart Mavi Koyu", C="Robot Kontur"),
    "cable": dict(T="Kablo", L="Kablo", R="Kablo Koyu", C="Robot Kontur"),
    "plexi": dict(T="Pleksi Açık", L="Pleksi", R="Pleksi Koyu", C="Robot Kontur"),
    "white": dict(T="Panel Beyaz", L="Panel Gri", R="Panel Koyu", C="Robot Kontur"),
    "yellow": dict(T="Motor Sarı Açık", L="Motor Sarı", R="Motor Sarı Koyu", C="Robot Kontur"),
}
SLOT = {"T": "L", "L": "R", "R": "C"}          # an extrusion slot: one tone darker than its face


class Iso:
    """Projection: model point -> badge point (scale S, origin O)."""
    def __init__(self, S, ox, oy): self.S, self.ox, self.oy = S, ox, oy

    def __call__(self, p):
        x, y, z = p
        return (self.ox + self.S * (x - y) * C30, self.oy + self.S * (z - 0.5 * (x + y)))


def hull(pts):
    pts = sorted(set((round(x, 6), round(y, 6)) for x, y in pts))
    if len(pts) < 3:
        return pts
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 1e-9:
                h.pop()
            h.append(p)
        return h
    lo = half(pts); hi = half(pts[::-1])
    return lo[:-1] + hi[:-1]   # counter-clockwise


def offset(pl, d):
    """Counter-clockwise polygon pushed outward by d (negative: inward), miter joins."""
    n = len(pl); out = []
    for k in range(n):
        ax, ay = pl[k - 1]; bx, by = pl[k]; cx, cy = pl[(k + 1) % n]
        u1 = (bx - ax, by - ay); l1 = math.hypot(*u1); u2 = (cx - bx, cy - by); l2 = math.hypot(*u2)
        n1 = (u1[1] / l1, -u1[0] / l1); n2 = (u2[1] / l2, -u2[0] / l2)
        m = (n1[0] + n2[0], n1[1] + n2[1]); lm = math.hypot(*m); m = (m[0] / lm, m[1] / lm)
        L = d / max(0.3, m[0] * n1[0] + m[1] * n1[1])
        out.append((bx + m[0] * L, by + m[1] * L))
    return out


def ccw_pts(pl):
    a = sum(pl[i][0] * pl[(i + 1) % len(pl)][1] - pl[(i + 1) % len(pl)][0] * pl[i][1] for i in range(len(pl)))
    return list(pl) if a > 0 else list(pl)[::-1]


def tone(n):
    """Face tone from its outward normal: up -> T, +y (lower left on screen) -> L, +x (lower right) -> R."""
    ax = [abs(v) for v in n]
    if n[2] > 0 and ax[2] >= max(ax[0], ax[1]):
        return "T"
    return "L" if ax[1] >= ax[0] else "R"


def slot_strip(pl):
    """A slot along the long side of a face quad (screen points), or None for a squat face."""
    if len(pl) != 4:
        return None
    p0, p1, p2, p3 = pl
    a = math.dist(p0, p1); b = math.dist(p1, p2)
    if max(a, b) < 2.6 * min(a, b) or min(a, b) < 2.2:
        return None
    if a < b:                                   # make p0 -> p1 the long side
        p0, p1, p2, p3 = p1, p2, p3, p0
    lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    A = lerp(p0, p1, 0.03); B = lerp(p0, p1, 0.97); C = lerp(p3, p2, 0.97); D = lerp(p3, p2, 0.03)
    return [lerp(A, D, 0.42), lerp(B, C, 0.42), lerp(B, C, 0.58), lerp(A, D, 0.58)]


class Robot:
    """Collects parts in drawing order (back to front), then draws them into an Art group."""
    def __init__(self, iso): self.iso = iso; self.parts = []

    # --- prisms
    def prism(self, base, ext, mat="alu", name="Profil", slots=False, tones=None, holes=0):
        """Convex polygon base (3D points) extruded by ext; holes = pitch of a perforation grid on the faces."""
        top = [tuple(b[i] + ext[i] for i in range(3)) for b in base]
        n = len(base)
        faces = [base[::-1], top] + [[base[k], base[(k + 1) % n], top[(k + 1) % n], top[k]] for k in range(n)]
        verts = base + top
        c = [sum(q[i] for q in verts) / len(verts) for i in range(3)]
        shown = []
        for p in faces:
            u = [p[1][i] - p[0][i] for i in range(3)]; v = [p[2][i] - p[1][i] for i in range(3)]
            nrm = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            fc = [sum(q[i] for q in p) / len(p) for i in range(3)]
            if sum(nrm[i] * (fc[i] - c[i]) for i in range(3)) < 0:
                nrm = tuple(-x for x in nrm)
            if sum(nrm[i] * VIEW[i] for i in range(3)) > 1e-9:
                t = tone(nrm); M = MATS[mat]
                pl = ccw_pts([self.iso(q) for q in p])
                shown.append((M[(tones or {}).get(t, t)], pl))
                if slots:
                    s = slot_strip(pl)
                    if s:
                        shown.append((M[SLOT[t]], s))
                if holes:
                    h = self.holes(p, nrm, holes)
                    if h:
                        shown.append((M[SLOT[t]], h))
        self.parts.append(("prism", name, MATS[mat]["C"], hull([self.iso(v) for v in verts]), shown))

    def box(self, x0, x1, y0, y1, z0, z1, mat="alu", name="Profil", slots=False, tones=None, holes=0):
        self.prism([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, z1 - z0), mat, name, slots, tones,
                   holes)

    def holes(self, face, nrm, P):
        """A grid of round holes (pitch P) inside a planar face, kept clear of its edges; badge-space subpaths."""
        sub = lambda a, b: [a[i] - b[i] for i in range(3)]
        dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
        cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
        unit = lambda a: [v / math.sqrt(dot(a, a)) for v in a]
        p0 = face[0]; e1 = unit(sub(face[1], p0)); e2 = unit(cross(unit(nrm), e1))
        loc = [(dot(sub(q, p0), e1), dot(sub(q, p0), e2)) for q in face]
        r = 0.27 * P; m = r + 0.7
        def inside(u, v):
            n = len(loc); s = 0
            for i in range(n):
                (a, b), (c, d) = loc[i], loc[(i + 1) % n]
                L = math.hypot(c - a, d - b)
                cr = ((c - a) * (v - b) - (d - b) * (u - a)) / L
                t = ((u - a) * (c - a) + (v - b) * (d - b)) / L
                if abs(cr) < m and -m < t < L + m:
                    return False
                if (b > v) != (d > v) and u < a + (v - b) * (c - a) / (d - b):
                    s ^= 1
            return s == 1
        us = [q[0] for q in loc]; vs = [q[1] for q in loc]
        out = []
        u = min(us) + P / 2
        while u < max(us):
            v = min(vs) + P / 2
            while v < max(vs):
                if inside(u, v):
                    c3 = [p0[i] + u * e1[i] + v * e2[i] for i in range(3)]
                    out.append(ccw(xform(circle(0, 0, 1), lambda q, c3=c3: self.iso(
                        tuple(c3[i] + r * (q[0] * e1[i] + q[1] * e2[i]) for i in range(3))))))
                v += P
            u += P
        return out

    def rail(self, x0, x1, y0, y1, z0, z1, mat="alu"):
        """An extrusion: a box with slots on its long faces."""
        self.box(x0, x1, y0, y1, z0, z1, mat, "Profil", True)

    def bar(self, a, b, w, axis_w, mat="alu", name="Profil"):
        """Bar of square section w between centre points a and b; axis_w = the model axis its width runs along."""
        d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(v * v for v in d)); d = [v / L for v in d]
        e = [0, 0, 0]; e[axis_w] = 1.0
        q = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]
        h = w / 2
        corner = lambda p, s1: tuple(p[i] + s1 * h * q[i] - h * e[i] for i in range(3))
        self.prism([corner(a, -1), corner(b, -1), corner(b, 1), corner(a, 1)], tuple(w * v for v in e), mat, name, True)

    # --- cylinders
    def cyl(self, c, axis, r, h, mat="black", cap=None, rings=(), rollers=0, name="Silindir", rmat="rubber", rsize=(0.15, 0.30), decor=()):
        """Cylinder from the base centre c along +axis ("x", "y" or "z") by h, radius r; its +axis end faces the
        viewer: cap colour (default the material's top tone), rings = [(radius fraction, colour)] on the cap,
        rollers = number of mecanum rollers round the cap's rim."""
        E = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}
        o = self.iso((0, 0, 0))
        pr = lambda e: (self.iso(e)[0] - o[0], self.iso(e)[1] - o[1])
        a1, a2 = {"x": ("y", "z"), "y": ("x", "z"), "z": ("x", "y")}[axis]
        U = tuple(r * v for v in pr(E[a1])); V = tuple(r * v for v in pr(E[a2]))
        end = tuple(c[i] + h * E[axis][i] for i in range(3))
        def aff(p3):
            q0 = self.iso(p3)
            return lambda q: (q0[0] + q[0] * U[0] + q[1] * V[0], q0[1] + q[0] * U[1] + q[1] * V[1])
        back, front = aff(c), aff(end)
        D = (front((0, 0))[0] - back((0, 0))[0], front((0, 0))[1] - back((0, 0))[1])
        cr = lambda A, B: A[0] * B[1] - A[1] * B[0]
        th = math.degrees(math.atan2(cr(V, D), cr(U, D)))
        mid = math.radians(th + 90); pm = (math.cos(mid) * U[0] + math.sin(mid) * V[0], math.cos(mid) * U[1] + math.sin(mid) * V[1])
        a = th if pm[0] * D[0] + pm[1] * D[1] < 0 else th + 180     # back half faces away from D
        b1 = xform(arc_nodes(0, 0, 1, a, a + 180), back); f1 = xform(arc_nodes(0, 0, 1, a + 180, a + 360), front)
        for seg in (b1, f1):
            seg[0]["i"] = seg[0]["p"]; seg[-1]["o"] = seg[-1]["p"]
        body = ccw(b1 + f1)
        M = MATS[mat]
        disc = lambda f: ccw(xform(circle(0, 0, f), front))
        shown = [(M["L"], [body]), (M["C"], [disc(1.0)]), (cap or M["T"], [disc(1.0 - JOINT / max(self.iso.S * r, 1e-6))])]
        if rollers:
            rol, hi = [], []
            for k in range(rollers):
                ph = 2 * math.pi * k / rollers; cx, cy = 0.78 * math.cos(ph), 0.78 * math.sin(ph)
                ang = ph + math.pi / 2 + math.pi / 4; ca, sa = math.cos(ang), math.sin(ang)
                mk = lambda w, l, cx=cx, cy=cy, ca=ca, sa=sa: ccw(xform(xform(circle(0, 0, 1), lambda q: (
                    cx + l * q[0] * ca - w * q[1] * sa, cy + l * q[0] * sa + w * q[1] * ca)), front))
                rol.append(mk(*rsize)); hi.append(mk(rsize[0] * 0.4, rsize[1] * 0.67))
            shown += [(MATS[rmat]["C"], rol), (MATS[rmat]["T"], hi)]
        for col, pts in decor:                          # unit-cap polygons: [(colour, [(u, v), ...]), ...]
            shown.append((col, [ccw(poly([front(q) for q in pts]))]))
        for f, col in rings:
            shown.append((col, [disc(f)]))
        self.parts.append(("cyl", name, M["C"], body, shown))

    def text(self, s, cap, face, origin, col="Beyaz", name="Tampon yazısı"):
        """Text (logo font outlines) lying on a box face: face "y" = the face toward +y (u along +x), "x" = the face
        toward +x (u along -y); origin = model point of the text's baseline start; v is up (z)."""
        from fontTools.ttLib import TTFont
        from fontTools.pens.boundsPen import BoundsPen
        from rozet_tasarim import CubicPen, FONT, tidy
        f = TTFont(FONT); gs = f.getGlyphSet(); cm = f.getBestCmap()
        bp = BoundsPen(gs); gs[cm[ord("H")]].draw(bp); k = cap / (bp.bounds[3] - bp.bounds[1])
        ox, oy, oz = origin; subs = []; u0 = 0.0
        for ch in s:
            gname = cm[ord(ch)]; pen = CubicPen(gs); gs[gname].draw(pen)
            for c in pen.out:
                def f3(q, u0=u0):
                    u, v = u0 + q[0] * k, q[1] * k
                    p3 = (ox + u, oy, oz + v) if face == "y" else (ox, oy - u, oz + v)
                    return self.iso(p3)
                subs.append(tidy(xform(c, f3)))
            u0 += gs[gname].width * k
        self.parts.append(("text", name, None, None, [(col, subs)]))
        return u0

    def text_centred(self, s, cap, face, centre, col="Beyaz"):
        w = self.text(s, cap, face, (0, 0, 0), col); self.parts.pop()
        cx, cy, cz = centre
        o = (cx - w / 2, cy, cz - cap / 2) if face == "y" else (cx, cy + w / 2, cz - cap / 2)
        self.text(s, cap, face, o, col)

    # --- output
    def draw(self, art, gname):
        g = art.group(gname)
        for kind, name, C, sil, shown in self.parts:
            if kind == "prism":
                Art.item(g, name + " kontur", C, [ccw(poly(offset(sil, OUT)))])
                for col, pl in shown:
                    if isinstance(pl[0], list):                 # curved subpaths (holes)
                        Art.item(g, name, col, pl)
                    else:
                        Art.item(g, name, col, [ccw(poly(offset(ccw_pts(pl), -JOINT)))])
            elif kind == "cyl":
                Art.item(g, name + " kontur", C, [outline_curve(sil, OUT)])
                for col, subs in shown:
                    Art.item(g, name, col, subs)
            else:
                for col, subs in shown:
                    Art.item(g, name, col, subs)
        return g

    def points(self):
        """All drawn outline points (for fitting the robot into the white field)."""
        from rozet_tasarim import flat
        out = []
        for kind, name, C, sil, shown in self.parts:
            if kind == "prism":
                out += offset(sil, OUT)
            elif kind == "cyl":
                out += [tuple(p) for p in flat(outline_curve(sil, OUT), 8)]
        return out


def outline_curve(sub, d):
    """A curved closed outline pushed outward by d: each node moves along its bisector normal (handles with it)."""
    import numpy as np
    out = []
    n = len(sub)
    for k in range(n):
        p = np.array(sub[k]["p"]); i = np.array(sub[k]["i"]); o = np.array(sub[k]["o"])
        a = np.array(sub[k - 1]["p"]); b = np.array(sub[(k + 1) % n]["p"])
        t1 = p - i if np.linalg.norm(p - i) > 1e-9 else p - a
        t2 = o - p if np.linalg.norm(o - p) > 1e-9 else b - p
        t1 /= np.linalg.norm(t1); t2 /= np.linalg.norm(t2)
        n1 = np.array([t1[1], -t1[0]]); n2 = np.array([t2[1], -t2[0]])
        m = n1 + n2; m /= np.linalg.norm(m); L = d / max(0.3, float(m @ n1))
        sh = m * L
        out.append(N(tuple(p + sh), tuple(p + sh + (i - p)), tuple(p + sh + (o - p))))
    return out


# ------------------------------------------------------------------ the two robots
def mecanum(R, x, y, z, r, t, side):
    """A mecanum wheel with its axle along x: side -1 far (outside x), +1 near."""
    HUB = MATS["alu"]
    R.cyl((x, y, z), "x", r, t, "rubber", cap=MATS["rubber"]["L"], rollers=9,
          rings=[(0.50, HUB["C"]), (0.47, HUB["T"]), (0.36, HUB["L"]), (0.20, HUB["T"]), (0.08, HUB["C"])],
          name="Tekerlek")


class Swap:
    """A Robot proxy that swaps the model axes x and y (the same drawing, its front turned to the other side)."""
    def __init__(self, R): self.R = R
    s = staticmethod(lambda p: (p[1], p[0], p[2]))
    def box(self, x0, x1, y0, y1, z0, z1, *a, **k): self.R.box(y0, y1, x0, x1, z0, z1, *a, **k)
    def prism(self, base, ext, *a, **k): self.R.prism([self.s(p) for p in base], self.s(ext), *a, **k)
    def cyl(self, c, axis, *a, **k): self.R.cyl(self.s(c), {"x": "y", "y": "x"}.get(axis, axis), *a, **k)
    def bar(self, a, b, w, axis_w, *r, **k): self.R.bar(self.s(a), self.s(b), w, {0: 1, 1: 0}.get(axis_w, axis_w), *r, **k)


def gobilda_decor(n):
    """The yellow star side plate of a goBILDA mecanum wheel (n arms between the n rollers, a bolt at each tip),
    as unit-cap polygons for Robot.cyl(decor=...)."""
    pol = lambda r, a: (r * math.cos(a), r * math.sin(a))
    star = []
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n                 # arms between the rollers
        star += [pol(0.56, a - math.pi / n), pol(0.66, a - 0.11), pol(0.92, a - 0.075), pol(0.94, a), pol(0.92, a + 0.075), pol(0.66, a + 0.11)]
    out = [("Motor Sarı", star)]
    for k in range(n):
        c = pol(0.86, 2 * math.pi * (k + 0.5) / n)
        out.append(("Alüminyum Açık", [(c[0] + 0.045 * math.cos(t), c[1] + 0.045 * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(10)]]))
    return out


def meb_robot(R):
    meb_robot_x(Swap(R))                                # front to the lower left, as in the source badge


def meb_robot_x(R):
    """MEB robot after the user's reference (goBILDA FTC starter bot, 2026-11-28): perforated aluminium U-channel
    chassis on four mecanum wheels with yellow rollers (axles across, opposite and equal), yellow drive motors
    standing at the back corners, two perforated side plates carrying a sloped perforated ramp, the control hub
    inside, intake arms with big hubs at the front, a ribbed black intake roller between them and two small guide
    wheels on servos at the front corners. Front = +x; mirror symmetric about y = 40."""
    H = 4.0                                             # perforation pitch
    WR, WT, WZ = 12, 8, 12
    XW = (16, 78)
    def wheel(x, y):                                    # goBILDA mecanum: black rollers, yellow star plate, black hub
        R.cyl((x, y, WZ), "y", WR, WT, "rubber", cap="Motor Siyah", rollers=12, rmat="rubber", rsize=(0.19, 0.36),
              decor=gobilda_decor(12), rings=[(0.50, "Robot Kontur"), (0.47, "Motor Siyah"), (0.40, "Motor Sarı"),
              (0.37, "Robot Kontur"), (0.30, "Motor Siyah"), (0.11, "Alüminyum Açık")], name="Mekanum")
    for x in XW:                                        # far wheels
        wheel(x, -1 - WT)
    R.box(0, 96, 0, 6, 8, 20, "alu", "U profil", holes=H)            # far channel, back channel
    R.box(0, 6, 6, 74, 8, 20, "alu", "U profil", holes=H)
    R.box(6, 90, 6, 74, 8, 10, "alu", "Taban", holes=H)
    def motor(x, y):                                    # goBILDA motor: black gearbox, yellow can, black end cap
        R.cyl((x, y, 20), "z", 4, 8, "black", name="Dişli kutusu")
        R.cyl((x, y, 28), "z", 4, 14, "yellow", name="Motor")
        R.cyl((x, y, 37), "z", 4.3, 2, "pcbr", cap="Kart Kırmızı", name="Kablo")
        R.cyl((x, y, 42), "z", 3.4, 4, "black", cap="Motor Gri", name="Motor kapağı")
    motor(4, 3)
    R.prism([(8, 10, 20), (62, 10, 20), (62, 10, 40), (24, 10, 74), (16, 10, 86), (8, 10, 74)], (0, 1.5, 0), "alu", "Yan plaka", holes=H)
    R.box(8, 14, 11.5, 17.5, 20, 90, "alu", "Dikme", holes=H)         # far upright of the back goal post
    R.box(14, 28, 24, 56, 10, 24, "black", "Pil")                    # battery with its handle
    R.box(18, 24, 30, 50, 24, 27, "black", "Pil sapı"); R.box(14.5, 27.5, 28, 52, 18, 20, "cable", "Pil etiketi")
    R.box(30, 56, 22, 58, 10, 18, "black", "Kontrol ünitesi"); R.box(34, 46, 26, 36, 18, 18.6, "cable", "Etiket")
    R.box(50, 96, 4, 12, 20, 30, "alu", "Kol", holes=H)               # far intake arm with its hub
    R.cyl((90, 3, 25), "y", 9, 2, "alu", cap="Alüminyum", rings=[(0.75, "Alüminyum Koyu"), (0.3, "Robot Kontur")], name="Göbek")
    R.box(8, 14, 62.5, 68.5, 20, 90, "alu", "Dikme", holes=H)         # near upright, top beam across
    R.box(8, 14, 11.5, 68.5, 84, 90, "alu", "Üst kiriş", holes=H)
    R.prism([(62, 11.5, 40), (62, 68.5, 40), (24, 68.5, 74), (24, 11.5, 74)], (2.2, 0, 2.2), "alu", "Rampa", holes=H)
    R.prism([(8, 68.5, 20), (62, 68.5, 20), (62, 68.5, 40), (24, 68.5, 74), (16, 68.5, 86), (8, 68.5, 74)], (0, 1.5, 0), "alu", "Yan plaka", holes=H)
    motor(4, 77)
    R.box(0, 96, 74, 80, 8, 20, "alu", "U profil", holes=H)          # near channel, front channel
    R.box(90, 96, 6, 74, 8, 20, "alu", "U profil", holes=H)
    def guide(y):                                       # guide wheel on a servo at a front corner
        R.cyl((101, y, 6), "y", 6, 6, "rubber", cap="Kauçuk", rings=[(0.4, "Motor Gri")], name="Teker")
        R.box(97, 107, y - 1, y + 7, 12, 19, "black", "Servo")
        R.box(99, 105, y, y + 6, 19, 20, "alu", "Servo başı")
    guide(2)
    for y0 in range(12, 68, 4):                         # ribbed intake roller in front, between the guide wheels
        R.cyl((101, y0, 13), "y", 6.5, 2, "black", cap="Motor Siyah", name="Silindir")
        R.cyl((101, y0 + 2, 13), "y", 5, 2, "rubber", cap="Kauçuk Koyu", name="Silindir")
    guide(72)
    R.box(88, 98, 12, 68, 20, 32, "alu", "Ön kiriş", holes=6.0)      # front cross channel over the roller (big holes)
    R.box(50, 96, 68, 76, 20, 30, "alu", "Kol", holes=H)              # near intake arm with its hub
    R.cyl((90, 76, 25), "y", 9, 2, "alu", cap="Alüminyum", rings=[(0.75, "Alüminyum Koyu"), (0.3, "Robot Kontur")], name="Göbek")
    for x in XW:                                        # near wheels
        wheel(x, 81)


def alfa_robot(R):
    """ALFA 8084 FRC robot after the user's reference (a low robot with an A-frame pivot tower, 2026-11-28): bumpers
    all round (ALFA / 8084 lettering), a swerve module in each corner, a belly pan with the battery and the
    electronics under a polycarbonate cover, an A-frame of two white triangular side panels with aluminium edge
    tubes, a pivot shaft at the apex with a big sprocket and a gearbox on the near panel, an orange signal light on
    top, and a pocketed arm reaching from the apex down to the front with blue intake wheels at its end."""
    B = 9; H = 5.0
    R.box(0, 100, 0, B, 0, 16, "cyan", "Tampon")                     # back and far bumpers
    R.box(0, B, B, 100, 0, 16, "cyan", "Tampon")
    R.box(B, 100 - B, B, 100 - B, 3, 5, "alu", "Taban")              # belly pan
    for y in (B, 100 - B - 3):                          # frame tubes
        R.rail(B, 100 - B, y, y + 3, 5, 11, "alu")
    for x in (B, 100 - B - 3):
        R.rail(x, x + 3, B + 3, 100 - B - 3, 5, 11, "alu")
    def pod(x, y):                                      # swerve module
        R.box(x - 9, x + 9, y - 9, y + 9, 11, 14, "alu", "Modül")
        for dx, dy in ((-3.5, -3.5), (3.5, 3.5)):
            R.cyl((x + dx, y + dy, 14), "z", 3.8, 15, "black", cap="Alüminyum",
                  rings=[(0.55, "Alüminyum Koyu"), (0.25, "Alüminyum Açık")], name="Motor")
    pod(20, 20); pod(80, 20)
    S = Swap(R)                                         # the tower is built with its front along +y, drawn turned
    def panel(x0):                                      # (side panels face the lower left, as in the reference view)
        S.prism([(x0, 10, 5), (x0, 58, 5), (x0, 58, 86)], (1.5, 0, 0), "white", "Yan panel", tones={"R": "T", "L": "T"})
        S.bar((x0 + 0.75, 12, 7), (x0 + 0.75, 56, 82), 4, 0, "alu", "Profil")
        S.bar((x0 + 0.75, 57, 7), (x0 + 0.75, 57, 96), 4, 0, "alu", "Profil")
    def frame(x0):                                      # tower box on top: front upright and top bar, pocketed
        S.box(x0, x0 + 3, 66, 70, 40, 96, "alu", "Dikme", holes=3.5)
        S.box(x0, x0 + 3, 59, 66, 92, 96, "alu", "Üst kiriş", holes=3.5)
    S.cyl((26, 63, 94), "x", 11, 2, "alu", cap="Alüminyum", rollers=22, rmat="black", rsize=(0.06, 0.09),
          rings=[(0.82, "Alüminyum Koyu"), (0.78, "Alüminyum"), (0.3, "Alüminyum Koyu"), (0.18, "Robot Kontur")],
          name="Dişli")                                 # big sprocket on the top shaft
    panel(30); frame(30)
    S.box(36, 64, 18, 34, 5, 20, "black", "Akü"); S.box(40, 60, 22, 30, 20, 20.6, "alu", "Etiket")
    S.box(36, 64, 24, 28, 20, 21.2, "pcbr", "Akü kayışı")
    pod(20, 80)
    S.box(34, 66, 74, 90, 5, 10, "black", "Güç kartı")                # electronics under a polycarbonate cover
    S.box(38, 50, 77, 87, 10, 12, "alu", "Kontrolcü"); S.box(54, 62, 77, 85, 10, 13, "pcbr", "Sigorta")
    S.box(34, 66, 74, 90, 16, 17, "plexi", "Polikarbon kapak")
    S.cyl((28, 63, 94), "x", 2.6, 46, "black", cap="Motor Gri", name="Üst mil")
    for x0 in (40, 57):                                 # pocketed arm plates from the top shaft down to the front
        S.prism([(x0, 58, 96), (x0, 68, 92), (x0, 96, 44), (x0, 86, 34)], (2, 0, 0), "alu", "Kol plakası", holes=5.0, tones={"R": "L"})
    for a3, b3 in (((58, 72, 30), (58, 72, 68)), ((58, 72, 68), (60, 72, 76)), ((60, 72, 76), (65, 72, 76)),
                   ((65, 72, 76), (67, 72, 68)), ((67, 72, 68), (67, 72, 44))):
        S.bar(a3, b3, 4, 1, "black", "Kablo zinciri")   # black cable chain hanging in a U at the tower front
    for x, z in ((38, 54), (62, 54), (38, 36), (62, 36)):   # four intake wheels: black tyres, blue rims
        S.cyl((x, 90, z), "y", 7, 6, "rubber", cap="Kauçuk", rings=[(0.92, "Tampon"), (0.78, "Kauçuk"), (0.16, "Alüminyum Açık")], name="Tutucu teker")
    S.box(66, 72, 74, 80, 84, 90, "cable", "Sinyal lambası")        # orange signal light by the sprocket
    panel(68.5); frame(68.5)
    R.text_centred("ALFA", 7.0, "y", (38, 70, 22), col="Tampon Koyu")   # team name on the white panel
    pod(80, 80)
    R.box(100 - B, 100, B, 100, 0, 16, "cyan", "Tampon")             # near and front bumpers with the lettering
    R.box(0, 100, 100 - B, 100, 0, 16, "cyan", "Tampon")
    R.text_centred("ALFA", 8.0, "y", (50, 100, 8))
    R.text_centred("8084", 8.0, "x", (100, 50, 8))
