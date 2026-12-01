# Export the active part's display tessellation to OBJ + MTL for the Blender renders, one material group per
# appearance: face render material > face colour > body render material > body colour. SW model coordinates
# (metres, Y up) - Blender's OBJ importer turns Y-up into Z-up.
#   g = dict(globals()); g.update(MESH_OUT=r"...\renders\mesh\body.obj", TESS_DEV=None); exec(open(...).read(), g)
import json
import time
from pathlib import Path

t0 = time.time()
OUT = Path(globals()["MESH_OUT"])
OUT.parent.mkdir(parents=True, exist_ok=True)
_dp = globals().get("DOC_PATH")                       # a part opened by the assembly may not activate
md_e = typed(sw.GetOpenDocumentByName(_dp) if _dp else sw.ActiveDoc, "IModelDoc2")
assert md_e is not None and (not _dp or md_e.GetPathName().lower() == _dp.lower()), f"document {_dp}"
ext_e = typed(md_e.Extension, "IModelDocExtension")
part_e = typed(md_e, "IPartDoc")
dev = globals().get("TESS_DEV")
if dev:
    ext_e.SetUserPreferenceInteger(44, 0, 3)          # swImageQualityShaded = custom
    ext_e.SetUserPreferenceDouble(32, 0, float(dev))  # swImageQualityShadedDeviation
    md_e.ForceRebuild3(False)
    md_e.GraphicsRedraw2()


def _hex(v):
    return "%02x%02x%02x" % tuple(max(0, min(255, round(c * 255))) for c in v[:3])


def _fkey(f):
    return (round(f.GetArea() * 1e6 / 2.0),) + tuple(round(v * 1000) for v in f.GetBox())


body_key, face_key, mtl = {}, {}, {}
for r in ext_e.GetRenderMaterials2(1, None) or ():
    r = typed(r, "IRenderMaterial")
    stem = Path(r.FileName).stem.replace(" ", "_")
    c = r.PrimaryColor
    rgb = "%02x%02x%02x" % (c & 255, (c >> 8) & 255, (c >> 16) & 255)
    key = f"rm_{stem}_{rgb}_t{int(round(r.Transparency * 100))}"
    mtl[key] = ((c & 255) / 255, ((c >> 8) & 255) / 255, ((c >> 16) & 255) / 255, r.Transparency)
    for e in r.GetEntities() or ():
        try:
            f = typed(e, "IFace2")
            bn = typed(f.GetBody(), "IBody2").Name
            face_key[(bn, _fkey(f))] = key
        except Exception:
            try:
                body_key[typed(e, "IBody2").Name] = key
            except Exception:
                pass


def _colkey(v):
    k = f"col_{_hex(v)}_t{int(round(v[7] * 100))}"
    mtl.setdefault(k, (v[0], v[1], v[2], v[7]))
    return k


groups = {}
ntri = 0
for b in part_e.GetBodies2(0, True) or ():           # visible solid bodies
    b = typed(b, "IBody2")
    if any(x in b.Name for x in (globals().get("EXCLUDE") or ())):   # e.g. roof trim left out of a cutaway mesh
        continue
    bc = b.MaterialPropertyValues2
    bkey = body_key.get(b.Name) or (_colkey(bc) if bc else "col_808080_t0")
    mtl.setdefault("col_808080_t0", (0.5, 0.5, 0.5, 0.0))
    ov = (globals().get("KEY_OVERRIDE") or {}).get(b.Name)   # whole-body material for the renders (glass, carbon)
    if ov:
        mtl.setdefault(ov, (0.1, 0.1, 0.1, 0.0))
    for f in b.GetFaces() or ():
        f = typed(f, "IFace2")
        k = ov or face_key.get((b.Name, _fkey(f)))
        if k is None:
            fc = f.MaterialPropertyValues
            k = _colkey(fc) if fc else bkey
        t = f.GetTessTriangles(True)
        n = f.GetTessNorms()
        if not t or not n or len(t) != len(n):
            continue
        groups.setdefault(k, []).append((t, n))
        ntri += len(t) // 9
with open(OUT.with_suffix(".mtl"), "w") as fm:
    for k, (r_, g_, b_, tr) in mtl.items():
        fm.write(f"newmtl {k}\nKd {r_:.4f} {g_:.4f} {b_:.4f}\nd {1 - tr:.3f}\n\n")
vi = 1
with open(OUT, "w") as fo:
    fo.write(f"mtllib {OUT.with_suffix('.mtl').name}\n")
    for k, lst in groups.items():
        fo.write(f"o {k}\nusemtl {k}\n")
        vs, ns, fs = [], [], []
        for t, n in lst:
            for i in range(0, len(t), 9):
                for j in range(3):
                    vs.append("v %.5f %.5f %.5f\n" % (t[i + 3 * j], t[i + 3 * j + 1], t[i + 3 * j + 2]))
                    ns.append("vn %.4f %.4f %.4f\n" % (n[i + 3 * j], n[i + 3 * j + 1], n[i + 3 * j + 2]))
                fs.append("f %d//%d %d//%d %d//%d\n" % (vi, vi, vi + 1, vi + 1, vi + 2, vi + 2))
                vi += 3
        fo.writelines(vs)
        fo.writelines(ns)
        fo.writelines(fs)
result = {"obj": OUT.name, "s": round(time.time() - t0), "triangles": ntri, "groups": {k: len(v) for k, v in groups.items()}}
(OUT.with_suffix(".json")).write_text(json.dumps(result))
