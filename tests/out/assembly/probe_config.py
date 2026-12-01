"""Probe: does the 'Long' configuration of my AsmTestPin part carry the 50 mm depth, and what does AsmFinal show?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import typed  # noqa: E402

PIN = str(Path(__file__).resolve().parent / "AsmTestPin.SLDPRT")


def comp_box():
    asm = swcom.doc_by_name("AsmFinal")
    comp = typed(typed(asm, "IAssemblyDoc").GetComponentByName("AsmTestPin-1"), "IComponent2")
    box = comp.GetBox(False, False)
    return comp.ReferencedConfiguration, [round(v * 1000, 3) for v in box]


def main():
    pin = swcom.doc_by_name(PIN)
    dim = typed(pin.Parameter("D1@Boss-Extrude1"), "IDimension")
    for cfg, depth in (("Default", 0.03), ("Long", 0.05)):
        pin.ShowConfiguration2(cfg)
        d = typed(pin.Parameter("D1@Boss-Extrude1"), "IDimension")
        print("set", cfg, d.SetSystemValue3(depth, 1, None), pin.EditRebuild3())  # swSetValue_InThisConfiguration
    for cfg in ("Long", "Default"):
        pin.ShowConfiguration2(cfg)
        pin.EditRebuild3()
        d = typed(pin.Parameter("D1@Boss-Extrude1"), "IDimension")
        print("show", cfg, "depth", d.SystemValue, "box", [round(v * 1000, 1) for v in typed(pin, "IPartDoc").GetPartBox(True)])
    print("save", pin.Save3(1, 0, 0))
    print("before asm rebuild", comp_box())
    asm = swcom.doc_by_name("AsmFinal")
    print("rebuild", asm.ForceRebuild3(False))
    print("after asm rebuild", comp_box())


swcom.call_com(main)
