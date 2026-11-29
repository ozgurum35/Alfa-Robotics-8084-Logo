// ALFA 202502 / ALFA FRC 8084 logo family ($.global.AILE = "meb" / "frc") in Illustrator from
// kaynak/tmp/rozet/aile_<key>_data.jsx (aile_meb.py <key> veri): same set and
// formats as the ALFA 8084 emblem family. .ai, .svg, .pdf (RGB), "Baski CMYK" .pdf; badge sheet also .eps.
// Only documents made here are touched. Log: kaynak/tmp/rozet/aile_meb_log.txt
var OUT, KEY = $.global.AILE;
var TMP = "D:/CLAUDE/Alfa Logo/kaynak/tmp/rozet/";
var MM = 72 / 25.4, EDGE = 12, MARGIN = 1.22;   // white edge on dark (2 % of the badge); square side / badge diameter
var T0 = new Date().getTime(), CUR = [], DATA;

function log(s) {
    var f = new File(TMP + "aile_" + KEY + "_log.txt"); f.encoding = "UTF-8"; f.open("a");
    f.writeln(((new Date().getTime() - T0) / 1000).toFixed(0) + " s  " + s); f.close();
}
function load() {
    var f = new File(TMP + "aile_" + KEY + "_data.jsx"); f.encoding = "UTF-8"; f.open("r"); var t = f.read(); f.close();
    eval(t); return D;
}
function color(name, cmyk) {
    var v = DATA.colors[name], c;
    if (cmyk) { c = new CMYKColor(); c.cyan = v.cmyk[0]; c.magenta = v.cmyk[1]; c.yellow = v.cmyk[2]; c.black = v.cmyk[3]; }
    else { c = new RGBColor(); c.red = v.rgb[0]; c.green = v.rgb[1]; c.blue = v.rgb[2]; }
    return c;
}
function newDoc(w, h, cmyk) {
    var d = app.documents.add(cmyk ? DocumentColorSpace.CMYK : DocumentColorSpace.RGB, w, h); CUR.push(d); return d;
}
function closeDoc(d) { CUR.pop(); d.close(SaveOptions.DONOTSAVECHANGES); }   // documents close in reverse order
function addSub(holder, s, c) {
    var p = holder.pathItems.add();
    if (s.s) {                                   // setEntirePath takes at most 1000 points: the rest one by one
        p.setEntirePath(s.p.slice(0, 1000));
        for (var m = 1000; m < s.p.length; m++) { var u = p.pathPoints.add(); u.anchor = u.leftDirection = u.rightDirection = s.p[m]; u.pointType = PointType.CORNER; }
    }
    else for (var k = 0; k < s.p.length; k++) {
        var n = s.p[k], q = p.pathPoints.add();
        q.anchor = [n[0], n[1]]; q.leftDirection = [n[2], n[3]]; q.rightDirection = [n[4], n[5]]; q.pointType = PointType.CORNER;
    }
    p.closed = true; p.stroked = false; p.filled = true; p.fillColor = c; return p;
}
function addItem(L, name, subs, c) {
    if (subs.length == 1) { addSub(L, subs[0], c).name = name; return; }
    var h = L.compoundPathItems.add(); h.name = name;
    for (var i = 0; i < subs.length; i++) addSub(h, subs[i], c);
}
function board(d, h) { d.artboards[0].artboardRect = [-h, h, h, -h]; }
function swatch(d, n, c) { var sw = d.swatches.add(); sw.name = n; sw.color = c; }

