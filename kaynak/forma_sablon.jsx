// ALFA 8084 blank jersey template (forma şablonu), drawn from scratch with exact geometry.
// Keeps the look of the user's 2024 forma (D:/alfa/2024/2024 forma/Forma 2024.ai): same size, proportions,
// neck, sleeve and colours; but every line is a defined shape, so there are no drawing errors:
//  - body: mirrored about the axis; straight shoulder + circular round tangent to the straight sleeve edge;
//    sleeve edges parallel (same width everywhere), cuff exactly perpendicular to them; vertical sides; straight hem
//  - collar: concentric circular arcs -> rib band has exactly the same thickness everywhere, front and back
//  - piping: filled 1 pt strips ending exactly on the shoulder line / sleeve edges; collar cyan, sleeves logo navy
//  - front square pattern (user 2026-11-27/28, from the 2024 forma): 6 per row, 4 rows, whole squares at the side seams
//    and in the bottom row, cut parallel to the shoulder line and to the collar, light blue -> navy -> smoky navy (see below)
// Drawn into a new, empty A4 landscape CMYK document (nothing carried over from the 2024 file); after saving, the .ai
// is reopened and scanned for drawing errors (open paths, stray/duplicate/unneeded points, strokes, extra objects).
// Units pt; coordinates relative to the body axis (x = 0), placed at AF (front) and AB (back), then centred on the page.
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu";
var AF = 265.8, AB = 632.2;
var LOG = [];

function cmyk(c, m, y, k) { var x = new CMYKColor(); x.cyan = c; x.magenta = m; x.yellow = y; x.black = k; return x; }
// collar rib across its width, t = 0 at the upper (inner) edge to 1 at the lower (outer) edge (user 2026-11-28):
// solid logo light blue, then solid logo navy, each a clear band ("belirgin"), then into the body colour; the blends
// between the bands are eased (smoothstep, 5 extra stops each) so they stay gradual ("yavaş yavaş")
var COLLAR_KEYS = [[0, "light"], [0.12, "light"], [0.45, "navy"], [0.55, "navy"], [1, "body"]];   // user: bands, then "çok keskin" -> narrower bands, longer blends
function mixCMYK(a, b, w) {
    function ch(n) { return a[n] + (b[n] - a[n]) * w; }
    return cmyk(ch("cyan"), ch("magenta"), ch("yellow"), ch("black"));
}
function collarStops(raw) {                       // -> [[t, CMYKColor], ...] in t order
    var out = [];
    for (var k = 0; k < COLLAR_KEYS.length; k++) {
        var t = COLLAR_KEYS[k][0], c = raw[COLLAR_KEYS[k][1]];
        out.push([t, mixCMYK(c, c, 0)]);
        if (k + 1 < COLLAR_KEYS.length && COLLAR_KEYS[k + 1][1] != COLLAR_KEYS[k][1]) {
            var t1 = COLLAR_KEYS[k + 1][0], c1 = raw[COLLAR_KEYS[k + 1][1]];
            for (var e = 1; e < 6; e++) { var f = e / 6; out.push([t + (t1 - t) * f, mixCMYK(c, c1, f * f * (3 - 2 * f))]); }
        }
    }
    return out;
}
// body (user 2026-11-28): smoky navy, closer to smoke = 3/4 2024 smoke body 79/71/55/72 + 1/4 logo navy 100/82/36/23
var C = { body: cmyk(84, 74, 50, 60), inside: cmyk(65, 11, 11, 0) };

// ---- vector helpers ----
function add(a, b) { return [a[0] + b[0], a[1] + b[1]]; }
function sub(a, b) { return [a[0] - b[0], a[1] - b[1]]; }
function mul(a, k) { return [a[0] * k, a[1] * k]; }
function dot(a, b) { return a[0] * b[0] + a[1] * b[1]; }
function unit(v) { return mul(v, 1 / Math.sqrt(dot(v, v))); }
function mxp(p) { return [-p[0], p[1]]; }                          // mirror about the axis
function ang(p, c) { return Math.atan2(p[1] - c[1], p[0] - c[0]); }
function onCircle(c, R, a) { return [c[0] + R * Math.cos(a), c[1] + R * Math.sin(a)]; }
function lineCircle(A, D, c, R) {                                   // A + D t on the circle, larger root (D unit)
    var f = sub(A, c), b = dot(f, D), q = dot(f, f) - R * R;
    return add(A, mul(D, -b + Math.sqrt(b * b - q)));
}
function circleThrough(hw, top, depth) {                            // circle through (+-hw, top), lowest point (0, top - depth)
    var R = (hw * hw + depth * depth) / (2 * depth);
    return { c: [0, top - depth + R], R: R };
}

