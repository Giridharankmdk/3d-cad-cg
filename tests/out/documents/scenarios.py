from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parent
TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates"


def _box():
    from drive import BOX
    return BOX


async def part(s, mine):
    r = await s("sw_new_document", {"doc_type": "part", "template": TPL + r"\Part.prtdot"})
    t = r["title"]; mine.append(t)
    await s("sw_run_python", {"code": _box(), "doc": t})
    p = str(OUT / "doc_box.SLDPRT")
    r = await s("sw_save_as", {"path": p, "doc": t})
    mine[-1] = p
    for ext in ("step", "stl", "pdf", "x_t", "igs", "3mf", "jpg", "tif", "eprt"):
        await s("sw_save_as", {"path": str(OUT / f"doc_box.{ext}"), "doc": p})
    await s("sw_rebuild", {"doc": p})
    await s("sw_rebuild", {"doc": p, "force": True})
    await s("sw_save", {"doc": p})
    await s("sw_list_documents")

async def misc(s, mine):
    p = str(OUT / "doc_box.SLDPRT")
    # bad inputs (no documents involved)
    await s("sw_open_document", {"path": "doc_box.SLDPRT"}, expect_error=True)
    await s("sw_open_document", {"path": str(OUT / "doc_box.step")}, expect_error=True)
    await s("sw_open_document", {"path": str(OUT / "missing.SLDPRT")}, expect_error=True)
    await s("sw_new_document", {"doc_type": "part", "template": TPL + r"\Drawing.drwdot"}, expect_error=True)
    await s("sw_new_document", {"doc_type": "drawing", "template": TPL + r"\Drawing.drwdot", "paper_size": "custom"}, expect_error=True)
    await s("sw_new_document", {"doc_type": "part", "template": r"C:\nope\x.prtdot"}, expect_error=True)
    await s("sw_activate_document", {"doc": "NoSuchDoc_xyz"}, expect_error=True)
    await s("sw_close_document", {"doc": "NoSuchDoc_xyz"}, expect_error=True)
    await s("sw_new_document", {"doc_type": "blob"}, expect_error=True)
    # read-only open
    r = await s("sw_open_document", {"path": p, "read_only": True}); mine.append(p)
    await s("sw_save", {"doc": p}, expect_error=True)
    await s("sw_save_as", {"path": "rel.step", "doc": p}, expect_error=True)
    await s("sw_save_as", {"path": str(OUT / "x.dxf"), "doc": p}, expect_error=True)
    await s("sw_save_as", {"path": str(OUT / "x.abc"), "doc": p}, expect_error=True)
    await s("sw_close_document", {"doc": p}); mine.remove(p)
    # bad configuration name
    r = await s("sw_open_document", {"path": p, "configuration": "NoSuchConfig"}); mine.append(p)
    # already open -> just activated
    await s("sw_open_document", {"path": p})
    await s("sw_activate_document", {"doc": "doc_box"})
    # make a rebuild error: fillet r=8 then extrude depth 5
    await s("sw_fillet", {"radius": 8, "edge_points": [[0, 15, 20]], "doc": p})
    await s("sw_set_dimension", {"full_name": "D1@Boss-Extrude1", "value": 5, "doc": p})
    await s("sw_rebuild", {"doc": p})
    await s("sw_rebuild", {"doc": p, "force": True})
    await s("sw_list_documents")
    # never-saved doc: sw_save must refuse
    r = await s("sw_new_document", {"doc_type": "part", "template": TPL + r"\Part.prtdot"}); mine.append(r["title"])
    await s("sw_save", {"doc": r["title"]}, expect_error=True)
    await s("sw_close_document", {"doc": r["title"], "save": True}, expect_error=True)

DIAG = """
out = []
f = typed(doc.FirstFeature(), "IFeature")
while f is not None:
    out.append([f.Name, f.GetTypeName2(), list(f.GetErrorCode2())])
    f = typed(f.GetNextFeature(), "IFeature")
ext = typed(doc.Extension, "IModelDocExtension")
n = ext.GetWhatsWrongCount()
try:
    ww = ext.GetWhatsWrong()
    ww = [str(type(x)) + ":" + repr(x)[:200] for x in ww]
except Exception as e:
    ww = repr(e)
result = {"feats": [o for o in out if o[2][0]], "ww_count": n, "ww": ww,
          "vol_mm3": typed(ext.CreateMassProperty(), "IMassProperty").Volume * 1e9}
"""

