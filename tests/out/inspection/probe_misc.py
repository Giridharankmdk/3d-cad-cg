import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom
from solidworks_mcp.swcom import typed, C, mm

TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"


def eqs(mgr, label):
    print(label, "count", mgr.GetCount(), "disabledcount", mgr.GetDisabledEquationCount(), "status", mgr.Status)
    for i in range(mgr.GetCount()):
        print("   ", i, mgr.Equation(i), mgr.Value(i), "glob", mgr.GlobalVariable(i), "dis", mgr.Disabled(i),
              "supp", mgr.Suppression(i), "cfgopt", mgr.GetConfigurationOption(i))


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
        mgr = typed(doc.GetEquationMgr(), "IEquationMgr")
        print("add gv", mgr.Add2(-1, '"Width" = 80', True))
        print("add eq", mgr.Add2(-1, '"D1@Boss-Extrude1" = "Width" / 4', True))
        print("rebuild", doc.EditRebuild3())
        eqs(mgr, "one config")
        print("bad eq", mgr.Add2(-1, 'this is not = an equation (', True), "count", mgr.GetCount())
        print("eq to missing dim", mgr.Add2(-1, '"D7@Nowhere" = 5', True), "count", mgr.GetCount())
        eqs(mgr, "after bad")
        print("D1", typed(doc.Parameter("D1@Boss-Extrude1"), "IDimension").SystemValue)

        # custom property type change
        cpm = typed(typed(doc.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
        print("add qty num", cpm.Add3("Qty", C.swCustomInfoNumber, "4", C.swCustomPropertyReplaceValue))
        print("names", cpm.GetNames(), "type", cpm.GetType2("Qty"), cpm.Get6("Qty", False))
        r = cpm.Add3("Qty", C.swCustomInfoText, "four", C.swCustomPropertyReplaceValue)
        print("replace as text ->", r, "names", cpm.GetNames(), "type", cpm.GetType2("Qty"), cpm.Get6("Qty", False))
        r = cpm.Add3("Qty", C.swCustomInfoText, "four", C.swCustomPropertyDeleteAndAdd)
        print("deleteandadd ->", r, "names", cpm.GetNames(), "type", cpm.GetType2("Qty"), cpm.Get6("Qty", False))
        print("count", cpm.Count)
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
