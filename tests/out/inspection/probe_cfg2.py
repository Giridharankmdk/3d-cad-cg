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
        swcom.select(doc, "Top Plane", "PLANE")
        sm = typed(doc.SketchManager, "ISketchManager")
        sm.InsertSketch(True); sm.AddToDB = True
        segs = sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)
        sm.AddToDB = False
        line = typed(segs[1], "ISketchSegment")  # a 60 mm side
        doc.ClearSelection2(True); line.Select4(False, None)
        dd = doc.AddDimension2(mm(-70), 0, 0)
        print("dim", dd is not None)
        sm.InsertSketch(True)
        swcom.select(doc, "Sketch1", "SKETCH")
        fm = typed(doc.FeatureManager, "IFeatureManager")
        fm.FeatureExtrusion2(True, False, False, 0, 0, mm(20), 0, False, False, False, False, 0, 0, False, False,
                             False, False, True, True, True, 0, 0, False)
        cm = typed(doc.ConfigurationManager, "IConfigurationManager")
        cm.AddConfiguration2("Long", "", "", 0, "", "", True)
        doc.ShowConfiguration2("Default")
        part = typed(doc, "IPartDoc")

        def box():
            b = part.GetPartBox(True)
            return [round((b[i + 3] - b[i]) * 1000, 2) for i in range(3)]

        e = typed(doc.Parameter("D1@Boss-Extrude1"), "IDimension")
        s = typed(doc.Parameter("D1@Sketch1"), "IDimension")
        print("sketch dim", s is not None and s.FullName, s.SystemValue if s else None)
        print("this D1@Boss=40", e.SetSystemValue3(mm(40), C.swSetValue_InThisConfiguration, None), doc.EditRebuild3())
        print("all D1@Sketch1=50", s.SetSystemValue3(mm(50), C.swSetValue_InAllConfigurations, None), doc.EditRebuild3())
        print("  all values sketch", s.GetSystemValue3(C.swAllConfiguration), "extr", e.GetSystemValue3(C.swAllConfiguration))
        print("Default box", box())
        doc.ShowConfiguration2("Long")
        print("Long box after Show", box(), "sketch", s.SystemValue, s.GetSystemValue3(C.swThisConfiguration))
        doc.ForceRebuild3(False)
        print("Long box after ForceRebuild3", box())
        doc.ShowConfiguration2("Default")
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
