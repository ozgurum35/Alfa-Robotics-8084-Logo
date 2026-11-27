﻿// ALFA 8084 blank jersey template (forma şablonu): one template, flat front and back, 1:1, size M, centimetres.
// Style: clean technical flat – set-in sleeve hanging down, crew neck rib, double-needle stitching,
// white panels with black outline and light fold lines.
// Layers (bottom -> top): Renk alanları (fills, recolour here), Kıvrımlar (fold lines), Çizgiler, Dikiş izleri;
// hidden and non-printing: Baskı alanları, Ad - Numara, Ölçüler, Bilgi.
// Geometry: x right from the centre line, y down from the high-point-shoulder (HPS) line, in cm.
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu (M)";
var CM = 72 / 2.54;
var LOG = [];

// ---- size M (cm) ----
var M = {
    NW: 9.5,    // half neck width
    FND: 9,     // front neck drop
    BND: 2,     // back neck drop
    RIB: 2,     // collar rib width
    SH: 25,     // half shoulder width (slightly dropped shoulder)
    SS: 4.5,    // shoulder slope
    SA: 47,     // sleeve angle below horizontal (sleeves hang down)
    SL: 19,     // sleeve length along the top edge
    SO: 17,     // sleeve opening, flat
    LEN: 72,    // body length HPS -> hem
    HEM: [1.6, 2.2],   // double-needle hem stitches (cm from edge)
    SHEM: [1.4, 2.0]   // double-needle sleeve hem stitches
};

// ---- vectors ----
function add(a, b) { return [a[0] + b[0], a[1] + b[1]]; }
function sub(a, b) { return [a[0] - b[0], a[1] - b[1]]; }
function mul(a, k) { return [a[0] * k, a[1] * k]; }
function N(p, i, o) { return { p: p, i: i || null, o: o || null }; }
function mir(n) { return { p: [-n.p[0], n.p[1]], i: n.o ? [-n.o[0], n.o[1]] : null, o: n.i ? [-n.i[0], n.i[1]] : null }; }
function symClosed(half) {  // half: axis point -> round one side -> axis point
    var r = []; for (var i = half.length - 1; i >= 0; i--) r.push(mir(half[i]));
    var a = half.slice(), last = a.pop(), f = r.shift();
    a.push({ p: last.p, i: last.i, o: f.o });
    a = a.concat(r);
    var e = a.pop(); a[0].i = e.i;
    return a;
}
function symOpen(half) {  // half: outer end -> axis
    var r = []; for (var i = half.length - 1; i >= 0; i--) r.push(mir(half[i]));
    var a = half.slice(), last = a.pop(), f = r.shift();
    a.push({ p: last.p, i: last.i, o: f.o });
    return a.concat(r);
}
function mirrorAll(nodes) { var r = []; for (var i = nodes.length - 1; i >= 0; i--) r.push(mir(nodes[i])); return r; }
function shift(nodes, d) {  // move a node list by vector d
    var r = []; for (var i = 0; i < nodes.length; i++) { var k = nodes[i]; r.push({ p: add(k.p, d), i: k.i ? add(k.i, d) : null, o: k.o ? add(k.o, d) : null }); }
    return r;
}

