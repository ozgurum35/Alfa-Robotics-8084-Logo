// ALFA 8084 forma v12: the new template (forma_sablon.jsx output) with the front logos: Ümraniye Atatürk MTAL
// badge (okul_logo.jsx), Turkish flag in a circle (bayrak_geo.jsx), ALFA Yazı Logo v11.1 single-colour white;
// sleeves as on v11.1: FIRST (official, vertical, CMYK reverse) and Fikret Yüksel Eğitim Vakfı (vertical, coloured
// icon with white text, their guide's version for dark backgrounds, guide CMYK values).
// Positions are in the template's drawing coordinates (front axis x = 0, shoulder top y = -90.75); the template
// centres its drawing on the page, so the offset is read from the "Ön gövde" path.
#include "D:/CLAUDE/Alfa Logo/kaynak/bayrak_geo.jsx"
#include "D:/CLAUDE/Alfa Logo/kaynak/arka_yazi_data.jsx"   // MTAL: back text glyphs (arka_yazi.py)
var SABLON = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Sablon/ALFA Forma Sablonu.ai";
var OKUL = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/Umraniye Ataturk MTAL/Umraniye Ataturk MTAL logo.ai";
var AMBLEM = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/v11.1 surum ailesi/Amblem/Koyu zemin/ALFA 8084 - Amblem v11.1 - Koyu zemin - Baski CMYK.pdf";
var YAZI = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/v11.1 surum ailesi/Yazi Logo/Tek renk beyaz/ALFA 8084 - Yazi Logo v11.1 - Tek renk beyaz - Baski CMYK.pdf";
var LOGOS = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/";
var OUT = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/ALFA 8084 - Forma v12";
// user 2026-11-28: badge / flag (2024 diameter G) centred on the 2nd square column, 3rd row (school on the wearer's
// right, flag on the left); wordmark 138.6 pt wide = outer edges of badge and flag, top edge kept at the 2024 -208.16
var POS = { G: 39.95, dx: 49.34, cy: -177.55, wmW: 138.6, wmCY: -243.688, firstH: 30, fyevH: 44, glow: false, glowOpacity: 35, glowR: 0.75,
    depth: true, depthD: 3.6, glowN: 24, glowW: 6, glowOp: 4,
    // back sponsors (user 2026-11-28, from "forma ön 2026.ai"): one-colour white / dark-ground versions on the body.
    // Rows under the emblem (user): ITB alone (larger), then Boeing | Rockwell, then Umraniye Bld. | Cetinkaya; in a
    // two-logo row a glowing divider stands on the back axis and the logos sit sponsorPad from it, centred on the row.
    // Each logo: [file, width, height] (one of them 0).
    sponsorTop: -251, sponsorGap: 9, sponsorPad: 7, sponsorRows: [
        [["Istanbul Ticaret Borsasi/Istanbul Ticaret Borsasi - beyaz (2026 vektorunden).pdf", 125, 0]],
        [["Boeing/Boeing - beyaz (2026 vektorunden).pdf", 0, 15], ["Rockwell Automation/Rockwell Automation - beyaz (2026 vektorunden).pdf", 0, 15]],
        [["Umraniye Belediyesi/Umraniye Belediyesi - yatay beyaz (kurumsal kimlik kilavuzu 1.8).pdf", 0, 22], ["Cetinkaya/Cetinkaya - beyaz (seeklogo vektorunden, yalniz marka yazisi).pdf", 0, 13]]],
    // divider (user: one line, thin and elegant): one ALFA Açık Mavi hairline through all two-logo rows, divW wide
    // in the middle and tapering to points at both ends, divOver beyond the rows; no glow, no transparency
    divW: 0.45, divOver: 3,
    embH: 97, embCY: -191.5, embDepth: 3.6, embGlow: 6,   // back emblem (v11.1); depth + glow as the front logo (user 2026-11-28, option 3)
    sqDepth: 0, sqGlow: 2, sqGlowN: 12, sqGlowOp: 8 };   // squares: light glow (user 2026-11-28 "az da olsa ışıma")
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
function sleeveSpot(w, h, fixT, onEdge) {
    // centred on the sleeve centre line (user 2026-11-28: FIRST was off-centre); along the line it fits (clearance
    // >= 0) over [lo, hi]; the centre goes to the middle of that range, or to fixT (shared by both sleeves).
    // onEdge: centred on the outer sleeve edge instead, the fold where front meets back (user 2026-11-28: half on the
    // front, half on the back; drawn whole in both views, the other half shows outside the sleeve); then only the
    // inner half must clear the sleeve and the centre must stay on the straight edge
    var ud = [ARMPIT[0] - CUFF_I[0], ARMPIT[1] - CUFF_I[1]], l = Math.sqrt(ud[0] * ud[0] + ud[1] * ud[1]);
    ud = [ud[0] / l, ud[1] / l]; var nr = [-ud[1], ud[0]];
    function at(t) { return [CUFF_I[0] + nr[0] * SLEEVE_W * (onEdge ? 1 : 0.5) + ud[0] * t, CUFF_I[1] + nr[1] * SLEEVE_W * (onEdge ? 1 : 0.5) + ud[1] * t]; }
    function clear(cx, cy) {
        var m = onEdge ? E1[1] - cy : 1e9;
        for (var k = onEdge ? 1 : 0; k < 4; k += onEdge ? 2 : 1) {   // on the edge only the inner corners (k & 1) count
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
// one united silhouette of an item (Pathfinder Add on a copy), with an optional outward offset (round joins)
function silhouette(it, dest, off) {
    var c = it.duplicate(it.layer, ElementPlacement.PLACEATBEGINNING);   // at layer level: inside a group the menu
                                                                          // commands left nothing selected
    doc.selection = null; c.selected = true;
    app.executeMenuCommand("Live Pathfinder Add"); app.executeMenuCommand("expandStyle");
    var u = doc.selection[0];
    if (off) {
        u.applyEffect('<LiveEffect name="Adobe Offset Path"><Dict data="R mlim 4 R ofst ' + off + ' I jntp 0 "/></LiveEffect>');
        doc.selection = null; u.selected = true; app.executeMenuCommand("expandStyle"); u = doc.selection[0];
    }
    doc.selection = null;
    u.move(dest, ElementPlacement.PLACEATEND);
    return u;
}
function paint(it, col, opacity) {  // fill every path of an item (group / compound / path) with one colour
    var ps = [];
    var walk = function (g) {
        if (g.typename == "PathItem") { ps.push(g); return; }
        if (g.typename == "CompoundPathItem") { for (var k = 0; k < g.pathItems.length; k++) ps.push(g.pathItems[k]); return; }
        for (var i = 0; i < g.pageItems.length; i++) if (g.pageItems[i].parent == g) walk(g.pageItems[i]);
    };
    walk(it);
    for (var i = 0; i < ps.length; i++) { ps[i].filled = true; ps[i].fillColor = col; ps[i].stroked = false; }
    if (opacity !== undefined) it.opacity = opacity;
}
// shape-preserving clean-up (review 2026-11-28): drops stray points (paths under 3 points or ~0 area), merges
// consecutive points on the same spot (keeping the outgoing handle) and closes paths whose ends meet (PDF / offset
// imports leave them open with a doubled start point); returns the number of fixes
function divider(x, yHi, yLo, dest) {   // tapered vertical hairline on x from yHi to yLo (doc y)
    var lb = new SpotColor(); lb.spot = doc.spots.getByName("ALFA Açık Mavi"); lb.tint = 100;
    var m = (yHi + yLo) / 2, w = POS.divW / 2, p = dest.pathItems.add();
    p.setEntirePath([[x, yHi], [x + w, m], [x, yLo], [x - w, m]]); p.closed = true;
    p.filled = true; p.fillColor = lb; p.stroked = false; p.name = "ayirici cizgi";
    return p;
}
function tidy(it) {
    var ps = [], fixes = 0;
    var walk = function (g) {
        if (g.typename == "PathItem") { ps.push(g); return; }
        if (g.typename == "CompoundPathItem") { for (var k = 0; k < g.pathItems.length; k++) ps.push(g.pathItems[k]); return; }
        if (g.typename == "GroupItem") for (var i = 0; i < g.pageItems.length; i++) if (g.pageItems[i].parent == g) walk(g.pageItems[i]);
    };
    walk(it);
    var same = function (a, b) { return Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) < 0.001; };
    for (var i = 0; i < ps.length; i++) {
        var p = ps[i]; if (p.clipping) continue;
        for (var k = p.pathPoints.length - 2; k >= 0; k--) {
            var a = p.pathPoints[k], b = p.pathPoints[k + 1];
            if (same(a.anchor, b.anchor)) { a.rightDirection = b.rightDirection; b.remove(); fixes++; }
        }
        var n = p.pathPoints.length;
        if (p.closed && n > 3 && same(p.pathPoints[0].anchor, p.pathPoints[n - 1].anchor)) {
            p.pathPoints[0].leftDirection = p.pathPoints[n - 1].leftDirection; p.pathPoints[n - 1].remove(); fixes++; n--;
        }
        if (!p.closed && n > 2 && same(p.pathPoints[0].anchor, p.pathPoints[n - 1].anchor)) {
            p.pathPoints[0].leftDirection = p.pathPoints[n - 1].leftDirection; p.pathPoints[n - 1].remove(); p.closed = true; fixes++;
        }
        if (p.pathPoints.length < 3 || Math.abs(p.area) < 0.01) { p.remove(); fixes++; }
    }
    return fixes;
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
    LOG.push("temizlik: yazi logosu " + tidy(wm));
    fit(wm, POS.wmW, 0, AF, POS.wmCY + DY);
    // user 2026-11-28 (example 2): navy depth (extrusion down-right, light from the top left) and a clear light-blue
    // glow that follows the outline; all vector: the depth is the union of copies stepped along the extrusion, the glow
    // is glowN outward offsets of the silhouette, each at a low opacity, stacked; returns the effect group
    function logoEffect(it, title, depthD, glowW) {
        doc.activate();   // menu commands act on the active document (the logo sources were opened and closed)
        var navy = new SpotColor(); navy.spot = doc.spots.getByName("ALFA Lacivert"); navy.tint = 100;
        var lb2 = new SpotColor(); lb2.spot = doc.spots.getByName("ALFA Açık Mavi"); lb2.tint = 100;
        var gd = L.groupItems.add(); gd.name = title + " derinlik ve ışıma"; gd.move(it, ElementPlacement.PLACEAFTER);
        if (glowW) {
            var gl = gd.groupItems.add(); gl.name = "ışıma";
            for (var k = POS.glowN; k >= 1; k--) {
                var o = silhouette(it, gl, glowW * k / POS.glowN); paint(o, lb2, POS.glowOp); o.name = "ışıma " + k;
            }
        }
        var n = Math.round(depthD / 0.1);
        if (depthD) {
            var ex = L.groupItems.add(); ex.move(L, ElementPlacement.PLACEATBEGINNING);
            for (var k = n; k >= 1; k--) { var c = it.duplicate(ex, ElementPlacement.PLACEATEND); c.translate(depthD * k / n, -depthD * k / n); }
            doc.selection = null; ex.selected = true;
            app.executeMenuCommand("Live Pathfinder Add"); app.executeMenuCommand("expandStyle");
            ex = doc.selection[0]; ex.name = "derinlik (ALFA Lacivert)"; doc.selection = null; paint(ex, navy);
            ex.move(gd, ElementPlacement.PLACEATBEGINNING);
        }
        LOG.push(title + ": temizlik " + tidy(gd) + "; derinlik " + depthD + " pt (" + n + " kopya birlesik), isima " + (glowW ? POS.glowN : 0) + " kat, " + glowW + " pt, her kat %" + POS.glowOp);
        return gd;
    }
    if (POS.depth) logoEffect(wm, "ALFA yazı logosu", POS.depthD, POS.glowW);
    if (POS.sqDepth || POS.sqGlow) {
        // trial (user 2026-11-28): the logo's depth / glow on the front squares, inside the pattern clip group, behind the
        // squares; the glow carries the pattern gradient so the bottom row still fades into the body
        doc.activate();
        var pg = doc.layers.getByName("Desen").groupItems[0], sq = pg.compoundPathItems[0];
        var navy2 = new SpotColor(); navy2.spot = doc.spots.getByName("ALFA Lacivert"); navy2.tint = 100;
        if (POS.sqGlow) {
            var sg = pg.groupItems.add(); sg.name = "kare ışıması"; sg.move(sq, ElementPlacement.PLACEAFTER);
            for (var k = POS.sqGlowN; k >= 1; k--) {
                var o = silhouette(sq, sg, POS.sqGlow * k / POS.sqGlowN), gcol = new GradientColor();
                gcol.gradient = doc.gradients.getByName("ALFA Forma Desen Geçişi");
                if (o.typename == "GroupItem") {   // the offset of separate squares expands to a group: gather it into one
                    var cg = sg.compoundPathItems.add(), ps = [];   // compound path so one gradient spans all rows
                    for (var j = 0; j < o.pathItems.length; j++) ps.push(o.pathItems[j]);
                    for (var j = 0; j < ps.length; j++) ps[j].move(cg, ElementPlacement.PLACEATEND);
                    o.remove(); o = cg;
                }
                if (o.typename != "CompoundPathItem") throw new Error("kare isimasi bilesik yol degil: " + o.typename);
                o.pathItems[0].fillColor = gcol; o.pathItems[0].stroked = false;
                o.rotate(90, false, false, true, false, Transformation.CENTER);
                o.opacity = POS.sqGlowOp; o.name = "kare ışıması " + k;
            }
        }
        if (POS.sqDepth) {
            var sx = pg.groupItems.add(); sx.move(doc.layers.getByName("Desen"), ElementPlacement.PLACEATBEGINNING);
            var m = Math.round(POS.sqDepth / 0.1);
            for (var k = m; k >= 1; k--) { var c = sq.duplicate(sx, ElementPlacement.PLACEATEND); c.translate(POS.sqDepth * k / m, -POS.sqDepth * k / m); }
            doc.selection = null; sx.selected = true;
            app.executeMenuCommand("Live Pathfinder Add"); app.executeMenuCommand("expandStyle");
            sx = doc.selection[0]; doc.selection = null; paint(sx, navy2); sx.name = "kare derinliği (ALFA Lacivert)";
            sx.move(sq, ElementPlacement.PLACEAFTER);
        }
        LOG.push("kare efekti: derinlik " + POS.sqDepth + " pt, isima " + POS.sqGlow + " pt (" + POS.sqGlowN + " kat, her kat %" + POS.sqGlowOp + ")");
    }
    // back (user 2026-11-28): school name drawn as glyph paths (no font) and the v11.1 emblem "Koyu zemin" (chosen
    // 2026-11-27), both exactly on the back axis; sizes and heights as on v11.1 (text ink 111 pt, emblem 97 pt high)
    var back = doc.layers.getByName("Gövde").pathItems.getByName("Arka gövde").geometricBounds, AB = (back[0] + back[2]) / 2;
    var white = wh; try { white = new SpotColor(); white.spot = doc.spots.getByName("Beyaz"); white.tint = 100; } catch (e) { white = wh; }
    var gb = L.groupItems.add(); gb.name = "Arka: ÜMRANİYE ATATÜRK MTAL (çizim, font değil)";
    for (var g = 0; g < MTAL.length; g++) {
        var cp = gb.compoundPathItems.add();
        for (var c = 0; c < MTAL[g].length; c++) {
            var ct = MTAL[g][c], pa = cp.pathItems.add(), an = [];
            var tp = function (q) { return [AB + q[0], q[1] + DY]; };
            for (var k = 0; k < ct.length; k++) an.push(tp(ct[k][0]));
            pa.setEntirePath(an); pa.closed = true;
            for (var k = 0; k < ct.length; k++) {
                var q = pa.pathPoints[k], A = tp(ct[k][0]);
                q.leftDirection = ct[k][1] ? tp(ct[k][1]) : A; q.rightDirection = ct[k][2] ? tp(ct[k][2]) : A;
                q.pointType = PointType.CORNER;
            }
            pa.filled = true; pa.fillColor = white; pa.stroked = false; pa.evenodd = true;
        }
    }
    var gbb = gb.geometricBounds;
    LOG.push(MTAL_INFO + " | eksenden kayma " + ((gbb[0] + gbb[2]) / 2 - AB).toFixed(4) + " pt");
    var em = importLogo(AMBLEM, L); em.name = "ALFA 8084 Amblem v11.1 (Koyu zemin)";
    LOG.push("temizlik: amblem " + tidy(em));
    fit(em, 0, POS.embH, AB, POS.embCY + DY);
    // symmetry: the shield axis, not the ink box, goes on the back axis; in the emblem PDF (440 pt page) the shield
    // axis is the page centre x = 220 and the ink box is 50.7506 - 408.8006 x 31.3014 - 408.6994 (the ear juts right)
    var EMB_AXIS = (220 - (50.7506 + 408.8006) / 2) / (408.6994 - 31.3014);   // shield axis - ink centre, per ink height
    em.translate(-EMB_AXIS * POS.embH, 0);   // ink centre = axis - EMB_AXIS * h
    var eb = em.geometricBounds;
    if (POS.embDepth || POS.embGlow) logoEffect(em, "ALFA amblem (arka)", POS.embDepth, POS.embGlow);
    var gs = L.groupItems.add(); gs.name = "Arka: sponsorlar", yTop = POS.sponsorTop + DY, dHi = null, dLo = null;
    // import and size all logos first: the two-logo rows share two columns, each as wide as the widest logo in any
    // two-logo row, so the columns sit symmetric about the divider and the logos centre in them (user: logos one
    // under the other centred on each other, side-by-side ones centred on each other)
    var rows = [], colW = 0;
    for (var r = 0; r < POS.sponsorRows.length; r++) {
        var row = POS.sponsorRows[r], its = [], rh = 0;
        for (var i = 0; i < row.length; i++) {
            var sp = importLogo(LOGOS + row[i][0], L); sp.move(gs, ElementPlacement.PLACEATEND); sp.name = row[i][0].split("/").pop().replace(/\.(pdf|ai)$/, "");
            var fx = tidy(sp); fit(sp, row[i][1], row[i][2], AB, 0); fx += tidy(sp); its.push([sp, fx]);   // again after scaling: points that come closer than 0.001
            var b = sp.geometricBounds; rh = Math.max(rh, b[1] - b[3]); if (row.length == 2) colW = Math.max(colW, b[2] - b[0]);
        }
        rows.push([its, rh]);
    }
    var colX = POS.divW / 2 + POS.sponsorPad + colW / 2;   // column centre distance from the axis
    for (var r = 0; r < rows.length; r++) {
        var its = rows[r][0], rh = rows[r][1], yC = yTop - rh / 2;
        for (var i = 0; i < its.length; i++) {
            var sp = its[i][0], b = sp.geometricBounds;
            var cx = its.length == 1 ? AB : (i == 0 ? AB - colX : AB + colX);
            sp.translate(cx - (b[0] + b[2]) / 2, yC - (b[1] + b[3]) / 2); b = sp.geometricBounds;
            LOG.push("sponsor " + sp.name + ": " + (b[2] - b[0]).toFixed(1) + " x " + (b[1] - b[3]).toFixed(1) + " pt, merkez " + ((b[0] + b[2]) / 2 - AB).toFixed(4) + " / " + ((b[1] + b[3]) / 2 - DY).toFixed(4) +
                (its.length == 2 ? ", cizgiye " + (i == 0 ? AB - b[2] : b[0] - AB).toFixed(3) : "") + ", temizlik " + its[i][1]);
        }
        if (its.length == 2) { if (dHi === null) dHi = yTop + POS.divOver; dLo = yTop - rh - POS.divOver; }
        yTop -= rh + POS.sponsorGap;
    }
    LOG.push("sutun genisligi " + colW.toFixed(2) + ", sutun merkezi eksenden +/-" + colX.toFixed(3));
    if (dHi !== null) { var dv = divider(AB, dHi, dLo, gs), db = dv.geometricBounds;
        LOG.push("ayirici: eksenden " + ((db[0] + db[2]) / 2 - AB).toFixed(4) + ", en " + (db[2] - db[0]).toFixed(2) + ", boy " + (db[1] - db[3]).toFixed(1) + " pt (" + (dHi - DY).toFixed(1) + " / " + (dLo - DY).toFixed(1) + ")"); }
    LOG.push("sponsorlar " + POS.sponsorTop + " / " + (yTop + POS.sponsorGap - DY).toFixed(1) + " (etek " + (back[3] - DY).toFixed(2) + ", amblem alti " + (eb[3] - DY).toFixed(1) + ")");
    LOG.push("amblem " + (eb[2] - eb[0]).toFixed(2) + " x " + (eb[1] - eb[3]).toFixed(2) + " pt, kalkan ekseninin eksenden kaymasi " + ((eb[0] + eb[2]) / 2 + EMB_AXIS * POS.embH - AB).toFixed(4) + " (kutu kaymasi " + ((eb[0] + eb[2]) / 2 - AB).toFixed(3) + ")" +
        " pt, yazi ile arasi " + (gbb[3] - eb[1]).toFixed(2) + " pt");
    // sleeves (user 2026-11-28): FIRST on the wearer's right sleeve, FYEV on the left, heights as on v11.1
    var fi = importLogo(LOGOS + "FIRST/FIRST logo/Vertical/CMYK/FIRST_VerticalCMYK_reverse.eps", L, true);
    fi.name = "FIRST - Vertical CMYK reverse (resmî)";
    var fy = importSvg(LOGOS + "Fikret Yuksel Egitim Vakfi/Fikret Yüksel Eğitim Vakfı/SVG/Dikey/EV D Renk Simge Beyaz Metin.svg", L,
        { "febe40": [0, 27, 85, 0], "622b7f": [75, 100, 13, 3], "384a9f": [91, 82, 1, 0], "ffffff": [0, 0, 0, 0] });
    fy.name = "Fikret Yüksel Eğitim Vakfı - Dikey, Renkli simge beyaz metin";
    LOG.push("temizlik (gorunum degismez): FIRST " + tidy(fi) + ", FYEV " + tidy(fy));
    // both at the same place along the sleeve (mirror symmetry): the middle of the range where both logos fit
    var TILT = Math.atan2(ARMPIT[0] - CUFF_I[0], ARMPIT[1] - CUFF_I[1]) * 180 / Math.PI;   // sleeve axis from vertical
    LOG.push("kol egimi " + TILT.toFixed(3) + " derece");
    var sl = [[fi, POS.firstH], [fy, POS.fyevH]], ys = 0;
    var lo = -1e9, hi = 1e9;
    for (var i = 0; i < 2; i++) { var g = bnd(sl[i][0]); sl[i].push((g[2] - g[0]) * sl[i][1] / (g[1] - g[3])); var r = sleeveSpot(sl[i][2], sl[i][1]); lo = Math.max(lo, r[3]); hi = Math.min(hi, r[4]); }
    ys = (lo + hi) / 2;   // middle of the range where both fit on the centre line: the height along the sleeve stays
                          // as before when the logos moved onto the edge (user 2026-11-28: they rose too high)
    for (var i = 0; i < 2; i++) {
        var it = sl[i][0], h = sl[i][1], w = sl[i][2];
        var sp = sleeveSpot(w, h, ys, true), sx = i == 0 ? sp[0] : -sp[0];
        fit(it, 0, h, AF + sx, sp[1] + DY);
        // the same logo seen from behind: the same sleeve lies on the other side of the back view
        var bk = it.duplicate(L, ElementPlacement.PLACEATEND); bk.name = it.name + " (arka görünüm)";
        bk.translate(AB - sx - (AF + sx), 0);
        it.rotate((i == 0 ? -1 : 1) * TILT, true, true, true, true, Transformation.CENTER);
        bk.rotate((i == 0 ? 1 : -1) * TILT, true, true, true, true, Transformation.CENTER);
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
