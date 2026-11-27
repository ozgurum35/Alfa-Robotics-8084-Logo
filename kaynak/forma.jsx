// ALFA 8084 jersey (forma) rebuild from "Forma 2024.ai" with the current (v11.1) logos and a Turkish flag drawn
// to the Turkish Flag Regulation proportions. Run through Illustrator COM; set before #include / at top:
//   SRC  - copy of the 2024 jersey .ai (the original is never opened for writing)
//   OUT  - output .ai path (a PDF is saved next to it)
//   EMB  - back emblem variant folder: "Koyu zemin" (chosen, 2026-11-27) or "Tek renk beyaz"
#include "D:/CLAUDE/Alfa Logo/kaynak/bayrak_geo.jsx"
var VER = "v11.1";
var FAM = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/" + VER + " surum ailesi/";
var LOGOS = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/";  // per-company logo folders (local only)
var AX_F = 265.8, AX_B = 632.2;   // measured body axes (front / back) of the 2024 jersey silhouette
var LOG = [];

function bnd(it) { return it.geometricBounds; }
function near(g, t, tol) { for (var i = 0; i < 4; i++) if (Math.abs(g[i] - t[i]) > tol) return false; return true; }
function findOne(layer, t, type) {
    var hit = [];
    for (var i = 0; i < layer.pageItems.length; i++) {
        var it = layer.pageItems[i];
        if (it.parent != layer) continue;
        if (type && it.typename != type) continue;
        if (near(bnd(it), t, 1.5)) hit.push(it);
    }
    if (hit.length != 1) throw new Error("expected 1 item at [" + t + "] " + (type || "") + ", found " + hit.length);
    return hit[0];
}
function moveCX(items, cx) {  // move a set of items together so their joint bounds are centred on cx
    var l = 1e9, r = -1e9;
    for (var i = 0; i < items.length; i++) { var g = bnd(items[i]); l = Math.min(l, g[0]); r = Math.max(r, g[2]); }
    var dx = cx - (l + r) / 2;
    for (var i = 0; i < items.length; i++) items[i].translate(dx, 0);
    return dx;
}