// ---- Illustrator ----
var doc, OX = 0, OY = 0;
function pt(p) { return [OX + p[0] * CM, OY - p[1] * CM]; }
function cmyk(c, m, y, k) { var x = new CMYKColor(); x.cyan = c; x.magenta = m; x.yellow = y; x.black = k; return x; }
var C = {
    white: cmyk(0, 0, 0, 0), inside: cmyk(0, 0, 0, 12), line: cmyk(0, 0, 0, 100), stitch: cmyk(0, 0, 0, 80),
    fold: cmyk(0, 0, 0, 22), guide: cmyk(100, 0, 0, 0), dim: cmyk(0, 100, 0, 0)
};
var W = { out: 5, seam: 3.5, stitch: 1.8, fold: 3 };
var DASH = [7, 5];
function draw(parent, nodes, closed, s) {
    var p = parent.pathItems.add();
    for (var i = 0; i < nodes.length; i++) {
        var q = p.pathPoints.add(), n = nodes[i];
        q.anchor = pt(n.p); q.leftDirection = pt(n.i || n.p); q.rightDirection = pt(n.o || n.p);
        q.pointType = PointType.CORNER;
    }
    p.closed = closed;
    p.filled = !!s.fill; if (s.fill) p.fillColor = s.fill;
    p.stroked = !!s.stroke;
    if (s.stroke) {
        p.strokeColor = s.stroke; p.strokeWidth = s.w || 1;
        p.strokeJoin = StrokeJoin.ROUNDENDJOIN; p.strokeCap = StrokeCap.ROUNDENDCAP; p.strokeDashes = s.dash || [];
    }
    if (s.name) p.name = s.name;
    return p;
}
function line(L, a, b, s) { return draw(L, [N(a), N(b)], false, s); }
function both(L, nodes, closed, s) { draw(L, nodes, closed, s); var s2 = {}; for (var k in s) s2[k] = s[k]; s2.name = null; draw(L, mirrorAll(nodes), closed, s2); }
var FONT = null;
function text(L, s, p, size, color) {
    var t = L.textFrames.add();
    t.contents = s;
    t.textRange.characterAttributes.size = size;
    if (FONT) t.textRange.characterAttributes.textFont = FONT;
    t.textRange.characterAttributes.fillColor = color;
    for (var i = 0; i < t.paragraphs.length; i++) t.paragraphs[i].paragraphAttributes.justification = Justification.CENTER;
    var q = pt(p); t.position = [q[0], q[1]];
    var g = t.geometricBounds; t.translate(q[0] - (g[0] + g[2]) / 2, 0);
    return t;
}
function rectNodes(x0, y0, x1, y1) { return [N([x0, y0]), N([x1, y0]), N([x1, y1]), N([x0, y1])]; }
function guideRect(L, x0, y0, x1, y1, label, color, ly) {
    draw(L, rectNodes(x0, y0, x1, y1), true, { stroke: color, w: 1.5, dash: [8, 5] });
    text(L, label, [(x0 + x1) / 2, ly === undefined ? (y0 + y1) / 2 - 0.4 : ly], 22, color);
}
function layer(name, printable) { var L = doc.layers.add(); L.name = name; L.printable = printable !== false; return L; }

// ---- geometry ----
var D = Math.PI / 180, G = {};
(function () {
    G.HPS = [M.NW, 0];
    G.SP = [M.SH, M.SS];
    G.dir = [Math.cos(M.SA * D), Math.sin(M.SA * D)];
    G.nrm = [-Math.sin(M.SA * D), Math.cos(M.SA * D)];
    G.ST = add(G.SP, mul(G.dir, M.SL));          // cuff, outer corner
    G.SB = add(G.ST, mul(G.nrm, M.SO));          // cuff, inner corner = underarm
    G.UA = G.SB;
    G.UX = G.UA[0];                              // half chest
    G.HX = G.UX + 0.3;                           // half hem width
    // armhole seam SP -> underarm, bowing slightly towards the body
    G.ARM = [N(G.SP, null, add(G.SP, [-1.0, 8])), N(G.UA, add(G.UA, [-1.2, -7]))];
    // neck: front seam (rib to body), front rib inner edge, back rib inner edge (seen inside, front view), back neck seam
    G.TOP = 0.45;  // collar top edge drop at the centre
    G.FN = [N([M.NW, 0], null, [M.NW, 5.6]), N([0, M.FND], [5.2, M.FND])];
    G.FNI = [N([M.NW - M.RIB, 0.7], null, [M.NW - M.RIB, 4.8]), N([0, M.FND - M.RIB], [4.0, M.FND - M.RIB])];
    G.BNI = [N([M.NW - M.RIB, 0.7], null, [6.2, 2.1]), N([0, 2.2], [3.2, 2.2])];
    G.BN = [N([M.NW, 0], null, [7.6, M.BND]), N([0, M.BND], [3.2, M.BND])];
})();

function outline() {
    var h = [N([0, G.TOP], null, [3.5, G.TOP]), N(G.HPS, [6.8, 0.25]), N(G.SP), N(G.ST), N(G.UA),
             N([G.HX, M.LEN - 0.3], null, [16, M.LEN]), N([0, M.LEN], [8, M.LEN])];
    return symClosed(h);
}
function sleeve() {  // right sleeve panel: SP -> ST -> UA -> armhole seam back to SP
    return [N(G.SP, G.ARM[0].o), N(G.ST), N(G.UA, null, G.ARM[1].i)];
}
function hemLine(d) {  // body hem stitch d cm above the hem
    return symOpen([N([G.HX - 0.02, M.LEN - 0.3 - d], null, [16, M.LEN - d]), N([0, M.LEN - d], [8, M.LEN - d])]);
}
function cuffLine(d) {  // sleeve hem stitch d cm in from the cuff, from the top edge to the armhole seam side
    var a = add(G.ST, mul(G.dir, -d)), b = add(G.UA, mul(G.dir, -d));
    b = add(b, mul(sub(a, b), 0.04));
    return [N(a), N(b)];
}