// ---- path builder: nodes {p, i, o}; arcs become cubic segments of at most 90 degrees ----
function N(p, i, o) { return { p: p, i: i || null, o: o || null }; }
function PB(p0) { this.n = [N(p0)]; }
PB.prototype.line = function (p) { this.n.push(N(p)); return this; };
PB.prototype.arc = function (c, R, a0, a1) {                       // current point must be onCircle(c, R, a0)
    var m = Math.max(1, Math.ceil(Math.abs(a1 - a0) / (Math.PI / 2) - 1e-9)), s = (a1 - a0) / m, k = 4 / 3 * Math.tan(s / 4) * R;
    for (var j = 1; j <= m; j++) {
        var a = a0 + s * (j - 1), b = a0 + s * j, last = this.n[this.n.length - 1], pb = onCircle(c, R, b);
        last.o = [last.p[0] - k * Math.sin(a), last.p[1] + k * Math.cos(a)];
        this.n.push(N(pb, [pb[0] + k * Math.sin(b), pb[1] - k * Math.cos(b)], null));
    }
    return this;
};
PB.prototype.close = function () {                                   // merge a last node that repeats the first
    var f = this.n[0], l = this.n[this.n.length - 1];
    if (Math.abs(f.p[0] - l.p[0]) + Math.abs(f.p[1] - l.p[1]) < 1e-6) { f.i = l.i; this.n.pop(); }
    return this.n;
};
function mirNode(n) { return { p: mxp(n.p), i: n.o ? mxp(n.o) : null, o: n.i ? mxp(n.i) : null }; }
// closed symmetric path from a left half that runs from an axis point to an axis point
function sym(half) {
    var a = half.slice(), r = [];
    for (var i = half.length - 2; i >= 1; i--) r.push(mirNode(half[i]));
    a[0] = { p: half[0].p, i: half[0].o ? mxp(half[0].o) : null, o: half[0].o };
    var e = half[half.length - 1]; a[a.length - 1] = { p: e.p, i: e.i, o: e.i ? mxp(e.i) : null };
    return a.concat(r);
}
function draw(L, nodes, ax, s) {
    var p = L.pathItems.add();
    function f(v) { return [v[0] + ax, v[1]]; }
    for (var i = 0; i < nodes.length; i++) {
        var q = p.pathPoints.add(), n = nodes[i];
        q.anchor = f(n.p); q.leftDirection = f(n.i || n.p); q.rightDirection = f(n.o || n.p);
        q.pointType = (n.i && n.o) ? PointType.SMOOTH : PointType.CORNER;
    }
    p.closed = true; p.filled = !!s.fill; if (s.fill) p.fillColor = s.fill; p.stroked = false; p.name = s.name;
    return p;
}

// ---- measures (2024 drawing) ----
var HW = 37.79, TOP = -90.75;             // neck half width at the shoulder top, shoulder top height
var BACK_DIP = 7.95;                      // back neckline: lowest at the centre, 7.95 below the shoulder top
var FRONT_DEPTH = 33.45;                  // front neck (inner edge of the rib) at the centre
var T = 10.5;                             // rib band thickness, front and back (2024: 9.9-11.3, uneven)
var PIPE = 1;                             // piping width
var HEM = -468;
var HPS = [-HW, TOP];
var SD = unit([-63.66, -28.82]);          // shoulder line direction, outward (2024 slope)
var CUFF_I = [-109.62, -256.36], ARMPIT = [-94.57, -225.82];
var UD = unit(sub(ARMPIT, CUFF_I));       // along the sleeve, towards the body
var SLEEVE_W = 57.53;
var CUFF_O = add(CUFF_I, mul([-UD[1], UD[0]], SLEEVE_W));        // cuff exactly perpendicular to the sleeve
var FR = 35;                              // tangent length of the shoulder round

// corner of shoulder line and outer sleeve edge, and the circular round tangent to both
var K = (function () {  // HPS + SD a = CUFF_O + UD b
    var den = SD[0] * (-UD[1]) - SD[1] * (-UD[0]), r = sub(CUFF_O, HPS);
    var a = (r[0] * (-UD[1]) - r[1] * (-UD[0])) / den;
    return add(HPS, mul(SD, a));
})();
var S1 = sub(K, mul(SD, FR)), E1 = sub(K, mul(UD, FR));
var TURN = Math.acos(dot(SD, mul(UD, -1)));
var FRAD = FR / Math.tan(TURN / 2);
var nS = [-SD[1], SD[0]]; if (dot(nS, sub(E1, S1)) < 0) nS = mul(nS, -1);
var FC = add(S1, mul(nS, FRAD));
var fa0 = ang(S1, FC), fa1 = ang(E1, FC), fd = fa1 - fa0;
while (fd > Math.PI) fd -= 2 * Math.PI; while (fd <= -Math.PI) fd += 2 * Math.PI;

