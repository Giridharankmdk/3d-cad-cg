import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom
from solidworks_mcp.swcom import typed, C, mm

TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"
OUT = Path(__file__).resolve().parent


def show(doc, label):
    ext = typed(doc.Extension, "IModelDocExtension")
    mp = typed(ext.CreateMassProperty(), "IMassProperty")
    print(label, "mass", mp.Mass, "dens", mp.Density, "PMI", mp.PrincipleMomentsOfInertia,
          "pref", ext.GetUserPreferenceDouble(C.swMaterialPropertyDensity, 0),
          "GMP2 mass", ext.GetMassProperties2(1, 0, False)[0][5])


def build(doc):
    swcom.select(doc, "Top Plane", "PLANE")
    sm = typed(doc.SketchManager, "ISketchManager")
    sm.InsertSketch(True); sm.AddToDB = True
    sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)
    sm.AddToDB = False; sm.InsertSketch(True)
    swcom.select(doc, "Sketch1", "SKETCH")
    fm = typed(doc.FeatureManager, "IFeatureManager")
    fm.FeatureExtrusion2(True, False, False, 0, 0, mm(20), 0, False, False, False, False, 0, 0, False, False,
                         False, False, True, True, True, 0, 0, False)


def run():
    sw = swcom.app()
    doc = typed(sw.NewDocument(TPL, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    try:
        ext = typed(doc.Extension, "IModelDocExtension")
        path = str(OUT / "probe_mass2.SLDPRT")
        print("saveas", ext.SaveAs(path, 0, 1, None, 0, 0))
        title = doc.GetTitle()
        build(doc)
        show(doc, "after save-then-build")
        doc.ForceRebuild3(False)
        show(doc, "after ForceRebuild3")
        print("saveas2", doc.Save3(1, 0, 0))
        show(doc, "after save")
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