function drawView(front, Lc, Lf, Ll, Ls) {
    // fills
    draw(Lc, outline(), true, { fill: C.white, name: "Gövde" });
    draw(Lc, sleeve(), true, { fill: C.white, name: "Sağ kol" });
    draw(Lc, mirrorAll(sleeve()), true, { fill: C.white, name: "Sol kol" });
    if (front) {
        var rib = symClosed([N([0, G.TOP], null, [3.5, G.TOP]), N(G.HPS, [6.8, 0.25], G.FN[0].o), N([0, M.FND], G.FN[1].i)]);
        var inside = symClosed([N([0, 2.2], null, G.BNI[1].i), N(G.FNI[0].p, G.BNI[0].o, G.FNI[0].o), N([0, M.FND - M.RIB], G.FNI[1].i)]);
        draw(Lc, rib, true, { fill: C.white, name: "Yaka ribanası" });
        draw(Lc, inside, true, { fill: C.inside, name: "Arka yaka içi" });
        draw(Ll, inside, true, { stroke: C.line, w: W.seam });
        draw(Ll, symOpen(G.FN), false, { stroke: C.line, w: W.seam, name: "Yaka dikiş hattı" });
        // double needle on the rib, just inside the seam and the inner edge
        draw(Ls, symOpen(shift([N([M.NW - 0.45, 0.2], null, [M.NW - 0.45, 5.4]), N([0, M.FND - 0.45], [5.0, M.FND - 0.45])], [0, 0])), false,
            { stroke: C.stitch, w: W.stitch, dash: DASH, name: "Yaka çift dikiş" });
        draw(Ls, symOpen([N([M.NW - 0.9, 0.35], null, [M.NW - 0.9, 5.2]), N([0, M.FND - 0.9], [4.8, M.FND - 0.9])]), false,
            { stroke: C.stitch, w: W.stitch, dash: DASH });
    } else {
        var band = symClosed([N([0, G.TOP], null, [3.5, G.TOP]), N(G.HPS, [6.8, 0.25], G.BN[0].o), N([0, M.BND], G.BN[1].i)]);
        draw(Lc, band, true, { fill: C.white, name: "Yaka ribanası" });
        draw(Ll, symOpen(G.BN), false, { stroke: C.line, w: W.seam, name: "Yaka dikiş hattı" });
        draw(Ls, symOpen([N([M.NW - 0.3, 0.45], null, [7.4, M.BND + 0.5]), N([0, M.BND + 0.5], [3.2, M.BND + 0.5])]), false,
            { stroke: C.stitch, w: W.stitch, dash: DASH, name: "Yaka dikişi" });
    }
    // fold lines (light), under the outline
    both(Lf, [N([G.UX - 3.2, G.UA[1] + 3], null, [G.UX - 4.2, G.UA[1] + 12]), N([G.UX - 4.6, G.UA[1] + 27], [G.UX - 4.8, G.UA[1] + 20])], false,
        { stroke: C.fold, w: W.fold, name: "Kıvrım" });
    both(Lf, [N([G.UX - 1.4, M.LEN - 14], null, [G.UX - 1.6, M.LEN - 9]), N([G.UX - 1.2, M.LEN - 3.5], [G.UX - 1.4, M.LEN - 6])], false,
        { stroke: C.fold, w: W.fold });
    both(Lf, [N(add(G.SP, [1.6, 6]), null, add(G.SP, [1.3, 11])), N(add(G.UA, [1.4, -6]), add(G.UA, [1.0, -10]))], false,
        { stroke: C.fold, w: W.fold });
    // outline and seams
    draw(Ll, outline(), true, { stroke: C.line, w: W.out, name: "Dış hat" });
    both(Ll, G.ARM, false, { stroke: C.line, w: W.seam, name: "Kol takma dikişi" });
    // stitches
    for (var i = 0; i < 2; i++) {
        draw(Ls, hemLine(M.HEM[i]), false, { stroke: C.stitch, w: W.stitch, dash: DASH, name: "Etek çift dikiş" });
        both(Ls, cuffLine(M.SHEM[i]), false, { stroke: C.stitch, w: W.stitch, dash: DASH, name: "Kol ağzı çift dikiş" });
    }
    both(Ls, [N(add(G.SP, [-0.45, 0.4]), null, add(G.SP, [-1.4, 8.3])), N(add(G.UA, [-0.5, -0.4]), add(G.UA, [-1.7, -7]))], false,
        { stroke: C.stitch, w: W.stitch, dash: DASH, name: "Kol takma üst dikiş" });
}

