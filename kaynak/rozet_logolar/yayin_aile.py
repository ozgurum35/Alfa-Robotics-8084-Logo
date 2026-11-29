# Publishing files of the ALFA 202502 (meb) / ALFA FRC 8084 (frc) logo, as for the ALFA 8084 logo: the picker page (the page of kaynak/secici.py),
# the guide PDF with links to the files at the git tag, one ZIP and a preview picture.
#   python yayin_aile.py <meb|frc> <tag> [zip folder]
import glob
import json
import os
import shutil
import sys
import zipfile
from urllib.parse import quote

import pymupdf
from PIL import Image, ImageDraw

KEY, TAG = sys.argv[1:3]
NAME, SITE, ABOUT, PLATE, RED, SMALL, CREDIT = {
    "meb": ("ALFA 202502", "202502", "ALFA 202502 (MEB robot yarışması)", "plaka", ("Plaka Kırmızı", "robotun plakası"), "0,7 mm",
            "Robot çizimi goBILDA StarterBot modelinden üretildi."),
    "frc": ("ALFA FRC 8084", "frc8084", "ALFA FRC 8084 (robotlu)", "tampon", ("Tampon Kırmızı", "robotun tamponu"), "1,3 mm",
            "Robot çizimi FRC 2557 “2024 Tchaikovsky” STEP modelinden üretildi."),
}[KEY]
REPO = "https://github.com/ozgurum35/Alfa-Robotics-8084-Logo"
PAGE = "https://ozgurum35.github.io/Alfa-Robotics-8084-Logo/%s/" % SITE
BASE = "D:/CLAUDE/Alfa Logo/"
REL = "Yeniden Olusturulan/%s surum ailesi/" % NAME
ROOT = BASE + REL
SECICI, KILAVUZ = NAME + " - Logo Secici.html", NAME + " - Logo Kullanim Kilavuzu.pdf"
VARS = {"acik": "Renkli", "koyu": "Koyu zemin", "tek-l": "Tek renk lacivert", "tek-b": "Tek renk beyaz"}
SUF = {"cmyk": " - Baski CMYK.pdf", "pdf": ".pdf", "svg": ".svg", "ai": ".ai", "512": " 512px.png", "1024": " 1024px.png", "2048": " 2048px.png",
       "4096": " 4096px.png"}


def fname(folder, variant, suffix):
    p = f"{folder}/{variant}/{NAME} - {folder} - {variant}{suffix}"
    assert os.path.exists(ROOT + p), p
    return p


def rname(ground, suffix):
    p = f"Rozet A4/{NAME} - Rozet A4 70 mm - {ground} zemin{suffix}"
    assert os.path.exists(ROOT + p), p
    return p


def pname(ground, size):
    p = f"Profil/{NAME} - Profil {ground} {size}px.png"
    assert os.path.exists(ROOT + p), p
    return p


