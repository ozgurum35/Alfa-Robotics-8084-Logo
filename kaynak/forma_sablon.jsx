// ALFA 8084 blank jersey templates (forma şablonu), 1:1, size M, centimetres. Two files:
//   SUB  sublimation: raglan sleeve, crew neck; artboards: flat front/back, cut pattern pieces (reference)
//   TEE  ready-made T-shirt print (DTF / screen / embroidery): set-in sleeve, crew neck; artboard: flat front/back
// Layers (bottom -> top): Renk alanları (fills, to recolour), Çizgiler (outline, seams), Dikiş izleri (stitches),
// then non-printing guides: Baskı alanları, Ad - Numara, Ölçüler, Bilgi. Pattern pieces on their own layers.
// Geometry: x right from centre front/back, y down from the high-point-shoulder (HPS) line, in cm.
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/";
var CM = 72 / 2.54;
var LOG = [];

// ---- size M measurements (cm) ----
var M = {
    NW: 9,      // half neck width (seam to seam 18)
    FND: 9,     // front neck drop (from HPS line)
    BND: 2,     // back neck drop
    RIB: 2,     // collar rib width
    SH: 23,     // half shoulder width (46)
    SS: 4.5,    // shoulder slope
    SA: 25,     // sleeve angle below horizontal in the flat drawing (deg)
    SL: 20,     // sleeve length from shoulder point
    SO: 17,     // sleeve opening, flat (half circumference)
    UX: 26,     // half chest (52, 2.5 cm below the armpit)
    UY: 25.5,   // armpit depth from HPS line
    LEN: 72,    // body length HPS -> hem
    HEM: 2.5,   // hem stitch
    SHEM: 2,    // sleeve hem stitch
    BICEP: 19,  // raglan sleeve pattern: half bicep width
    RIBK: 0.85  // collar rib length = neck seam x 0.85 (rib stretch)
};

// ---- small vector helpers (cm) ----
function add(a, b) { return [a[0] + b[0], a[1] + b[1]]; }
function sub(a, b) { return [a[0] - b[0], a[1] - b[1]]; }
function mul(a, k) { return [a[0] * k, a[1] * k]; }
function len(a) { return Math.sqrt(a[0] * a[0] + a[1] * a[1]); }
function bez(P, t) {  // point on cubic P[0..3]
    var u = 1 - t;
    return [u * u * u * P[0][0] + 3 * u * u * t * P[1][0] + 3 * u * t * t * P[2][0] + t * t * t * P[3][0],
            u * u * u * P[0][1] + 3 * u * u * t * P[1][1] + 3 * u * t * t * P[2][1] + t * t * t * P[3][1]];
}
function split(P, t) {  // de Casteljau: [left, right] control polygons
    var l = function (a, b) { return add(a, mul(sub(b, a), t)); };
    var a = l(P[0], P[1]), b = l(P[1], P[2]), c = l(P[2], P[3]), d = l(a, b), e = l(b, c), f = l(d, e);
    return [[P[0], a, d, f], [f, e, c, P[3]]];
}
function arcLen(P, t0, t1) { var s = 0, n = 200, q = bez(P, t0); for (var i = 1; i <= n; i++) { var r = bez(P, t0 + (t1 - t0) * i / n); s += len(sub(r, q)); q = r; } return s; }
function isect(p, d, q, e) {  // line p + s d  with  q + u e
    var den = d[0] * e[1] - d[1] * e[0], s = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den;
    return add(p, mul(d, s));
}

// ---- node lists: {p, i, o} in cm; i / o = handles (null = corner without handle) ----
function N(p, i, o) { return { p: p, i: i || null, o: o || null }; }
function mir(n) { return { p: [-n.p[0], n.p[1]], i: n.o ? [-n.o[0], n.o[1]] : null, o: n.i ? [-n.i[0], n.i[1]] : null }; }
function symClosed(half) {  // half runs from a point on the axis round one side to another axis point
    var r = []; for (var i = half.length - 1; i >= 0; i--) r.push(mir(half[i]));
    var a = half.slice(), last = a.pop(), f = r.shift();
    a.push({ p: last.p, i: last.i, o: f.o });
    a = a.concat(r);
    var e = a.pop(); a[0].i = e.i;
    return a;
}
function symOpen(half) {  // half runs from its outer end to the axis
    var r = []; for (var i = half.length - 1; i >= 0; i--) r.push(mir(half[i]));
    var a = half.slice(), last = a.pop(), f = r.shift();
    a.push({ p: last.p, i: last.i, o: f.o });
    return a.concat(r);
}
function mirrorAll(nodes) { var r = []; for (var i = nodes.length - 1; i >= 0; i--) r.push(mir(nodes[i])); return r; }

