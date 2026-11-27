// ALFA 8084 blank jersey template (forma şablonu), drawn from scratch with exact geometry.
// Keeps the look of the user's 2024 forma (D:/alfa/2024/2024 forma/Forma 2024.ai): same size, proportions,
// neck, sleeve and colours; but every line is a defined shape, so there are no drawing errors:
//  - body: mirrored about the axis; straight shoulder + circular round tangent to the straight sleeve edge;
//    sleeve edges parallel (same width everywhere), cuff exactly perpendicular to them; vertical sides; straight hem
//  - collar: concentric circular arcs -> rib band has exactly the same thickness everywhere, front and back
//  - piping: filled 1 pt strips that end exactly on the shoulder line / sleeve edges (nothing sticks out)
// Drawn into a new, empty A4 landscape CMYK document (nothing carried over from the 2024 file); after saving, the .ai
// is reopened and scanned for drawing errors (open paths, stray/duplicate/unneeded points, strokes, extra objects).
// Units pt; coordinates relative to the body axis (x = 0), placed at AF (front) and AB (back), then centred on the page.
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu";
var AF = 265.8, AB = 632.2;
var LOG = [];

function cmyk(c, m, y, k) { var x = new CMYKColor(); x.cyan = c; x.magenta = m; x.yellow = y; x.black = k; return x; }
var C = { body: cmyk(79, 71, 55, 72), collar: cmyk(72, 64, 50, 54), inside: cmyk(65, 11, 11, 0), piping: cmyk(66, 10, 11, 0) };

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
    p.closed = true; p.filled = true; p.fillColor = s.fill; p.stroked = false; p.name = s.name;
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
function ringStrip(c, R) {                        // arc strip between R -+ PIPE/2, cut exactly by both shoulder lines
    var a = shoulderPt(c, R - PIPE / 2), b = shoulderPt(c, R + PIPE / 2);
    return bottomArcBack(bottomArc(new PB(a), c, R - PIPE / 2, a, mxp(a)).line(mxp(b)), c, R + PIPE / 2, mxp(b), b).close();
}
var frontPipe = ringStrip(FN.c, FO), backPipe = ringStrip(BN.c, BO);
var p0 = add(CUFF_O, mul(UD, 4.4 - PIPE / 2)), p1 = add(CUFF_I, mul(UD, 4.4 - PIPE / 2));
var sleevePipe = [N(p0), N(p1), N(add(p1, mul(UD, PIPE))), N(add(p0, mul(UD, PIPE)))];
var sleevePipeR = []; for (var i = sleevePipe.length - 1; i >= 0; i--) sleevePipeR.push(mirNode(sleevePipe[i]));

// scan a saved document for drawing errors; every count must be 0
function scan(d) {
    var e = { open: 0, few: 0, dup: 0, colinear: 0, stroked: 0, hidden: 0, extra: 0 }, names = [];
    for (var i = 0; i < d.pathItems.length; i++) {
        var it = d.pathItems[i], pp = it.pathPoints, n = pp.length;
        names.push(it.name);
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
    e.extra = d.pageItems.length - d.pathItems.length + d.rasterItems.length + d.placedItems.length + d.textFrames.length + d.symbolItems.length;
    LOG.push("kaydedilen .ai yeniden acildi: " + d.pathItems.length + " yol (" + names.join(", ") + "), katmanlar " + d.layers.length +
        ", renk " + (d.documentColorSpace == DocumentColorSpace.CMYK ? "CMYK" : "RGB") + ", sayfa " + d.width.toFixed(2) + " x " + d.height.toFixed(2));
    LOG.push("hata taramasi: acik yol " + e.open + ", 3ten az noktali yol " + e.few + ", ust uste nokta " + e.dup + ", gereksiz (dogru uzerinde) nokta " +
        e.colinear + ", konturlu yol " + e.stroked + ", gizli/kilitli " + e.hidden + ", fazladan nesne " + e.extra);
    d.close(SaveOptions.DONOTSAVECHANGES);
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    var doc = app.documents.add(DocumentColorSpace.CMYK, 841.89, 595.28);   // new empty A4 landscape
    var L0 = doc.layers[0]; L0.name = "Gövde";
    var Ly = doc.layers.add(); Ly.name = "Yaka";
    var Lp = doc.layers.add(); Lp.name = "Biye";

    draw(L0, BODY, AF, { fill: C.body, name: "Ön gövde" });
    draw(L0, BODY, AB, { fill: C.body, name: "Arka gövde" });
    draw(Ly, frontInside, AF, { fill: C.inside, name: "Ön – arka yaka içi" });
    draw(Ly, frontBand, AF, { fill: C.collar, name: "Ön yaka ribanası" });
    draw(Ly, backBand, AB, { fill: C.collar, name: "Arka yaka ribanası" });
    draw(Lp, frontPipe, AF, { fill: C.piping, name: "Ön yaka biyesi" });
    draw(Lp, backPipe, AB, { fill: C.piping, name: "Arka yaka biyesi" });
    var axes = [[AF, "Ön"], [AB, "Arka"]];
    for (var i = 0; i < 2; i++) {
        draw(Lp, sleevePipe, axes[i][0], { fill: C.piping, name: axes[i][1] + " sol kol biyesi" });
        draw(Lp, sleevePipeR, axes[i][0], { fill: C.piping, name: axes[i][1] + " sağ kol biyesi" });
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
            if (it.layer.name == "Gövde") continue;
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
    var b = null;
    for (var i = 0; i < doc.pageItems.length; i++) {
        var g = doc.pageItems[i].visibleBounds;
        if (!b) b = g.slice(); else { b[0] = Math.min(b[0], g[0]); b[1] = Math.max(b[1], g[1]); b[2] = Math.max(b[2], g[2]); b[3] = Math.min(b[3], g[3]); }
    }
    var abr = doc.artboards[0].artboardRect;
    var tx = (abr[0] + abr[2]) / 2 - (b[0] + b[2]) / 2, ty = (abr[1] + abr[3]) / 2 - (b[1] + b[3]) / 2;
    for (var i = 0; i < doc.pageItems.length; i++) doc.pageItems[i].translate(tx, ty);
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
