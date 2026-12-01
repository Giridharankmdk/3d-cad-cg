"""Probe InsertModelAnnotations3 DuplicateDims semantics on a drawing given by title."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C, typed  # noqa: E402


def probe(title, dup):
    doc = next(d for d in swcom.open_documents() if d.GetTitle() == title)
    dd = typed(doc, "IDrawingDoc")
    doc.ClearSelection2(True)
    res = dd.InsertModelAnnotations3(C.swImportModelItemsFromEntireModel, C.swInsertDimensionsMarkedForDrawing,
                                     True, dup == "1", False, True)
    print("returned", res and len(res))
    for g in dd.GetViews() or ():
        for v in swcom.typed_list(g, "IView")[1:]:
            print(v.GetName2(), "dims", v.GetDisplayDimensionCount())


if __name__ == "__main__":
    swcom.call_com(probe, sys.argv[1], sys.argv[2])
