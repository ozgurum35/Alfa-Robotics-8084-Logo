# Shared glyph outlines (Myriad Pro from the Acrobat install, read with fontTools; GPOS kerning) for drawing text
# as vector paths without a font: used by okul_logo.py (school badge) and arka_yazi.py (jersey back text).
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

FONTS = "C:/Program Files/Adobe/Acrobat DC/Acrobat/WebResources/Resource1/OWP/default/fonts/MyriadPro-"


class Font:
    def __init__(self, style):
        self.t = TTFont(FONTS + style + ".otf"); self.gs = self.t.getGlyphSet(); self.cmap = self.t.getBestCmap()
        self.kern = {}; self.cls = []
        gpos = self.t['GPOS'].table
        idx = [i for fr in gpos.FeatureList.FeatureRecord if fr.FeatureTag == 'kern' for i in fr.Feature.LookupListIndex]
        for li in sorted(set(idx)):
            for st in gpos.LookupList.Lookup[li].SubTable:
                if st.LookupType == 9: st = st.ExtSubTable
                if st.Format == 1:
                    for g, ps in zip(st.Coverage.glyphs, st.PairSet):
                        for r in ps.PairValueRecord:
                            v = r.Value1.XAdvance if r.Value1 and hasattr(r.Value1, 'XAdvance') else 0
                            self.kern.setdefault((g, r.SecondGlyph), v or 0)
                else:
                    self.cls.append(st)

    def glyph(self, ch): return self.cmap[ord(ch)]

    def pair(self, a, b):
        if (a, b) in self.kern: return self.kern[(a, b)]
        for st in self.cls:
            if a not in st.Coverage.glyphs: continue
            c1 = st.ClassDef1.classDefs.get(a, 0); c2 = st.ClassDef2.classDefs.get(b, 0)
            v = st.Class1Record[c1].Class2Record[c2].Value1
            x = getattr(v, 'XAdvance', 0) if v else 0
            if x: return x
            return 0
        return 0

    def contours(self, g):
        pen = RecordingPen(); self.gs[g].draw(pen)
        out, cur = [], None
        for op, args in pen.value:
            if op == 'moveTo': cur = [[args[0], None, None]]
            elif op == 'lineTo': cur.append([args[0], None, None])
            elif op == 'curveTo':
                assert len(args) == 3, 'multi-segment curve'
                cur[-1][2] = args[0]; cur.append([args[2], args[1], None])
            elif op in ('closePath', 'endPath'):
                if len(cur) > 1 and cur[-1][0] == cur[0][0]:        # explicit close: merge duplicate end point
                    cur[0][1] = cur[-1][1]; cur.pop()
                out.append(cur); cur = None
        return out


def layout(font, text, size, track):
    gl = [font.glyph(c) for c in text]
    adv = [font.gs[g].width * size / 1000 for g in gl]
    pos, x = [], 0.0
    for i, g in enumerate(gl):
        pos.append(x)
        x += adv[i] + track + (font.pair(g, gl[i + 1]) * size / 1000 if i + 1 < len(gl) else 0)
    return gl, adv, pos
