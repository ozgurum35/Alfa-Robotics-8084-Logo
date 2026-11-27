﻿// ALFA 8084 blank jersey template (forma şablonu) = the 2024 forma outline (D:/alfa/2024/2024 forma/Forma 2024.ai,
// the user's original template) without logos and pattern, with its line errors fixed:
//  - body was asymmetric (armpits 5.4 pt apart in height, one shoulder without handles, cuffs ~2 pt off,
//    one-handle hem curve) -> left half kept, mirrored about the body axis, hem made symmetric
//  - front collar 2.7 pt / back collar 1.9 pt off the axis and tilted, front collar band an open path
//    -> collar rebuilt symmetric on the axis, closed; collar corners placed on the shoulder line (no sliver)
//  - two invisible stray paths dropped
// Coordinates in pt, taken from the 2024 file (same artboard); front axis AF, back = front shifted by DX.
var SRC = "C:/Users/ZGR~1/AppData/Local/Temp/claude/07b8247c8877bf55/b9e47a40-38b7-4c58-8c96-451ed2262162/scratchpad/Forma_2024_kopya.ai";
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu";
var AF = 265.8, AB = 632.2, DX = AB - AF;
var LOG = [];

function cmyk(c, m, y, k) { var x = new CMYKColor(); x.cyan = c; x.magenta = m; x.yellow = y; x.black = k; return x; }
var C = { body: cmyk(79, 71, 55, 72), collar: cmyk(72, 64, 50, 54), inside: cmyk(65, 11, 11, 0), piping: cmyk(66, 10, 11, 0) };

// node {p, i, o}: anchor, incoming and outgoing handle (null = none)
function N(p, i, o) { return { p: p, i: i || null, o: o || null }; }
function mx(v, ax) { return v ? [2 * ax - v[0], v[1]] : null; }
function mir(n, ax) { return { p: mx(n.p, ax), i: mx(n.o, ax), o: mx(n.i, ax) }; }
function move(n, dx) { var f = function (v) { return v ? [v[0] + dx, v[1]] : null; }; return { p: f(n.p), i: f(n.i), o: f(n.o) }; }
// closed symmetric path: half runs from an axis point round the left side to an axis point
function sym(half, ax) {
    var a = half.slice(), r = [];
    for (var i = half.length - 2; i >= 1; i--) r.push(mir(half[i], ax));
    a[0] = { p: half[0].p, i: mx(half[0].o, ax), o: half[0].o };
    var e = half[half.length - 1]; a[a.length - 1] = { p: e.p, i: e.i, o: mx(e.i, ax) };
    return a.concat(r);
}
function bez(P0, P1, P2, P3, t) {
    var u = 1 - t;
    return [u * u * u * P0[0] + 3 * u * u * t * P1[0] + 3 * u * t * t * P2[0] + t * t * t * P3[0],
            u * u * u * P0[1] + 3 * u * u * t * P1[1] + 3 * u * t * t * P2[1] + t * t * t * P3[1]];
}
function yAtX(P0, P1, P2, P3, x) {  // cubic monotonic in x: y where it reaches x
    var lo = 0, hi = 1, inc = P3[0] > P0[0];
    for (var k = 0; k < 60; k++) { var m = (lo + hi) / 2, q = bez(P0, P1, P2, P3, m); if ((q[0] < x) == inc) lo = m; else hi = m; }
    return bez(P0, P1, P2, P3, (lo + hi) / 2)[1];
}
function draw(L, nodes, closed, s) {
    var p = L.pathItems.add();
    for (var i = 0; i < nodes.length; i++) {
        var q = p.pathPoints.add(), n = nodes[i];
        q.anchor = n.p; q.leftDirection = n.i || n.p; q.rightDirection = n.o || n.p;
        q.pointType = (n.i && n.o) ? PointType.SMOOTH : PointType.CORNER;
    }
    p.closed = closed;
    p.filled = !!s.fill; if (s.fill) p.fillColor = s.fill;
    p.stroked = !!s.stroke; if (s.stroke) { p.strokeColor = s.stroke; p.strokeWidth = s.w; p.strokeCap = StrokeCap.BUTTENDCAP; }
    p.name = s.name || "";
    return p;
}

// ---- front body, left half (2024 anchors and handles), axis AF ----
var HPS = [228.01, -90.75];
var SH = { p: [164.35, -119.57], i: [184.14, -113.11], o: [144.56, -126.02] };
var NECK_C = [AF, -98.7];                  // back neck dip at the top (2024: -98.7 at the middle)
var HEM_C = [AF, -468];                    // straight hem (user: no curve), at the 2024 hem side height
var NECK_H = [HPS[0] + 13, -95.25];        // HPS handle of the neck / collar top edge
var bodyHalf = [
    N(NECK_C, null, [AF - 16, -98.7]),
    N(HPS, NECK_H, null),
    N(SH.p, SH.i, SH.o),
    N([104.13, -231.84], [136.82, -131.18], null),     // sleeve, outer cuff corner
    N([156.18, -256.36]),                               // inner cuff corner (straight cuff, user: no curve)
    N([171.23, -225.82]),                               // armpit (left one; right was 5.4 pt lower)
    N([167.15, -468.00]),                               // hem side
    N(HEM_C)
];

