// Round badge logos drawn from scratch (user 2026-11-28): draws rozet_<key>_data.jsx (made by rozet_tasarim.py:
// vector paths, and the robots cut out of the source badges as embedded images, user choice) in Illustrator, one layer
// per group, fills only, named swatches in the ALFA colours. Output: Yeniden Olusturulan/Rozet Logolar/<name>.ai / .svg / .pdf (RGB) and
// "<name> - Baski CMYK" .pdf / .eps (the same document in CMYK mode with the logo's exact CMYK values).
// PNGs: rozet_png.py. Run from Illustrator (or COM DoJavaScript).
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Rozet Logolar/";
var SRC = "D:/CLAUDE/Alfa Logo/kaynak/rozet_logolar/";
var BADGES = [["meb", "MEB Robot Yarismasi Rozeti - ALFA 202502"], ["alfa", "ALFA 8084 Rozeti"]];
var LOG = [], CUR = null;   // CUR: the document being built (closed if a run fails)

function load(key) {
    var f = new File(SRC + "rozet_" + key + "_data.jsx"); f.encoding = "UTF-8"; f.open("r");
    var t = f.read(); f.close();
    eval(t);                 // defines ROZET_DATA
    return ROZET_DATA;
}

function draw(D) {
    var size = 2 * D.R0;
    var doc = CUR = app.documents.add(DocumentColorSpace.RGB, size, size);
    doc.artboards[0].artboardRect = [-D.R0, D.R0, D.R0, -D.R0];
    var col = {};
    for (var n in D.colors) {
        var c = new RGBColor(); c.red = D.colors[n].rgb[0]; c.green = D.colors[n].rgb[1]; c.blue = D.colors[n].rgb[2];
        var sw = doc.swatches.add(); sw.name = n; sw.color = c; col[n] = c;
    }
    var first = true, npath = 0, nitem = 0, nimg = 0;
    for (var g = 0; g < D.groups.length; g++) {
        var G = D.groups[g], L;
        if (first) { L = doc.layers[0]; first = false; } else { L = doc.layers.add(); }
        L.name = G.name;     // layers.add() puts the new layer on top: groups come back to front
        for (var i = 0; i < G.items.length; i++) {
            var it = G.items[i], holder;
            if (it.subs.length == 1) holder = L;
            else { holder = L.compoundPathItems.add(); holder.name = it.name; holder.note = it.color; }
            for (var s = 0; s < it.subs.length; s++) {
                var sub = it.subs[s], p = holder.pathItems.add();
                var pts = [], straight = true;
                for (var k = 0; k < sub.length; k++) {
                    var u = sub[k]; pts.push(u.p);
                    if (u.i[0] != u.p[0] || u.i[1] != u.p[1] || u.o[0] != u.p[0] || u.o[1] != u.p[1]) straight = false;
                }
                if (straight && pts.length <= 1000) p.setEntirePath(pts);      // much faster for the thousands of polygons of the STEP robot
                else for (var k = 0; k < sub.length; k++) {
                    var q = p.pathPoints.add(); q.anchor = sub[k].p; q.leftDirection = sub[k].i; q.rightDirection = sub[k].o;
                    q.pointType = PointType.CORNER;
                }
                p.closed = true; p.stroked = false; p.filled = true; p.fillColor = col[it.color];
                if (it.subs.length == 1) { p.name = it.name; p.note = it.color; }
                npath++;
            }
            nitem++;
        }
        if (G.image) {       // the robot cut out of its source badge: embedded over the group's paths
            var r = G.image.rect, pi = L.placedItems.add();
            pi.file = new File(G.image.file);
            pi.width = r[2] - r[0]; pi.height = r[1] - r[3]; pi.position = [r[0], r[1]];
            pi.name = G.name + " gorseli"; pi.embed(); nimg++;
        }
    }
    LOG.push("  " + nitem + " nesne, " + npath + " yol, " + nimg + " gomulu gorsel, " + doc.layers.length + " katman");
    return doc;
}

// every filled path gets its colour by name (note) again: exact CMYK after the mode change
function recolor(doc, D) {
    var cm = {};
    for (var n in D.colors) {
        var c = new CMYKColor(); var v = D.colors[n].cmyk; c.cyan = v[0]; c.magenta = v[1]; c.yellow = v[2]; c.black = v[3];
        cm[n] = c;
        try { doc.swatches.getByName(n).color = c; } catch (e) { }
    }
    var count = 0;
    for (var i = 0; i < doc.pathItems.length; i++) {
        var p = doc.pathItems[i];
        var name = p.parent.typename == "CompoundPathItem" ? p.parent.note : p.note;
        if (!cm[name]) throw new Error("renk adi yok: " + p.name);
        p.fillColor = cm[name]; count++;
    }
    return count;
}

function saveAll(key, name) {
    var D = load(key), base = OUT + name;
    LOG.push(name);
    var d = draw(D);
    var o = new IllustratorSaveOptions(); o.pdfCompatible = true; d.saveAs(new File(base + ".ai"), o);
    var sv = new ExportOptionsSVG(); sv.fontType = SVGFontType.OUTLINEFONT; sv.coordinatePrecision = 3; sv.embedRasterImages = true;
    sv.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; sv.documentEncoding = SVGDocumentEncoding.UTF8;
    d.exportFile(new File(base + ".svg"), ExportType.SVG, sv);
    var pp = new PDFSaveOptions(); pp.compatibility = PDFCompatibility.ACROBAT7; pp.preserveEditability = false;
    d.saveAs(new File(base + ".pdf"), pp);
    app.executeMenuCommand("doc-color-cmyk");
    var n = recolor(d, D);
    LOG.push("  baski: belge rengi " + d.documentColorSpace + ", " + n + " yol CMYK degeriyle");
    d.saveAs(new File(base + " - Baski CMYK.pdf"), pp);
    var e = new EPSSaveOptions(); e.cmykPostScript = true; e.embedAllFonts = false; e.preview = EPSPreview.TRANSPARENTCOLORTIFF;
    d.saveAs(new File(base + " - Baski CMYK.eps"), e);
    d.close(SaveOptions.DONOTSAVECHANGES); CUR = null;
}

app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    for (var b = 0; b < BADGES.length; b++)
        if (!$.global.ROZET_ONLY || $.global.ROZET_ONLY == BADGES[b][0]) saveAll(BADGES[b][0], BADGES[b][1]);
    LOG.push("TAMAM");
} catch (err) {
    LOG.push("HATA: " + err + " (satir " + err.line + ")");
    if (CUR) { try { CUR.close(SaveOptions.DONOTSAVECHANGES); } catch (e2) { } }   // only the document this run made
}
var lf = new File(Folder.temp + "/rozet_logo_log.txt"); lf.encoding = "UTF-8"; lf.open("w"); lf.write(LOG.join("\n")); lf.close();
