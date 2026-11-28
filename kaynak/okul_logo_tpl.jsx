// Template for okul_logo.jsx (written by okul_logo.py, which puts the computed geometry at the DATA line).
// Ümraniye Atatürk MTAL badge, drawn from scratch: CMYK, fills only, text as Myriad Pro outlines.
//@@DATA@@
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/Umraniye Ataturk MTAL/Umraniye Ataturk MTAL logo";
var AB_NAME = "Ümraniye Atatürk MTAL Logosu";
var LOG = [INFO];
function dot(u, v) { return u[0] * v[0] + u[1] * v[1]; }

function scan(d) {
    var e = { open: 0, few: 0, dup: 0, colinear: 0, stroked: 0, hidden: 0, extra: 0, tiny: 0 }, cols = {};
    for (var i = 0; i < d.pathItems.length; i++) {
        var it = d.pathItems[i], pp = it.pathPoints, n = pp.length;
        if (!it.closed) e.open++;
        if (n < 3) e.few++;
        if (it.stroked) e.stroked++;
        if (it.hidden || it.locked) e.hidden++;
        if (Math.abs(it.area) < 0.5) e.tiny++;
        var cn = "?"; try { cn = it.fillColor.typename == "SpotColor" ? it.fillColor.spot.name : it.fillColor.typename; } catch (e2) { cn = "okunamadi"; }
        cols[cn] = (cols[cn] || 0) + 1;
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
    var cs = []; for (var c in cols) cs.push(c + " " + cols[c]);
    LOG.push("kaydedilen .ai yeniden acildi: " + d.pathItems.length + " yol, " + d.compoundPathItems.length + " bilesik yol, renkler: " + cs.join(", ") +
        "; katman " + d.layers.length + ", renk " + (d.documentColorSpace == DocumentColorSpace.CMYK ? "CMYK" : "RGB") + ", sayfa " + d.width + " x " + d.height);
    var sn = []; for (var i = 0; i < d.swatches.length; i++) sn.push(d.swatches[i].name);
    LOG.push("renk ornekleri (" + d.swatches.length + "): " + sn.join(", ") + "; sembol " + d.symbols.length + ", grafik stil " + d.graphicStyles.length);
    LOG.push("hata taramasi: acik yol " + e.open + ", 3ten az noktali yol " + e.few + ", ust uste nokta " + e.dup + ", gereksiz nokta " +
        e.colinear + ", 0.5 pt2 alti yol " + e.tiny + ", konturlu yol " + e.stroked + ", gizli/kilitli " + e.hidden + ", fazladan nesne " + e.extra +
        ", raster " + d.rasterItems.length + ", metin " + d.textFrames.length);
    var b = d.pageItems.length ? d.layers[0].pageItems[0].geometricBounds : null;
    d.close(SaveOptions.DONOTSAVECHANGES);
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
var doc;
try {
    doc = app.documents.add(DocumentColorSpace.CMYK, G, G);
    doc.artboards[0].name = AB_NAME;
    for (var i = doc.swatchGroups.length - 1; i > 0; i--) { try { doc.swatchGroups[i].remove(); } catch (e) {} }
    for (var i = doc.swatches.length - 1; i >= 0; i--) {
        var w = doc.swatches[i], keep = false;
        try { var t = w.color.typename; keep = t == "NoColor" || (t == "SpotColor" && w.color.spot.colorType == ColorModel.REGISTRATION); } catch (e) {}
        if (!keep) { try { w.remove(); } catch (e) {} }
    }
    for (var i = doc.spots.length - 1; i >= 0; i--) { try { if (doc.spots[i].colorType != ColorModel.REGISTRATION) doc.spots[i].remove(); } catch (e) {} }
    for (var i = doc.gradients.length - 1; i >= 0; i--) { try { doc.gradients[i].remove(); } catch (e) {} }
    for (var i = doc.symbols.length - 1; i >= 0; i--) { try { doc.symbols[i].remove(); } catch (e) {} }
    for (var i = doc.graphicStyles.length - 1; i > 0; i--) { try { doc.graphicStyles[i].remove(); } catch (e) {} }

    function swatch(name, c, m, y, k) {
        var x = new CMYKColor(); x.cyan = c; x.magenta = m; x.yellow = y; x.black = k;
        var sp = doc.spots.add(); sp.name = name; sp.colorType = ColorModel.PROCESS; sp.color = x;
        var sc = new SpotColor(); sc.spot = sp; sc.tint = 100; return sc;
    }
    // colours of the 2024 forma copy (28.2/70.6/60/16.9, 9/31.4/76.1/1.6), rounded; blue = ALFA logo light blue (user 2026-11-28)
    var BRICK = swatch("Okul Kiremit", 28, 71, 60, 17), BLUE = swatch("ALFA Açık Mavi", 58, 4, 1, 0);
    var ORANGE = swatch("Okul Turuncu Kenar", 9, 31, 76, 2), BLACK = swatch("Okul Siyah", 0, 0, 0, 100);
    var WHITE = swatch("Beyaz", 0, 0, 0, 0);

    var ab = doc.artboards[0].artboardRect, CX = (ab[0] + ab[2]) / 2, CY = (ab[1] + ab[3]) / 2;
    function pt(p) { return [CX + p[0], CY + p[1]]; }
    function fillIt(p, col) { p.filled = true; p.fillColor = col; p.stroked = false; }
    function poly(parent, pts, col, name) {
        var p = parent.pathItems.add(), a = [];
        for (var i = 0; i < pts.length; i++) a.push(pt(pts[i]));
        p.setEntirePath(a); p.closed = true; fillIt(p, col); if (name) p.name = name; return p;
    }
    function circle(parent, r, col, name) {
        var p = parent.pathItems.ellipse(CY + r, CX - r, 2 * r, 2 * r); fillIt(p, col); p.name = name; return p;
    }
    // a contour is [[anchor, in-handle|null, out-handle|null], ...] in design coordinates
    function contour(parent, ct, col) {
        var p = parent.pathItems.add(), a = [];
        for (var i = 0; i < ct.length; i++) a.push(pt(ct[i][0]));
        p.setEntirePath(a); p.closed = true;
        for (var i = 0; i < ct.length; i++) {
            var q = p.pathPoints[i], A = pt(ct[i][0]);
            var L = ct[i][1] ? pt(ct[i][1]) : A, R = ct[i][2] ? pt(ct[i][2]) : A;
            q.leftDirection = L; q.rightDirection = R;
            var u = [A[0] - L[0], A[1] - L[1]], v = [R[0] - A[0], R[1] - A[1]];
            var smooth = ct[i][1] && ct[i][2] && Math.abs(u[0] * v[1] - u[1] * v[0]) < 1e-3 * Math.sqrt(dot(u, u) * dot(v, v)) && dot(u, v) > 0;
            q.pointType = smooth ? PointType.SMOOTH : PointType.CORNER;
        }
        fillIt(p, col); return p;
    }
    function glyphs(parent, list, col) {
        for (var g = 0; g < list.length; g++) {
            if (list[g].length == 1) { contour(parent, list[g][0], col); continue; }
            var cp = parent.compoundPathItems.add();
            for (var c = 0; c < list[g].length; c++) contour(cp, list[g][c], col).evenodd = true;
        }
    }

    var L = doc.layers[0]; L.name = "Okul Logosu";
    // background: light-blue disc, white disc, thin brick ring (as a filled ring)
    var gb = L.groupItems.add(); gb.name = "Zemin";
    circle(gb, R_OUT, BLUE, "Açık mavi daire");
    circle(gb, R_WHITE, WHITE, "Beyaz iç daire");
    var ring = gb.compoundPathItems.add(); ring.name = "İnce kiremit halka";
    circle(ring, R_LINE + LINE_W / 2, BRICK, "dış").evenodd = true;
    circle(ring, R_LINE - LINE_W / 2, BRICK, "iç").evenodd = true;

    // mark: per strand an orange quad (edge) under a brick quad, in z-order (c over a, a over e); at a joint the
    // lower strand runs on under the upper one, so there are no butt seams
    var gm = L.groupItems.add(); gm.name = "Amblem";
    for (var i = 0; i < MARK.length; i++) poly(gm, MARK[i][2], MARK[i][0] == "orange" ? ORANGE : BRICK, (MARK[i][0] == "orange" ? "kenar " : "şerit ") + MARK[i][1].replace("/", " üstte, altta "));

    var gt = L.groupItems.add(); gt.name = "Okul adı";
    glyphs(gt, TOP, BLACK);
    var gi = L.groupItems.add(); gi.name = "İSTANBUL";
    glyphs(gi, BOTTOM, BLACK);
    var gy = L.groupItems.add(); gy.name = "1994";
    glyphs(gy, YEAR, BRICK);

    var bb = L.visibleBounds;
    LOG.push("logo sinirlari: " + gb.geometricBounds.join(", ") + " | artboard " + ab.join(", "));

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
} catch (e) {
    LOG.push("HATA: " + e.message + " (satir " + e.line + ")");
    try { if (doc && doc.artboards[0].name == AB_NAME) doc.close(SaveOptions.DONOTSAVECHANGES); } catch (e2) {}
}
var fo = new File(Folder.temp + "/okul_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
