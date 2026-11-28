// Full-colour (official colour) vector versions of two sponsor logos for the light area on the jersey back.
// Sources are opened read-only and closed without saving.
//  1. Istanbul Ticaret Borsasi: no official colour vector is available; the 2026 jersey vector (white + light blue) is
//     recoloured to the colours of the official raster logo (istib logo-yatay.pdf, sampled): title, symbol and "1924"
//     dark grey, subtitle light grey, flag light blue. CMYK values are estimates from RGB and must be confirmed.
//  2. Umraniye Belediyesi: the horizontal colour logo (corporate identity guide 1.2, page 5), its own colours, without
//     the construction grid.
var LOGOS = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/";
var LOG = [];
app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
function cmyk(c, m, y, k) { var o = new CMYKColor(); o.cyan = c; o.magenta = m; o.yellow = y; o.black = k; return o; }
function fillAll(it, col) { var ps = it.typename == "CompoundPathItem" ? it.pathItems : [it]; for (var k = 0; k < ps.length; k++) { ps[k].filled = true; ps[k].fillColor = col; ps[k].stroked = false; } }
function firstFill(it) { var p = it.typename == "CompoundPathItem" ? it.pathItems[0] : it; return p.filled ? p.fillColor : null; }
function topItems(doc) {
    var a = [];
    for (var i = 0; i < doc.compoundPathItems.length; i++) if (doc.compoundPathItems[i].pathItems.length) a.push(doc.compoundPathItems[i]);
    for (var i = 0; i < doc.pathItems.length; i++) { var p = doc.pathItems[i]; if (p.parent.typename != "CompoundPathItem" && !p.clipping && p.filled) a.push(p); }
    return a;
}
function lightness(c) {   // 0 dark .. 1 light, any colour model
    if (!c) return -1;
    if (c.typename == "CMYKColor") return 1 - Math.min(100, Math.max(c.cyan, c.magenta, c.yellow) * 0.5 + c.black) / 100;
    if (c.typename == "RGBColor") return (c.red + c.green + c.blue) / 765;
    if (c.typename == "GrayColor") return 1 - c.gray / 100;
    if (c.typename == "SpotColor") return lightness(c.spot.color);
    return -1;
}
function save(d, g, base) {
    var b = g.geometricBounds, m = Math.max(b[2] - b[0], b[1] - b[3]) * 0.1;
    d.artboards[0].artboardRect = [b[0] - m, b[1] + m, b[2] + m, b[3] - m];
    var o = new IllustratorSaveOptions(); o.pdfCompatible = true; d.saveAs(new File(base + ".ai"), o);
    var s = new ExportOptionsSVG(); s.coordinatePrecision = 3; s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; s.documentEncoding = SVGDocumentEncoding.UTF8;
    d.exportFile(new File(base + ".svg"), ExportType.SVG, s);
    var po = new PDFSaveOptions(); po.compatibility = PDFCompatibility.ACROBAT7; po.preserveEditability = false; d.saveAs(new File(base + ".pdf"), po);
    LOG.push(base.split("/").pop() + ": " + (b[2] - b[0]).toFixed(2) + " x " + (b[1] - b[3]).toFixed(2) + " pt, yol " + d.pathItems.length + ", raster " + d.rasterItems.length);
}
function closeAll(d, src) { try { if (d) d.close(SaveOptions.DONOTSAVECHANGES); } catch (e) {} try { if (src) src.close(SaveOptions.DONOTSAVECHANGES); } catch (e) {} }
var DARK = cmyk(0, 0, 0, 90), GREY = cmyk(0, 2, 2, 35), BLUE = cmyk(40, 20, 0, 0);
// 1. ITB
var src = null, d = null;
try {
    src = app.open(new File(LOGOS + "Istanbul Ticaret Borsasi/Istanbul Ticaret Borsasi (2026 formasindan).ai"));
    var items = topItems(src);
    d = app.documents.add(DocumentColorSpace.CMYK, 100, 100); src.activate(); d.activate();
    var g = d.layers[0].groupItems.add(); g.name = "Istanbul Ticaret Borsasi renkli";
    var hiY = -1e9, loY = 1e9;
    for (var i = 0; i < items.length; i++) { var b = items[i].geometricBounds; hiY = Math.max(hiY, b[1]); loY = Math.min(loY, b[3]); }
    var sub = null, nD = 0, nB = 0;
    for (var i = 0; i < items.length; i++) {
        var c = items[i].duplicate(d.layers[0], ElementPlacement.PLACEATEND); c.move(g, ElementPlacement.PLACEATEND);
        var b = items[i].geometricBounds, light = lightness(firstFill(c)) > 0.97;   // source bounds (the copy may sit elsewhere)
        if (!light) { fillAll(c, BLUE); nB++; }
        else if (c.typename == "CompoundPathItem" && b[1] - loY < (hiY - loY) * 0.25 && b[1] - b[3] < (hiY - loY) * 0.3) sub = c;   // subtitle line (lowest, thin)
        else { fillAll(c, DARK); nD++; }
    }
    if (!sub) throw new Error("alt satir bulunamadi");
    // subtitle grey, "1924" (the sub-paths after the widest gap in its last third) dark
    var ps = [], sb = sub.geometricBounds;
    for (var k = 0; k < sub.pathItems.length; k++) ps.push(sub.pathItems[k]);
    ps.sort(function (a, b) { return a.geometricBounds[0] - b.geometricBounds[0]; });
    var gapX = null, best = 0, reach = -1e9;
    for (var k = 0; k < ps.length; k++) {
        var x0 = ps[k].geometricBounds[0];
        if (k && x0 > sb[0] + (sb[2] - sb[0]) * 0.66 && x0 - reach > best) { best = x0 - reach; gapX = x0; }
        reach = Math.max(reach, ps[k].geometricBounds[2]);
    }
    fillAll(sub, GREY);
    var yr = sub.duplicate(g, ElementPlacement.PLACEATEND);   // same document: plain duplicate works
    for (var k = sub.pathItems.length - 1; k >= 0; k--) if (sub.pathItems[k].geometricBounds[0] >= gapX - 0.01) sub.pathItems[k].remove();
    for (var k = yr.pathItems.length - 1; k >= 0; k--) if (yr.pathItems[k].geometricBounds[0] < gapX - 0.01) yr.pathItems[k].remove();
    fillAll(yr, DARK);
    LOG.push("itb: koyu " + nD + ", mavi " + nB + ", alt satir " + (sb[2] - sb[0]).toFixed(1) + " pt, '1924' x>=" + gapX.toFixed(2) + " (bosluk " + best.toFixed(2) + "), 1924 parca " + yr.pathItems.length);
    save(d, g, LOGOS + "Istanbul Ticaret Borsasi/Istanbul Ticaret Borsasi - renkli (2026 vektoru, resmi raster renkleri)");
} catch (e) { LOG.push("HATA itb: " + e.message + " (satir " + e.line + ")"); }
closeAll(d, src);
// 2. Umraniye 1.2
src = null; d = null;
try {
    app.preferences.PDFFileOptions.pageToOpen = 5;
    src = app.open(new File(LOGOS + "Umraniye Belediyesi/Umraniye Belediyesi Kurumsal Kimlik Kilavuzu (umraniye.bel.tr).pdf"));
    var H = src.artboards[0].artboardRect[1], BOX = [100, H - 280, 655, H - 530];   // logo area (y from top 280-530; red mark 104.5-243.5, text 281-649); grid labels and page text lie outside
    var items = topItems(src), picks = [];
    for (var i = 0; i < items.length; i++) {
        var b = items[i].geometricBounds, L = lightness(firstFill(items[i]));
        if (L >= 0 && L < 0.6 && b[0] > BOX[0] && b[2] < BOX[2] && b[1] < BOX[1] && b[3] > BOX[3]) picks.push(items[i]);   // red + dark text only (grid lines are light)
    }
    d = app.documents.add(DocumentColorSpace.CMYK, 100, 100); src.activate(); d.activate();
    var g = d.layers[0].groupItems.add(); g.name = "Umraniye Belediyesi yatay renkli (1.2)";
    for (var i = 0; i < picks.length; i++) picks[i].duplicate(d.layers[0], ElementPlacement.PLACEATEND).move(g, ElementPlacement.PLACEATEND);
    LOG.push("umraniye: secilen " + picks.length);
    save(d, g, LOGOS + "Umraniye Belediyesi/Umraniye Belediyesi - yatay renkli (kurumsal kimlik kilavuzu 1.2)");
} catch (e) { LOG.push("HATA umraniye: " + e.message + " (satir " + e.line + ")"); }
app.preferences.PDFFileOptions.pageToOpen = 1;
closeAll(d, src);
LOG.push("bitti");
var f = new File(Folder.temp + "/renkli_log.txt"); f.encoding = "UTF-8"; f.open("w"); f.write(LOG.join("\n")); f.close();