// ---- Illustrator drawing ----
var doc, OX = 0, OY = 0;  // view origin in pt
function pt(p) { return [OX + p[0] * CM, OY - p[1] * CM]; }
function cmyk(c, m, y, k) { var x = new CMYKColor(); x.cyan = c; x.magenta = m; x.yellow = y; x.black = k; return x; }
var C = {
    body: cmyk(0, 0, 0, 4), panel: cmyk(0, 0, 0, 12), collar: cmyk(0, 0, 0, 25), inside: cmyk(0, 0, 0, 55),
    line: cmyk(0, 0, 0, 90), stitch: cmyk(0, 0, 0, 65), guide: cmyk(100, 0, 0, 0), dim: cmyk(0, 100, 0, 0),
    cut: cmyk(0, 0, 0, 100), bleed: cmyk(22, 0, 0, 0), bleedLine: cmyk(70, 0, 0, 0), white: cmyk(0, 0, 0, 0)
};
function draw(parent, nodes, closed, style) {
    var p = parent.pathItems.add();
    for (var i = 0; i < nodes.length; i++) {
        var q = p.pathPoints.add(), n = nodes[i];
        q.anchor = pt(n.p); q.leftDirection = pt(n.i || n.p); q.rightDirection = pt(n.o || n.p);
        q.pointType = PointType.CORNER;
    }
    p.closed = closed;
    styleIt(p, style);
    return p;
}
function styleIt(p, s) {
    p.filled = !!s.fill; if (s.fill) p.fillColor = s.fill;
    p.stroked = !!s.stroke;
    if (s.stroke) {
        p.strokeColor = s.stroke; p.strokeWidth = s.w || 1;
        p.strokeJoin = StrokeJoin.ROUNDENDJOIN; p.strokeCap = StrokeCap.ROUNDENDCAP;
        p.strokeDashes = s.dash || [];
    }
    if (s.name) p.name = s.name;
}
function line(parent, a, b, style) { return draw(parent, [N(a), N(b)], false, style); }
var FONT = null;
function text(parent, s, p, size, color, just) {
    var t = parent.textFrames.add();
    t.contents = s;
    t.textRange.characterAttributes.size = size;
    if (FONT) t.textRange.characterAttributes.textFont = FONT;
    t.textRange.characterAttributes.fillColor = color;
    for (var i = 0; i < t.paragraphs.length; i++) t.paragraphs[i].paragraphAttributes.justification = just || Justification.CENTER;
    var q = pt(p); t.position = [q[0], q[1]];
    // centre horizontally on p when centred
    if (!just || just == Justification.CENTER) { var g = t.geometricBounds; t.translate(q[0] - (g[0] + g[2]) / 2, 0); }
    return t;
}
function rectNodes(x0, y0, x1, y1) { return [N([x0, y0]), N([x1, y0]), N([x1, y1]), N([x0, y1])]; }
function guideRect(L, x0, y0, x1, y1, label, color, ly) {  // ly: label y (default centre)
    draw(L, rectNodes(x0, y0, x1, y1), true, { stroke: color, w: 2, dash: [10, 6] });
    text(L, label, [(x0 + x1) / 2, ly === undefined ? (y0 + y1) / 2 - 0.4 : ly], 26, color);
}
function layer(name, printable) {
    var L = doc.layers.add(); L.name = name; L.printable = printable !== false; return L;
}

// ---- jersey geometry ----
var D = Math.PI / 180;
var G = {};
(function () {
    G.HPS = [M.NW, 0];
    G.SP = [M.SH, M.SS];
    G.dir = [Math.cos(M.SA * D), Math.sin(M.SA * D)];
    G.nrm = [-Math.sin(M.SA * D), Math.cos(M.SA * D)];
    G.ST = add(G.SP, mul(G.dir, M.SL));
    G.SB = add(G.ST, mul(G.nrm, M.SO));
    G.UA = [M.UX, M.UY];
    // necklines (HPS -> centre): front seam (rib to body), front rib inner edge, back seam
    G.FN = [[M.NW, 0], [M.NW, 5.5], [5, M.FND], [0, M.FND]];
    G.FNI = [[M.NW - M.RIB * 0.95, 0.6], [M.NW - M.RIB * 0.95, 4.6], [3.9, M.FND - M.RIB], [0, M.FND - M.RIB]];
    G.BN = [[M.NW, 0], [7.4, M.BND], [3, M.BND], [0, M.BND]];
    // raglan neck points (front / back) and seams to the armpit
    G.tF = 0.3; G.tB = 0.28;
    G.RF = bez(G.FN, G.tF); G.RB = bez(G.BN, G.tB);
    // raglan seam R -> armpit as a cubic: straight upper part, scooped armhole at the bottom
    G.rag = function (R) { return [R, add(R, mul(sub(G.UA, R), 0.5)), add(G.UA, [-3.2, -0.8]), G.UA]; };
    G.PF = G.rag(G.RF); G.PB = G.rag(G.RB);
})();