// print areas (sizes: TUSEMSPOR logo placement guide typical values); clear of collar, seams and hem
function frontAreas(Lg, Ln) {
    guideRect(Lg, 3, 15, 13, 25, "Takım logosu\n(sol göğüs) 10 × 10", C.guide);
    guideRect(Lg, -10, 28, 10, 36, "Göğüs sponsoru 20 × 8", C.guide);
    guideRect(Ln, -5, 39, 5, 49, "Ön numara\n10 cm", C.dim);
}
function backAreas(Lg, Ln) {
    guideRect(Lg, -2.5, M.BND + 1.5, 2.5, M.BND + 4.5, "Yaka altı 5 × 3", C.guide, M.BND + 6);
    guideRect(Ln, -12, 12, 12, 19, "Oyuncu adı 24 × 7", C.dim);
    guideRect(Ln, -12, 21, 12, 46, "Numara\n25 cm yükseklik", C.dim);
    guideRect(Lg, -6, 48, 6, 52, "Sırt altı sponsoru 12 × 4", C.guide);
}
function sleeveArea(L, mx) {  // 6 x 6 sleeve sponsor, rotated with the sleeve
    var c = add(add(G.SP, mul(G.dir, 12)), mul(G.nrm, 6));
    if (mx) c = [-c[0], c[1]];
    var g = L.groupItems.add();
    draw(g, rectNodes(c[0] - 3, c[1] - 3, c[0] + 3, c[1] + 3), true, { stroke: C.guide, w: 1.5, dash: [8, 5] });
    g.rotate(mx ? M.SA : -M.SA);
    text(L, "Kol 6 × 6", [c[0], c[1] - 0.4], 20, C.guide);
}
function dimH(L, x0, x1, y, label, lx) {
    line(L, [x0, y], [x1, y], { stroke: C.dim, w: 1.2 });
    line(L, [x0, y - 0.7], [x0, y + 0.7], { stroke: C.dim, w: 1.2 }); line(L, [x1, y - 0.7], [x1, y + 0.7], { stroke: C.dim, w: 1.2 });
    text(L, label, [lx === undefined ? (x0 + x1) / 2 : lx, y - 0.6], 24, C.dim);
}
function dimV(L, x, y0, y1, label) {
    line(L, [x, y0], [x, y1], { stroke: C.dim, w: 1.2 });
    line(L, [x - 0.7, y0], [x + 0.7, y0], { stroke: C.dim, w: 1.2 }); line(L, [x - 0.7, y1], [x + 0.7, y1], { stroke: C.dim, w: 1.2 });
    var t = text(L, label, [x - 1, (y0 + y1) / 2], 24, C.dim); t.rotate(90);
}

