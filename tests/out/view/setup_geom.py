"""Create throwaway test documents for the view module (part, drawing, assembly) under tests/out/view."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C, mm, typed  # noqa: E402

OUT = Path(__file__).resolve().parent
PART = str(OUT / "view_box.SLDPRT")
DRW = str(OUT / "view_box.SLDDRW")
ASM = str(OUT / "view_asm.SLDASM")
TEMPLATES = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates"
what = sys.argv[1:] or ["part", "drawing", "assembly"]


def extrude(doc, sketch, depth):
    swcom.select(doc, sketch, "SKETCH")
    fm = typed(doc.FeatureManager, "IFeatureManager")
    f = fm.FeatureExtrusion2(True, False, False, C.swEndCondBlind, C.swEndCondBlind, mm(depth), 0,
                             False, False, False, False, 0, 0, False, False, False, False, True, True, True,
                             C.swStartSketchPlane, 0, False)
    assert f is not None, "extrude failed"
    return typed(f, "IFeature").Name


def save(doc, path):
    ext = typed(doc.Extension, "IModelDocExtension")
    ok, errs, warns = ext.SaveAs(path, 0, 1, None, 0, 0)
    print("save", path, ok, errs, warns)


def make_part():
    sw = swcom.app()
    doc = typed(sw.NewDocument(sw.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0), "IModelDoc2")
    print("new part", doc.GetTitle())
    sm = typed(doc.SketchManager, "ISketchManager")
    # base box 100 x 60 x 20
    doc.ClearSelection2(True)
    swcom.select(doc, "Front Plane", "PLANE")
    sm.InsertSketch(True); sm.AddToDB = True
    sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)
    sm.AddToDB = False; sm.InsertSketch(True)
    print(extrude(doc, "Sketch1", 20))
    # off-centre cylinder r=10, 50 deep -> sticks out 30 mm
    doc.ClearSelection2(True)
    swcom.select(doc, "Front Plane", "PLANE")
    sm.InsertSketch(True); sm.AddToDB = True
    sm.CreateCircleByRadius(mm(30), mm(10), 0, mm(10))
    sm.AddToDB = False; sm.InsertSketch(True)
    print(extrude(doc, "Sketch2", 50))
    # tall tab on the left: 15 x 40 above the box
    doc.ClearSelection2(True)
    swcom.select(doc, "Front Plane", "PLANE")
    sm.InsertSketch(True); sm.AddToDB = True
    sm.CreateCenterRectangle(mm(-40), mm(45), 0, mm(-32.5), mm(65), 0)
    sm.AddToDB = False; sm.InsertSketch(True)
    print(extrude(doc, "Sketch3", 10))
    doc.ClearSelection2(True)
    doc.ShowNamedView2("*Isometric", 7); doc.ViewZoomtofit2()
    save(doc, PART)
    print("part title", doc.GetTitle(), "dirty", doc.GetSaveFlag())


def make_drawing():
    sw = swcom.app()
    tmpl = sw.GetUserPreferenceStringValue(C.swDefaultTemplateDrawing) or TEMPLATES + r"\Drawing.drwdot"
    print("drawing template", tmpl)
    doc = typed(sw.NewDocument(tmpl, C.swDwgPaperA3size, 0.42, 0.297), "IModelDoc2")
    print("new drawing", doc.GetTitle())
    dd = typed(doc, "IDrawingDoc")
    print("3rd angle", dd.Create3rdAngleViews2(PART))
    v = dd.CreateDrawViewFromModelView3(PART, "*Isometric", 0.32, 0.21, 0)
    print("iso view", v is not None)
    doc.ViewZoomtofit2()
    save(doc, DRW)
    print("drawing title", doc.GetTitle())


def make_assembly():
    sw = swcom.app()
    tmpl = sw.GetUserPreferenceStringValue(C.swDefaultTemplateAssembly) or TEMPLATES + r"\Assembly.asmdot"
    doc = typed(sw.NewDocument(tmpl, 0, 0, 0), "IModelDoc2")
    print("new asm", doc.GetTitle())
    asm = typed(doc, "IAssemblyDoc")
    for x in (0, 0.15):
        c = asm.AddComponent5(PART, 0, "", False, "", x, 0, 0)
        print("comp", typed(c, "IComponent2").Name2 if c else None)
    doc.ShowNamedView2("*Isometric", 7); doc.ViewZoomtofit2()
    save(doc, ASM)
    print("asm title", doc.GetTitle())


def main():
    if "part" in what:
        make_part()
    if "drawing" in what:
        make_drawing()
    if "assembly" in what:
        make_assembly()
    print("open:", [(d.GetTitle(), d.GetPathName()) for d in swcom.open_documents()])


swcom.call_com(main)

