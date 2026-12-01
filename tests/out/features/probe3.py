import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom
from solidworks_mcp.swcom import typed, C, mm

TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"


def run():
    sw = swcom.app()
    doc = typed(sw.NewDocument(TPL, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    try:
        sm = typed(doc.SketchManager, "ISketchManager")
        swcom.select(doc, "Top Plane", "PLANE")
        sm.InsertSketch(True); sm.AddToDB = True
        sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)
        sm.AddToDB = False; sm.InsertSketch(True)
        swcom.select(doc, "Sketch1", "SKETCH")
        fm = typed(doc.FeatureManager, "IFeatureManager")
        fm.FeatureExtrusion2(True, False, False, 0, 0, mm(20), 0, False, False, False, False, 0, 0, False, False,
                             False, False, True, True, True, 0, 0, False)
        doc.ClearSelection2(True)
        ext = typed(doc.Extension, "IModelDocExtension")
        for label, args in [
            ("thru Sd", (mm(10), True, False, False, C.swEndCondThroughAll, C.swEndCondBlind, 0.0, 0.0)),
            ("blind Sd", (mm(10), True, False, False, C.swEndCondBlind, C.swEndCondBlind, mm(8), 0.0)),
            ("blind dir", (mm(10), True, False, True, C.swEndCondBlind, C.swEndCondBlind, mm(8), 0.0)),
            ("blind flip", (mm(10), True, True, False, C.swEndCondBlind, C.swEndCondBlind, mm(8), 0.0)),
        ]:
            doc.ClearSelection2(True)
            ok = ext.SelectByID2("", "FACE", mm(20), mm(20), 0, False, 0, None, 0)
            f = fm.SimpleHole2(*args, False, False, False, False, 0.0, 0.0, False, False, False, False,
                               True, True, False, False, False)
            print(label, "sel", ok, "->", f is not None and typed(f, "IFeature").Name)
            if f is not None:
                break
        # alternative: HoleWizard / legacy doc.SimpleHole?
        print("vol", typed(ext.CreateMassProperty(), "IMassProperty").Volume * 1e9)
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