// outline (silhouette) of one view; top = collar top edge
function outline(front) {
    var top = front ? 0.4 : 0;
    var h = [N([0, top], null, [3, top]), N([M.NW, 0], [6, top]), N(G.SP), N(G.ST), N(G.SB), N(G.UA),
             N([M.UX, M.LEN - 0.5], null, [17, M.LEN - 0.1]), N([0, M.LEN], [8, M.LEN])];
    return symClosed(h);
}
function sleevePanel(front, raglan) {  // right sleeve area (as drawn); mirrored for the left
    var nodes;
    if (raglan) {
        var P = front ? G.FN : G.BN, t = front ? G.tF : G.tB, s = split(P, t)[0];  // HPS -> R
        var Q = front ? G.PF : G.PB;
        nodes = [N(s[3], Q[1], s[2]), N(s[0], s[1]), N(G.SP), N(G.ST), N(G.SB), N(G.UA, null, Q[2])];
    } else {
        nodes = [N(G.SP), N(G.ST), N(G.SB), N(G.UA, [23.4, 21]), ];
        nodes[0].i = [22.4, 11];
    }
    return nodes;
}
function seam(front, raglan) {  // right seam line nodes (neck/shoulder -> armpit)
    if (raglan) { var Q = front ? G.PF : G.PB; return [N(Q[0], null, Q[1]), N(Q[3], Q[2])]; }
    return [N(G.SP, null, [22.4, 11]), N(G.UA, [23.4, 21])];
}
function offsetSeam(nodes, d) {  // shift a seam towards the body (left) by d cm
    var a = nodes[0].p, b = nodes[nodes.length - 1].p, v = sub(b, a), n = mul([v[1], -v[0]], 1 / len(v));
    if (n[0] > 0) n = mul(n, -1);
    var r = [];
    for (var i = 0; i < nodes.length; i++) {
        var k = nodes[i];
        r.push({ p: add(k.p, mul(n, d)), i: k.i ? add(k.i, mul(n, d)) : null, o: k.o ? add(k.o, mul(n, d)) : null });
    }
    return r;
}

