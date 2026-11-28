// Extracts logos that have no source file (school badge, 3M, YouTube) from the 2024 jersey as separate vector files
// (.ai / .pdf / .svg, artboard = artwork bounds + 10 % of the longer side). Set SRC (copy of Forma 2024.ai) first;
// for another source also set JOBS and LAYER (layer name) before running.
var L = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/";
if (typeof JOBS == "undefined") var JOBS = [[[188, -159, 228, -199], "GroupItem", "Umraniye Ataturk MTAL", "Umraniye Ataturk MTAL logo (2024 formasindan)"],
            [[574, -305, 612, -325], "CompoundPathItem", "3M", "3M logo (2024 formasindan)"],
            [[653, -338, 694, -361], "GroupItem", "YouTube Mustafa Karaca", "YouTube Mustafa Karaca (2024 formasindan)"]];
var LOG = [];
function near(g, t) { for (var i = 0; i < 4; i++) if (Math.abs(g[i] - t[i]) > 1.5) return false; return true; }
function outline(g) {  // GroupItem.textFrames lists only direct children
    if (g.typename != "GroupItem") return;
    for (var k = g.groupItems.length - 1; k >= 0; k--) outline(g.groupItems[k]);
    for (var k = g.textFrames.length - 1; k >= 0; k--) g.textFrames[k].createOutline();
}
app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    var src = app.open(new File(SRC)), lay = typeof LAYER == "undefined" ? src.layers[0] : src.layers.getByName(LAYER);
    for (var j = 0; j < JOBS.length; j++) {
        var it = null;
        for (var i = 0; i < lay.pageItems.length; i++) { var p = lay.pageItems[i]; if (p.parent == lay && p.typename == JOBS[j][1] && near(p.geometricBounds, JOBS[j][0])) it = p; }
        if (!it) throw new Error("yok: " + JOBS[j][2]);
        // outline text in the (unsaved) source first: text frames duplicated across documents are not listed until later
        outline(it);
        var d = app.documents.add(DocumentColorSpace.CMYK, 100, 100);
        var c = it.duplicate(d.layers[0], ElementPlacement.PLACEATEND);
        for (var k = d.pathItems.length - 1; k >= 0; k--) { var g = d.pathItems[k].geometricBounds; if (g[2] - g[0] < 0.3 && g[1] - g[3] < 0.3) d.pathItems[k].remove(); }
        var g = c.visibleBounds, m = Math.max(g[2] - g[0], g[1] - g[3]) * 0.1;
        d.artboards[0].artboardRect = [g[0] - m, g[1] + m, g[2] + m, g[3] - m];
        var f = new Folder(L + JOBS[j][2]); if (!f.exists) f.create();
        var base = f.fsName + "/" + JOBS[j][3];
        var o = new IllustratorSaveOptions(); o.pdfCompatible = true; d.saveAs(new File(base + ".ai"), o);
        var s = new ExportOptionsSVG(); s.embedRasterImages = true; s.fontType = SVGFontType.OUTLINEFONT; s.coordinatePrecision = 3;
        s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; s.documentEncoding = SVGDocumentEncoding.UTF8;
        d.exportFile(new File(base + ".svg"), ExportType.SVG, s);
        var po = new PDFSaveOptions(); po.compatibility = PDFCompatibility.ACROBAT7; po.preserveEditability = false; d.saveAs(new File(base + ".pdf"), po);
        LOG.push(JOBS[j][2] + ": raster " + d.rasterItems.length + ", yazi " + d.textFrames.length);
        d.close(SaveOptions.DONOTSAVECHANGES);
    }
    src.close(SaveOptions.DONOTSAVECHANGES); LOG.push("OK");
} catch (e) { LOG.push("HATA: " + e.message + " (satir " + e.line + ")"); }
var fo = new File(Folder.temp + "/cikar_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
