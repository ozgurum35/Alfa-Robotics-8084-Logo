# A STEP assembly (XCAF) as triangles with the file's own colours, face by face: mesh.npz (T float32 (n,3,3) mm in
# world coordinates, C uint8 (n,3) sRGB as written in the file, H bool: has a colour of its own, F int32: face number) + mesh.json (name,
# path and triangle range of every part instance).
#   kaynak/tmp/ocpenv/Scripts/python step_renkli_oku.py file.step out_dir
import json
import os
import sys
import time

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_AsciiString, TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label, TDF_Tool
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_ColorTool, XCAFDoc_ColorType, XCAFDoc_DocumentTool
from OCP.collections import Sequence_TDF_Label

t0 = time.time()
log = lambda *a: print(*a, round(time.time() - t0, 1), flush=True)
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True)
log("read", r.ReadFile(sys.argv[1])); r.Transfer(doc); log("transfer")
ST = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
TYPES = (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen)


def name(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else ""


def entry(lab):
    s = TCollection_AsciiString(); TDF_Tool.Entry_s(lab, s)
    return s.ToCString()


def colour(lab):
    c = Quantity_Color()
    for t in TYPES:
        if XCAFDoc_ColorTool.GetColor_s(lab, t, c):
            v = c.Values(Quantity_TOC_sRGB)
            return tuple(int(round(255 * float(x))) for x in v)
    return None


def faces(sh):
    ex = TopExp_Explorer(sh, TopAbs_FACE)
    while ex.More():
        yield TopoDS.Face(ex.Current()); ex.Next()


CACHE = {}


def proto(lab):
    """Local triangles of a part and their colours (-1 where the part's own label gives none)."""
    e = entry(lab)
    if e in CACHE:
        return CACHE[e]
    sh = ST.GetShape_s(lab); BRepMesh_IncrementalMesh(sh, 0.8, False, 0.35, True)
    sub = Sequence_TDF_Label(); ST.GetSubShapes_s(lab, sub); own = {}
    cs = []
    for i in range(1, sub.Length() + 1):
        c = colour(sub.Value(i))
        if c:
            s = ST.GetShape_s(sub.Value(i)); cs.append((sum(1 for _ in faces(s)), c, s))
    for n, c, s in sorted(cs, key=lambda q: -q[0]):         # bodies first, single faces last (they win)
        for f in faces(s):
            own[hash(f)] = own.get(hash(f), []) + [(f, c)]
    base = colour(lab); T, C, FN = [], [], []
    for f in faces(sh):
        L = TopLoc_Location(); tri = BRep_Tool.Triangulation_s(f, L)
        if tri is None:
            continue
        c = base
        for g, q in own.get(hash(f), []):
            if g.IsSame(f):
                c = q
        tr = L.Transformation()
        P = np.array([(p.X(), p.Y(), p.Z()) for p in (tri.Node(i).Transformed(tr) for i in range(1, tri.NbNodes() + 1))])
        I = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)]) - 1
        if f.Orientation() == TopAbs_REVERSED:
            I = I[:, ::-1]
        T.append(P[I]); FN.append(np.full(len(I), len(FN))); C.append(np.full((len(I), 3), -1 if c is None else 0, int) if c is None else np.tile(c, (len(I), 1)))
    CACHE[e] = (np.concatenate(T), np.concatenate(C), np.concatenate(FN)) if T else (np.zeros((0, 3, 3)), np.zeros((0, 3), int), np.zeros(0, int))
    return CACHE[e]


inst = []


def walk(lab, loc, path, inh):
    if ST.IsReference_s(lab):
        ref = TDF_Label(); ST.GetReferredShape_s(lab, ref)
        return walk(ref, loc.Multiplied(ST.GetLocation_s(lab)), path + [name(lab) or name(ref)], colour(lab) or inh)
    if ST.IsAssembly_s(lab):
        kids = Sequence_TDF_Label(); ST.GetComponents_s(lab, kids); c = colour(lab) or inh
        for i in range(1, kids.Length() + 1):
            walk(kids.Value(i), loc, path, c)
    else:
        inst.append((path, name(lab), lab, loc, inh))


roots = Sequence_TDF_Label(); ST.GetFreeShapes(roots)
for i in range(1, roots.Length() + 1):
    walk(roots.Value(i), TopLoc_Location(), [name(roots.Value(i))], None)
log("parts", len(inst))
T, C, H, FF, M, n, nf = [], [], [], [], [], 0, 0
for k, (path, nm, lab, loc, inh) in enumerate(inst):
    t, c, fn = proto(lab); g = loc.Transformation()
    A = np.array([[g.Value(i, j) for j in range(1, 5)] for i in range(1, 4)])
    w = t @ A[:, :3].T + A[:, 3]
    if np.linalg.det(A[:, :3]) < 0:
        w = w[:, ::-1]
    c = c.copy(); no = c[:, 0] < 0
    if inh:
        c[no] = inh
    H.append(~no | bool(inh)); c[c < 0] = 160
    FF.append((fn + nf).astype(np.int32)); nf += int(fn.max()) + 1 if len(fn) else 0
    T.append(w.astype(np.float32)); C.append(c.astype(np.uint8))
    M.append(dict(name=nm, path=" / ".join(path), t=[n, n + len(w)])); n += len(w)
    if k % 300 == 0:
        log("mesh", k, n)
os.makedirs(sys.argv[2], exist_ok=True)
np.savez(os.path.join(sys.argv[2], "mesh.npz"), T=np.concatenate(T), C=np.concatenate(C), H=np.concatenate(H), F=np.concatenate(FF))
json.dump(M, open(os.path.join(sys.argv[2], "mesh.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
log("done", n)