function drawColor(cmyk) {
    var d = newDoc(2 * DATA.R0, 2 * DATA.R0, cmyk), col = {}; board(d, DATA.R0);
    for (var n in DATA.colors) { col[n] = color(n, cmyk); swatch(d, n, col[n]); }
    for (var g = 0; g < DATA.groups.length; g++) {
        var G = DATA.groups[g], L = g == 0 ? d.layers[0] : d.layers.add(); L.name = G.name;
        for (var i = 0; i < G.items.length; i++) addItem(L, G.items[i].name, G.items[i].subs, col[G.items[i].color]);
        log("  katman " + G.name);
    }
    return d;
}
function drawMono(which, cmyk) {
    var d = newDoc(2 * DATA.R0, 2 * DATA.R0, cmyk); board(d, DATA.R0); d.layers[0].name = "Logo";
    var n = which == "lacivert" ? "ALFA Lacivert" : "Beyaz", c = color(n, cmyk);
    swatch(d, n, c); addItem(d.layers[0], "Logo tek renk", DATA.mono[which], c);
    return d;
}
// background layer: white edge under the badge, square of a colour; half = half the artboard side
function back(d, edge, square, half, cmyk) {
    for (var i = d.layers.length - 1; i >= 0; i--) if (d.layers[i].name == "Arka zemin") d.layers[i].remove();
    board(d, half);
    if (!edge && !square) return;
    var L = d.layers.add(); L.name = "Arka zemin"; L.zOrder(ZOrderMethod.SENDTOBACK);
    if (square) {
        var s = L.pathItems.rectangle(half, -half, 2 * half, 2 * half);
        s.stroked = false; s.filled = true; s.fillColor = color(square, cmyk); s.name = "Kare zemin";
    }
    if (edge) {
        var r = DATA.R0 + EDGE, e = L.pathItems.ellipse(r, -r, 2 * r, 2 * r);
        e.stroked = false; e.filled = true; e.fillColor = color("Beyaz", cmyk); e.name = "Beyaz kenar";
    }
}
function pdfo() {
    var o = new PDFSaveOptions(); o.compatibility = PDFCompatibility.ACROBAT7; o.preserveEditability = false; o.viewAfterSaving = false; return o;
}
function save(d, dir, base, cmyk) {
    new Folder(OUT + dir).create();
    var b = OUT + dir + "/" + base;
    if (cmyk) d.saveAs(new File(b + " - Baski CMYK.pdf"), pdfo());
    else {
        var ai = new IllustratorSaveOptions(); ai.pdfCompatible = true; d.saveAs(new File(b + ".ai"), ai);
        var sv = new ExportOptionsSVG(); sv.fontType = SVGFontType.OUTLINEFONT; sv.coordinatePrecision = 3;
        sv.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; sv.documentEncoding = SVGDocumentEncoding.UTF8;
        d.exportFile(new File(b + ".svg"), ExportType.SVG, sv);
        d.saveAs(new File(b + ".pdf"), pdfo());
    }
    log("  kayit " + base + (cmyk ? " CMYK" : ""));
}
function family(d, kind, cmyk) {
    var R = DATA.R0, edge = kind == "Koyu zemin", dark = edge || kind == "Tek renk beyaz";
    back(d, edge, null, edge ? R + EDGE : R, cmyk);
    save(d, "Logo/" + kind, DATA.name + " - Logo - " + kind, cmyk);
    back(d, edge, dark ? "ALFA Lacivert" : "Beyaz", R * MARGIN, cmyk);
    save(d, "Logo Kare/" + kind, DATA.name + " - Logo Kare - " + kind, cmyk);
}
// the circuit layer drawn anew: the badge sheet has thicker tracks (1.8 pt)
function badgeTracks(d, cmyk) {
    var L = d.layers.getByName("Devre"), I = DATA.rozetDevre.items;
    L.pageItems.removeAll();
    for (var i = 0; i < I.length; i++) addItem(L, I[i].name, I[i].subs, color(I[i].color, cmyk));
}
// badge print sheet, layout of kaynak/rozet.jsx: 6 badges, 70 mm cut circle, logo 52 mm (white edge included)
function sheet(src, dark, cmyk) {
    back(src, dark, null, DATA.R0, cmyk);
    var CUT = 70 * MM, LOGO = 52 * MM, BLEED = 2 * MM, GX = (210 * MM - 2 * CUT) / 3, GY = (297 * MM - 3 * CUT) / 4;
    var d = newDoc(210 * MM, 297 * MM, cmyk), r = d.artboards[0].artboardRect;
    var z = d.layers[0]; z.name = "Zemin";
    var LL = d.layers.add(); LL.name = "Logo";
    var K = d.layers.add(); K.name = "Kesim çizgisi 70 mm";
    app.activeDocument = src;
    var items = [];                                  // back to front, gathered into one group, then copied over
    for (var i = src.layers.length - 1; i >= 0; i--)
        for (var j = src.layers[i].pageItems.length - 1; j >= 0; j--) items.push(src.layers[i].pageItems[j]);
    var tmp = src.layers[0].groupItems.add();
    for (var i = 0; i < items.length; i++) items[i].duplicate(tmp, ElementPlacement.PLACEATBEGINNING);
    var g = tmp.duplicate(LL, ElementPlacement.PLACEATEND); tmp.remove();
    app.activeDocument = d;
    var sym = d.symbols.add(g); sym.name = DATA.name + " logo"; g.remove();
    var f = LOGO / (2 * (DATA.R0 + (dark ? EDGE : 0))) * 100, bg = color(dark ? "ALFA Lacivert" : "Beyaz", cmyk), grey;
    if (cmyk) { grey = new CMYKColor(); grey.cyan = grey.magenta = grey.yellow = 0; grey.black = 40; }
    else { grey = new RGBColor(); grey.red = grey.green = grey.blue = 150; }
    for (var row = 0; row < 3; row++) for (var c = 0; c < 2; c++) {
        var x = r[0] + GX + CUT / 2 + c * (GX + CUT), y = r[1] - (GY + CUT / 2 + row * (GY + CUT)), rb = CUT / 2 + (dark ? BLEED : 0);
        var e = z.pathItems.ellipse(y + rb, x - rb, 2 * rb, 2 * rb);
        e.filled = true; e.fillColor = bg; e.stroked = false; e.name = dark ? "Lacivert zemin (2 mm taşma)" : "Beyaz zemin";
        var si = LL.symbolItems.add(sym); si.resize(f, f); si.left = x - si.width / 2; si.top = y + si.height / 2; si.name = "Logo 52 mm";
        var k = K.pathItems.ellipse(y + CUT / 2, x - CUT / 2, CUT, CUT);
        k.filled = false; k.stroked = true; k.strokeWidth = 0.25; k.strokeColor = grey; k.name = "Kesim 70 mm";
    }
    K.locked = true;
    var base = DATA.name + " - Rozet A4 70 mm - " + (dark ? "Lacivert zemin" : "Beyaz zemin");
    save(d, "Rozet A4", base, cmyk);
    if (cmyk) {
        var o = new EPSSaveOptions(); o.cmykPostScript = true; o.embedAllFonts = false; o.preview = EPSPreview.TRANSPARENTCOLORTIFF;
        d.saveAs(new File(OUT + "Rozet A4/" + base + " - Baski CMYK.eps"), o);
        log("  kayit " + base + " EPS");
    }
    closeDoc(d);
    app.activeDocument = src;
}

var lf0 = new File(TMP + "aile_" + KEY + "_log.txt"); if (lf0.exists) lf0.remove();
app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try {
    DATA = load(); log("veri okundu"); OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/" + DATA.name + " surum ailesi/";
    new Folder(OUT).create(); new Folder(OUT + "Logo").create(); new Folder(OUT + "Logo Kare").create();
    for (var m = 0; m < 2; m++) {
        var cm = m == 1, d = drawColor(cm); log("cizildi " + (cm ? "CMYK" : "RGB"));
        family(d, "Renkli", cm); family(d, "Koyu zemin", cm); badgeTracks(d, cm); sheet(d, false, cm); sheet(d, true, cm); closeDoc(d);
        var w = ["lacivert", "beyaz"];
        for (var t = 0; t < 2; t++) { d = drawMono(w[t], cm); family(d, "Tek renk " + w[t], cm); closeDoc(d); }
    }
    log("TAMAM");
} catch (err) {
    log("HATA: " + err + " (satir " + err.line + ")");
    while (CUR.length) try { CUR.pop().close(SaveOptions.DONOTSAVECHANGES); } catch (e2) { }
}
