"""Build s3i_place.json: place the side view's R5 / 10 dimensions by hand, then save + export PDF."""
import json
from pathlib import Path

E2E = str(Path(__file__).resolve().parent)

CODE = r'''
drw = typed(doc, "IDrawingDoc")
v = typed(drw.GetFirstView(), "IView")
while v is not None and v.GetName2() != "Drawing View3":
    v = typed(v.GetNextView(), "IView")
out = []
for d in v.GetDisplayDimensions() or ():
    dd = typed(d, "IDisplayDimension")
    dim = typed(dd.GetDimension2(0), "IDimension")
    ann = typed(dd.GetAnnotation(), "IAnnotation")
    name, val = dim.FullName, round(dim.SystemValue * 1000, 3)
    before = [round(c * 1000, 1) for c in ann.GetPosition()[:2]]
    target = {5.0: (232, 112), 10.0: (275, 80)}.get(val)   # R5 inside the L, 10 right of the plate
    if target:
        ann.SetPosition2(mm(target[0]), mm(target[1]), 0)
    out.append({"dim": name, "value": val, "before_mm": before,
                "after_mm": [round(c * 1000, 1) for c in ann.GetPosition()[:2]]})
doc.GraphicsRedraw2()
result = out
'''

steps = [
    ["sw_run_python", {"code": CODE, "doc": "bracket - Sheet1"}],
    ["sw_screenshot", {"doc": "bracket - Sheet1"}],
]
Path(__file__).with_name("s3i_place.json").write_text(json.dumps(steps, indent=1), encoding="utf-8")