function drawView(front, raglan, Lc, Ll, Ls) {
    // fills
    draw(Lc, outline(front), true, { fill: C.body, name: "Gövde" });
    var sp = sleevePanel(front, raglan);
    draw(Lc, sp, true, { fill: raglan ? C.panel : C.body, name: "Sağ kol" + (raglan ? " (raglan panel)" : "") });
    draw(Lc, mirrorAll(sp), true, { fill: raglan ? C.panel : C.body, name: "Sol kol" + (raglan ? " (raglan panel)" : "") });
    // collar
    if (front) {
        var outer = symClosed([N([0, 0.4], null, [3, 0.4]), N([M.NW, 0], [6, 0.4], G.FN[1]), N([0, M.FND], G.FN[2])]);
        var inner = symClosed([N([0, 2.3], null, [2.5, 2.3]), N(G.FNI[0], [5, 2.3], G.FNI[1]), N(G.FNI[3], G.FNI[2])]);
        var cp = Lc.compoundPathItems.add();
        draw(cp, outer, true, { fill: C.collar }); draw(cp, inner, true, { fill: C.collar });
        cp.name = "Yaka ribanası";
        draw(Lc, inner, true, { fill: C.inside, name: "İç (arka yaka içi)" });
        draw(Ll, outer, true, { stroke: C.line, w: 2.5 }); draw(Ll, inner, true, { stroke: C.line, w: 2.5 });
        draw(Ls, symOpen([N([M.NW + 0.45, 0.25], null, [M.NW + 0.45, 6]), N([0, M.FND + 0.5], [5.2, M.FND + 0.5])]), false,
            { stroke: C.stitch, w: 1.2, dash: [6, 4], name: "Yaka dikişi" });
    } else {
        var bo = symClosed([N([0, 0], null, [3, 0]), N([M.NW - 0.3, -0.25], [6.5, -0.05], [8.6, 1]), N([0, M.BND + 0.01], [3, M.BND])]);
        // band: top edge to back neck seam
        var band = symClosed([N([0, 0], null, [3, 0]), N([M.NW, 0], [6.5, 0], G.BN[1]), N([0, M.BND], G.BN[2])]);
        draw(Lc, band, true, { fill: C.collar, name: "Yaka ribanası" });
        draw(Ll, band, true, { stroke: C.line, w: 2.5 });
        draw(Ls, symOpen([N([M.NW + 0.3, 0.45], null, [7.6, M.BND + 0.5]), N([0, M.BND + 0.5], [3, M.BND + 0.5])]), false,
            { stroke: C.stitch, w: 1.2, dash: [6, 4], name: "Yaka dikişi" });
    }
    // outline and seams
    draw(Ll, outline(front), true, { stroke: C.line, w: 2.5, name: "Dış hat" });
    var s = seam(front, raglan);
    draw(Ll, s, false, { stroke: C.line, w: 1.8, name: raglan ? "Raglan dikişi" : "Kol takma dikişi" });
    draw(Ll, mirrorAll(s), false, { stroke: C.line, w: 1.8 });
    draw(Ls, offsetSeam(s, -0.6), false, { stroke: C.stitch, w: 1.2, dash: [6, 4] });
    draw(Ls, mirrorAll(offsetSeam(s, -0.6)), false, { stroke: C.stitch, w: 1.2, dash: [6, 4] });
    // hem and sleeve hem stitches
    draw(Ls, symOpen([N([M.UX, M.LEN - 0.5 - M.HEM], null, [17, M.LEN - 0.1 - M.HEM]), N([0, M.LEN - M.HEM], [8, M.LEN - M.HEM])]), false,
        { stroke: C.stitch, w: 1.2, dash: [6, 4], name: "Etek dikişi" });
    var a = sub(G.ST, mul(G.dir, M.SHEM)), b = isect(a, G.nrm, G.SB, sub(G.UA, G.SB));
    line(Ls, a, b, { stroke: C.stitch, w: 1.2, dash: [6, 4], name: "Kol ağzı dikişi" });
    line(Ls, [-a[0], a[1]], [-b[0], b[1]], { stroke: C.stitch, w: 1.2, dash: [6, 4] });
}

function sleeveGuide(L, mirrorX, label) {  // 8 x 5 cm sleeve sponsor area, rotated with the sleeve
    var c = add(add(G.SP, mul(G.dir, M.SL * 0.55)), mul(G.nrm, M.SO * 0.45));
    if (mirrorX) c = [-c[0], c[1]];
    var g = L.groupItems.add();
    draw(g, rectNodes(c[0] - 4, c[1] - 2.5, c[0] + 4, c[1] + 2.5), true, { stroke: C.guide, w: 2, dash: [10, 6] });
    g.rotate(mirrorX ? M.SA : -M.SA);
    text(L, label, [c[0], c[1] + 5.2], 22, C.guide);
}
function dimH(L, x0, x1, y, label, lx) {  // lx: label centre x (default: middle)
    line(L, [x0, y], [x1, y], { stroke: C.dim, w: 1.5 });
    line(L, [x0, y - 0.8], [x0, y + 0.8], { stroke: C.dim, w: 1.5 }); line(L, [x1, y - 0.8], [x1, y + 0.8], { stroke: C.dim, w: 1.5 });
    text(L, label, [lx === undefined ? (x0 + x1) / 2 : lx, y - 0.6], 26, C.dim);
}
function dimV(L, x, y0, y1, label) {
    line(L, [x, y0], [x, y1], { stroke: C.dim, w: 1.5 });
    line(L, [x - 0.8, y0], [x + 0.8, y0], { stroke: C.dim, w: 1.5 }); line(L, [x - 0.8, y1], [x + 0.8, y1], { stroke: C.dim, w: 1.5 });
    var t = text(L, label, [x - 1, (y0 + y1) / 2], 26, C.dim); t.rotate(90);
}