// --- logo from a print (CMYK) PDF of the family: exact CMYK values, artboard clip masks removed ---
function unclip(g) {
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
function importLogo(pdf, dest, keepClips) {  // keepClips: owner's EPS, whose clipping masks belong to the artwork
    var src = app.open(new File(pdf));
    var grp = src.layers[0].groupItems.add();
    for (var l = src.layers.length - 1; l >= 0; l--) {
        var L = src.layers[l]; L.locked = false; L.visible = true;
        for (var i = L.pageItems.length - 1; i >= 0; i--) if (L.pageItems[i] != grp && L.pageItems[i].parent == L) L.pageItems[i].move(grp, ElementPlacement.PLACEATBEGINNING);
    }
    if (!keepClips) unclip(grp);
    // invisible paths (no fill, no stroke, not a mask) draw nothing; the FIRST EPS carries such crop-mark points
    // 8000 pt away, which wreck the logo's bounds (the 2024 jersey had inherited them)
    for (var i = src.pathItems.length - 1; i >= 0; i--) { var p = src.pathItems[i]; if (!p.filled && !p.stroked && !p.clipping) p.remove(); }
    var out = grp.duplicate(dest, ElementPlacement.PLACEATEND);
    src.close(SaveOptions.DONOTSAVECHANGES);
    return out;
}
// --- vector SVG logo with its RGB colours replaced by the owner's CMYK values (map: hex -> [c, m, y, k]) ---
function hex(c) {
    if (c.typename != "RGBColor") return "";
    var h = function (v) { v = Math.round(v).toString(16); return v.length < 2 ? "0" + v : v; };
    return h(c.red) + h(c.green) + h(c.blue);
}
function importSvg(svg, dest, map) {
    var src = app.open(new File(svg));
    for (var i = 0; i < src.pathItems.length; i++) { var p = src.pathItems[i]; if (p.filled) p.name = "rgb_" + hex(p.fillColor); }
    var L = src.layers[0], grp = L.groupItems.add();
    for (var l = src.layers.length - 1; l >= 0; l--)
        for (var i = src.layers[l].pageItems.length - 1; i >= 0; i--) { var it = src.layers[l].pageItems[i]; if (it != grp && it.parent == src.layers[l]) it.move(grp, ElementPlacement.PLACEATBEGINNING); }
    var out = grp.duplicate(dest, ElementPlacement.PLACEATEND);
    src.close(SaveOptions.DONOTSAVECHANGES);
    var miss = [], paths = [];
    var walk = function (g) {  // group collections list only direct children
        for (var i = 0; i < g.pageItems.length; i++) {
            var it = g.pageItems[i];
            if (it.parent != g) continue;
            if (it.typename == "PathItem") paths.push(it);
            else if (it.typename == "CompoundPathItem") for (var k = 0; k < it.pathItems.length; k++) paths.push(it.pathItems[k]);
            else if (it.typename == "GroupItem") walk(it);
        }
    };
    walk(out);
    for (var i = 0; i < paths.length; i++) {
        var p = paths[i], v = map[p.name.replace("rgb_", "")];
        if (!v) { if (p.filled) miss.push(p.name); continue; }
        var c = new CMYKColor(); c.cyan = v[0]; c.magenta = v[1]; c.yellow = v[2]; c.black = v[3];
        p.fillColor = c; p.name = "";
    }
    if (miss.length) throw new Error("renk eşlenmedi: " + miss.join(", "));
    return out;
}
function fit(it, w, h, cx, cy) {  // uniform scale to width w (or height h) and centre on (cx, cy)
    var g = bnd(it), s = w ? w / (g[2] - g[0]) : h / (g[1] - g[3]);
    it.resize(s * 100, s * 100, true, true, true, true, s * 100, Transformation.CENTER);
    g = bnd(it);
    it.translate(cx - (g[0] + g[2]) / 2, cy - (g[1] + g[3]) / 2);
    return s;
}

function main() {
    var doc = app.open(new File(SRC));
    var L = doc.layers[0];
    L.name = "Forma";

    // 1. remove: old ALFA logos, the circular flag (vector + hidden raster copy), the hidden duplicate school badge,
    //    the back sponsor logos (added later, sponsors change) and a stray empty group
    var del = [
        [[305, -160, 344, -200], "GroupItem", "bayrak (yuvarlak)"], [[304, -168, 344, -208], "RasterItem", "bayrak raster kopyası"],
        [[216, -210, 309, -254], "GroupItem", "eski yazı logo"], [[574, -138, 685, -259], "GroupItem", "eski amblem"],
        [[186, -167, 226, -207], "GroupItem", "okul logosu kopyası"], [[282, -230, 286, -230], "GroupItem", "boş grup"],
        [[573, -249, 683, -270], "GroupItem", "sponsor İTB"], [[551, -278, 635, -297], "GroupItem", "sponsor Boeing"],
        [[646, -279, 701, -297], "GroupItem", "sponsor Dow"], [[574, -305, 612, -325], "CompoundPathItem", "sponsor 3M"],
        [[650, -306, 698, -324], "GroupItem", "sponsor Ford"], [[565, -338, 621, -361], "GroupItem", "sponsor HKN"],
        [[653, -338, 694, -361], "GroupItem", "sponsor YouTube"], [[569, -370, 617, -396], "GroupItem", "sponsor HLS Filo"],
        [[660, -369, 687, -396], "GroupItem", "sponsor Plascam"],
        [[372, -172, 415, -212], "RasterItem", "eski FYF logosu (raster)"],
        [[115, 8078, 237, -8305], "GroupItem", "eski FIRST logosu (2024 çizimi, başıboş noktalarla)"]];
    var items = [];
    for (var i = 0; i < del.length; i++) items.push(findOne(L, del[i][0], del[i][1]));
    for (var i = 0; i < items.length; i++) { items[i].remove(); LOG.push("silindi: " + del[i][2]); }

    // 2. keep, centre on the body axis
    var school = findOne(L, [188, -159, 228, -199], "GroupItem");
    var neckF = [findOne(L, [215, -96, 311, -135]), findOne(L, [215, -90, 311, -135]), findOne(L, [215, -90, 311, -111])];
    var neckB = [findOne(L, [583, -96, 678, -112]), findOne(L, [583, -90, 678, -111])];
    var mtal = findOne(L, [574, -127, 685, -135], "GroupItem");
    LOG.push("ön yaka kaydı " + moveCX(neckF, AX_F).toFixed(2) + " pt");
    LOG.push("arka yaka kaydı " + moveCX(neckB, AX_B).toFixed(2) + " pt");
    LOG.push("ÜMRANİYE ATATÜRK MTAL kaydı " + moveCX([mtal], AX_B).toFixed(2) + " pt");
    var OFF = 58.25;  // badge / flag offset from the front axis (2024: 57.8 left, 58.7 right)
    LOG.push("okul logosu kaydı " + moveCX([school], AX_F - OFF).toFixed(2) + " pt");

    // 3. clean-up: empty points (zero-size paths) anywhere, live text to outlines (no font needed at the printer)
    var n0 = 0;
    for (var i = doc.pathItems.length - 1; i >= 0; i--) {
        var p = doc.pathItems[i], g = p.geometricBounds;
        if (g[2] - g[0] < 0.3 && g[1] - g[3] < 0.3) { p.remove(); n0++; }
    }
    LOG.push("boş nokta / sıfır boyutlu yol silindi: " + n0);
    var nt = doc.textFrames.length;
    for (var i = nt - 1; i >= 0; i--) doc.textFrames[i].createOutline();
    LOG.push("yazı çerçevesi anahata çevrildi: " + nt);

    // 4. current logos (v11.1, print CMYK PDFs)
    var LL = doc.layers.add(); LL.name = "ALFA logolar";
    var wm = importLogo(FAM + "Yazi Logo/Tek renk beyaz/ALFA 8084 - Yazi Logo " + VER + " - Tek renk beyaz - Baski CMYK.pdf", LL);
    wm.name = "Yazı Logo " + VER + " - Tek renk beyaz";
    fit(wm, 93, 0, AX_F, -232);
    var em = importLogo(FAM + "Amblem/" + EMB + "/ALFA 8084 - Amblem " + VER + " - " + EMB + " - Baski CMYK.pdf", LL);
    em.name = "Amblem " + VER + " - " + EMB;
    fit(em, 0, 97, AX_B, -191.5);
    LOG.push("yazı logo " + bnd(wm).join(", ") + " | amblem " + bnd(em).join(", "));

    // 4a. left sleeve: official FIRST logo (firstinspires.org/brand/logos-guidelines package), vertical, CMYK reverse
    //     (white wordmark, for dark backgrounds); 30 pt high, centred where the 2024 drawing was (135 / -188 pt)
    var KL = doc.layers.add(); KL.name = "Kurum logoları";
    var fi = importLogo(LOGOS + "FIRST/FIRST logo/Vertical/CMYK/FIRST_VerticalCMYK_reverse.eps", KL, true);
    fi.name = "FIRST - Vertical CMYK reverse (resmî)";
    fit(fi, 0, 30, 135, -188);
    LOG.push("FIRST " + bnd(fi).join(", "));

    // 4b. right sleeve: Fikret Yüksel Eğitim Vakfı, vertical, "coloured icon, white text" (their guide: dark backgrounds),
    //     guide CMYK values; mirror of the FIRST logo on the left sleeve (centre 135 / -188 pt), 44 pt high
    var fy = importSvg(LOGOS + "Fikret Yuksel Egitim Vakfi/Fikret Yüksel Eğitim Vakfı/SVG/Dikey/EV D Renk Simge Beyaz Metin.svg", KL,
        { "febe40": [0, 27, 85, 0], "622b7f": [75, 100, 13, 3], "384a9f": [91, 82, 1, 0], "ffffff": [0, 0, 0, 0] });
    fy.name = "Fikret Yüksel Eğitim Vakfı - Dikey, Renkli simge beyaz metin";
    fit(fy, 0, 44, 2 * AX_F - 135, -188);
    LOG.push("FYEV " + bnd(fy).join(", "));

    // 5. Turkish flag, round badge (user: crescent and star to the standard, in a circle): circle diameter G = 40 pt,
    //    the school badge's diameter, mirrored about the front axis, same height
    var FL = doc.layers.add(); FL.name = "Türk Bayrağı";
    // #E30A17 converted by Illustrator to the document CMYK profile (0.4/99/95.6/0.2), rounded
    var red = new CMYKColor(); red.cyan = 0; red.magenta = 99; red.yellow = 96; red.black = 0;
    var sw = doc.swatches.add(); sw.name = "Türk Bayrağı Kırmızısı"; sw.color = red;
    var white = new CMYKColor(); white.cyan = white.magenta = white.yellow = white.black = 0;
    var sb = bnd(school), fg = turkFlag(FL, AX_F + OFF, (sb[1] + sb[3]) / 2, sb[2] - sb[0], sw.color, white, true);
    var c = sw.color; LOG.push("bayrak kırmızısı CMYK " + [c.cyan, c.magenta, c.yellow, c.black].join("/") + " | bayrak " + bnd(fg).join(", "));

    // all vector: no raster / placed images, no live text
    LOG.push("vektör denetimi: raster " + doc.rasterItems.length + ", bağlı/yerleşik görsel " + doc.placedItems.length +
        ", canlı yazı " + doc.textFrames.length + ", eklenti nesnesi " + doc.pluginItems.length + ", gradyan ağı " + doc.meshItems.length);
    var o = new IllustratorSaveOptions(); o.pdfCompatible = true; o.embedICCProfile = true;
    doc.saveAs(new File(OUT), o);
    var s = new ExportOptionsSVG();
    s.embedRasterImages = true; s.fontType = SVGFontType.OUTLINEFONT; s.coordinatePrecision = 3;
    s.cssProperties = SVGCSSPropertyLocation.PRESENTATIONATTRIBUTES; s.documentEncoding = SVGDocumentEncoding.UTF8;
    var sf = new File(OUT.replace(/\.ai$/, ".svg"));
    doc.exportFile(sf, ExportType.SVG, s);
    // real size (A4 landscape) and a title; Illustrator writes only a pt viewBox
    sf.encoding = "UTF-8"; sf.open("r"); var txt = sf.read(); sf.close();
    txt = txt.replace('x="0px" y="0px"', 'width="297mm" height="210mm" x="0px" y="0px"')
             .replace(/(<svg[^>]*>)/, "$1\n<title>ALFA Robotics 8084 - Forma " + VER + "</title>");
    sf.open("w"); sf.write(txt); sf.close();
    var po = new PDFSaveOptions(); po.compatibility = PDFCompatibility.ACROBAT7; po.preserveEditability = false;
    doc.saveAs(new File(OUT.replace(/\.ai$/, ".pdf")), po);
    doc.close(SaveOptions.DONOTSAVECHANGES);
}
app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
try { main(); LOG.push("OK"); } catch (e) { LOG.push("HATA: " + e.message + " (satır " + e.line + ")"); }
var fo = new File(Folder.temp + "/forma_log.txt"); fo.encoding = "UTF-8"; fo.open("w"); fo.write(LOG.join("\n")); fo.close();
