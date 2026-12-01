"""Build s3h_arrange.json: auto-arrange drawing dimensions per view via sw_run_python."""
import json
from pathlib import Path

CODE = r'''
drw = typed(doc, "IDrawingDoc")
ext = typed(doc.Extension, "IModelDocExtension")
out = {}
v = typed(drw.GetFirstView(), "IView")   # the first "view" is the sheet itself
v = typed(v.GetNextView(), "IView")
while v is not None:
    dims = v.GetDisplayDimensions() or ()
    doc.ClearSelection2(True)
    n = 0
    for d in dims:
        ann = typed(typed(d, "IDisplayDimension").GetAnnotation(), "IAnnotation")
        n += bool(ann.Select2(True, 0))
    ok = bool(ext.AlignDimensions(C.swAlignDimensionType_AutoArrange, mm(6))) if n else None
    out[v.GetName2()] = {"dims": len(dims), "selected": n, "arranged": ok}
    v = typed(v.GetNextView(), "IView")
doc.ClearSelection2(True)
result = out
'''

steps = [
    ["sw_run_python", {"code": CODE, "doc": "bracket - Sheet1"}],
    ["sw_screenshot", {"doc": "bracket - Sheet1"}],
]
Path(__file__).with_name("s3h_arrange.json").write_text(json.dumps(steps, indent=1), encoding="utf-8")
