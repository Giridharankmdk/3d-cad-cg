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
    print("title", title)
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
        ext = typed(doc.Extension, "IModelDocExtension")
        print("density pref", ext.GetUserPreferenceDouble(C.swMaterialPropertyDensity, 0))
        print("unit system", ext.GetUserPreferenceInteger(C.swUnitSystem, 0))
        print("mass unit", ext.GetUserPreferenceInteger(C.swUnitsMassPropMass, 0),
              "vol unit", ext.GetUserPreferenceInteger(C.swUnitsMassPropVolume, 0),
              "len unit", ext.GetUserPreferenceInteger(C.swUnitsMassPropLength, 0))
        for usu in (None, True, False):
            mp = typed(ext.CreateMassProperty(), "IMassProperty")
            if usu is not None:
                mp.UseSystemUnits = usu
            print("USU", usu, "->", mp.UseSystemUnits, "mass", mp.Mass, "vol", mp.Volume, "dens", mp.Density,
                  "area", mp.SurfaceArea, "PMI", mp.PrincipleMomentsOfInertia, "com", mp.CenterOfMass,
                  "override", mp.OverrideMass, "UA", mp.UserAssigned)
        r = ext.GetMassProperties2(1, 0, False)
        print("GetMassProperties2", r)
        r = doc.GetMassProperties2(0) if hasattr(doc, "GetMassProperties2") else None
        print("doc.GetMassProperties2", r)
        part = typed(doc, "IPartDoc")
        print("material", part.GetMaterialPropertyName2(""), part.GetMaterialPropertyName2("Default"))
        # set material and re-check
        part.SetMaterialPropertyName2("Default", "SOLIDWORKS Materials", "AISI 304")
        print("material after", part.GetMaterialPropertyName2("Default"))
        mp = typed(ext.CreateMassProperty(), "IMassProperty")
        mp.UseSystemUnits = True
        print("AISI mass", mp.Mass, "dens", mp.Density, "PMI", mp.PrincipleMomentsOfInertia)
        print("GetMassProperties2", ext.GetMassProperties2(1, 0, False))
        print("density pref after", ext.GetUserPreferenceDouble(C.swMaterialPropertyDensity, 0))
    finally:
        sw.CloseDoc(title)


swcom.call_com(run)
