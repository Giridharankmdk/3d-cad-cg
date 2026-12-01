import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom
from solidworks_mcp.swcom import typed, C, mm

TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"


def revolve(fm):
    return fm.FeatureRevolve2(True, True, False, False, False, False, C.swEndCondBlind, C.swEndCondBlind,
                              6.283185307179586, 0.0, False, False, 0.0, 0.0, 0, 0.0, 0.0, True, True, True)


def run():
    sw = swcom.app()
    doc = typed(sw.NewDocument(TPL, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    ext = typed(doc.Extension, "IModelDocExtension")
    fm = typed(doc.FeatureManager, "IFeatureManager")
    sm = typed(doc.SketchManager, "ISketchManager")
    try:
        n = 0
        for kind in ("line", "centerline", "axis"):
            for mark in (16, 4, 0, 1, 2):
                n += 1
                swcom.select(doc, "Front Plane", "PLANE")
                sm.InsertSketch(True); sm.AddToDB = True
                y0 = 20 * n
                if kind != "axis":
                    seg = typed(sm.CreateLine(0, mm(y0), 0, 0, mm(y0 + 10), 0) if kind == "line"
                                else sm.CreateCenterLine(0, mm(y0), 0, 0, mm(y0 + 10), 0), "ISketchSegment")
                sm.CreateCornerRectangle(mm(5), mm(y0 + 2), 0, mm(10), mm(y0 + 8), 0)
                sm.AddToDB = False
                sk_name = typed(typed(sm.ActiveSketch, "ISketch"), "IFeature").Name if False else None
                sm.InsertSketch(True)
                feats = []
                f = typed(doc.FirstFeature(), "IFeature")
                while f is not None:
                    feats.append(f); f = typed(f.GetNextFeature(), "IFeature")
                sk = [f for f in feats if f.GetTypeName2() == "ProfileFeature"][-1]
                if kind == "axis" and not any(f.Name == "Axis1" for f in feats):
                    doc.ClearSelection2(True)
                    swcom.select(doc, "Front Plane", "PLANE"); swcom.select(doc, "Right Plane", "PLANE", append=True)
                    doc.InsertAxis2(True)
                doc.ClearSelection2(True)
                sk.Select2(False, 0)
                if kind == "axis":
                    ok = ext.SelectByID2("Axis1", "AXIS", 0, 0, 0, True, mark, None, 0)
                else:
                    ok = ext.SelectByID2(f"Line1@{sk.Name}", "EXTSKETCHSEGMENT", 0, 0, 0, True, mark, None, 0)
                r = revolve(fm)
                print(kind, "mark", mark, "sel", ok, "->", r is not None and typed(r, "IFeature").Name)
                doc.ClearSelection2(True)
                if r is None:
                    pass
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
