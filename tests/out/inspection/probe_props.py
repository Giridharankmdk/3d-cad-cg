import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom
from solidworks_mcp.swcom import typed, C

TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"


def run():
    sw = swcom.app()
    doc = typed(sw.NewDocument(TPL, 0, 0, 0), "IModelDoc2")
    title = doc.GetTitle()
    try:
        cpm = typed(typed(doc.Extension, "IModelDocExtension").CustomPropertyManager(""), "ICustomPropertyManager")
        show = lambda lbl: print(lbl, "names", cpm.GetNames(), "type", cpm.GetType2("Qty"), cpm.Get6("Qty", False))
        print("add num", cpm.Add3("Qty", C.swCustomInfoNumber, "4", C.swCustomPropertyReplaceValue)); show("  ")
        print("delete", cpm.Delete2("Qty")); show("  ")
        print("add text", cpm.Add3("Qty", C.swCustomInfoText, "four", C.swCustomPropertyReplaceValue)); show("  ")
        print("same type replace", cpm.Add3("Qty", C.swCustomInfoText, "five", C.swCustomPropertyReplaceValue)); show("  ")
        print("number with text value", cpm.Add3("N", C.swCustomInfoNumber, "abc", C.swCustomPropertyReplaceValue),
              cpm.GetNames(), cpm.GetType2("N"), cpm.Get6("N", False))
        print("yesno", cpm.Add3("YN", C.swCustomInfoYesOrNo, "Yes", C.swCustomPropertyReplaceValue),
              cpm.GetType2("YN"), cpm.Get6("YN", False))
        print("date", cpm.Add3("DT", C.swCustomInfoDate, "2026-10-13", C.swCustomPropertyReplaceValue),
              cpm.GetType2("DT"), cpm.Get6("DT", False))
        print("double", cpm.Add3("DB", C.swCustomInfoDouble, "2.5", C.swCustomPropertyReplaceValue),
              cpm.GetType2("DB"), cpm.Get6("DB", False))
        print("get missing", cpm.Get6("Missing", False), cpm.GetType2("Missing"))
        print("names", cpm.GetNames())
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
