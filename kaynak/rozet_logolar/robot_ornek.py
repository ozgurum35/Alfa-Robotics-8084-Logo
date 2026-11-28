# Preview of the two vector robots alone (robot.py), large: kaynak/tmp/rozet/robot_<key>_ornek.png
#   python robot_ornek.py
import os

import pymupdf

import robot
from rozet_tasarim import Art, TMP, svg

for key, fn in (("meb", robot.meb_robot), ("alfa", robot.alfa_robot)):
    a = Art(key); R = robot.Robot(robot.Iso(1.6, 0.0, -60.0)); fn(R); R.draw(a, "Robot")
    sp = os.path.join(TMP, "robot_%s_ornek.svg" % key); svg(a, sp)
    P = R.points(); x0 = min(q[0] for q in P) - 8; x1 = max(q[0] for q in P) + 8
    y0 = min(q[1] for q in P) - 8; y1 = max(q[1] for q in P) + 8
    p = pymupdf.open(sp)[0]; W = p.rect.width; k = W / 600
    p.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(W * 0.5 + x0 * k, W * 0.5 - y1 * k, W * 0.5 + x1 * k, W * 0.5 - y0 * k)).save(
        os.path.join(TMP, "robot_%s_ornek.png" % key))
print("ok")
