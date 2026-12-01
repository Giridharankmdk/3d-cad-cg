"""Probe: object identity for sketch->feature names, reference entity, non-active doc sketching."""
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
        swcom.select(doc, "Top Plane", "PLANE")
        sm = typed(doc.SketchManager, "ISketchManager")
        sm.InsertSketch(True)
        sk = typed(doc.GetActiveSketch2(), "ISketch")
        fm = typed(doc.FeatureManager, "IFeatureManager")
        feats = [typed(f, "IFeature") for f in fm.GetFeatures(False)]
        out["feats"] = [(f.Name, f.GetTypeName2()) for f in feats]
        for f in feats:
            if f.GetTypeName2() == "ProfileFeature":
                spec = f.GetSpecificFeature2()
                out["eq"] = (spec == sk._oleobj_) if spec is not None else None
                out["eq2"] = (getattr(spec, "_oleobj_", spec) == sk._oleobj_)
                out["issame"] = sw.IsSame(spec, sk)
        res = sk.GetReferenceEntity(0)
        out["ref"] = repr(res)
        ent, et = res
        for f in feats:
            if f.GetTypeName2() == "RefPlane":
                out.setdefault("plane_same", []).append((f.Name, sw.IsSame(f.GetSpecificFeature2(), ent)))
        # rectangle + CheckFeatureUse
        sm.AddToDB = True
        r = sm.CreateCornerRectangle(0, 0, 0, 0.05, 0.03, 0)
        out["rect"] = repr(r)[:200]
        line = sm.CreateLine(0.06, 0, 0, 0.08, 0.01, 0)
        sm.AddToDB = False
        out["cfu"] = sk.CheckFeatureUse(C.swSketchCheckFeature_BOSSEXTRUDE, 0, 0)
        out["segs"] = len(sk.GetSketchSegments())
        sm.InsertSketch(True)
        out["active_after_close"] = doc.GetActiveSketch2() is not None
        # non-active doc test: make another doc active (new doc), then sketch in ours
        doc2 = typed(sw.NewDocument(tpl, 0, 0, 0), "IModelDoc2")
        t2 = doc2.GetTitle()
        out["active_now"] = typed(sw.ActiveDoc, "IModelDoc2").GetTitle()
        try:
            doc.ClearSelection2(True)
            ok = typed(doc.Extension, "IModelDocExtension").SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, None, 0)
            out["sel_inactive"] = ok
            sm.InsertSketch(True)
            sk2 = doc.GetActiveSketch2()
            out["inactive_sketch_open"] = sk2 is not None
            if sk2 is not None:
                sm.AddToDB = True
                ln = sm.CreateLine(0, 0, 0, 0.02, 0.02, 0)
                sm.AddToDB = False
                out["inactive_line"] = ln is not None
                sm.InsertSketch(True)
            out["doc2_sketch"] = doc2.GetActiveSketch2() is not None
            out["feats2"] = [typed(f, "IFeature").Name for f in fm.GetFeatures(False)]
        finally:
            sw.CloseDoc(t2)
    except Exception:
        out["error"] = traceback.format_exc()
    finally:
        sw.CloseDoc(title)
    return out


print(json.dumps(swcom.call_com(run), indent=1, default=str))
