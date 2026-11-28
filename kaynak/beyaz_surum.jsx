// One-colour white (reverse) versions of sponsor logos for the dark jersey: copies the chosen filled shapes of a
// source logo into a new CMYK document, fills them white (0/0/0/0) and saves .ai / .pdf / .svg (artboard = artwork
// + 10 %). Set JOBS = [[source file, output base path, dropBelow]] before running; dropBelow (0-1, or 0) drops the
// shapes whose top edge lies in that bottom fraction of the artwork (e.g. a tagline under a wordmark). Sources are
// opened read-only (closed without saving).
var LOG = [];
app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
for (var j = 0; j < JOBS.length; j++) {
    var src = null, d = null;
    try {
        src = app.open(new File(JOBS[j][0]));
        var picks = [];
        for (var i = 0; i < src.compoundPathItems.length; i++) { var c = src.compoundPathItems[i]; if (c.pathItems.length && c.pathItems[0].filled) picks.push(c); }
        for (var i = 0; i < src.pathItems.length; i++) { var p = src.pathItems[i]; if (p.parent.typename != "CompoundPathItem" && !p.clipping && p.filled) picks.push(p); }
        if (JOBS[j][2]) {
            var hi = -1e9, lo = 1e9;   // (not "top": a global in ExtendScript)
            for (var i = 0; i < picks.length; i++) { var q = picks[i].geometricBounds; hi = Math.max(hi, q[1]); lo = Math.min(lo, q[3]); }
            var lim = lo + (hi - lo) * JOBS[j][2], keep = [];
            for (var i = 0; i < picks.length; i++) if (picks[i].geometricBounds[1] > lim) keep.push(picks[i]);
            LOG.push("ust " + hi.toFixed(1) + " alt " + lo.toFixed(1) + " sinir " + lim.toFixed(1) + "; alt %" + Math.round(JOBS[j][2] * 100) + " icinde kalan " + (picks.length - keep.length) + " parca atildi"); picks = keep;
        }
        d = app.documents.add(DocumentColorSpace.CMYK, 100, 100);
        var g = d.layers[0].groupItems.add();
        for (var i = 0; i < picks.length; i++) picks[i].duplicate(d.layers[0], ElementPlacement.PLACEATEND).move(g, ElementPlacement.PLACEATEND);
        var wh = new CMYKColor(); wh.cyan = wh.magenta = wh.yellow = wh.black = 0;
        for (var i = 0; i < d.pathItems.length; i++) { d.pathItems[i].filled = true; d.pathItems[i].fillColor = wh; d.pathItems[i].stroked = false; }
        var b = g.geometricBounds, m = Math.max(b[2] - b[0], b[1] - b[3]) * 0.1;
        d.artboards[0].artboardRect = [b[0] - m, b[1] + m, b[2] + m, b[3] - m];
        var o = new IllustratorSaveOptions(); o.pdfCompatible = true; d.saveAs(new File(JOBS[j][1] + ".ai"), o);
        var s = new ExportOptionsSVG(); s.coordinatePrecision = 3; s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; s.documentEncoding = SVGDocumentEncoding.UTF8;
        d.exportFile(new File(JOBS[j][1] + ".svg"), ExportType.SVG, s);
        var po = new PDFSaveOptions(); po.compatibility = PDFCompatibility.ACROBAT7; po.preserveEditability = false; d.saveAs(new File(JOBS[j][1] + ".pdf"), po);
        LOG.push(JOBS[j][1].split("/").pop() + ": " + picks.length + " parca, " + (b[2] - b[0]).toFixed(2) + " x " + (b[1] - b[3]).toFixed(2) + " pt, raster " + d.rasterItems.length);
    } catch (e) { LOG.push("HATA " + JOBS[j][1].split("/").pop() + ": " + e.message + " (satir " + e.line + ")"); }
    try { if (d) d.close(SaveOptions.DONOTSAVECHANGES); } catch (e) {}
    try { if (src) src.close(SaveOptions.DONOTSAVECHANGES); } catch (e) {}
}
LOG.push("bitti");
var f = new File(Folder.temp + "/beyaz_log.txt"); f.encoding = "UTF-8"; f.open("w"); f.write(LOG.join("\n")); f.close();