function build() {
    doc = app.documents.add(DocumentColorSpace.CMYK, 1000, 1000);
    try { FONT = app.textFonts.getByName("ArialMT"); } catch (e) { FONT = null; }
    var Lc = doc.layers[0]; Lc.name = "Renk alanları";
    var Lf = layer("Kıvrımlar"), Ll = layer("Çizgiler"), Ls = layer("Dikiş izleri");
    var Lg = layer("Baskı alanları (yazdırılmaz)", false), Ln = layer("Ad - Numara (yazdırılmaz)", false);
    var Ld = layer("Ölçüler (yazdırılmaz)", false), Li = layer("Bilgi (yazdırılmaz)", false);
    var GAP = 92;
    for (var v = 0; v < 2; v++) {
        var front = v == 0; OX = v * GAP * CM; OY = 0;
        drawView(front, Lc, Lf, Ll, Ls);
        text(Li, front ? "ÖN" : "ARKA", [0, M.LEN + 6], 60, C.line);
        sleeveArea(Lg, false); sleeveArea(Lg, true);
        if (front) {
            frontAreas(Lg, Ln);
            dimH(Ld, -G.UX, G.UX, G.UA[1] + 2.5, "Göğüs " + (2 * G.UX).toFixed(0) + " cm", -G.UX + 7);
            dimH(Ld, -M.NW, M.NW, -3, "Yaka " + 2 * M.NW + " cm");
            dimV(Ld, -G.UX - 16, 0, M.LEN, "Boy " + M.LEN + " cm (omuz üstünden)");
        } else {
            backAreas(Lg, Ln);
            dimH(Ld, -M.SH, M.SH, -3, "Omuz " + 2 * M.SH + " cm");
        }
    }
    OX = 0; OY = 0;
    text(Li, "ALFA Robotics 8084 – boş forma şablonu · takma kol, bisiklet yaka · M beden · ölçek 1:1 · ölçüler cm\n" +
        "Renkler: Renk alanları katmanı · Baskı alanları, Ad - Numara, Ölçüler katmanları yazdırılmaz (göstermek için katmanı açın)\n" +
        "Baskı alanları yaygın uygulama ölçüleridir; baskıdan önce baskı firmasının ölçü tablosuyla karşılaştırın ve her bedende kontrol edin.",
        [GAP / 2, M.LEN + 13], 26, C.line);
    // artboard: the garments only (guides and info stay outside the visible frame where possible)
    var b = null;
    var ls = [Lc, Lf, Ll, Ls];
    for (var l = 0; l < ls.length; l++) for (var i = 0; i < ls[l].pageItems.length; i++) {
        var g = ls[l].pageItems[i].visibleBounds;
        if (!b) b = g.slice(); else { b[0] = Math.min(b[0], g[0]); b[1] = Math.max(b[1], g[1]); b[2] = Math.max(b[2], g[2]); b[3] = Math.min(b[3], g[3]); }
    }
    var mg = 6 * CM;
    doc.artboards[0].artboardRect = [b[0] - mg, b[1] + mg, b[2] + mg, b[3] - mg];
    doc.artboards[0].name = "Ön - Arka";
    LOG.push("göğüs " + (2 * G.UX).toFixed(1) + " cm, koltuk altı " + G.UA[1].toFixed(1) + " cm, kol ucu " + G.ST[0].toFixed(1) + "/" + G.ST[1].toFixed(1));
    // guide layers hidden by default
    Lg.visible = false; Ln.visible = false; Ld.visible = false; Li.visible = false;
    return doc;
}

function save(d, base) {
    var o = new IllustratorSaveOptions(); o.pdfCompatible = true; d.saveAs(new File(base + ".ai"), o);
    var p = new PDFSaveOptions(); p.compatibility = PDFCompatibility.ACROBAT7; p.preserveEditability = false;
    d.saveAs(new File(base + ".pdf"), p);
    // guide preview: all layers visible and printable
    var hid = [];
    for (var i = 0; i < d.layers.length; i++) if (!d.layers[i].visible) { hid.push(d.layers[i]); d.layers[i].visible = true; d.layers[i].printable = true; }
    var ab = d.artboards[0].artboardRect, e = 24 * CM;
    d.artboards[0].artboardRect = [ab[0] - e, ab[1] + 8 * CM, ab[2] + e, ab[3] - 20 * CM];
    d.saveAs(new File(base + " (kilavuzlu).pdf"), p);
    d.artboards[0].artboardRect = ab;
    for (var i = 0; i < hid.length; i++) { hid[i].visible = false; hid[i].printable = false; }
    var s = new ExportOptionsSVG(); s.fontType = SVGFontType.OUTLINEFONT; s.coordinatePrecision = 3;
    s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; s.documentEncoding = SVGDocumentEncoding.UTF8;
    d.exportFile(new File(base + ".svg"), ExportType.SVG, s);
    d.close(SaveOptions.DONOTSAVECHANGES);
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    var f = new Folder(OUT.replace(/\/[^\/]*$/, "")); if (!f.exists) f.create();
    save(build(), OUT);
    LOG.push("OK");
} catch (e) { LOG.push("HATA: " + e.message + " (satir " + e.line + ")"); }
var fo = new File(Folder.temp + "/sablon_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
