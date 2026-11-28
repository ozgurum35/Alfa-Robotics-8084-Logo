// ALFA 8084 forma v12: the new template (forma_sablon.jsx output) with the front logos: Ümraniye Atatürk MTAL
// badge (okul_logo.jsx), Turkish flag in a circle (bayrak_geo.jsx), ALFA Yazı Logo v11.1 single-colour white.
// Positions are in the template's drawing coordinates (front axis x = 0, shoulder top y = -90.75); the template
// centres its drawing on the page, so the offset is read from the "Ön gövde" path.
#include "D:/CLAUDE/Alfa Logo/kaynak/bayrak_geo.jsx"
var SABLON = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu.ai";
var OKUL = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/Umraniye Ataturk MTAL/Umraniye Ataturk MTAL logo.ai";
var YAZI = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/v11.1 surum ailesi/Yazi Logo/Tek renk beyaz/ALFA 8084 - Yazi Logo v11.1 - Tek renk beyaz - Baski CMYK.pdf";
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/ALFA 8084 - Forma v12";
// user 2026-11-28: badge / flag (2024 diameter G) centred on the 2nd square column, 3rd row (school on the wearer's
// right, flag on the left); wordmark 138.6 pt wide = outer edges of badge and flag, top edge kept at the 2024 -208.16
var POS = { G: 39.95, dx: 49.34, cy: -177.55, wmW: 138.6, wmCY: -243.688 };
var LOG = [];

function bnd(it) { return it.geometricBounds; }
function unclip(g) {  // remove artboard clip masks that a PDF brings along
    for (var i = g.groupItems.length - 1; i >= 0; i--) unclip(g.groupItems[i]);
    if (g.clipped) {
        var masks = [];
        for (var i = 0; i < g.pageItems.length; i++) {
            var it = g.pageItems[i];
            if (it.parent == g && ((it.typename == "PathItem" && it.clipping) || (it.typename == "CompoundPathItem" && it.pathItems.length && it.pathItems[0].clipping))) masks.push(it);
        }
        g.clipped = false;
        for (var i = 0; i < masks.length; i++) masks[i].remove();
    }
}
function importLogo(file, dest) {
    var src = app.open(new File(file));
    var grp = src.layers[0].groupItems.add();
    for (var l = src.layers.length - 1; l >= 0; l--) {
        var L = src.layers[l]; L.locked = false; L.visible = true;
        for (var i = L.pageItems.length - 1; i >= 0; i--) if (L.pageItems[i] != grp && L.pageItems[i].parent == L) L.pageItems[i].move(grp, ElementPlacement.PLACEATBEGINNING);
    }
    unclip(grp);
    for (var i = src.pathItems.length - 1; i >= 0; i--) { var p = src.pathItems[i]; if (!p.filled && !p.stroked && !p.clipping) p.remove(); }
    var out = grp.duplicate(dest, ElementPlacement.PLACEATEND);
    src.close(SaveOptions.DONOTSAVECHANGES);
    return out;
}
function fit(it, w, h, cx, cy) {  // uniform scale to width w (or height h) and centre on (cx, cy)
    var g = bnd(it), s = w ? w / (g[2] - g[0]) : h / (g[1] - g[3]);
    it.resize(s * 100, s * 100, true, true, true, true, s * 100, Transformation.CENTER);
    g = bnd(it);
    it.translate(cx - (g[0] + g[2]) / 2, cy - (g[1] + g[3]) / 2);
    return s;
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
var doc;
try {
    doc = app.open(new File(SABLON));
    var body = doc.layers.getByName("Gövde").pathItems.getByName("Ön gövde").geometricBounds;
    var AF = (body[0] + body[2]) / 2, DY = body[1] - (-90.75);   // front axis; drawing y -> document y
    var L = doc.layers.add(); L.name = "Logolar";
    var okul = importLogo(OKUL, L); okul.name = "Ümraniye Atatürk MTAL logosu";
    fit(okul, POS.G, 0, AF - POS.dx, POS.cy + DY);
    var red = doc.spots.add(); red.name = "Türk Bayrağı Kırmızısı"; red.colorType = ColorModel.PROCESS;
    var rc = new CMYKColor(); rc.cyan = 0; rc.magenta = 99; rc.yellow = 96; rc.black = 0; red.color = rc;
    var sc = new SpotColor(); sc.spot = red; sc.tint = 100;
    var wh = new CMYKColor(); wh.cyan = wh.magenta = wh.yellow = wh.black = 0;
    var fl = turkFlag(L, AF + POS.dx, POS.cy + DY, POS.G, sc, wh, true); fl.name = "Türk bayrağı (daire)";
    var wm = importLogo(YAZI, L); wm.name = "ALFA 8084 Yazı Logo v11.1 (tek renk beyaz)";
    fit(wm, POS.wmW, 0, AF, POS.wmCY + DY);
 LOG.push("on eksen " + AF.toFixed(3) + ", dikey kayma " + DY.toFixed(3));
    LOG.push("okul " + bnd(okul).join(", ") + " | bayrak " + bnd(fl).join(", ") + " | yazi " + bnd(wm).join(", "));
    doc.artboards[0].name = "ALFA 8084 Forma v12";
    var o = new IllustratorSaveOptions(); o.pdfCompatible = true;
    doc.saveAs(new File(OUT + ".ai"), o);
    var p = new PDFSaveOptions(); p.compatibility = PDFCompatibility.ACROBAT7; p.preserveEditability = false;
    doc.saveAs(new File(OUT + ".pdf"), p);
    var s = new ExportOptionsSVG(); s.coordinatePrecision = 3; s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES;
    s.documentEncoding = SVGDocumentEncoding.UTF8;
    doc.exportFile(new File(OUT + ".svg"), ExportType.SVG, s);
    doc.close(SaveOptions.DONOTSAVECHANGES);
    LOG.push("OK");
} catch (e) {
    LOG.push("HATA: " + e.message + " (satir " + e.line + ")");
    try { if (doc) doc.close(SaveOptions.DONOTSAVECHANGES); } catch (e2) {}
}
var fo = new File(Folder.temp + "/forma12_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
