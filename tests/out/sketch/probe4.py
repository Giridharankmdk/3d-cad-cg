"""Probe: ICurve.GetClosestPointOn space, Select4 picks + AddDimension2, deleting a dimension."""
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
        doc.ShowNamedView2("*Front", 1)
        swcom.select(doc, "Top Plane", "PLANE")
        sm = typed(doc.SketchManager, "ISketchManager")
        sm.InsertSketch(True)
        s = typed(doc.GetActiveSketch2(), "ISketch")
        sm.AddToDB = True
        circ = sm.CreateCircleByRadius(0.03, 0.02, 0, 0.01)
        spl = sm.CreateSpline2(sk._doubles([0.05, 0, 0, 0.06, 0.01, 0, 0.08, 0, 0]), True)
        sm.AddToDB = False
        for name, seg in (("circle", circ), ("spline", spl)):
            seg = typed(seg, "ISketchSegment")
            cur = typed(seg.GetCurve(), "ICurve")
            out[name + "_closest_sketchpt"] = cur.GetClosestPointOn(0.045, 0.02, 0)
            out[name + "_closest_modelpt"] = cur.GetClosestPointOn(0.045, 0, -0.02)
        # select the circle's centre via Select4 and the origin by name, then horizontal dim
        cp = typed(typed(circ, "ISketchArc").GetCenterPoint2(), "ISketchPoint")
        doc.ClearSelection2(True)
        ext = typed(doc.Extension, "IModelDocExtension")
        out["sel_origin"] = ext.SelectByID2("Point1@Origin", "EXTSKETCHPOINT", 0, 0, 0, False, 0, None, 0)
        out["sel_centre"] = cp.Select4(True, None)
        out["selcount"] = typed(doc.SelectionManager, "ISelectionMgr").GetSelectedObjectCount2(-1)
        sw.SetUserPreferenceToggle(C.swInputDimValOnCreate, False)
        try:
            disp = typed(doc.AddHorizontalDimension2(0.015, 0, -0.04), "IDisplayDimension")
        finally:
            sw.SetUserPreferenceToggle(C.swInputDimValOnCreate, True)
        out["hdim"] = None if disp is None else typed(disp.GetDimension2(0), "IDimension").SystemValue
        # delete it again
        if disp is not None:
            ann = typed(disp.GetAnnotation(), "IAnnotation")
            doc.ClearSelection2(True)
            out["ann_sel"] = ann.Select3(False, None)
            out["del"] = ext.DeleteSelection2(0)
            out["dims_left"] = len(list(typed(s, "ISketch").GetSketchSegments()))
        # count display dims of the sketch feature
        feat = sk._feature_of(doc, s, sk._SKETCH_FEATURES)
        n = 0
        dd = feat.GetFirstDisplayDimension()
        while dd is not None:
            n += 1
            dd = feat.GetNextDisplayDimension(dd)
        out["display_dims_after_delete"] = n
        out["still_editing"] = doc.GetActiveSketch2() is not None
        sm.InsertSketch(True)
    except Exception:
        out["error"] = traceback.format_exc()
    finally:
        sw.CloseDoc(title)
    return out


print(json.dumps(swcom.call_com(run), indent=1, default=str))
