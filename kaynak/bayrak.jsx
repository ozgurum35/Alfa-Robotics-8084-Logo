// Turkish flag files (rectangle 3:2 and round badge) in every format, into Logolar/Turk Bayragi/:
// .ai / .pdf / .svg in RGB (#E30A17, white), "Baski CMYK" .pdf / .eps in CMYK (0/99/96/0, white). PNGs: bayrak_png.py.
#include "D:/CLAUDE/Alfa Logo/kaynak/bayrak_geo.jsx"
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/Turk Bayragi/";
var G = 400, LOG = [];
function build(round, cmyk) {
    var d = app.documents.add(cmyk ? DocumentColorSpace.CMYK : DocumentColorSpace.RGB, round ? G : 1.5 * G, G);
    var red, white;
    if (cmyk) { red = new CMYKColor(); red.cyan = 0; red.magenta = 99; red.yellow = 96; red.black = 0;
                white = new CMYKColor(); white.cyan = white.magenta = white.yellow = white.black = 0; }
    else { red = new RGBColor(); red.red = 227; red.green = 10; red.blue = 23;
           white = new RGBColor(); white.red = white.green = white.blue = 255; }
    var sw = d.swatches.add(); sw.name = "Türk Bayrağı Kırmızısı"; sw.color = red;
    var ab = d.artboards[0].artboardRect, cx = (ab[0] + ab[2]) / 2, cy = (ab[1] + ab[3]) / 2;
    d.layers[0].name = "Türk Bayrağı";
    var g = turkFlag(d.layers[0], cx, cy, G, sw.color, white, round);
    var b = g.geometricBounds;
    LOG.push((round ? "daire" : "dikdörtgen") + (cmyk ? " CMYK" : " RGB") + ": " + b.join(", ") + " | artboard " + ab.join(", "));
    return d;
}
function save(round) {
    var base = OUT + (round ? "Turk Bayragi Daire" : "Turk Bayragi");
    var d = build(round, false);
    var o = new IllustratorSaveOptions(); o.pdfCompatible = true; d.saveAs(new File(base + ".ai"), o);
    var s = new ExportOptionsSVG(); s.fontType = SVGFontType.OUTLINEFONT; s.coordinatePrecision = 3;
    s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; s.documentEncoding = SVGDocumentEncoding.UTF8;
    d.exportFile(new File(base + ".svg"), ExportType.SVG, s);
    var p = new PDFSaveOptions(); p.compatibility = PDFCompatibility.ACROBAT7; p.preserveEditability = false;
    d.saveAs(new File(base + ".pdf"), p);
    d.close(SaveOptions.DONOTSAVECHANGES);
    d = build(round, true);
    d.saveAs(new File(base + " - Baski CMYK.pdf"), p);
    var e = new EPSSaveOptions(); e.cmykPostScript = true; e.embedAllFonts = false; e.preview = EPSPreview.TRANSPARENTCOLORTIFF;
    d.saveAs(new File(base + " - Baski CMYK.eps"), e);
    d.close(SaveOptions.DONOTSAVECHANGES);
}
app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try { var f = new Folder(OUT); if (!f.exists) f.create(); save(false); save(true); LOG.push("OK"); }
catch (e) { LOG.push("HATA: " + e.message + " (satir " + e.line + ")"); }
var fo = new File(Folder.temp + "/bayrak_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