// print areas (shared by the flats and the pattern pieces; same coordinate frame).
// Sizes: TUSEMSPOR "Formada logo yerlesimi" typical values (chest sponsor 20x8, back under number 12x4,
// sleeve 8x5, under collar 5x3); positions kept 3+ cm clear of collar, raglan/side seams and hem.
function frontAreas(Lg, Ln) {
    guideRect(Lg, 3, 15, 13, 25, "Takım logosu\n(sol göğüs) 10 × 10", C.guide);
    guideRect(Lg, -10, 27, 10, 35, "Göğüs sponsoru 20 × 8 cm", C.guide);
    guideRect(Ln, -5, 38, 5, 48, "Ön numara\n10 cm", C.dim);
}
function backAreas(Lg, Ln) {
    guideRect(Lg, -2.5, M.BND + 1.5, 2.5, M.BND + 4.5, "Yaka altı 5 × 3", C.guide, M.BND + 6);
    guideRect(Ln, -12, 12, 12, 19, "Oyuncu adı  24 × 7 cm", C.dim);
    guideRect(Ln, -12, 21, 12, 46, "Numara\n25 cm yükseklik", C.dim);
    guideRect(Lg, -6, 48, 6, 52, "Sırt altı sponsoru 12 × 4", C.guide);
}

// ---- one file ----
function build(kind) {
    var raglan = kind == "SUB";
    doc = app.documents.add(DocumentColorSpace.CMYK, 1000, 1000);
    try { FONT = app.textFonts.getByName("ArialMT"); } catch (e) { FONT = null; }
    doc.layers[0].name = "Renk alanları";
    var Lc = doc.layers[0], Ll = layer("Çizgiler"), Ls = layer("Dikiş izleri");
    var Lg = layer("Baskı alanları (yazdırılmaz)", false), Ln = layer("Ad - Numara (yazdırılmaz)", false);
    var Ld = layer("Ölçüler (yazdırılmaz)", false), Li = layer("Bilgi (yazdırılmaz)", false);

    var GAP = 100;  // cm between view centres
    var views = [[true, 0], [false, GAP]];
    for (var v = 0; v < 2; v++) {
        var front = views[v][0]; OX = views[v][1] * CM; OY = 0;
        drawView(front, raglan, Lc, Ll, Ls);
        text(Li, front ? "ÖN" : "ARKA", [0, M.LEN + 6], 90, C.line);
        if (front) {
            frontAreas(Lg, Ln);
            sleeveGuide(Lg, false, "Kol sponsoru 8 × 5"); sleeveGuide(Lg, true, "Kol sponsoru 8 × 5");
            dimH(Ld, -M.UX, M.UX, M.UY + 2.5, "Göğüs " + 2 * M.UX + " cm", 18);
            dimH(Ld, -M.NW, M.NW, -3, "Yaka " + 2 * M.NW + " cm");
            dimV(Ld, -M.UX - 4, 0, M.LEN, "Boy " + M.LEN + " cm (omuz üstünden)");
        } else {
            backAreas(Lg, Ln);
            sleeveGuide(Lg, false, "Kol sponsoru 8 × 5"); sleeveGuide(Lg, true, "Kol sponsoru 8 × 5");
            dimH(Ld, -M.SH, M.SH, -3, "Omuz " + 2 * M.SH + " cm");
            var k = add(G.SP, mul(G.nrm, -1.5)), e = add(G.ST, mul(G.nrm, -1.5));
            line(Ld, k, e, { stroke: C.dim, w: 1.5 });
            var t = text(Ld, "Kol " + M.SL + " cm", add(mul(add(k, e), 0.5), mul(G.nrm, -0.8)), 26, C.dim); t.rotate(-M.SA);
        }
    }
    // info block under the views
    OX = 0; OY = 0;
    var info = (raglan ? "ALFA Robotics 8084 – Forma şablonu – SÜBLİMASYON\nRaglan kol, bisiklet yaka · M beden · ölçek 1:1 · ölçüler cm"
                       : "ALFA Robotics 8084 – Forma şablonu – HAZIR TİŞÖRT (DTF / serigrafi / nakış)\nTakma kol, bisiklet yaka · M beden · ölçek 1:1 · ölçüler cm") +
        "\nKatmanlar: Renk alanları (renkleri buradan değiştirin) · Çizgiler · Dikiş izleri · Baskı alanları / Ad - Numara / Ölçüler / Bilgi (yazdırılmaz)" +
        "\nBaskı alanları yaygın uygulama ölçüleridir (sponsor ölçüleri: TUSEMSPOR logo yerleşimi rehberi); baskıdan önce baskı firmasının tablosuyla karşılaştırın, her bedende kontrol edin." +
        (raglan ? "\nSüblimasyon: desen kesim kalıbının taşma çizgisine kadar uzatılır. Kalıp parçaları ikinci çalışma yüzeyindedir (referans; kesin kalıp baskı firmasından alınır)."
                : "\nHazır tişört: baskı yalnız baskı alanlarına yapılır; dikiş, yaka ve kol ağzına 2 cm'den yakın baskı yapılmaz.");
    text(Li, info, [-M.UX - 8, M.LEN + 14], 30, C.line, Justification.LEFT);

    // artboard 1 = everything drawn so far + margin
    var b = boundsOf(doc);
    var mg = 8 * CM;
    doc.artboards[0].artboardRect = [b[0] - mg, b[1] + mg, b[2] + mg, b[3] - mg];
    doc.artboards[0].name = "Ön - Arka teknik çizim";

    if (raglan) pattern(b);
    return doc;
}
function boundsOf(d) {
    var b = null;
    for (var i = 0; i < d.pageItems.length; i++) {
        var g = d.pageItems[i].visibleBounds;
        if (!b) b = g.slice(); else { b[0] = Math.min(b[0], g[0]); b[1] = Math.max(b[1], g[1]); b[2] = Math.max(b[2], g[2]); b[3] = Math.min(b[3], g[3]); }
    }
    return b;
}