# ------------------------------------------------------------------ picker
def secici():
    src = open(BASE + "kaynak/secici.py", encoding="utf-8").read()
    ns = {}
    for name in ("GROUNDS", "USES", "ROZET"):                # the same questions and wording
        a = src.index("\n" + name + " = ") + 1; b = src.index("\n\n", a) if name == "ROZET" else src.index("\n" + {"GROUNDS": "USES", "USES": "# step 3"}[name], a)
        exec(src[a:b].split("\nSHAPES")[0], ns)
    html = src[src.index('HTML = r"""') + len('HTML = r"""'):]; html = html[:html.index('"""')]
    def rep(a, b, n=1):
        nonlocal html
        assert html.count(a) == n, (html.count(a), a); html = html.replace(a, b)
    rep("ALFA Robotics 8084 – Logo Seçici", NAME + " – Logo Seçici", 2)
    rep("Üç soruyu sırayla yanıtlayın", "İki soruyu yanıtlayın")
    rep("Yukarıdaki üç soruyu yanıtlayınca", "Yukarıdaki iki soruyu yanıtlayınca")
    rep('<section id="s1">', '<section id="s1" hidden>')
    rep('<span class="no">2</span>', '<span class="no">1</span>'); rep('<span class="no">3</span>', '<span class="no">2</span>')
    rep("const st = { logo: null,", 'const st = { logo: "logo",'); rep("st.logo = st.ground = st.use = null", "st.ground = st.use = null")
    rep("ALFA 8084 - ${folder} ${D.ver} - ${variant}${suffix}", NAME + " - ${folder} - ${variant}${suffix}")
    rep("ALFA 8084 - Rozet A4 70 mm ${D.ver} - ${sheet}", NAME + " - Rozet A4 70 mm - ${sheet}")
    rep(' + (L.id !== "amblem" ? ` (rozet sayfası amblemle hazırlandı)` : "")', "")
    a = html.index('<p style="margin:8px 0 0">Telefon ve bilgisayar'); b = html.index("</p>", a) + 5; html = html[:a] + html[b:]
    rep("ALFA%208084%20-%20Logo%20Kullanim%20Kilavuzu.pdf", quote(KILAVUZ))
    rep("ALFA Robotics 8084 · Logo __VER__", NAME + " · Logo " + TAG)
    P = [pname(c, s) for c, s in (("beyaz", 1080), ("beyaz", 4096), ("lacivert", 1080), ("lacivert", 4096), ("beyaz", 400), ("beyaz", 2048), ("lacivert", 400), ("lacivert", 2048))]
    B = [rname(c, s) for c in ("Beyaz", "Lacivert") for s in (" - Baski CMYK.pdf", ".pdf")]
    for i, p in enumerate(P):
        html = html.replace(f"__P{i}__", quote(p))
    for i, p in enumerate(B):
        html = html.replace(f"__B{i}__", quote(p))
    html = html.replace("__RZTREE__", f"{REPO}/tree/{TAG}/" + quote(REL + "Rozet A4"))
    R = ns["ROZET"]
    for f in R["files"]:
        for c in set(R["sheets"].values()):
            rname(c, f["suffix"])
    shapes = [("", "Yuvarlak, zeminsiz", "Dairenin dışı saydam."), (" Kare", "Kare içinde", "Dolu kare zemin.")]
    for _, _, _, files in ns["USES"]:
        for suf, _, _ in files:
            for sh, _, _ in shapes:
                for v in VARS.values():
                    fname("Logo" + sh, v, suf)
    data = dict(ver=TAG, logos=[dict(id="logo", folder="Logo", title=NAME, hint="", variants=VARS)],
                grounds=[dict(id=i, title=t, hint=h, dark=d) for i, t, h, d in ns["GROUNDS"]],
                uses=[dict(id=i, title=t, hint=h, files=[dict(suffix=s, label=l, note=n) for s, l, n in fs]) for i, t, h, fs in ns["USES"]] + [R],
                shapes=[dict(suffix=s, title=t, hint=h) for s, t, h in shapes])
    html = html.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    assert "__" not in html, "placeholder left"
    open(ROOT + SECICI, "w", encoding="utf-8", newline="\n").write(html)
    print(SECICI, len(html) // 1024, "KB")


# ------------------------------------------------------------------ guide
def kilavuz():
    IMG = BASE + "kaynak/tmp/kilavuz_%s/" % KEY; os.makedirs(IMG, exist_ok=True)
    for f in ("segoeui.ttf", "segoeuib.ttf"):
        shutil.copy("C:/Windows/Fonts/" + f, IMG + f)
    NAVY, WHITE, GREY = (0, 58, 111), (255, 255, 255), (236, 240, 244)
    src = open(BASE + "kaynak/kilavuz.py", encoding="utf-8").read()
    css = src[src.index('CSS = """') + 9:]; css = css[:css.index('"""')]
    url = lambda p: f"{REPO}/raw/{TAG}/{quote(REL + p)}"
    tree = lambda p: f"{REPO}/tree/{TAG}/{quote(REL + p)}"
    A = lambda p, t: f'<a href="{url(p)}">{t}</a>'
    L = lambda v, k, t, f="Logo": A(fname(f, v, SUF[k]), t)
    RL = lambda c, s, t: A(rname(c, s), t)

    def card(p, bg, name, size):
        im = Image.open(ROOT + p).convert("RGBA")
        if "Rozet" in p:
            im = im.crop((0, 0, im.width, im.height * 34 // 100))
        im.thumbnail((size[0] - 16, size[1] - 12)); c = Image.new("RGBA", size, bg + (255,))
        c.alpha_composite(im, ((size[0] - im.width) // 2, (size[1] - im.height) // 2))
        ImageDraw.Draw(c).rectangle((0, 0, size[0] - 1, size[1] - 1), outline=(210, 216, 222), width=2)
        c.convert("RGB").save(IMG + name)
    G = {"Renkli": WHITE, "Koyu zemin": NAVY, "Tek renk lacivert": WHITE, "Tek renk beyaz": NAVY}
    for i, (v, bg) in enumerate(G.items()):
        card(fname("Logo", v, SUF["1024"]), bg, f"v{i}.png", (520, 300)); card(fname("Logo", v, SUF["512"]), bg, f"t{i}.png", (240, 150))
    card(pname("beyaz", 400), GREY, "pw.png", (240, 150)); card(pname("lacivert", 400), GREY, "pn.png", (240, 150))
    card(rname("Beyaz", " 300dpi.png"), GREY, "rz.png", (240, 150)); card(rname("Lacivert", " 300dpi.png"), GREY, "rl.png", (240, 150))
    card(fname("Logo Kare", "Koyu zemin", SUF["512"]), GREY, "tk.png", (240, 150))
    Image.open(ROOT + fname("Logo", "Koyu zemin", SUF["512"])).convert("RGBA").resize((200, 200), Image.LANCZOS).save(IMG + "head.png")
    COLS = [("ALFA Lacivert", "#003A6F", "0 58 111", "100 82 36 23", "zemin, kurt"), ("ALFA Açık Mavi", "#63C4F2", "99 196 242", "58 4 1 0", "halka, kurt"),
            ("ALFA Buz", "#D0E9E8", "208 233 232", "22 2 12 0", "kurt tüyleri"), ("Beyaz", "#FFFFFF", "255 255 255", "0 0 0 0", "yazı, kontur"),
            (RED[0], "#D62027", "214 32 39", None, RED[1])]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rozet_tasarim as T
    COLS[4] = COLS[4][:3] + (" ".join(str(v) for v in T._cmyk((214, 32, 39))),) + COLS[4][4:]
    for i, c in enumerate(COLS):
        im = Image.new("RGB", (160, 110), c[1]); ImageDraw.Draw(im).rectangle((0, 0, 159, 109), outline=(210, 216, 222), width=2); im.save(IMG + f"s{i}.png")
    pic = lambda n, to, w=92: f'<a href="{tree(to)}"><img src="{n}.png" width="{w}"/></a>'
    P = {"t0": "Logo/Renkli", "t1": "Logo/Koyu zemin", "t2": "Logo/Tek renk lacivert", "t3": "Logo/Tek renk beyaz", "pw": "Profil", "pn": "Profil", "rz": "Rozet A4",
         "rl": "Rozet A4", "tk": "Logo Kare"}

    def need(rows):
        r = "".join(f'<tr class="{"z" if i % 2 else ""}"><td class="t">{" ".join(pic(n, P[n]) for n in th.split())}</td><td><b>{t}</b><br/><span class="note">{n_}</span></td>'
                    f'<td class="dl">{lk}</td></tr>' for i, (th, t, n_, lk) in enumerate(rows))
        return f'<table><tr><th style="width:192pt">Logo</th><th>Ne yapacaksınız?</th><th style="width:150pt">Tıklayın, dosya insin</th></tr>{r}</table>'
    SCREEN = [("pw pn", "Profil fotoğrafı", "Kare; yuvarlak kırpılınca logo ortada kalır.", A(pname("beyaz", 1080), "Beyaz zeminli") + " · " + A(pname("lacivert", 1080), "Lacivert zeminli")),
              ("t0 t1", "Sunum, Word, Canva", "Açık sayfada Renkli, koyu sayfada Koyu zemin.", L("Renkli", "1024", "Açık sayfa için") + " · " + L("Koyu zemin", "1024", "Koyu sayfa için")),
              ("t0 t1", "Sosyal medya, video, kapak", "Büyük ve net görsel.", L("Renkli", "4096", "Açık zemin için") + " · " + L("Koyu zemin", "4096", "Koyu zemin için"))]
    PRINT = [("t0 t1", "Afiş, broşür, tişört", "Matbaaya bu dosyayı gönderin.", L("Renkli", "cmyk", "Açık zemin") + " · " + L("Koyu zemin", "cmyk", "Koyu zemin")),
             ("rz rl", "Rozet (rozet makinesi)", "A4'te 6 rozet: kesim 70 mm, logo 52 mm. Ölçek %100 (Gerçek boyut).",
              RL("Beyaz", " - Baski CMYK.pdf", "Beyaz zemin") + " · " + RL("Lacivert", " - Baski CMYK.pdf", "Lacivert zemin") + '<br/><span class="note">Ev / ofis yazıcısı: </span>'
              + RL("Beyaz", ".pdf", "Beyaz") + " · " + RL("Lacivert", ".pdf", "Lacivert")),
             ("tk", "Çıkartma, kare alan", "Logo hazır kare zeminin içinde.", L("Renkli", "cmyk", "Kare, beyaz", "Logo Kare") + " · " + L("Koyu zemin", "cmyk", "Kare, lacivert", "Logo Kare")),
             ("t2 t3", "Tek renkli baskı, kesim", "Işıma, derinlik ve devre hatları olmadan.",
              L("Tek renk lacivert", "cmyk", "Lacivert") + " · " + L("Tek renk beyaz", "cmyk", "Beyaz") + "<br/>" + L("Tek renk lacivert", "svg", "Kesim dosyası (SVG)")),
             ("t0", "Tasarımcıya vermek", "Adobe Illustrator kaynağı.", L("Renkli", "ai", "Kaynak dosya"))]
    WHERE = [["Beyaz ve açık zeminler", "Belge, sunum, web, afiş"], ["Lacivert, siyah, koyu zeminler", "Beyaz kenar logoyu ayırır"],
             ["Tek mürekkeple baskı, damga", "Açık zemin"], ["Koyu zeminde tek renk", "Beyaz serigrafi, folyo"]]
    cells = []
    for i, v in enumerate(G):
        lk = " · ".join(L(v, k, t) for k, t in (("ai", "AI"), ("pdf", "PDF"), ("cmyk", "Baskı CMYK PDF"), ("svg", "SVG"), ("1024", "PNG 1024"), ("4096", "PNG 4096")))
        cells.append(f'<td class="c"><a href="{tree("Logo/" + v)}"><img src="v{i}.png" width="245"/></a><h3><a href="{tree("Logo/" + v)}">{v} ›</a></h3><ul>'
                     + "".join(f"<li>{w}</li>" for w in WHERE[i]) + f'</ul><div class="lk"><a href="{tree("Logo/" + v)}">Klasörü aç</a> &nbsp;|&nbsp; Dosya: {lk}</div></td>')
    grid = "<table>" + "".join("<tr>" + "".join(cells[k:k + 2]) + "</tr>" for k in (0, 2)) + "</table>"
    step = lambda no, t, cs: f'<h2><span class="no">{no}</span> {t}</h2><table><tr>' + "".join(f'<td class="s">{p}<br/><b>{h}</b><br/><span class="note">{n}</span></td>' for p, h, n in cs) + "</tr></table>"
    PAGES = [
        ("Önce burayı okuyun: doğru dosya", f"""<p>Bu kılavuz, {ABOUT} logosunun hangi dosyasını nerede kullanacağınızı gösterir. <b>Mavi yazılara tıklayınca dosya iner</b>
(internet gerekir). Aynı dosyalar ZIP'in içinde de aynı adlarla durur.</p>
<p class="box"><b>Daha kolayı:</b> ZIP'teki <b>{SECICI}</b> dosyasına çift tıklayın ya da <a href="{PAGE}">internetten açın</a>; iki soruyu yanıtlayınca dosyalar hazır çıkar.</p>
{step(1, "Zemin ne renk?", [(pic("t0", P["t0"], 120), "Açık zemin → Renkli", "Beyaz kâğıt, açık renk kumaş, açık sayfa."), (pic("t1", P["t1"], 120), "Koyu zemin → Koyu zemin", "Lacivert, siyah, koyu fotoğraf."),
 (pic("t2", P["t2"], 120), "Tek renk → Tek renk", "Tek mürekkeple baskı, damga, kesim.")])}
<h2><span class="no">2</span> Nerede kullanılacak?</h2>
<table><tr><th style="width:150pt">Kullanım</th><th style="width:120pt">Dosya türü</th><th>Açıklama</th></tr>
<tr><td><b>Ekranda</b></td><td class="f">PNG</td><td>Her programda açılır; sayı büyüdükçe (512 → 4096) resim büyür.</td></tr>
<tr class="z"><td><b>Matbaada, kumaşta</b></td><td class="f">Baskı CMYK PDF</td><td>Baskı renkleriyle hazırlandı; matbaaya bunu gönderin.</td></tr>
<tr><td><b>Kesim, tasarım</b></td><td class="f">SVG veya AI</td><td>Vektör; istenen boyuta bozulmadan büyür.</td></tr>
<tr class="z"><td><b>Rozet</b></td><td class="f">Rozet A4 sayfası</td><td>Kesim 70 mm, logo 52 mm; beyaz ve lacivert zemin.</td></tr></table>
<p class="box"><b>Kararsız mısınız?</b> {L("Renkli", "1024", "Renkli – PNG 1024")} · koyu zemin için {L("Koyu zemin", "1024", "Koyu zemin – PNG 1024")}</p>"""),
        ("Ne yapacaksınız?", f"<h2>Ekranda</h2>{need(SCREEN)}<h2 style='margin-top:10pt'>Baskı, kesim, tasarım</h2>{need(PRINT)}"),
        ("Logo sürümleri", f"<p>Her sürümün kare zeminli hali de vardır: <a href='{tree('Logo Kare')}'>Logo Kare klasörü</a>.</p>{grid}"),
        ("Renkler, en küçük boyut, kurallar", "<table><tr><th></th><th>Renk</th><th>HEX</th><th>RGB</th><th>CMYK</th></tr>" + "".join(
            f'<tr class="{"z" if i % 2 else ""}"><td><img src="s{i}.png" width="46"/></td><td><b>{n}</b><br/>{u}</td><td>{h}</td><td>{r}</td><td>{c}</td></tr>' for i, (n, h, r, c, u) in enumerate(COLS)) + """</table>
<p class="note">İlk üç renk ALFA Robotics logosunun renkleridir (CMYK: Coated FOGRA39). Işıma ve devre Lacivert ile Açık Mavinin karışımıdır; derinlik laciverdin koyusudur; robot parçaları model renklerindedir.</p>
<h2 style="margin-top:8pt">En küçük boyut</h2>
<table><tr><th>Kullanım</th><th>En az</th><th>Not</th></tr><tr><td>Ekran</td><td>128 px</td><td>64 px ve altında robot, """ + PLATE + """ yazısı ve devre okunmaz.</td></tr>
<tr class="z"><td>Baskı</td><td>52 mm</td><td>52 mm'de """ + PLATE + " yazısı " + SMALL + """, devre hattı 0,16 mm: baskıdan önce tek kopya deneyin.</td></tr></table>
<h2 style="margin-top:8pt">Yapmayın</h2><ul><li>Germeyin, sıkıştırmayın, döndürmeyin.</li><li>Renkleri değiştirmeyin.</li><li>Işıma, gölge ya da kontur eklemeyin.</li>
<li>Kurdu, robotu ya da yazıyı ayırıp yeniden düzenlemeyin.</li><li>Renkli sürümü koyu zemine koymayın; Koyu zemin sürümünü kullanın.</li></ul>
<p class="note">AI, PDF, SVG ve EPS dosyalarında yazı tipi, resim ya da saydamlık yoktur; yazıların tamamı vektör çizimdir. """ + CREDIT + """</p>"""),
    ]
    doc = pymupdf.open(); A4 = pymupdf.paper_rect("a4"); arch = pymupdf.Archive(IMG)
    for n, (title, body) in enumerate(PAGES, 1):
        pg = doc.new_page(width=A4.width, height=A4.height)
        pg.draw_rect(pymupdf.Rect(0, 0, A4.width, 78), color=None, fill=tuple(c / 255 for c in NAVY))
        pg.draw_rect(pymupdf.Rect(0, 78, A4.width, 81), color=None, fill=(99 / 255, 196 / 255, 242 / 255))
        pg.insert_image(pymupdf.Rect(A4.width - 100, 6, A4.width - 34, 72), filename=IMG + "head.png")
        pg.insert_htmlbox(pymupdf.Rect(40, 16, A4.width - 110, 76), f'<div style="color:#9fd9f6;font-size:9pt">{NAME} · LOGO KULLANIM KILAVUZU · {TAG}</div>'
                          f'<div style="color:#ffffff;font-size:20pt;font-weight:bold">{title}</div>', css=css, archive=arch)
        spare, _ = pg.insert_htmlbox(pymupdf.Rect(40, 98, A4.width - 40, A4.height - 46), body, css=css, archive=arch, scale_low=1)
        if spare < 0:
            raise SystemExit(f"sayfa {n} taştı: {title}")
        pg.insert_htmlbox(pymupdf.Rect(40, A4.height - 34, A4.width - 40, A4.height - 18), f'<div style="font-size:8pt;color:#8a95a1">{NAME} – Logo Kullanım Kılavuzu · '
                          f'<a href="{REPO}/releases/tag/{TAG}">GitHub sürüm sayfası</a> · Sayfa {n} / {len(PAGES)}</div>', css=css, archive=arch)
    doc.set_metadata({"title": NAME + " – Logo Kullanım Kılavuzu", "author": "ALFA Robotics 8084", "subject": f"Logo {TAG}"})
    doc.save(ROOT + KILAVUZ, garbage=4, deflate=True)
    print(KILAVUZ, len(doc), "sayfa,", sum(len(p.get_links()) for p in doc), "bağlantı")
    o = Image.new("RGB", (1000, 1420))
    for i, p in enumerate(doc):
        px = p.get_pixmap(dpi=61); im = Image.frombytes("RGB", (px.width, px.height), px.samples); im = im.resize((500, 707)); o.paste(im, (i % 2 * 500, i // 2 * 710))
    o.save(BASE + "kaynak/tmp/kilavuz_%s/kontrol.png" % KEY)


def paket(out):
    z = f"{out}/{NAME.replace(" ", "-")}-Logo-{TAG.split('-')[1]}.zip"; files = sorted(f for f in glob.glob(ROOT + "**/*", recursive=True) if os.path.isfile(f))
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for x in files:
            f.write(x, NAME + " Logo/" + os.path.relpath(x, ROOT).replace("\\", "/"))
    print(z, len(files), "dosya, %.0f MB" % (os.path.getsize(z) / 1e6))
    o = Image.new("RGB", (1600, 820), (236, 240, 244))
    for i, (v, bg) in enumerate((("Renkli", (255, 255, 255)), ("Koyu zemin", (0, 58, 111)))):
        ImageDraw.Draw(o).rectangle((i * 800, 0, i * 800 + 799, 819), fill=bg)
        q = Image.open(ROOT + fname("Logo", v, SUF["1024"])).convert("RGBA").resize((740, 740), Image.LANCZOS); o.paste(q, (i * 800 + 30, 40), q)
    o.save(f"{out}/Onizleme-{TAG}.jpg", quality=90)


if __name__ == "__main__":
    secici(); kilavuz()
    if len(sys.argv) > 3:
        paket(sys.argv[3])
