import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import pythoncom
from win32com.client import VARIANT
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
        sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)
        sm.AddToDB = False; sm.InsertSketch(True)
        swcom.select(doc, "Sketch1", "SKETCH")
        fm = typed(doc.FeatureManager, "IFeatureManager")
        fm.FeatureExtrusion2(True, False, False, 0, 0, mm(20), 0, False, False, False, False, 0, 0, False, False,
                             False, False, True, True, True, 0, 0, False)
        cm = typed(doc.ConfigurationManager, "IConfigurationManager")
        cm.AddConfiguration2("Long", "", "", 0, "", "", True)
        cm.AddConfiguration2("Short", "", "", 0, "", "", True)
        doc.ShowConfiguration2("Default")
        dim = typed(doc.Parameter("D1@Boss-Extrude1"), "IDimension")
        names = ["Default", "Long", "Short"]

        def per_cfg(label):
            vals = dim.GetSystemValue3(C.swSpecifyConfiguration, names)
            print(label, "GetSystemValue3(specify)", vals, "| this", dim.GetSystemValue3(C.swThisConfiguration),
                  "| all", dim.GetSystemValue3(C.swAllConfiguration))

        per_cfg("start")
        print("set all, omitted names ->", dim.SetSystemValue3(mm(30), C.swSetValue_InAllConfigurations))
        per_cfg("after omitted")
        print("set all, None ->", dim.SetSystemValue3(mm(31), C.swSetValue_InAllConfigurations, None))
        per_cfg("after None")
        print("set all, names ->", dim.SetSystemValue3(mm(32), C.swSetValue_InAllConfigurations, names))
        per_cfg("after names")
        print("set this ->", dim.SetSystemValue3(mm(40), C.swSetValue_InThisConfiguration, None))
        per_cfg("after this(Default)=40")
        print("set all, None ->", dim.SetSystemValue3(mm(33), C.swSetValue_InAllConfigurations, None))
        per_cfg("after all=33")
        print("set specific Long ->", dim.SetSystemValue3(mm(44), C.swSetValue_InSpecificConfigurations, ["Long"]))
        per_cfg("after specific Long=44")
        # driven state of an equation-driven dim
        mgr = typed(doc.GetEquationMgr(), "IEquationMgr")
        mgr.Add2(-1, '"D1@Boss-Extrude1" = 25', True); doc.EditRebuild3()
        print("eq-driven DrivenState", dim.DrivenState, "IsReference", dim.IsReference(), "ReadOnly", dim.ReadOnly,
              "set ->", dim.SetSystemValue3(mm(50), C.swSetValue_InThisConfiguration, None), dim.SystemValue)
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
