"""Probe: deleting a sketch dimension created through AddDimension2."""
import json
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C, typed  # noqa: E402
from solidworks_mcp.tools import sketch as sk  # noqa: E402


def ndims(doc, s):
    feat = sk._feature_of(doc, s, sk._SKETCH_FEATURES)
    n, dd = 0, feat.GetFirstDisplayDimension()
    while dd is not None:
        n += 1
        dd = feat.GetNextDisplayDimension(dd)
    return n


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
        lines = [typed(sm.CreateLine(0, 0.01 * i, 0, 0.03, 0.01 * i, 0), "ISketchSegment") for i in range(4)]
        sm.AddToDB = False
        ext = typed(doc.Extension, "IModelDocExtension")
        sw.SetUserPreferenceToggle(C.swInputDimValOnCreate, False)
        disps = []
        try:
            for ln in lines:
                doc.ClearSelection2(True)
                ln.Select4(False, None)
                disps.append(typed(doc.AddDimension2(0.015, 0.005, 0), "IDisplayDimension"))
        finally:
            sw.SetUserPreferenceToggle(C.swInputDimValOnCreate, True)
        out["n0"] = ndims(doc, s)
        attempts = {
            "ann.Select3": lambda d: typed(d.GetAnnotation(), "IAnnotation").Select3(False, None),
            "ann.Select2": lambda d: typed(d.GetAnnotation(), "IAnnotation").Select2(False, 0),
            "byid": lambda d: ext.SelectByID2(typed(d.GetDimension2(0), "IDimension").FullName.rsplit("@", 1)[0],
                                              "DIMENSION", 0, 0, 0, False, 0, None, 0),
        }
        for (label, fn), d in zip(attempts.items(), disps):
            doc.ClearSelection2(True)
            try:
                sel = fn(d)
            except Exception as e:
                sel = repr(e)
            cnt = typed(doc.SelectionManager, "ISelectionMgr").GetSelectedObjectCount2(-1)
            dele = doc.EditDelete() if cnt else None
            out[label] = (sel, cnt, dele, ndims(doc, s))
        out["still_editing"] = doc.GetActiveSketch2() is not None
        sm.InsertSketch(True)
    except Exception:
        out["error"] = traceback.format_exc()
    finally:
        sw.CloseDoc(title)
    return out


print(json.dumps(swcom.call_com(run), indent=1, default=str))