// ---- front collar: outer corner on the shoulder line 47.69 pt from the axis (2024 width), inner corner = HPS ----
var CO_X = AF - 47.69, CO_Y = yAtX(HPS, HPS, SH.i, SH.p, CO_X), CO = [CO_X, CO_Y];
var F_OUT_C = [AF, -135.0], F_IN_C = [AF, -124.2];
var OUT_H = [CO_X - 1.0, -135.0];          // 2024 outer curve: handle only at the centre, reaching back to the corner
var IN_H = [AF - 40.71, -124.2];           // 2024 inner curve: handle only at the centre
var outerCurve = [N(CO), N(F_OUT_C, OUT_H, mx(OUT_H, AF)), N(mx(CO, AF))];
var frontBand = outerCurve.concat([N(mx(HPS, AF)), N(F_IN_C, mx(IN_H, AF), IN_H), N(HPS)]);
var frontInside = [N(HPS, null, NECK_H), N(NECK_C, [AF - 16, -98.7], [AF + 16, -98.7]), N(mx(HPS, AF), mx(NECK_H, AF), null),
                   N(mx(CO, AF)), N(F_OUT_C, mx(OUT_H, AF), OUT_H), N(CO)];

// ---- back collar band (2024: ~10 pt deep at the middle, ~5.6 pt at the sides), on the back axis ----
var bHPS = [HPS[0] + DX, HPS[1]], bCO = [CO[0] + DX, CO[1]], bNH = [NECK_H[0] + DX, NECK_H[1]];
var B_TOP_C = [AB, -98.7], B_BOT_C = [AB, -108.8], B_H = [bCO[0] + 11, -106.2];
var backBottom = [N(bCO, null, B_H), N(B_BOT_C, [AB - 20, -108.8], [AB + 20, -108.8]), N(mx(bCO, AB), mx(B_H, AB), null)];
var backBand = [N(bHPS, null, bNH), N(B_TOP_C, [AB - 16, -98.7], [AB + 16, -98.7]), N(mx(bHPS, AB), mx(bNH, AB), null),
                N(mx(bCO, AB), null, mx(B_H, AB)), N(B_BOT_C, [AB + 20, -108.8], [AB - 20, -108.8]), N(bCO, B_H, null)];

