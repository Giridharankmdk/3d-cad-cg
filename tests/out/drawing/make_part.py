"""Build and save a test part for the drawing module: 120 x 60 x 20 block with a 20 mm hole."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C, mm, typed  # noqa: E402

OUT = ROOT / "tests" / "out" / "drawing"
PATH = str(OUT / "dwg_block.SLDPRT")


def build():
    sw = swcom.app()
    tpl = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"
    doc = typed(sw.NewDocument(tpl, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    try:
        swcom.select(doc, "Front Plane", "PLANE")
        sm = typed(doc.SketchManager, "ISketchManager")
        sm.InsertSketch(True)
        sm.AddToDB = True
        sm.CreateCenterRectangle(0, 0, 0, mm(60), mm(30), 0)
        sm.CreateCircleByRadius(mm(30), 0, 0, mm(10))
        sm.AddToDB = False
        # dimensions (marked for drawing) on the circle
        doc.ClearSelection2(True)
        ext = typed(doc.Extension, "IModelDocExtension")
        ext.SelectByID2("", "SKETCHSEGMENT", mm(40), 0, 0, False, 0, None, 0)
        doc.AddDimension2(mm(45), mm(15), 0)
        doc.ClearSelection2(True)
        sm.InsertSketch(True)
        swcom.select(doc, "Sketch1", "SKETCH")
        fm = typed(doc.FeatureManager, "IFeatureManager")
        feat = fm.FeatureExtrusion2(True, False, False, C.swEndCondBlind, C.swEndCondBlind, mm(20), 0,
                                    False, False, False, False, 0, 0, False, False, False, False, True, True, True,
                                    C.swStartSketchPlane, 0, False)
        assert feat is not None, "extrude failed"
        ok, errs, warns = ext.SaveAs(PATH, 0, 1, None, 0, 0)
        print("saved", ok, errs, warns, doc.GetTitle(), doc.GetPathName())
    except Exception:
        sw.CloseDoc(title)
        raise


if __name__ == "__main__":
    swcom.call_com(build)
