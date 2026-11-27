# Turkish flag PNGs (transparent outside the shape) from the RGB PDFs made by bayrak.jsx, plus a geometry check:
# rectangle against the Wikimedia construction, round badge margins (crescent left edge / star tip to the circle).
import numpy as np
import pymupdf

D = "D:/CLAUDE/Alfa Logo/Yeniden Olusturulan/Forma/Logolar/Turk Bayragi/"
REF = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -30000 90000 60000"><path fill="#e30a17" d="m0-30000h90000v60000H0z"/><path fill="#fff" d="m41750 0 13568-4408-8386 11541V-7133l8386 11541zm925 8021a15000 15000 0 1 1 0-16042 12000 12000 0 1 0 0 16042z"/></svg>'


def pix(page, width, alpha=True):
    z = width / page.rect.width
    p = page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=alpha)
    return p, np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width, p.n)


for name in ("Turk Bayragi", "Turk Bayragi Daire"):
    page = pymupdf.open(D + name + ".pdf")[0]
    for w in (512, 1024, 2048, 4096):
        pix(page, w)[0].save(f"{D}{name} {w}px.png")
    _, a = pix(page, 1200, alpha=False)
    white = a[..., :3].min(2) > 200
    if name == "Turk Bayragi":
        rp = pymupdf.open(stream=REF, filetype="svg")[0]
        _, r = pix(rp, 1200, alpha=False)
        rw = r[..., :3].min(2) > 200
        h = min(len(white), len(rw))
        print(f"{name}: Wikimedia ile farkli beyaz piksel %{100 * (white[:h] != rw[:h]).sum() / rw.sum():.2f} (kenar)")
    else:
        g = 1200  # G in px: circle diameter = artboard width
        yy, xx = np.mgrid[0:len(white), 0:white.shape[1]]
        inside = (xx + 0.5 - g / 2) ** 2 + (yy + 0.5 - g / 2) ** 2 < (0.48 * g) ** 2  # ignore the page outside the circle
        ys, xs = np.nonzero(white & inside)
        left, right = xs.min() / g, (xs.max() + 1) / g
        print(f"{name}: ay sol kenari {left:.4f} G, yildiz ucu {1 - right:.4f} G uzakta (beklenen 0,1640 / 0,1640)")