// collar circles
var BN = circleThrough(HW, TOP, BACK_DIP);        // back neckline (body top edge)
var FN = circleThrough(HW, TOP, FRONT_DEPTH);     // front neck = inner edge of the front rib
function shoulderPt(c, R) { return lineCircle(HPS, SD, c, R); }   // left shoulder line meets the circle
function bottomArc(pb, c, R, from, to) {          // left -> right through the lowest point
    var a = ang(from, c), b = ang(to, c); if (b < a) b += 2 * Math.PI;
    return pb.arc(c, R, a, b);
}
function bottomArcBack(pb, c, R, from, to) {      // right -> left through the lowest point
    var a = ang(from, c), b = ang(to, c); if (b > a) b -= 2 * Math.PI;
    return pb.arc(c, R, a, b);
}

// ---- body, left half: back-neck centre -> neck -> shoulder -> round -> sleeve -> cuff -> armpit -> side -> hem centre ----
var bodyHalf = new PB([0, TOP - BACK_DIP])
    .arc(BN.c, BN.R, -Math.PI / 2, ang(HPS, BN.c))
    .line(S1).arc(FC, FRAD, fa0, fa0 + fd)
    .line(CUFF_O).line(CUFF_I).line(ARMPIT).line([ARMPIT[0], HEM]).line([0, HEM]).n;
// drop corner points that lie on a straight line between their neighbours (e.g. the hem centre): unneeded points
function dropCollinear(nodes) {
    var out = nodes.slice(), changed = true;
    while (changed) {
        changed = false;
        for (var i = 0; i < out.length; i++) {
            var a = out[(i + out.length - 1) % out.length], n = out[i], b = out[(i + 1) % out.length];
            if (n.i || n.o || a.o || b.i) continue;
            var u = sub(n.p, a.p), v = sub(b.p, n.p);
            if (Math.abs(u[0] * v[1] - u[1] * v[0]) < 1e-9 * Math.sqrt(dot(u, u) * dot(v, v)) && dot(u, v) > 0) { out.splice(i, 1); changed = true; break; }
        }
    }
    return out;
}
var BODY = dropCollinear(sym(bodyHalf));

// ---- front collar: inside (back of the neck, seen through the opening) and the rib band ----
var FO = FN.R + T, FCO = shoulderPt(FN.c, FO);   // outer edge meets the shoulder line
var frontInside = bottomArcBack(bottomArc(new PB(HPS), BN.c, BN.R, HPS, mxp(HPS)), FN.c, FN.R, mxp(HPS), HPS).close();
var frontBand = bottomArcBack(bottomArc(new PB(HPS).line(FCO), FN.c, FO, FCO, mxp(FCO)).line(mxp(HPS)), FN.c, FN.R, mxp(HPS), HPS).close();
// ---- back collar rib: between the back neckline and a concentric arc T lower ----
var BO = BN.R + T, BCO = shoulderPt(BN.c, BO);
var backBand = bottomArcBack(bottomArc(new PB(HPS), BN.c, BN.R, HPS, mxp(HPS)).line(mxp(BCO)), BN.c, BO, mxp(BCO), BCO).close();

// ---- piping strips (PIPE wide, centred on the rib's outer edge / 4.4 pt inside the cuff) ----
// collar piping: removed, then brought back by the user (2026-11-28)
function ringStrip(c, R) {                        // arc strip between R -+ PIPE/2, cut exactly by both shoulder lines
    var a = shoulderPt(c, R - PIPE / 2), b = shoulderPt(c, R + PIPE / 2);
    return bottomArcBack(bottomArc(new PB(a), c, R - PIPE / 2, a, mxp(a)).line(mxp(b)), c, R + PIPE / 2, mxp(b), b).close();
}
var frontPipe = ringStrip(FN.c, FO), backPipe = ringStrip(BN.c, BO);
var p0 = add(CUFF_O, mul(UD, 4.4 - PIPE / 2)), p1 = add(CUFF_I, mul(UD, 4.4 - PIPE / 2));
var sleevePipe = [N(p0), N(p1), N(add(p1, mul(UD, PIPE))), N(add(p0, mul(UD, PIPE)))];
var sleevePipeR = []; for (var i = sleevePipe.length - 1; i >= 0; i--) sleevePipeR.push(mirNode(sleevePipe[i]));