// ---- sleeve piping: straight, parallel to the straight cuff, 4.4 pt in (2024 distance), ends on the sleeve edges ----
function sleevePiping() {
    var A = [104.13, -231.84], B = [156.18, -256.36], u = [B[0] - A[0], B[1] - A[1]], L = Math.sqrt(u[0] * u[0] + u[1] * u[1]);
    var n = [-u[1] / L, u[0] / L]; if (n[1] < 0) n = [-n[0], -n[1]];           // normal pointing into the sleeve
    var d = 4.4, O = [A[0] + n[0] * d, A[1] + n[1] * d];
    function side(q) { return (q[0] - O[0]) * n[0] + (q[1] - O[1]) * n[1]; }   // signed distance to the piping line
    var lo = 0, hi = 1, P0 = SH.p, P1 = SH.o, P2 = [136.82, -131.18], P3 = A;  // outer sleeve edge, shoulder -> cuff
    for (var k = 0; k < 60; k++) { var m = (lo + hi) / 2; if (side(bez(P0, P1, P2, P3, m)) > 0) lo = m; else hi = m; }
    var a = bez(P0, P1, P2, P3, (lo + hi) / 2);
    var c0 = B, c1 = [171.23, -225.82], s0 = side(c0), s1 = side(c1), t = s0 / (s0 - s1);  // underarm line
    var b = [c0[0] + t * (c1[0] - c0[0]), c0[1] + t * (c1[1] - c0[1])];
    return [N(a), N(b)];
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    app.open(new File(SRC));
    var doc = null; for (var i = 0; i < app.documents.length; i++) if (app.documents[i].name == "Forma_2024_kopya.ai") doc = app.documents[i];
    // empty the copy (keeps the 2024 artboard and colour mode)
    for (var l = doc.layers.length - 1; l >= 0; l--) { doc.layers[l].locked = false; doc.layers[l].visible = true; }
    while (doc.layers.length > 1) doc.layers[doc.layers.length - 1].remove();
    var L0 = doc.layers[0];
    while (L0.pageItems.length) L0.pageItems[0].remove();
    L0.name = "Gövde";
    var Ly = doc.layers.add(); Ly.name = "Yaka";
    var Lp = doc.layers.add(); Lp.name = "Biye";

    var body = sym(bodyHalf, AF), bodyBack = [];
    for (var i = 0; i < body.length; i++) bodyBack.push(move(body[i], DX));
    var front = draw(L0, body, true, { fill: C.body, name: "Ön gövde" });
    draw(L0, bodyBack, true, { fill: C.body, name: "Arka gövde" });

    draw(Ly, frontInside, true, { fill: C.inside, name: "Ön – arka yaka içi" });
    draw(Ly, frontBand, true, { fill: C.collar, name: "Ön yaka ribanası" });
    draw(Ly, backBand, true, { fill: C.collar, name: "Arka yaka ribanası" });

    var sp = sleevePiping();
    var pipes = [[sp, "sol kol biyesi"], [[mir(sp[1], AF), mir(sp[0], AF)], "sağ kol biyesi"]];
    for (var i = 0; i < 2; i++) {
        draw(Lp, pipes[i][0], false, { stroke: C.piping, w: 1, name: "Ön " + pipes[i][1] });
        draw(Lp, [move(pipes[i][0][0], DX), move(pipes[i][0][1], DX)], false, { stroke: C.piping, w: 1, name: "Arka " + pipes[i][1] });
    }
    draw(Lp, outerCurve, false, { stroke: C.piping, w: 1, name: "Ön yaka biyesi" });
    draw(Lp, backBottom, false, { stroke: C.piping, w: 1, name: "Arka yaka biyesi" });

    // symmetry check over every path of both jerseys: each anchor and handle has a mirror partner about its axis
    var worst = 0, all = [];
    for (var i = 0; i < doc.pathItems.length; i++) {
        var pp = doc.pathItems[i].pathPoints;
        for (var k = 0; k < pp.length; k++) all.push(pp[k].anchor, pp[k].leftDirection, pp[k].rightDirection);
    }
    for (var i = 0; i < all.length; i++) {
        var a = all[i], ax = a[0] < (AF + AB) / 2 ? AF : AB, best = 1e9;
        for (var j = 0; j < all.length; j++) { var b = all[j]; best = Math.min(best, Math.abs(2 * ax - a[0] - b[0]) + Math.abs(a[1] - b[1])); }
        worst = Math.max(worst, best);
    }
    LOG.push("simetri sapmasi, tum yollar (pt): " + worst.toFixed(4) + " (" + doc.pathItems.length + " yol, " + all.length + " nokta)");

    // centre the front/back pair on the artboard (2024 layout was 104 pt left / 48 pt right, 90 top / 115 bottom)
    var b = null;
    for (var i = 0; i < doc.pageItems.length; i++) {
        var g = doc.pageItems[i].visibleBounds;
        if (!b) b = g.slice(); else { b[0] = Math.min(b[0], g[0]); b[1] = Math.max(b[1], g[1]); b[2] = Math.max(b[2], g[2]); b[3] = Math.min(b[3], g[3]); }
    }
    var ab = doc.artboards[0].artboardRect;
    var tx = (ab[0] + ab[2]) / 2 - (b[0] + b[2]) / 2, ty = (ab[1] + ab[3]) / 2 - (b[1] + b[3]) / 2;
    for (var i = 0; i < doc.pageItems.length; i++) doc.pageItems[i].translate(tx, ty);
    LOG.push("ortalama: " + tx.toFixed(2) + " / " + ty.toFixed(2) + " pt; yeni eksenler on " + (AF + tx).toFixed(2) + ", arka " + (AB + tx).toFixed(2) +
        "; bosluk sol " + (b[0] + tx - ab[0]).toFixed(2) + " sag " + (ab[2] - b[2] - tx).toFixed(2) + " ust " + (ab[1] - b[1] - ty).toFixed(2) + " alt " + (b[3] + ty - ab[3]).toFixed(2));

    var o = new IllustratorSaveOptions(); o.pdfCompatible = true;
    doc.saveAs(new File(OUT + ".ai"), o);
    var p = new PDFSaveOptions(); p.compatibility = PDFCompatibility.ACROBAT7; p.preserveEditability = false;
    doc.saveAs(new File(OUT + ".pdf"), p);
    var s = new ExportOptionsSVG(); s.coordinatePrecision = 3; s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES;
    s.documentEncoding = SVGDocumentEncoding.UTF8;
    doc.exportFile(new File(OUT + ".svg"), ExportType.SVG, s);
    doc.close(SaveOptions.DONOTSAVECHANGES);
    LOG.push("OK");
} catch (e) { LOG.push("HATA: " + e.message + " (satir " + e.line + ")"); }
var fo = new File(Folder.temp + "/sablon_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
