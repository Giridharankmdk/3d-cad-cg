import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom
from solidworks_mcp.swcom import typed, C, mm

TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"


def r(v):
    return [round(x * 1000, 3) for x in v[:3]]


def extrude(doc, sk, depth):
    swcom.select(doc, sk, "SKETCH")
    fm = typed(doc.FeatureManager, "IFeatureManager")
    return fm.FeatureExtrusion2(True, False, False, 0, 0, mm(depth), 0, False, False, False, False, 0, 0, False, False,
                                False, False, True, True, True, 0, 0, False)


def run():
    sw = swcom.app()
    doc = typed(sw.NewDocument(TPL, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    try:
        sm = typed(doc.SketchManager, "ISketchManager")
        swcom.select(doc, "Top Plane", "PLANE")
        sm.InsertSketch(True); sm.AddToDB = True
        sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)
        sm.AddToDB = False; sm.InsertSketch(True)
        extrude(doc, "Sketch1", 20)
        swcom.select(doc, "", "FACE", x=0, y=mm(20), z=0)
        sm.InsertSketch(True); sm.AddToDB = True
        sm.CreateCircleByRadius(mm(10), mm(5), 0, mm(8))
        sm.CreateArc(mm(-25), 0, 0, mm(-15), 0, 0, mm(-35), 0, 0, 1)
        sm.CreateLine(mm(-35), 0, 0, mm(-15), 0, 0)
        sm.AddToDB = False; sm.InsertSketch(True)
        print("ext2", extrude(doc, "Sketch2", 10))
        body = typed(typed(doc, "IPartDoc").GetBodies2(0, True)[0], "IBody2")
        for i, e in enumerate(body.GetEdges()):
            e = typed(e, "IEdge")
            cu = typed(e.GetCurve(), "ICurve")
            p = typed(e.GetCurveParams3(), "ICurveParamData")
            u0, u1 = p.UMinValue, p.UMaxValue
            m = (u0 + u1) / 2
            print(i, "id", cu.Identity(), "U", round(u0, 5), round(u1, 5), "S", r(p.StartPoint), "E", r(p.EndPoint),
                  "rev", e.IsParamReversed(), "sense", p.Sense, "cEv(m)", r(cu.Evaluate2(m, 0)), "cEv(-m)", r(cu.Evaluate2(-m, 0)),
                  "eEv(m)", r(e.Evaluate2(m, 0)), "eGP(S)", e.GetParameter(*p.StartPoint[:3]),
                  "endp", cu.GetEndParams())
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
