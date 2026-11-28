// ALFA 8084 forma v12: the new template (forma_sablon.jsx output) with the front logos: Ümraniye Atatürk MTAL
// badge (okul_logo.jsx), Turkish flag in a circle (bayrak_geo.jsx), ALFA Yazı Logo v11.1 single-colour white;
// sleeves as on v11.1: FIRST (official, vertical, CMYK reverse) and Fikret Yüksel Eğitim Vakfı (vertical, coloured
// icon with white text, their guide's version for dark backgrounds, guide CMYK values).
// Positions are in the template's drawing coordinates (front axis x = 0, shoulder top y = -90.75); the template
// centres its drawing on the page, so the offset is read from the "Ön gövde" path.
#include "D:/CLAUDE/Alfa Logo/kaynak/bayrak_geo.jsx"
var SABLON = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu.ai";
var OKUL = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/Umraniye Ataturk MTAL/Umraniye Ataturk MTAL logo.ai";
var YAZI = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/v11.1 surum ailesi/Yazi Logo/Tek renk beyaz/ALFA 8084 - Yazi Logo v11.1 - Tek renk beyaz - Baski CMYK.pdf";
var LOGOS = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/";
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/ALFA 8084 - Forma v12";
// user 2026-11-28: badge / flag (2024 diameter G) centred on the 2nd square column, 3rd row (school on the wearer's
// right, flag on the left); wordmark 138.6 pt wide = outer edges of badge and flag, top edge kept at the 2024 -208.16
var POS = { G: 39.95, dx: 49.34, cy: -177.55, wmW: 138.6, wmCY: -243.688, firstH: 30, fyevH: 44, glow: false, glowOpacity: 35, glowR: 0.75 };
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
function importLogo(file, dest, keepClips) {  // keepClips: owner's EPS, whose clip masks belong to the artwork
    var src = app.open(new File(file));
    var grp = src.layers[0].groupItems.add();
    for (var l = src.layers.length - 1; l >= 0; l--) {
        var L = src.layers[l]; L.locked = false; L.visible = true;
        for (var i = L.pageItems.length - 1; i >= 0; i--) if (L.pageItems[i] != grp && L.pageItems[i].parent == L) L.pageItems[i].move(grp, ElementPlacement.PLACEATBEGINNING);
    }
    if (!keepClips) unclip(grp);
    for (var i = src.pathItems.length - 1; i >= 0; i--) { var p = src.pathItems[i]; if (!p.filled && !p.stroked && !p.clipping) p.remove(); }
    var out = grp.duplicate(dest, ElementPlacement.PLACEATEND);
    src.close(SaveOptions.DONOTSAVECHANGES);
    return out;
}
function hex(c) {
    if (c.typename != "RGBColor") return "";
    var h = function (v) { v = Math.round(v).toString(16); return v.length < 2 ? "0" + v : v; };
    return h(c.red) + h(c.green) + h(c.blue);
}
function importSvg(svg, dest, map) {  // vector SVG logo, its RGB colours replaced by the owner's CMYK (hex -> cmyk)
    var src = app.open(new File(svg));
    for (var i = 0; i < src.pathItems.length; i++) { var p = src.pathItems[i]; if (p.filled) p.name = "rgb_" + hex(p.fillColor); }
    var L = src.layers[0], grp = L.groupItems.add();
    for (var l = src.layers.length - 1; l >= 0; l--)
        for (var i = src.layers[l].pageItems.length - 1; i >= 0; i--) { var it = src.layers[l].pageItems[i]; if (it != grp && it.parent == src.layers[l]) it.move(grp, ElementPlacement.PLACEATBEGINNING); }
    var out = grp.duplicate(dest, ElementPlacement.PLACEATEND);
    src.close(SaveOptions.DONOTSAVECHANGES);
    var miss = [], paths = [];
    var walk = function (g) {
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
// sleeve of the template (drawing coordinates, left sleeve; the right one is its mirror): inner (underarm) line
// through CUFF_I along UD, outer edge SLEEVE_W away, cuff band T high (values from forma_sablon.jsx)
var CUFF_I = [-109.62, -256.36], ARMPIT = [-94.57, -225.82], SLEEVE_W = 57.53, T = 10.5;
var E1 = [-123.224, -153.818];   // where the shoulder round (centre FC, radius FRAD) meets the straight sleeve edge
var FC = [-35.5632, -197.0172], FRAD = 97.727, PX = 94.57;   // PX: side seam, where the chest pattern ends
// a logo w x h on the sleeve, turned parallel to the cuff (user 2026-11-28: on the worn jersey the arm hangs and
// the cuff piping is level, so the logo stands upright), goes where its smallest clearance (from its corners to the
// outer sleeve edge or the shoulder round, the cuff band and the side seam, so it stays off the chest pattern) is
// largest
function sleeveSpot(w, h, fixT) {
    // centred on the sleeve centre line (user 2026-11-28: FIRST was off-centre); along the line it fits (clearance
    // >= 0) over [lo, hi]; the centre goes to the middle of that range, or to fixT (shared by both sleeves)
    var ud = [ARMPIT[0] - CUFF_I[0], ARMPIT[1] - CUFF_I[1]], l = Math.sqrt(ud[0] * ud[0] + ud[1] * ud[1]);
    ud = [ud[0] / l, ud[1] / l]; var nr = [-ud[1], ud[0]];
    function at(t) { return [CUFF_I[0] + nr[0] * SLEEVE_W / 2 + ud[0] * t, CUFF_I[1] + nr[1] * SLEEVE_W / 2 + ud[1] * t]; }
    function clear(cx, cy) {
        var m = 1e9;
        for (var k = 0; k < 4; k++) {
            var a = (k & 1 ? w : -w) / 2, b = (k & 2 ? h : -h) / 2;   // across (nr) and along (ud) the sleeve
            var px = cx + a * -nr[0] + b * ud[0], py = cy + a * -nr[1] + b * ud[1], qx = px - CUFF_I[0], qy = py - CUFF_I[1];
            var sv = qx * nr[0] + qy * nr[1], tv = qx * ud[0] + qy * ud[1];
            var edge = py > E1[1] ? FRAD - Math.sqrt((px - FC[0]) * (px - FC[0]) + (py - FC[1]) * (py - FC[1])) : SLEEVE_W - sv;
            m = Math.min(m, edge, sv, tv - T, -PX - px);
        }
        return m;
    }
    var lo = null, hi = null;
    for (var t = T; t <= 160; t += 0.05) { var c = at(t); if (clear(c[0], c[1]) >= 0) { if (lo === null) lo = t; hi = t; } else if (lo !== null) break; }
    if (lo === null) throw new Error("logo kola sığmıyor: " + w.toFixed(1) + " x " + h.toFixed(1));
    var tm = fixT !== undefined ? fixT : (lo + hi) / 2;
    if (tm < lo || tm > hi) throw new Error("ortak konum " + tm.toFixed(2) + " bu logonun araligi disinda: " + lo.toFixed(2) + " - " + hi.toFixed(2));
    var c = at(tm);
    return [c[0], c[1], clear(c[0], c[1]), lo, hi, tm];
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
    // sleeves (user 2026-11-28): FIRST on the wearer's right sleeve, FYEV on the left, heights as on v11.1
    var fi = importLogo(LOGOS + "FIRST/FIRST logo/Vertical/CMYK/FIRST_VerticalCMYK_reverse.eps", L, true);
    fi.name = "FIRST - Vertical CMYK reverse (resmî)";
    var fy = importSvg(LOGOS + "Fikret Yuksel Egitim Vakfi/Fikret Yüksel Eğitim Vakfı/SVG/Dikey/EV D Renk Simge Beyaz Metin.svg", L,
        { "febe40": [0, 27, 85, 0], "622b7f": [75, 100, 13, 3], "384a9f": [91, 82, 1, 0], "ffffff": [0, 0, 0, 0] });
    fy.name = "Fikret Yüksel Eğitim Vakfı - Dikey, Renkli simge beyaz metin";
    // both at the same place along the sleeve (mirror symmetry): the middle of the range where both logos fit
    var TILT = Math.atan2(ARMPIT[0] - CUFF_I[0], ARMPIT[1] - CUFF_I[1]) * 180 / Math.PI;   // sleeve axis from vertical
    LOG.push("kol egimi " + TILT.toFixed(3) + " derece");
    var sl = [[fi, POS.firstH], [fy, POS.fyevH]], ys = 0;
    var lo = -1e9, hi = 1e9;
    for (var i = 0; i < 2; i++) { var g = bnd(sl[i][0]); sl[i].push((g[2] - g[0]) * sl[i][1] / (g[1] - g[3])); var r = sleeveSpot(sl[i][2], sl[i][1]); lo = Math.max(lo, r[3]); hi = Math.min(hi, r[4]); }
    ys = (lo + hi) / 2;   // middle of the range where both fit
    for (var i = 0; i < 2; i++) {
        var it = sl[i][0], h = sl[i][1], w = sl[i][2];
        var sp = sleeveSpot(w, h, ys), sx = i == 0 ? sp[0] : -sp[0];
        fit(it, 0, h, AF + sx, sp[1] + DY);
        it.rotate((i == 0 ? -1 : 1) * TILT, true, true, true, true, Transformation.CENTER);
        LOG.push(it.name + ": " + w.toFixed(2) + " x " + h + " pt, kol boyunca sigdigi aralik " + sp[3].toFixed(2) + " - " + sp[4].toFixed(2) + ", konum " + sp[5].toFixed(2) + ", en dar bosluk " + sp[2].toFixed(2) + " pt, merkez " + sx.toFixed(2) + " / " + sp[1].toFixed(2));
    }
    if (POS.glow) {   // trial (user 2026-11-28): soft ALFA light blue glow behind every logo, clipped to the front body
        var Lg = doc.layers.add(); Lg.name = "Logo ışıması"; Lg.move(L, ElementPlacement.PLACEAFTER);
        var gr = doc.gradients.add(); gr.name = "ALFA Logo Işıması"; gr.type = GradientType.RADIAL;
        var lb = new SpotColor(); lb.spot = doc.spots.getByName("ALFA Açık Mavi"); lb.tint = 100;
        gr.gradientStops[0].rampPoint = 0; gr.gradientStops[0].color = lb; gr.gradientStops[0].opacity = POS.glowOpacity;
        gr.gradientStops[1].rampPoint = 100; gr.gradientStops[1].color = lb; gr.gradientStops[1].opacity = 0;
        var gg = Lg.groupItems.add(); gg.name = "Işımalar (ön gövdeye kırpılı)";
        var its = [okul, fl, wm, fi, fy];
        for (var i = 0; i < its.length; i++) {
            var g = bnd(its[i]), cx = (g[0] + g[2]) / 2, cy = (g[1] + g[3]) / 2, r = POS.glowR * Math.max(g[2] - g[0], g[1] - g[3]);
            var c = gg.pathItems.ellipse(cy + r, cx - r, 2 * r, 2 * r); c.stroked = false; c.filled = true;
            var gc = new GradientColor(); gc.gradient = gr; c.fillColor = gc; c.name = "ışıma " + its[i].name;
        }
        var mask = doc.layers.getByName("Gövde").pathItems.getByName("Ön gövde").duplicate(gg, ElementPlacement.PLACEATBEGINNING);
        mask.name = "kırpma: ön gövde"; gg.clipped = true;
    }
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
