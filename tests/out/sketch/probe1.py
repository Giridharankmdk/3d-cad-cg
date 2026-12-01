"""Probe: sketch coordinate mapping on Front/Top/Right, QI casts, basic entities."""
import json
import sys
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
        for plane in ("Front Plane", "Top Plane", "Right Plane"):
            r = sk.sw_create_sketch(plane, None, title)
            out[plane] = r
            line = sk.sw_sketch_line(10, 20, 30, 50)
            out[plane + " line"] = line
            sketch = sk._active_sketch(swcom.active_doc())
            # model coords of the line endpoints
            seg = sk._cast(sketch.GetSketchSegments()[0], "ISketchLine")
            sp = sk._cast(seg.GetStartPoint2(), "ISketchPoint")
            out[plane + " xf"] = sk._Xform(sketch).to_model(10, 20)
            out[plane + " close"] = sk.sw_close_sketch(title)
        out["info"] = sk.sw_get_sketch_info("Sketch2", title)
    except Exception as e:
        import traceback
        out["error"] = traceback.format_exc()
    finally:
        sw.CloseDoc(title)
    return out, title


out, title = swcom.call_com(run)
print(json.dumps(out, indent=1, default=str))
print("TITLE", title)
