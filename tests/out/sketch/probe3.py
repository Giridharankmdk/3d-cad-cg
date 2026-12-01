"""Probe: merging polyline endpoints created with AddToDB=True; CheckFeatureUse counts."""
import json
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C, typed  # noqa: E402
from solidworks_mcp.tools import sketch as sk  # noqa: E402


def run():
    sw = swcom.app()
    tpl = sw.GetUserPreferenceStringValue(C.swDefaultTemplatePart)
    doc = typed(sw.NewDocument(tpl, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    out = {"title": title}
    try:
        swcom.select(doc, "Front Plane", "PLANE")
        sm = typed(doc.SketchManager, "ISketchManager")
        sm.InsertSketch(True)
        s = typed(doc.GetActiveSketch2(), "ISketch")
        sm.AddToDB = True
        pts = [(0, 0), (0.04, 0), (0.02, 0.03), (0, 0)]
        lines = [typed(sm.CreateLine(a[0], a[1], 0, b[0], b[1], 0), "ISketchLine") for a, b in zip(pts, pts[1:])]
        sm.AddToDB = False
        out["pts_before"] = len(s.GetSketchPoints2())
        out["cfu_before"] = s.CheckFeatureUse(C.swSketchCheckFeature_BOSSEXTRUDE, 0, 0)
        rm = typed(s.RelationManager, "ISketchRelationManager")
        out["rel_before"] = rm.GetRelationsCount(C.swAll)
        n = len(lines)
        for i in range(n):
            a = typed(lines[i].GetEndPoint2(), "ISketchPoint")
            b = typed(lines[(i + 1) % n].GetStartPoint2(), "ISketchPoint")
            doc.ClearSelection2(True)
            r1 = a.Select4(False, None)
            r2 = b.Select4(True, None)
            doc.SketchAddConstraints("sgMERGEPOINTS")
            out.setdefault("merge", []).append((r1, r2, len(s.GetSketchPoints2()), rm.GetRelationsCount(C.swAll)))
        doc.ClearSelection2(True)
        out["cfu_after"] = s.CheckFeatureUse(C.swSketchCheckFeature_BOSSEXTRUDE, 0, 0)
        out["summary"] = sk._summary(doc, s)
        sm.InsertSketch(True)
        # extrude it to prove the profile
        swcom.select(doc, "Sketch1", "SKETCH")
        fm = typed(doc.FeatureManager, "IFeatureManager")
        f = fm.FeatureExtrusion2(True, False, False, 0, 0, 0.01, 0, False, False, False, False, 0, 0, False, False,
                                 False, False, True, True, True, 0, 0, False)
        out["extrude"] = typed(f, "IFeature").Name if f is not None else None
    except Exception:
        out["error"] = traceback.format_exc()
    finally:
        sw.CloseDoc(title)
    return out


print(json.dumps(swcom.call_com(run), indent=1, default=str))
