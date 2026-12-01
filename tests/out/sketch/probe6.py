"""Probe: merging two standalone sketch points / a point with a line endpoint."""
import json
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C, typed  # noqa: E402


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
        rm = typed(s.RelationManager, "ISketchRelationManager")

        def pts():
            return [(round(typed(p, "ISketchPoint").X * 1000, 3), round(typed(p, "ISketchPoint").Y * 1000, 3))
                    for p in s.GetSketchPoints2() or ()]

        for i, rel in enumerate(("sgMERGEPOINTS", "sgCOINCIDENT", "sgSAMEPOINT", "sgMERGEPOINTS2D")):
            y = 0.01 * i
            sm.AddToDB = True
            a = typed(sm.CreatePoint(0.0, y, 0), "ISketchPoint")
            b = typed(sm.CreatePoint(0.01, y, 0), "ISketchPoint")
            sm.AddToDB = False
            doc.ClearSelection2(True)
            sel = (a.Select4(False, None), b.Select4(True, None))
            try:
                doc.SketchAddConstraints(rel)
                err = None
            except Exception as e:
                err = repr(e)[:80]
            out[rel] = {"sel": sel, "err": err, "rels": rm.GetRelationsCount(C.swAll), "pts": pts()}
        # point + line endpoint
        sm.AddToDB = True
        ln = typed(sm.CreateLine(0.05, 0, 0, 0.08, 0, 0), "ISketchLine")
        p = typed(sm.CreatePoint(0.05, 0.005, 0), "ISketchPoint")
        sm.AddToDB = False
        doc.ClearSelection2(True)
        typed(ln.GetStartPoint2(), "ISketchPoint").Select4(False, None)
        p.Select4(True, None)
        try:
            doc.SketchAddConstraints("sgMERGEPOINTS")
            err = None
        except Exception as e:
            err = repr(e)[:80]
        out["endpoint_merge"] = {"err": err, "rels": rm.GetRelationsCount(C.swAll), "pts": pts()}
        doc.ClearSelection2(True)
        sm.InsertSketch(True)
    except Exception:
        out["error"] = traceback.format_exc()
    finally:
        sw.CloseDoc(title)
    return out


print(json.dumps(swcom.call_com(run), indent=1, default=str))
