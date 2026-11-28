# The badge wolf (user 2026-11-28: the wolf of the ALFA 8084 source badge): paths from kurt_veri.json, made by
# kurt_kaynak.py from the source wolf's measured shapes; mirror-symmetric about x = 0 (local units, y up). The eyes
# and the red flame turning into circuit tracks are drawn as geometry by kurt_alev.py (the traced eye layers of the
# data are not used). head() places it in the badge (scale s, axis at x = dx, shifted by dy).
#   python kurt.py   -> kaynak/tmp/rozet/kurt_onizleme.png (the head alone, large)
import json
import os

from rozet_tasarim import Art, ccw, flat, save_preview_only

HERE = os.path.dirname(os.path.abspath(__file__))
POS = dict(s=1.0, dx=0.0, dy=0.0)


def data():
    return json.load(open(os.path.join(HERE, "kurt_veri.json"), encoding="utf-8"))


def place_node(n):
    f = lambda q: (POS["dx"] + q[0] * POS["s"], POS["dy"] + q[1] * POS["s"])
    return {"p": f(n["p"]), "i": f(n["i"]), "o": f(n["o"])}


def border_polygon(s, dx, dy):
    """The outer edge of the head's border, flattened (for clearance checks)."""
    POS.update(s=s, dx=dx, dy=dy)
    it = [d for d in data()["layers"] if d["name"] == "Kenar"][0]
    sub = [place_node(n) for n in it["subs"][0]]
    return [tuple(p) for p in flat(ccw(sub), 12)]


def head(art, gname="Kurt", s=1.0, dx=0.0, dy=0.0):
    import kurt_alev
    POS.update(s=s, dx=dx, dy=dy)
    D = data()
    g = art.group(gname)
    for it in D["layers"]:
        if it["name"].startswith("Göz") and not kurt_alev.EYES[kurt_alev.OPT["eye"]].get("traced"):
            continue
        Art.item(g, it["name"], it["color"], [[place_node(n) for n in sub] for sub in it["subs"]], sym=dx)
    for name, col, subs in kurt_alev.items(D["meta"]):
        Art.item(g, name, col, [[place_node(n) for n in sub] for sub in subs], sym=dx)
    if kurt_alev.OPT["flame"] == "yok":                      # user 2026-11-28: no flame ("alevi iptal edelim")
        return g
    gl = art.group("Alev ışıltısı")                          # the flame: a soft glow image over the head
    png = os.path.join(HERE, "alev_isilti.png")
    gl["image"] = {"file": png.replace("\\", "/"), "rect": (kurt_alev.glow_src if kurt_alev.OPT["flame"] == "kaynak" else kurt_alev.glow)(D["meta"], lambda q: place_node({"p": q, "i": q, "o": q})["p"], png)}
    return g


if __name__ == "__main__":
    a = Art("kurt"); head(a); save_preview_only(a, "kurt", (-190, -200, 380, 380))