// ---- sublimation cut pattern pieces (reference), second artboard below the flats ----
function offsetOf(item, cm) {  // Illustrator Offset Path (live effect, expanded)
    var d = item.duplicate();
    d.filled = false; d.stroked = true;
    d.applyEffect('<LiveEffect name="Adobe Offset Path"><Dict data="R mlim 4 R ofst ' + (cm * CM) + ' I jntp 2 "/></LiveEffect>');
    doc.selection = null; d.selected = true;
    app.executeMenuCommand("expandStyle");
    var r = doc.selection[0];
    doc.selection = null;
    // the expanded item may be a group with one path
    while (r && r.typename == "GroupItem" && r.pageItems.length == 1) { var c = r.pageItems[0]; c.move(r, ElementPlacement.PLACEBEFORE); r.remove(); r = c; }
    return r;
}
function piece(Lp, Lb, nodes, label, count, grain) {
    var net = draw(Lp, nodes, true, { stroke: C.cut, w: 1.5, dash: [8, 5], name: label + " – dikiş çizgisi" });
    var cut = offsetOf(net, 1); cut.zOrder(ZOrderMethod.SENDTOBACK); styleIt(cut, { fill: C.white, stroke: C.cut, w: 2.5, name: label + " – kesim çizgisi (+1 cm dikiş payı)" });
    var bl = offsetOf(net, 2.5); bl.move(Lb, ElementPlacement.PLACEATEND);
    styleIt(bl, { fill: C.bleed, stroke: C.bleedLine, w: 1, name: label + " – baskı taşması (+1,5 cm)" });
    var sf = offsetOf(net, -2); styleIt(sf, { stroke: C.dim, w: 1.2, dash: [3, 4], name: label + " – güvenli alan (-2 cm)" });
    var g = net.geometricBounds, cx = (g[0] + g[2]) / 2 / CM - OX / CM, cy = (OY - (g[1] + g[3]) / 2) / CM;
    if (!grain) { text(Lp, label + " · " + count, [cx, cy - 0.5], 34, C.cut); return; }
    // label and grain line (düz boy) in the lower part of the piece, clear of the print areas
    var h = (g[1] - g[3]) / CM, ly = cy + h * 0.28, ax = cx + 8;
    text(Lp, label + "\n" + count, [cx, ly - 1], 40, C.cut);
    line(Lp, [ax, ly - 6], [ax, ly + 4], { stroke: C.cut, w: 2 });
    draw(Lp, [N([ax, ly - 6]), N([ax - 0.8, ly - 4.5]), N([ax + 0.8, ly - 4.5])], true, { fill: C.cut });
    draw(Lp, [N([ax, ly + 4]), N([ax - 0.8, ly + 2.5]), N([ax + 0.8, ly + 2.5])], true, { fill: C.cut });
}
function pattern(b1) {
    var Lb = layer("Kalıp – baskı taşması"), Lp = layer("Kalıp – çizgiler");
    Lp.zOrder(ZOrderMethod.SENDTOBACK); Lb.zOrder(ZOrderMethod.SENDTOBACK);  // guide layers stay above the white pieces
    var top = (b1[3] / CM) * -1 + 30;  // cm below the first artboard
    // front piece: CF neck -> R -> armpit -> side -> hem
    var fr = split(G.FN, G.tF)[1];  // R -> CF
    var front = symClosed([N([0, M.FND], null, fr[2]), N(G.RF, fr[1], G.PF[1]), N(G.UA, G.PF[2]), N([M.UX, M.LEN - 0.5], null, [17, M.LEN - 0.1]), N([0, M.LEN], [8, M.LEN])]);
    var br = split(G.BN, G.tB)[1];
    var back = symClosed([N([0, M.BND], null, br[2]), N(G.RB, br[1], G.PB[1]), N(G.UA, G.PB[2]), N([M.UX, M.LEN - 0.5], null, [17, M.LEN - 0.1]), N([0, M.LEN], [8, M.LEN])]);
    // raglan sleeve: neck edge = front + back neck parts, raglan seams equal to the body seams
    var a = arcLen(G.FN, 0, G.tF), bb = arcLen(G.BN, 0, G.tB);
    var Lf = arcLen(G.PF, 0, 1), Lbk = arcLen(G.PB, 0, 1), w = M.BICEP;
    // sleeve raglan seam: neck point -> underarm point, mirror of the body armhole scoop; underarm height solved so lengths match
    function sSeam(n0, sx, L) {
        var lo = 2, hi = 45, P;
        for (var k = 0; k < 40; k++) {
            var y = (lo + hi) / 2, U = [sx * w, y];
            P = [n0, add(n0, mul(sub(U, n0), 0.5)), add(U, [-sx * 3.2, -0.8]), U];
            if (arcLen(P, 0, 1) > L) hi = y; else lo = y;
        }
        return P;
    }
    var Nf = [-a, 0.6], Nb = [bb, 0.6], Sf = sSeam(Nf, -1, Lf), Sb = sSeam(Nb, 1, Lbk);
    var SLC = len(sub(G.SP, G.HPS)) + M.SL;
    var sleeve = [N(Nf, Sf[1]), N([0, 0], [-a / 2, 0], [bb / 2, 0]), N(Nb, null, Sb[1]), N(Sb[3], Sb[2]),
                  N([M.SO, SLC]), N([-M.SO, SLC]), N(Sf[3], null, Sf[2])];
    var neck = 2 * arcLen(G.FN, 0, 1) + 2 * arcLen(G.BN, 0, 1), ribL = neck * M.RIBK;
    LOG.push("kalıp: raglan dikişi ön " + Lf.toFixed(2) + " / arka " + Lbk.toFixed(2) + " cm, kol boyu (orta) " + SLC.toFixed(2) +
        " cm, yaka dikişi " + neck.toFixed(2) + " cm, ribana " + ribL.toFixed(2) + " cm");

    // notches (çentik): matching points across seams; single = front, double = back
    function tAt(P, d) { var s = 0, q = bez(P, 0); for (var i = 1; i <= 400; i++) { var r = bez(P, i / 400); s += len(sub(r, q)); q = r; if (s >= d) return i / 400; } return 1; }
    function notch(P, d, mx, dbl) {
        var t = tAt(P, d), q = bez(P, t), tg = sub(bez(P, Math.min(t + 0.01, 1)), bez(P, Math.max(t - 0.01, 0)));
        tg = mul(tg, 1 / len(tg)); var n = [tg[1], -tg[0]];
        var offs = dbl ? [-0.35, 0.35] : [0];
        for (var k = 0; k < offs.length; k++) {
            var c = add(q, mul(tg, offs[k])), a = add(c, mul(n, -1.2)), b = add(c, mul(n, 1.2));
            if (mx) { a = [-a[0], a[1]]; b = [-b[0], b[1]]; }
            line(Lp, a, b, { stroke: C.cut, w: 2, name: "Çentik" });
        }
    }
    var NR = 12, SIDE = [[M.UX, M.UY], [M.UX, M.UY], [M.UX, M.UY + 40], [M.UX, M.UY + 40]];
    var Lg = doc.layers.getByName("Baskı alanları (yazdırılmaz)"), Ln = doc.layers.getByName("Ad - Numara (yazdırılmaz)");
    OY = -top * CM;
    OX = 0;          piece(Lp, Lb, front, "ÖN", "1 adet", true);
    notch(G.PF, NR, false, false); notch(G.PF, NR, true, false); notch(SIDE, 20, false, false); notch(SIDE, 20, true, false);
    frontAreas(Lg, Ln);
    OX = 70 * CM;    piece(Lp, Lb, back, "ARKA", "1 adet", true);
    notch(G.PB, NR, false, true); notch(G.PB, NR, true, true); notch(SIDE, 20, false, true); notch(SIDE, 20, true, true);
    backAreas(Lg, Ln);
    var sx = [135, 180];
    for (var q = 0; q < 2; q++) {
        var mx = q == 1;
        OX = sx[q] * CM; piece(Lp, Lb, mx ? mirrorAll(sleeve) : sleeve, mx ? "SOL KOL" : "SAĞ KOL", "1 adet", true);
        notch(Sf, NR, mx, false); notch(Sb, NR, mx, true);
        var cy = SLC * 0.62, f = bez(Sf, 0.5), b2 = bez(Sb, 0.5);
        guideRect(Lg, -4, cy - 2.5, 4, cy + 2.5, "Kol sponsoru 8 × 5", C.guide);
        text(Lp, "ön", [(mx ? -1 : 1) * (f[0] + 3.5), f[1]], 30, C.cut);
        text(Lp, "arka", [(mx ? -1 : 1) * (b2[0] - 4), b2[1]], 30, C.cut);
        text(Lp, "omuz", [0, 2.5], 30, C.cut);
    }
    OX = 135 * CM; OY = -(top + 48) * CM;
    piece(Lp, Lb, rectNodes(-ribL / 2 + 22.5, 0, ribL / 2 + 22.5, 2 * M.RIB), "YAKA RİBANASI (2 kat)", "1 adet", false);
    OX = 0; OY = -top * CM;
    var Li = doc.layers.getByName("Bilgi (yazdırılmaz)");
    text(Li, "KESİM KALIBI (referans, M beden, 1:1) · kesikli = dikiş çizgisi · kalın = kesim çizgisi (+1 cm dikiş payı) · mavi bant = baskı taşması (+1,5 cm; desen buraya kadar uzatılır) · pembe noktalı = güvenli alan (dikişe 2 cm; logo, yazı, numara içinde kalır)\n" +
        "Çentikler: tek = ön, çift = arka dikiş; desen çizgileri dikişte bu noktalarda hizalanır. Sağ ve sol kol ayrı parçadır, her biri ayrı kontrol edilir (ön/arka kenar yazılı).\n" +
        "Dikiş payı, güvenli alan ve kalıp modele, bedene ve üretim sistemine göre değişir: kesin değerler baskı firmasından alınır. Yerleşim her bedende ayrıca kontrol edilir.", [-30, -8], 34, C.line, Justification.LEFT);
    // second artboard round the pattern
    var b = null;
    var items = [Lp, Lb];
    for (var l = 0; l < items.length; l++) for (var i = 0; i < items[l].pageItems.length; i++) {
        var g = items[l].pageItems[i].visibleBounds;
        if (!b) b = g.slice(); else { b[0] = Math.min(b[0], g[0]); b[1] = Math.max(b[1], g[1]); b[2] = Math.max(b[2], g[2]); b[3] = Math.min(b[3], g[3]); }
    }
    var mg = 8 * CM;
    var ab = doc.artboards.add([b[0] - mg, b[1] + 14 * CM, b[2] + mg, b[3] - mg]);
    ab.name = "Kesim kalıbı (referans)";
}

