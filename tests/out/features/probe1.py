import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom
from solidworks_mcp.swcom import typed, C, mm

TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"


def run():
    sw = swcom.app()
    doc = typed(sw.NewDocument(TPL, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    try:
        swcom.select(doc, "Top Plane", "PLANE")
        sm = typed(doc.SketchManager, "ISketchManager")
        sm.InsertSketch(True); sm.AddToDB = True
        sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)
        sm.AddToDB = False; sm.InsertSketch(True)
        swcom.select(doc, "Sketch1", "SKETCH")
        fm = typed(doc.FeatureManager, "IFeatureManager")
        fm.FeatureExtrusion2(True, False, False, 0, 0, mm(20), 0, False, False, False, False, 0, 0, False, False,
                             False, False, True, True, True, 0, 0, False)
        body = typed(typed(doc, "IPartDoc").GetBodies2(0, True)[0], "IBody2")
        for i, e in enumerate(body.GetEdges()):
            e = typed(e, "IEdge")
            cu = typed(e.GetCurve(), "ICurve")
            p = typed(e.GetCurveParams3(), "ICurveParamData")
            print(i, "U", p.UMinValue, p.UMaxValue, "S", [round(v*1000, 2) for v in p.StartPoint],
                  "E", [round(v*1000, 2) for v in p.EndPoint], "sense", p.Sense,
                  "eval_mid", [round(v*1000, 2) for v in cu.Evaluate2((p.UMinValue+p.UMaxValue)/2, 0)[:3]],
                  "raw", [round(v,5) for v in cu.Evaluate2((p.UMinValue+p.UMaxValue)/2, 1)], "ev", [round(v,5) for v in cu.Evaluate((p.UMinValue+p.UMaxValue)/2)], "len", cu.GetLength3(p.UMinValue, p.UMaxValue))
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)

