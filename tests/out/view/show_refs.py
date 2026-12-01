"""Make Front/Right Plane and Sketch1 individually visible in view_box (test setup for hide/show)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solidworks_mcp import swcom  # noqa: E402


def main():
    doc = swcom.activate(swcom.doc_by_name("view_box"))
    doc.ClearSelection2(True)
    swcom.select(doc, "Front Plane", "PLANE")
    swcom.select(doc, "Right Plane", "PLANE", append=True)
    doc.UnBlankRefGeom()
    doc.ClearSelection2(True)
    swcom.select(doc, "Sketch2", "SKETCH")
    doc.UnblankSketch()
    doc.ClearSelection2(True)
    doc.GraphicsRedraw2()
    print("dirty", doc.GetSaveFlag())


swcom.call_com(main)