// ---- front square pattern (user 2026-11-28) ----
// squares end exactly at both side seams; whole squares in the bottom row; top cut parallel to the shoulder line;
// colour: logo light blue (top) -> logo navy (middle) -> body smoky navy (bottom). 2024 proportions kept (square : line = 3 : 1).
// N_PER_ROW odd: a square on the axis; even: a line on the axis. 6 per row (user, 2026-11-28): square 24.67 pt
// (2024: 17.01), half width = BAR/2 + 3 squares + 2 lines.
var N_PER_ROW = 6, N_SIDE = Math.floor(N_PER_ROW / 2), ODD = N_PER_ROW % 2 == 1;
var PX = -ARMPIT[0];                                   // pattern half width = side seam
var U = PX / (ODD ? 1.5 + 4 * N_SIDE : 4 * N_SIDE - 0.5), SQ = 3 * U, BAR = U, PITCH = SQ + BAR;
var A1 = ODD ? SQ / 2 + BAR : BAR / 2;                // inner edge of the first side column (k = 1)
var LOGO = { navy: cmyk(100, 82, 36, 23), light: cmyk(58, 4, 1, 0) };   // ALFA Lacivert / ALFA Açık Mavi (logo CMYK)
var DOWN = [SD[1], -SD[0]]; if (DOWN[1] > 0) DOWN = mul(DOWN, -1);   // normal of the shoulder line, into the body
var SA = add(HPS, mul(DOWN, BAR));                    // shoulder cut: shoulder line moved in by one line width
var RP = FO + PIPE / 2 + BAR;                         // collar cut: outer edge of the piping + one line width (parallel to the collar)
var PT = lineCircle(SA, SD, FN.c, RP);                // where the shoulder cut meets the collar
// the shoulder edge is straight up to S1, then the round (FC, FRAD) begins; the cut follows both one line width
// inside (user: "üst taraflar omuza paralel kesilmemiş" - a straight cut drifted away from the round near the seam)
var S1C = add(S1, mul(nS, BAR)), FRC = FRAD - BAR;    // cut: end of its straight part, radius of its round
var FAE = Math.acos((-PX - FC[0]) / FRC);             // round angle where the cut meets the side seam
if (FAE < fa0 || FAE > fa0 + fd) throw new Error('desen: omuz kesimi yan dikise yuvarlakta ulasmiyor');
var SP = onCircle(FC, FRC, FAE);                      // where the cut meets the side seam
function cutY(x) {                                    // shoulder cut height at x
    var ax = -Math.abs(x);
    if (ax >= S1C[0]) return SA[1] + (ax - SA[0]) / SD[0] * SD[1];
    return FC[1] + Math.sqrt(FRC * FRC - (ax - FC[0]) * (ax - FC[0]));
}
// rows: N_ROWS rows of whole squares from the bottom; the shoulder cut passes exactly through the inner top corner of
// the squares in side column CORNER_COL (1 = nearest the axis), so no small nick is left at a corner. Chosen by
// sampling all options (scratchpad desen_hesap6.py) for: no piece of a further row showing, no tiny pieces, bottom
// row near the armpit line. 6 per row, 4 rows: column 2, bottom 3 pt above the armpit (smallest piece 17 %).
var N_ROWS = 4, CORNER_COL = 2;
var CUT_TOP = cutY(A1 + (CORNER_COL - 1) * PITCH);    // top of the rows = shoulder cut at that corner
var PAT_BOTTOM = CUT_TOP - SQ - (N_ROWS - 1) * PITCH;
var patRegion = bottomArcBack(new PB(mxp(PT)), FN.c, RP, mxp(PT), PT)
    .line(S1C).arc(FC, FRC, fa0, FAE).line([-PX, PAT_BOTTOM]).line([PX, PAT_BOTTOM]).line(mxp(SP))
    .arc(mxp(FC), FRC, Math.PI - FAE, Math.PI - fa0).close();
function rect(x0, y0, x1, y1) { return [N([x0, y1]), N([x1, y1]), N([x1, y0]), N([x0, y0])]; }   // y0 below y1
function patTopY(x) {                                    // top of the pattern area at x
    var ax = Math.abs(x);
    if (ax <= -PT[0]) return FN.c[1] - Math.sqrt(RP * RP - ax * ax);
    return cutY(x);
}
function squareInArea(x0, x1, y0) {                        // does the square [x0, x1] from y0 up reach into the area?
    var m = Math.max(patTopY(x0), patTopY(x1));
    if (x0 < PT[0] && PT[0] < x1 || x0 < -PT[0] && -PT[0] < x1) m = Math.max(m, PT[1]);
    return m > y0 + 1e-6;
}
var cols = ODD ? [[-SQ / 2, SQ / 2]] : [];
for (var k = 1; k <= N_SIDE; k++) { var a0 = A1 + (k - 1) * PITCH; cols.push([a0, a0 + SQ]); cols.push([-a0 - SQ, -a0]); }
var squares = [], SQ_TOP = PAT_BOTTOM, nRows = 0;
if (squareInArea(-PX, PX, PAT_BOTTOM + N_ROWS * PITCH)) throw new Error('desen: fazladan bir siranin parcasi gorunurdu');
for (var r = 0; r < N_ROWS; r++) { var y0 = PAT_BOTTOM + r * PITCH;
    nRows++;
    for (var c = 0; c < cols.length; c++) if (squareInArea(cols[c][0], cols[c][1], y0)) {
        squares.push(rect(cols[c][0], y0, cols[c][1], y0 + SQ)); SQ_TOP = Math.max(SQ_TOP, y0 + SQ);
    }
}

