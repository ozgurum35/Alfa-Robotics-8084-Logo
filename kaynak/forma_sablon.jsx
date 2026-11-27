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
var SH0 = [164.35, -119.57];               // 2024 shoulder point (direction of the shoulder line)
var CUFF_O = [104.13, -231.84], CUFF_I = [156.18, -256.36], ARMPIT = [171.23, -225.82];
function unit(v) { var l = Math.sqrt(v[0] * v[0] + v[1] * v[1]); return [v[0] / l, v[1] / l]; }
// shoulder: straight line HPS -> outward (2024 direction); sleeve outer edge: straight, parallel to the underarm line,
// so the sleeve has the same width everywhere; the corner between them is one round arc tangent to both lines
var SD = unit([SH0[0] - HPS[0], SH0[1] - HPS[1]]);           // along the shoulder, outward
var UD = unit([ARMPIT[0] - CUFF_I[0], ARMPIT[1] - CUFF_I[1]]); // along the sleeve, upward
var K = (function () {  // corner: HPS + SD a = CUFF_O + UD b
    var den = SD[0] * (-UD[1]) - SD[1] * (-UD[0]), rx = CUFF_O[0] - HPS[0], ry = CUFF_O[1] - HPS[1];
    var a = (rx * (-UD[1]) - ry * (-UD[0])) / den;
    return [HPS[0] + SD[0] * a, HPS[1] + SD[1] * a];
})();
var FR = 35;                                                    // tangent length of the shoulder round
var TURN = Math.acos(-(SD[0] * UD[0] + SD[1] * UD[1]));          // direction change at the corner (rad)
var FH = 4 / 3 * Math.tan(TURN / 4) * FR / Math.tan(TURN / 2);  // circular-arc handle length
var S1 = [K[0] - SD[0] * FR, K[1] - SD[1] * FR], E1 = [K[0] - UD[0] * FR, K[1] - UD[1] * FR];
var S1H = [S1[0] + SD[0] * FH, S1[1] + SD[1] * FH], E1H = [E1[0] + UD[0] * FH, E1[1] + UD[1] * FH];
var SLEEVE_W = Math.abs((CUFF_I[0] - CUFF_O[0]) * (-UD[1]) + (CUFF_I[1] - CUFF_O[1]) * UD[0]);
var NECK_C = [AF, -98.7];                  // back neck dip at the top (2024: -98.7 at the middle)
var HEM_C = [AF, -468];                    // straight hem (user: no curve), at the 2024 hem side height
var NECK_H = [HPS[0] + 13, -95.25];        // HPS handle of the neck / collar top edge
var bodyHalf = [
    N(NECK_C, null, [AF - 16, -98.7]),
    N(HPS, NECK_H, null),
    N(S1, null, S1H),                                   // end of the straight shoulder line, start of the round
    N(E1, E1H, null),                                   // end of the round, start of the straight sleeve edge
    N(CUFF_O),                                          // sleeve, outer cuff corner
    N(CUFF_I),                                          // inner cuff corner (straight cuff, user: no curve)
    N(ARMPIT),                                          // armpit (left one; right was 5.4 pt lower)
    N([ARMPIT[0], -468.00]),                            // hem side: straight down from the armpit (2024 widened 4.1 pt)
    N(HEM_C)
];

// ---- front collar: outer corner on the shoulder line 47.69 pt from the axis (2024 width), inner corner = HPS ----
var CO_X = AF - 47.69, CO_Y = HPS[1] + (CO_X - HPS[0]) / SD[0] * SD[1], CO = [CO_X, CO_Y];  // on the straight shoulder line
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
    var A = CUFF_O, B = CUFF_I, u = [B[0] - A[0], B[1] - A[1]], L = Math.sqrt(u[0] * u[0] + u[1] * u[1]);
    var n = [-u[1] / L, u[0] / L]; if (n[1] < 0) n = [-n[0], -n[1]];           // normal pointing into the sleeve
    var d = 4.4, O = [A[0] + n[0] * d, A[1] + n[1] * d];
    function side(q) { return (q[0] - O[0]) * n[0] + (q[1] - O[1]) * n[1]; }   // signed distance to the piping line
    function cut(c0, c1) { var s0 = side(c0), s1 = side(c1), t = s0 / (s0 - s1); return [c0[0] + t * (c1[0] - c0[0]), c0[1] + t * (c1[1] - c0[1])]; }
    var a = cut(E1, A), b = cut(B, ARMPIT);   // straight outer sleeve edge and underarm line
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
    // tangency check at both ends of the shoulder round (angle between handle and the adjoining straight line)
    function ang(u, v) { u = unit(u); v = unit(v); return Math.acos(Math.min(1, u[0] * v[0] + u[1] * v[1])) * 180 / Math.PI; }
    LOG.push("omuz yuvarlagi teget hatasi: omuz tarafi " + ang([S1H[0] - S1[0], S1H[1] - S1[1]], [S1[0] - HPS[0], S1[1] - HPS[1]]).toFixed(4) +
        " derece, kol tarafi " + ang([E1[0] - E1H[0], E1[1] - E1H[1]], [CUFF_O[0] - E1[0], CUFF_O[1] - E1[1]]).toFixed(4) + " derece");
    LOG.push("kol kalinligi (kol ucu ile koltuk alti arasi, dik): " + SLEEVE_W.toFixed(2) + " pt; kenarlar paralel: " +
        ang([E1[0] - CUFF_O[0], E1[1] - CUFF_O[1]], [ARMPIT[0] - CUFF_I[0], ARMPIT[1] - CUFF_I[1]]).toFixed(4) + " derece fark");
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