async def rerr(s, mine):
    r = await s("sw_new_document", {"doc_type": "part", "template": TPL + r"\Part.prtdot"})
    t = r["title"]; mine.append(t)
    await s("sw_run_python", {"code": _box(), "doc": t})
    await s("sw_fillet", {"radius": 8, "edge_points": [[0, 15, 20]], "doc": t})
    await s("sw_run_python", {"code": DIAG, "doc": t})
    await s("sw_set_dimension", {"full_name": "D1@Fillet1", "value": 40, "doc": t})
    await s("sw_run_python", {"code": DIAG, "doc": t})
    await s("sw_rebuild", {"doc": t})
    await s("sw_rebuild", {"doc": t, "force": True})

CIRCLE = """
doc.ClearSelection2(True)
select(doc, "Plane1", "PLANE")
sm = typed(doc.SketchManager, "ISketchManager")
sm.InsertSketch(True); sm.AddToDB = True
sm.CreateCircleByRadius(0, 0, 0, mm(5))
sm.AddToDB = False; sm.InsertSketch(True)
result = typed(doc.FeatureByPositionReverse(0), "IFeature").Name
"""

async def rerr2(s, mine):
    r = await s("sw_new_document", {"doc_type": "part", "template": TPL + r"\Part.prtdot"})
    t = r["title"]; mine.append(t)
    await s("sw_run_python", {"code": _box(), "doc": t})
    await s("sw_reference_plane", {"reference": "Front Plane", "offset": 30, "doc": t})
    await s("sw_run_python", {"code": CIRCLE, "doc": t})
    r = await s("sw_cut_extrude", {"depth": 15, "sketch": "Sketch2", "doc": t})
    await s("sw_run_python", {"code": DIAG, "doc": t})
    await s("sw_set_dimension", {"full_name": "D1@Plane1", "value": 60, "doc": t})
    await s("sw_run_python", {"code": DIAG, "doc": t})
    await s("sw_rebuild", {"doc": t})
    await s("sw_rebuild", {"doc": t, "force": True})

VIEW = """
dd = typed(doc, "IDrawingDoc")
v = typed(dd.CreateDrawViewFromModelView3(MODEL, "*Front", 0.15, 0.15, 0), "IView")
v2 = typed(dd.CreateDrawViewFromModelView3(MODEL, "*Isometric", 0.30, 0.15, 0), "IView")
result = [v.Name if v else None, v2.Name if v2 else None]
"""

async def drawing(s, mine):
    model = str(OUT / "doc_box.SLDPRT")
    r = await s("sw_new_document", {"doc_type": "drawing"})
    t = r["title"]; mine.append(t)
    r = await s("sw_new_document", {"doc_type": "drawing", "template": TPL + r"\Drawing.drwdot", "paper_size": "A4_portrait"})
    mine.append(r["title"])
    r = await s("sw_new_document", {"doc_type": "drawing", "template": TPL + r"\Drawing.drwdot", "paper_size": "custom", "width_mm": 500, "height_mm": 350})
    mine.append(r["title"])
    await s("sw_run_python", {"code": f"MODEL = {model!r}\n" + VIEW, "doc": t})
    p = str(OUT / "doc_box.SLDDRW")
    await s("sw_save_as", {"path": p, "doc": t})
    mine[0] = p
    for ext in ("pdf", "dxf", "dwg", "edrw", "jpg"):
        await s("sw_save_as", {"path": str(OUT / f"doc_box_drw.{ext}"), "doc": p})
    await s("sw_save_as", {"path": str(OUT / "x.step"), "doc": p}, expect_error=True)
    await s("sw_rebuild", {"doc": p})
    await s("sw_rebuild", {"doc": p, "force": True})
    await s("sw_activate_document", {"doc": p})
    await s("sw_save", {"doc": p})
    await s("sw_list_documents")

SHEET2 = """
dd = typed(doc, "IDrawingDoc")
ok = dd.NewSheet3("Sheet2", C.swDwgPaperA4size, C.swDwgTemplateNone, 1, 1, False, "", 0.297, 0.21, "Default")
v = typed(dd.CreateDrawViewFromModelView3(MODEL, "*Top", 0.15, 0.10, 0), "IView")
result = [ok, list(dd.GetSheetNames()), typed(dd.GetCurrentSheet(), "ISheet").GetName()]
"""

