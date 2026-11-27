// Turkish flag geometry (Türk Bayrağı Tüzüğü), shared by forma.jsx and bayrak.jsx (#include).
// G height, L = 1.5 G; outer crescent circle centre 1/2 G from the hoist, diameter 1/2 G; inner circle centre 1/16 G
// further, diameter 2/5 G; star circle diameter 1/4 G, its left edge 1/3 G from the left edge of the inner circle; one
// star point towards the hoist on the centre line. Checked against the Wikimedia construction (edge pixels only).
// Round badge: the same crescent and star (same G) in a red circle of diameter G centred on the visible crescent + star
// group: the crescent's left edge and the star's two right-hand points (R cos 36 right of its centre; the star points
// towards the hoist) are equally far (0.164 G) from the circle.
function arc(cx, cy, r, a0, a1) {  // anchors with handles; angles in degrees, counter-clockwise when a1 > a0
    var n = Math.ceil(Math.abs(a1 - a0) / 90), d = (a1 - a0) / n, k = 4 / 3 * Math.tan(d * Math.PI / 720), pts = [];
    for (var i = 0; i <= n; i++) {
        var a = (a0 + d * i) * Math.PI / 180, x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
        var tx = -Math.sin(a) * r * k, ty = Math.cos(a) * r * k;
        pts.push({ p: [x, y], i: [x - tx, y - ty], o: [x + tx, y + ty] });
    }
    return pts;
}
function bezPath(layer, pts) {
    var p = layer.pathItems.add();
    for (var i = 0; i < pts.length; i++) {
        var q = p.pathPoints.add();
        q.anchor = pts[i].p; q.leftDirection = pts[i].i || pts[i].p; q.rightDirection = pts[i].o || pts[i].p;
        q.pointType = PointType.CORNER;
    }
    p.closed = true; p.stroked = false;
    return p;
}
// x positions relative to the hoist, in G
var FLAG = { xo: 0.5, ro: 0.25, xi: 0.5625, ri: 0.2, R: 0.125 };
FLAG.sx = FLAG.xi - FLAG.ri + 1 / 3 + FLAG.R;                           // star centre 0.8208 G
FLAG.cx = ((FLAG.xo - FLAG.ro) + (FLAG.sx + FLAG.R * Math.cos(Math.PI / 5))) / 2;  // round badge centre 0.5860 G
// Draws the flag into a new group in layer; (cx, cy) is the centre of the rectangle (round = false) or of the circle
function turkFlag(layer, cx, cy, G, red, white, round) {
    var grp = layer.groupItems.add();
    var x0 = round ? cx - FLAG.cx * G : cx - 0.75 * G;
    var bg = round ? grp.pathItems.ellipse(cy + G / 2, cx - G / 2, G, G) : grp.pathItems.rectangle(cy + G / 2, x0, 1.5 * G, G);
    bg.stroked = false; bg.fillColor = red; bg.name = "Zemin";
    // crescent: outer circle minus inner circle, one closed path; tips where the two circles meet (x 0.71125 G)
    var xo = x0 + FLAG.xo * G, ro = FLAG.ro * G, xi = x0 + FLAG.xi * G, ri = FLAG.ri * G;
    var xt = (ro * ro - ri * ri + xi * xi - xo * xo) / (2 * (xi - xo)), yt = Math.sqrt(ro * ro - (xt - xo) * (xt - xo));
    var ao = Math.atan2(yt, xt - xo) * 180 / Math.PI, ai = Math.atan2(yt, xt - xi) * 180 / Math.PI;
    var outer = arc(xo, cy, ro, ao, 360 - ao), inner = arc(xi, cy, ri, -ai, -360 + ai);
    outer[outer.length - 1].o = inner[0].o; inner.shift();   // corner at the lower tip, both handles kept
    outer[0].i = inner[inner.length - 1].i; inner.pop();      // and at the upper tip
    var cr = bezPath(grp, outer.concat(inner));
    cr.fillColor = white; cr.name = "Ay";
    // star: regular five-pointed star, inner radius R cos72 / cos36, first point towards the hoist
    var R = FLAG.R * G, r = R * Math.cos(72 * Math.PI / 180) / Math.cos(36 * Math.PI / 180), sx = x0 + FLAG.sx * G, sp = [];
    for (var i = 0; i < 10; i++) {
        var a = Math.PI + i * Math.PI / 5, rr = i % 2 ? r : R;
        sp.push({ p: [sx + rr * Math.cos(a), cy + rr * Math.sin(a)] });
    }
    var st = bezPath(grp, sp);
    st.fillColor = white; st.name = "Yıldız";
    bg.zOrder(ZOrderMethod.SENDTOBACK);
    grp.name = "Türk Bayrağı" + (round ? " (daire)" : "") + " - Tüzük oranları, G = " + (Math.round(G * 100) / 100) + " pt";
    return grp;
}