// scan a saved document for drawing errors; every count must be 0
function scan(d) {
    var e = { open: 0, few: 0, dup: 0, colinear: 0, stroked: 0, hidden: 0, extra: 0 }, names = [];
    for (var i = 0; i < d.pathItems.length; i++) {
        var it = d.pathItems[i], pp = it.pathPoints, n = pp.length;
        var seen = false; for (var z = 0; z < names.length; z++) if (names[z] == it.name) seen = true; if (!seen) names.push(it.name);
        if (!it.closed) e.open++;
        if (n < 3) e.few++;
        if (it.stroked) e.stroked++;
        if (it.hidden || it.locked) e.hidden++;
        for (var k = 0; k < n; k++) {
            var a = pp[(k + n - 1) % n], q = pp[k], b = pp[(k + 1) % n];
            var dx = q.anchor[0] - b.anchor[0], dy = q.anchor[1] - b.anchor[1];
            if (Math.sqrt(dx * dx + dy * dy) < 0.01) e.dup++;
            function same(p, r) { return Math.abs(p[0] - r[0]) + Math.abs(p[1] - r[1]) < 1e-4; }
            if (same(q.leftDirection, q.anchor) && same(q.rightDirection, q.anchor) && same(a.rightDirection, a.anchor) && same(b.leftDirection, b.anchor)) {
                var u = [q.anchor[0] - a.anchor[0], q.anchor[1] - a.anchor[1]], v = [b.anchor[0] - q.anchor[0], b.anchor[1] - q.anchor[1]];
                if (Math.abs(u[0] * v[1] - u[1] * v[0]) < 1e-6 * Math.sqrt(dot(u, u) * dot(v, v)) && dot(u, v) > 0) e.colinear++;
            }
        }
    }
    e.extra = d.pageItems.length - d.pathItems.length - d.groupItems.length - d.compoundPathItems.length + d.rasterItems.length + d.placedItems.length + d.textFrames.length + d.symbolItems.length;
    LOG.push("kaydedilen .ai yeniden acildi: " + d.pathItems.length + " yol (" + names.join(", ") + "), katmanlar " + d.layers.length +
        ", renk " + (d.documentColorSpace == DocumentColorSpace.CMYK ? "CMYK" : "RGB") + ", sayfa " + d.width.toFixed(2) + " x " + d.height.toFixed(2));
    var sn = []; for (var i = 0; i < d.swatches.length; i++) sn.push(d.swatches[i].name);
    LOG.push("renk ornekleri (" + d.swatches.length + "): " + sn.join(", ") + "; sembol " + d.symbols.length + ", grafik stil " + d.graphicStyles.length);
    LOG.push("hata taramasi: acik yol " + e.open + ", 3ten az noktali yol " + e.few + ", ust uste nokta " + e.dup + ", gereksiz (dogru uzerinde) nokta " +
        e.colinear + ", konturlu yol " + e.stroked + ", gizli/kilitli " + e.hidden + ", fazladan nesne " + e.extra);
    d.close(SaveOptions.DONOTSAVECHANGES);
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    var doc = app.documents.add(DocumentColorSpace.CMYK, 841.89, 595.28);   // new empty A4 landscape
    doc.artboards[0].name = "ALFA Forma Şablonu";
    // clean file: drop Illustrator's default swatches, swatch groups, gradients, symbols and graphic styles
    for (var i = doc.swatchGroups.length - 1; i > 0; i--) { try { doc.swatchGroups[i].remove(); } catch (e) {} }
    for (var i = doc.swatches.length - 1; i >= 0; i--) {
        var w = doc.swatches[i], keep = false;
        // some default swatches throw PARM when their spot is read: those are removed like the others
        try { var t = w.color.typename; keep = t == "NoColor" || (t == "SpotColor" && w.color.spot.colorType == ColorModel.REGISTRATION); } catch (e) {}
        if (keep) continue;
        try { w.remove(); } catch (e) {}
    }
    for (var i = doc.spots.length - 1; i >= 0; i--) { try { if (doc.spots[i].colorType != ColorModel.REGISTRATION) doc.spots[i].remove(); } catch (e) {} }
    for (var i = doc.gradients.length - 1; i >= 0; i--) { try { doc.gradients[i].remove(); } catch (e) {} }
    for (var i = doc.symbols.length - 1; i >= 0; i--) { try { doc.symbols[i].remove(); } catch (e) {} }
    for (var i = doc.graphicStyles.length - 1; i > 0; i--) { try { doc.graphicStyles[i].remove(); } catch (e) {} }
    // one named global process swatch per colour; every fill uses them (the 2024 file had two nearly equal cyans,
    // 65/11/11/0 for the collar inside and 66/10/11/0 for the piping: now one; collar piping later removed)
    function swatch(name, c) {
        var sp = doc.spots.add(); sp.name = name; sp.colorType = ColorModel.PROCESS; sp.color = c;
        var sc = new SpotColor(); sc.spot = sp; sc.tint = 100; return sc;
    }
    var RAW = { light: LOGO.light, navy: LOGO.navy, body: C.body };   // CMYK values, before they become swatches
    C.body = swatch("ALFA Füme Lacivert", C.body);
    C.inside = swatch("ALFA Forma Camgöbeği", C.inside);
    LOGO.navy = swatch("ALFA Lacivert", LOGO.navy);
    LOGO.light = swatch("ALFA Açık Mavi", LOGO.light);
    var L0 = doc.layers[0]; L0.name = "Gövde";
    var Ld = doc.layers.add(); Ld.name = "Desen";
    var Ly = doc.layers.add(); Ly.name = "Yaka";
    var Lp = doc.layers.add(); Lp.name = "Biye";

    draw(L0, BODY, AF, { fill: C.body, name: "Ön gövde" });
    draw(L0, BODY, AB, { fill: C.body, name: "Arka gövde" });
    // front square pattern: one compound path of squares with one gradient, clipped to the pattern area
    var gr = doc.gradients.add(); gr.name = "ALFA Forma Desen Geçişi"; gr.type = GradientType.LINEAR;
    // Illustrator spreads a gradient over the whole height of the squares (PAT_BOTTOM -> SQ_TOP) and ignores attempts
    // to shorten or move it, so the stops carry the span: body smoky navy at the bottom of the bottom row, logo navy
    // in the middle, full logo light blue at the top of the rows (CUT_TOP); square tops above it stay light blue
    // (user 2026-11-28: "üst açık mavi, ortalara doğru lacivert, en alt füme lacivert")
    var R1 = Math.min(100, (CUT_TOP - PAT_BOTTOM) / (SQ_TOP - PAT_BOTTOM) * 100);
    gr.gradientStops[0].rampPoint = 0; gr.gradientStops[0].midPoint = 50; gr.gradientStops[0].color = C.body;
    gr.gradientStops[1].rampPoint = R1; gr.gradientStops[1].midPoint = 50; gr.gradientStops[1].color = LOGO.light;
    var gm = gr.gradientStops.add(); gm.rampPoint = R1 / 2; gm.midPoint = 50; gm.color = LOGO.navy;
    var pg = Ld.groupItems.add(); pg.name = "Ön kare deseni";
    var cp = pg.compoundPathItems.add(); cp.name = "Kareler";
    for (var i = 0; i < squares.length; i++) {
        var q = cp.pathItems.add(), sq = squares[i];
        for (var k = 0; k < 4; k++) { var pt = q.pathPoints.add(), v = [sq[k].p[0] + AF, sq[k].p[1]]; pt.anchor = v; pt.leftDirection = v; pt.rightDirection = v; pt.pointType = PointType.CORNER; }
        q.closed = true; q.stroked = false; q.name = "Kare";
    }
    var gc = new GradientColor(); gc.gradient = gr; cp.pathItems[0].fillColor = gc;  // default: left -> right over the width
    cp.rotate(90, false, false, true, false, Transformation.CENTER);   // gradient only: bottom (smoky navy) -> top (light blue)
    // letters and spaces only: Illustrator writes SVG url() references in Windows-1254 (breaks non-ASCII ids) and
    // escapes "-" there as _x002D_ but not in the id
    draw(pg, patRegion, AF, { fill: null, name: "Desen alani kirpma" });
    pg.clipped = true;
    LOG.push("desen: kare " + SQ.toFixed(3) + " pt, cizgi " + BAR.toFixed(3) + " pt, satirda " + cols.length + " kare (yan dikiste tam kare: " +
        (A1 + (N_SIDE - 1) * PITCH + SQ - PX).toFixed(4) + " pt fark), " + nRows + " satir, " + squares.length + " kare; alt sira tabani " + PAT_BOTTOM.toFixed(2) +
        " (koltuk alti " + ARMPIT[1].toFixed(2) + "); omuz kesimi omuz cizgisine ve omuz yuvarlagina paralel (es merkezli, yaricap " + FRC.toFixed(3) + " = " + FRAD.toFixed(3) + " - cizgi), " + BAR.toFixed(3) + " pt iceride, yan dikiste " + SP[1].toFixed(2) + "; renk fume lacivert %0 -> lacivert %" + (R1 / 2).toFixed(2) + " -> acik mavi %" + R1.toFixed(2) + "; yaka kesimi yakaya paralel, " + BAR.toFixed(3) + " pt bosluklu");
    draw(Ly, frontInside, AF, { fill: C.inside, name: "Ön – arka yaka içi" });
    // collar rib (user 2026-11-28): across the rib, from its lower (outer) edge to its upper (inner) edge: body smoky
    // navy -> logo navy -> logo light blue, the same all round the collar (a top-to-bottom gradient over the band's
    // height changed colour along the band instead). Made as a disc on the collar circle's centre with a radial
    // gradient (Illustrator centres it on the disc and runs it to the rim), clipped to the band; stops at the rib's radii.
    var bands = [[frontBand, AF, FN.c, FN.R, FO, "Ön"], [backBand, AB, BN.c, BN.R, BO, "Arka"]];
    for (var i = 0; i < 2; i++) {
        var B = bands[i], rin = B[3] / B[4] * 100;
        var yg = doc.gradients.add(); yg.name = "ALFA Forma " + B[5] + " Yaka Geçişi"; yg.type = GradientType.RADIAL;
        // Illustrator refuses a ramp point on or past a neighbour: end stops first, then each new stop between them in
        // order; colours afterwards by position. All stops are process colours with the swatch values (giving swatch
        // colours to stops of a gradient with added stops turned every swatch stop into the last swatch set)
        var cs = collarStops(RAW), n = cs.length;
        yg.gradientStops[0].rampPoint = rin; yg.gradientStops[1].rampPoint = 100;
        for (var j = 1; j < n - 1; j++) yg.gradientStops.add().rampPoint = rin + (100 - rin) * cs[j][0];
        var objs = []; for (var j = 0; j < n; j++) { objs.push(yg.gradientStops[j]); objs[j].midPoint = 50; }
        objs.sort(function (p, q) { return p.rampPoint - q.rampPoint; });
        for (var j = 0; j < n; j++) objs[j].color = cs[j][1];
        var dbg = []; for (var j = 0; j < yg.gradientStops.length; j++) { var q = yg.gradientStops[j], c = q.color; if (c.typename == "SpotColor") c = c.spot.color;
            dbg.push(q.rampPoint.toFixed(1) + ":" + Math.round(c.cyan) + "/" + Math.round(c.magenta) + "/" + Math.round(c.yellow) + "/" + Math.round(c.black)); }
        LOG.push(B[5] + " yaka gecis duraklari (konum %: CMYK): " + dbg.join("  "));
        var yc = new GradientColor(); yc.gradient = yg;
        var g = Ly.groupItems.add(); g.name = B[5] + " yaka ribanası";
        var b0 = [B[2][0], B[2][1] - B[4]];
        draw(g, new PB(b0).arc(B[2], B[4], -Math.PI / 2, 1.5 * Math.PI).close(), B[1], { fill: yc, name: "Yaka gecis dairesi" });
        // letters and spaces only (SVG reference bug, see the pattern clip)
        draw(g, B[0], B[1], { fill: null, name: (i ? "Arka" : "On") + " yaka kirpma" });
        g.clipped = true;
    }
    draw(Lp, frontPipe, AF, { fill: C.inside, name: "Ön yaka biyesi" });
    draw(Lp, backPipe, AB, { fill: C.inside, name: "Arka yaka biyesi" });
    var axes = [[AF, "Ön"], [AB, "Arka"]];
    for (var i = 0; i < 2; i++) {
        draw(Lp, sleevePipe, axes[i][0], { fill: LOGO.navy, name: axes[i][1] + " sol kol biyesi" });   // user: logo navy
        draw(Lp, sleevePipeR, axes[i][0], { fill: LOGO.navy, name: axes[i][1] + " sağ kol biyesi" });
    }

    // ---- checks ----
    function deg(r) { return (r * 180 / Math.PI).toFixed(4); }
    function angBetween(u, v) { u = unit(u); v = unit(v); return Math.acos(Math.max(-1, Math.min(1, dot(u, v)))); }
    var s1 = bodyHalf[2], e1 = bodyHalf[bodyHalf.length - 6];   // ends of the shoulder round
    LOG.push("omuz yuvarlagi teget hatasi: omuz tarafi " + deg(angBetween(sub(s1.o, s1.p), SD)) + ", kol tarafi " +
        deg(angBetween(sub(e1.p, e1.i), mul(UD, -1))) + " derece (yay ucu sapmasi " + Math.sqrt(dot(sub(e1.p, E1), sub(e1.p, E1))).toFixed(5) + " pt)");
    LOG.push("kol ucu - kol kenari acisi: " + deg(angBetween(sub(CUFF_I, CUFF_O), UD)) + " derece; kol kalinligi her yerde " + SLEEVE_W + " pt");
    LOG.push("yaka ribanasi kalinligi: on " + (FO - FN.R).toFixed(4) + " pt, arka " + (BO - BN.R).toFixed(4) + " pt (es merkezli yaylar)");
    // nothing of collar/piping above the shoulder lines: largest height of any of their anchors above the line
    var up = [SD[1], -SD[0]]; if (up[1] < 0) up = mul(up, -1);
    var worstUp = -1e9, all = [];
    for (var i = 0; i < doc.pathItems.length; i++) {
        var it = doc.pathItems[i], pp = it.pathPoints, ax = pp[0].anchor[0] < (AF + AB) / 2 ? AF : AB;
        for (var k = 0; k < pp.length; k++) {
            all.push(pp[k].anchor, pp[k].leftDirection, pp[k].rightDirection);
            if (it.layer.name == "Gövde" || it.layer.name == "Desen" || it.name == "Yaka gecis dairesi") continue;  // clipped fills
            var q = [-Math.abs(pp[k].anchor[0] - ax), pp[k].anchor[1]];
            if (-q[0] >= HW - 1e-6) worstUp = Math.max(worstUp, dot(sub(q, HPS), up));
        }
    }
    LOG.push("yaka/biye noktalarinin omuz cizgisi ustundeki en buyuk yuksekligi: " + worstUp.toFixed(5) + " pt (<= 0 olmali)");
    var worst = 0;  // symmetry: every anchor and handle has a mirror partner about its axis
    for (var i = 0; i < all.length; i++) {
        var a = all[i], ax = a[0] < (AF + AB) / 2 ? AF : AB, best = 1e9;
        for (var j = 0; j < all.length; j++) { var b = all[j]; best = Math.min(best, Math.abs(2 * ax - a[0] - b[0]) + Math.abs(a[1] - b[1])); }
        worst = Math.max(worst, best);
    }
    LOG.push("simetri sapmasi, tum yollar (pt): " + worst.toFixed(4) + " (" + doc.pathItems.length + " yol, " + all.length + " nokta)");

    // centre the front/back pair on the artboard
    var b = null;   // page layout from the two body outlines (everything else lies inside them)
    for (var i = 0; i < L0.pathItems.length; i++) {
        var g = L0.pathItems[i].visibleBounds;
        if (!b) b = g.slice(); else { b[0] = Math.min(b[0], g[0]); b[1] = Math.max(b[1], g[1]); b[2] = Math.max(b[2], g[2]); b[3] = Math.min(b[3], g[3]); }
    }
    var abr = doc.artboards[0].artboardRect;
    var tx = (abr[0] + abr[2]) / 2 - (b[0] + b[2]) / 2, ty = (abr[1] + abr[3]) / 2 - (b[1] + b[3]) / 2;
    // move top-level items only (doc.pageItems also lists items inside groups, which would move twice)
    for (var l = 0; l < doc.layers.length; l++) for (var i = 0; i < doc.layers[l].pageItems.length; i++) doc.layers[l].pageItems[i].translate(tx, ty);
    LOG.push("ortalama: " + tx.toFixed(2) + " / " + ty.toFixed(2) + " pt; eksenler on " + (AF + tx).toFixed(2) + ", arka " + (AB + tx).toFixed(2) +
        "; bosluk sol " + (b[0] + tx - abr[0]).toFixed(2) + " sag " + (abr[2] - b[2] - tx).toFixed(2) + " ust " + (abr[1] - b[1] - ty).toFixed(2) + " alt " + (b[3] + ty - abr[3]).toFixed(2));

    var o = new IllustratorSaveOptions(); o.pdfCompatible = true;
    doc.saveAs(new File(OUT + ".ai"), o);
    var p = new PDFSaveOptions(); p.compatibility = PDFCompatibility.ACROBAT7; p.preserveEditability = false;
    doc.saveAs(new File(OUT + ".pdf"), p);
    var s = new ExportOptionsSVG(); s.coordinatePrecision = 3; s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES;
    s.documentEncoding = SVGDocumentEncoding.UTF8;
    doc.exportFile(new File(OUT + ".svg"), ExportType.SVG, s);
    doc.close(SaveOptions.DONOTSAVECHANGES);
    scan(app.open(new File(OUT + ".ai")));
    LOG.push("OK");
} catch (e) { LOG.push("HATA: " + e.message + " (satir " + e.line + ")"); }
var fo = new File(Folder.temp + "/sablon_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
