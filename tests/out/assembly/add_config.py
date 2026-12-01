"""Add a 'Long' configuration (pin depth 50 mm) to my own test part AsmTestPin.SLDPRT and save it."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import mm, typed  # noqa: E402

PIN = str(Path(__file__).resolve().parent / "AsmTestPin.SLDPRT")


def main():
    doc = swcom.doc_by_name(PIN)
    print("doc", doc.GetTitle(), doc.GetPathName())
    cm = typed(doc.ConfigurationManager, "IConfigurationManager")
    cfg = cm.AddConfiguration2("Long", "", "", 0, "", "", True)
    print("added", cfg is not None, doc.GetConfigurationNames())
    dim = typed(doc.Parameter("D1@Boss-Extrude1"), "IDimension")
    print("dim", dim.SystemValue, dim.SetSystemValue3(mm(50), 3, ["Long"]))  # swSetValue_InSpecificConfigurations
    doc.EditRebuild3()
    print("show default", doc.ShowConfiguration2("Default"))
    print("save", doc.Save3(1, 0, 0))
    print("names", swcom.app().GetConfigurationNames(PIN))


swcom.call_com(main)