function save(d, base) {
    var o = new IllustratorSaveOptions(); o.pdfCompatible = true; d.saveAs(new File(base + ".ai"), o);
    // PDF and SVG with the guides (template preview): make guide layers printable for the export only
    var np = [];
    for (var i = 0; i < d.layers.length; i++) if (!d.layers[i].printable) { np.push(d.layers[i]); d.layers[i].printable = true; }
    var p = new PDFSaveOptions(); p.compatibility = PDFCompatibility.ACROBAT7; p.preserveEditability = false;
    d.saveAs(new File(base + " (kilavuzlu).pdf"), p);
    for (var i = 0; i < np.length; i++) np[i].printable = false;
    var s = new ExportOptionsSVG(); s.fontType = SVGFontType.OUTLINEFONT; s.coordinatePrecision = 3;
    s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; s.documentEncoding = SVGDocumentEncoding.UTF8;
    s.saveMultipleArtboards = true; s.artboardRange = "";
    d.exportFile(new File(base + ".svg"), ExportType.SVG, s);
    d.close(SaveOptions.DONOTSAVECHANGES);
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    var f = new Folder(OUT); if (!f.exists) f.create();
    save(build("SUB"), OUT + "ALFA Forma Sablonu - Sublimasyon (raglan, M)");
    save(build("TEE"), OUT + "ALFA Forma Sablonu - Hazir Tisort (takma kol, M)");
    LOG.push("OK");
} catch (e) { LOG.push("HATA: " + e.message + " (satir " + e.line + ")"); }
var fo = new File(Folder.temp + "/sablon_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