async def asm(s, mine):
    part = str(OUT / "doc_box.SLDPRT")
    r = await s("sw_new_document", {"doc_type": "assembly"})
    t = r["title"]; mine.append(t)
    await s("sw_insert_component", {"path": part, "doc": t})
    await s("sw_insert_component", {"path": part, "x": 80, "doc": t})
    p = str(OUT / "doc_asm.SLDASM")
    await s("sw_save_as", {"path": p, "doc": t}); mine[-1] = p
    for ext in ("stl", "step", "easm", "pdf", "x_b"):
        await s("sw_save_as", {"path": str(OUT / f"doc_asm.{ext}"), "doc": p})
    await s("sw_save_as", {"path": str(OUT / "doc_asm_as_part.SLDPRT"), "doc": p, "as_copy": True})
    await s("sw_rebuild", {"doc": p, "force": True})
    # part referenced by the open assembly: close -> still loaded
    await s("sw_open_document", {"path": part})
    await s("sw_save_as", {"path": str(OUT / "doc_box_copy.SLDPRT"), "doc": part, "as_copy": True})
    await s("sw_close_document", {"doc": part})
    await s("sw_close_document", {"doc": p, "save": True}); mine.remove(p)
    # two-sheet drawing -> PDF with both sheets
    r = await s("sw_new_document", {"doc_type": "drawing", "paper_size": "A3"})
    d = r["title"]; mine.append(d)
    await s("sw_run_python", {"code": f"MODEL = {part!r}\n" + VIEW, "doc": d})
    await s("sw_run_python", {"code": f"MODEL = {part!r}\n" + SHEET2, "doc": d})
    await s("sw_save_as", {"path": str(OUT / "doc_two_sheets.pdf"), "doc": d})
    await s("sw_list_documents")

async def _others(s, mine_keys):
    r = await s("sw_list_documents")
    return [d["path"] or d["title"] for d in r["documents"]
            if d["visible"] and (d["path"] or d["title"]).lower() not in mine_keys]

async def closeall(s, mine):
    box, copy = str(OUT / "doc_box.SLDPRT"), str(OUT / "doc_box_copy.SLDPRT")
    r = await s("sw_new_document", {"doc_type": "part"})
    t = r["title"]; mine.append(t)
    await s("sw_open_document", {"path": box}); mine.append(box)
    await s("sw_open_document", {"path": copy}); mine.append(copy)
    # needs-rebuild doc: change a dimension without rebuilding, then activate it from another doc
    await s("sw_set_dimension", {"full_name": "D1@Boss-Extrude1", "value": 22, "doc": copy, "rebuild": False})
    await s("sw_activate_document", {"doc": box})
    await s("sw_activate_document", {"doc": copy})
    await s("sw_rebuild", {"doc": copy})
    keys = {t.lower(), box.lower(), copy.lower()}
    r = await s("sw_close_all", {"save": True, "exclude": await _others(s, keys)})
    for p in (box, copy):
        if p in mine: mine.remove(p)
    await s("sw_close_all", {"exclude": "notalist"}, expect_error=True)
    r = await s("sw_close_all", {"exclude": await _others(s, keys)})
    if t in mine: mine.remove(t)
    await s("sw_list_documents")

PROBE = """
other = swcom.doc_by_name(OTHER)
swcom.activate(other)
_d, err = sw.ActivateDoc3(doc.GetTitle(), False, C.swDontRebuildActiveDoc, 0)
_d2, err_other = sw.ActivateDoc3(other.GetTitle(), False, C.swDontRebuildActiveDoc, 0)
_d3, err_user = sw.ActivateDoc3(doc.GetTitle(), False, C.swUserDecision, 0)
ext = typed(doc.Extension, "IModelDocExtension")
result = {"err_dont_rebuild": err, "err_user_decision": err_user, "needs_rebuild2": ext.NeedsRebuild2,
          "vol_mm3": typed(ext.CreateMassProperty(), "IMassProperty").Volume * 1e9}
"""

async def act(s, mine):
    box, copy = str(OUT / "doc_box.SLDPRT"), str(OUT / "doc_box_copy.SLDPRT")
    await s("sw_open_document", {"path": box}); mine.append(box)
    await s("sw_open_document", {"path": copy}); mine.append(copy)
    await s("sw_run_python", {"code": "result = typed(typed(doc.Extension, 'IModelDocExtension').CreateMassProperty(), 'IMassProperty').Volume * 1e9", "doc": copy})
    await s("sw_set_dimension", {"full_name": "D1@Boss-Extrude1", "value": 30, "doc": copy, "rebuild": False})
    await s("sw_rebuild", {"doc": box})
    await s("sw_run_python", {"code": f"OTHER = {box!r}\n" + PROBE, "doc": copy})
    await s("sw_activate_document", {"doc": box})
    await s("sw_activate_document", {"doc": copy})


