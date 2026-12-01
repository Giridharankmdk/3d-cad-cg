"""Inspection scenarios (see drive.py)."""
import json


async def block(s, stem="i_block", dims=False):
    p = await s.new_part(stem)
    await s("sw_create_sketch", {"plane": "Top Plane", "doc": p}, quiet=True)
    await s("sw_sketch_center_rectangle", {"cx": 0, "cy": 0, "width": 100, "height": 60, "doc": p}, quiet=True)
    if dims:
        await s("sw_add_dimension", {"entity_point": [0, -30], "text_point": [0, -45], "value": 100, "doc": p},
                quiet=True)
        await s("sw_add_dimension", {"entity_point": [-50, 0], "text_point": [-65, 0], "value": 60, "doc": p},
                quiet=True)
    await s("sw_close_sketch", {"doc": p}, quiet=True)
    await s("sw_extrude", {"depth": 20, "doc": p})
    return p


async def mass(s):
    p = await block(s)
    await s("sw_get_mass_properties", {"doc": p})
    await s("sw_get_bounding_box", {"doc": p})


async def full(s):
    p = await block(s, "i_full", dims=True)
    await s("sw_chamfer", {"distance": 5, "angle": 30, "edge_points": [[0, 20, 30]], "doc": p})
    await s("sw_hole", {"diameter": 10, "face_point": [25, 20, 0], "doc": p})
    await s("sw_fillet", {"radius": 3, "edge_points": [[-50, 10, -30]], "doc": p})
    await s("sw_linear_pattern", {"features": ["Hole1"], "count": 3, "spacing": 20, "direction_point": [0, 0, 30],
                                  "reverse": True, "doc": p})
    await s("sw_run_python", {"doc": p, "code": (  # user folder around Fillet1
        "doc.ClearSelection2(True)\n"
        "select(doc, 'Fillet1', 'BODYFEATURE')\n"
        "f = typed(typed(doc.FeatureManager, 'IFeatureManager').InsertFeatureTreeFolder2(C.swFeatureTreeFolder_Containing), 'IFeature')\n"
        "result = f.Name if f else None")})

    # --- tree
    await s("sw_get_feature_tree", {"doc": p})
    await s("sw_get_feature_tree", {"doc": p, "include_sketches": False})
    await s("sw_get_feature_tree", {"doc": p, "include_hidden_folders": True}, quiet=False)

    # --- mass / box
    await s("sw_get_mass_properties", {"doc": p})
    await s("sw_get_bounding_box", {"doc": p})

    # --- dimensions
    dims = await s("sw_list_dimensions", {"doc": p})
    await s("sw_list_dimensions", {"doc": p, "feature": "Boss-Extrude1"})
    await s("sw_list_dimensions", {"doc": p, "feature": "Chamfer1"})
    await s("sw_list_dimensions", {"doc": p, "feature": "Hole1"})
    await s("sw_list_dimensions", {"doc": p, "feature": "LPattern1"})
    await s("sw_list_dimensions", {"doc": p, "feature": "NoSuchFeature"}, expect_error=True)
    await s("sw_set_dimension", {"full_name": "D1@Sketch2", "value": 12, "doc": p})   # hole diameter
    await s("sw_set_dimension", {"full_name": "D1@Hole1", "value": 11, "doc": p})     # alias via owner feature
    await s("sw_get_mass_properties", {"doc": p}, quiet=True)
    lp = [d for d in dims.get("dimensions", []) if d["type"] == "integer"] if isinstance(dims, dict) else []
    if lp:
        await s("sw_set_dimension", {"full_name": lp[0]["full_name"], "value": 2, "doc": p})
        await s("sw_set_dimension", {"full_name": lp[0]["full_name"], "value": 3, "doc": p})
    await s("sw_set_dimension", {"full_name": "D1@Boss-Extrude1", "value": 30, "doc": p})
    await s("sw_get_bounding_box", {"doc": p})
    ang = next((d["full_name"] for d in dims.get("dimensions", []) if d["type"] == "angular"), None) \
        if isinstance(dims, dict) else None
    if ang:
        await s("sw_set_dimension", {"full_name": ang, "value": 45, "doc": p})
    await s("sw_set_dimension", {"full_name": "D9@Nowhere", "value": 1, "doc": p}, expect_error=True)
    await s("sw_set_dimension", {"full_name": "D1@Boss-Extrude1", "value": -5, "doc": p}, expect_error=True)
    await s("sw_list_dimensions", {"doc": p, "feature": "Boss-Extrude1"})

    # --- custom properties
    await s("sw_set_custom_property", {"name": "Description", "value": "Inspection test block", "doc": p})
    await s("sw_set_custom_property", {"name": "Qty", "value": 4, "property_type": "number", "doc": p})
    await s("sw_set_custom_property", {"name": "Weight", "value": '"SW-Mass@i_full.SLDPRT"', "doc": p})
    await s("sw_set_custom_property", {"name": "Qty", "value": "four", "property_type": "text", "doc": p})
    await s("sw_set_custom_property", {"name": "Qty", "value": "abc", "property_type": "number", "doc": p},
            expect_error=True)
    await s("sw_set_custom_property", {"name": "Approved", "value": "Yes", "property_type": "yes_or_no", "doc": p})
    await s("sw_set_custom_property", {"name": "Released", "value": "2026-10-13", "property_type": "date", "doc": p})
    await s("sw_set_custom_property", {"name": "Description", "value": "Renamed block", "doc": p})
    await s("sw_set_custom_property", {"name": "CfgNote", "value": "cfg only", "configuration": "Default",
                                       "doc": p})
    await s("sw_get_custom_properties", {"doc": p})
    await s("sw_get_custom_properties", {"doc": p, "configuration": "Default"})
    await s("sw_delete_custom_property", {"name": "Qty", "doc": p})
    await s("sw_delete_custom_property", {"name": "Qty", "doc": p}, expect_error=True)
    await s("sw_get_custom_properties", {"doc": p, "configuration": "Bogus"}, expect_error=True)

    # --- configurations (add one through the escape hatch)
    await s("sw_run_python", {"doc": p, "code": (
        "cm = typed(doc.ConfigurationManager, 'IConfigurationManager')\n"
        "c = cm.AddConfiguration2('Long', 'long variant', '', 0, '', '', True)\n"
        "result = typed(c, 'IConfiguration').Name if c else None")})
    await s("sw_list_configurations", {"doc": p})
    await s("sw_activate_configuration", {"name": "Default", "doc": p})
    await s("sw_set_dimension", {"full_name": "D1@Boss-Extrude1", "value": 40, "doc": p})
    await s("sw_activate_configuration", {"name": "Long", "doc": p})
    await s("sw_list_dimensions", {"doc": p, "feature": "Boss-Extrude1"})
    await s("sw_activate_configuration", {"name": "Default", "doc": p})
    await s("sw_list_dimensions", {"doc": p, "feature": "Boss-Extrude1"})
    await s("sw_set_dimension", {"full_name": "D2@Sketch1", "value": 50, "all_configurations": True, "doc": p})
    await s("sw_activate_configuration", {"name": "Long", "doc": p})
    await s("sw_get_bounding_box", {"doc": p})
    await s("sw_activate_configuration", {"name": "Default", "doc": p})
    await s("sw_get_bounding_box", {"doc": p})
    await s("sw_activate_configuration", {"name": "Nope", "doc": p}, expect_error=True)

    # --- equations
    await s("sw_get_equations", {"doc": p})
    await s("sw_add_equation", {"equation": '"Width" = 80', "doc": p})
    await s("sw_add_equation", {"equation": '"D1@Boss-Extrude1" = "Width" / 4', "doc": p})
    await s("sw_get_equations", {"doc": p})
    await s("sw_list_dimensions", {"doc": p, "feature": "Boss-Extrude1"})
    await s("sw_set_dimension", {"full_name": "D1@Boss-Extrude1", "value": 33, "doc": p}, expect_error=True)
    await s("sw_add_equation", {"equation": '"D1@Fillet1" = "Width" / 20', "doc": p})
    await s("sw_add_equation", {"equation": 'this is not = an equation (', "doc": p}, expect_error=True)
    await s("sw_add_equation", {"equation": '"D7@Nowhere" = 5', "doc": p}, expect_error=True)
    await s("sw_get_equations", {"doc": p})

    # --- material
    await s("sw_get_material", {"doc": p})
    await s("sw_set_material", {"material": "AISI 304", "doc": p})
    await s("sw_get_material", {"doc": p})
    await s("sw_get_mass_properties", {"doc": p})
    await s("sw_set_material", {"material": "6061 Alloy", "doc": p})
    await s("sw_set_material", {"material": "Unobtainium 9000", "doc": p}, expect_error=True)
    await s("sw_get_material", {"doc": p})

    # --- suppression
    await s("sw_set_feature_suppression", {"feature": "Chamfer1", "suppressed": True, "doc": p})
    await s("sw_get_mass_properties", {"doc": p}, quiet=True)
    await s("sw_set_feature_suppression", {"feature": "Chamfer1", "suppressed": False, "doc": p})
    await s("sw_set_feature_suppression", {"feature": "Ghost", "suppressed": True, "doc": p}, expect_error=True)
    await s("sw_get_feature_tree", {"doc": p, "include_sketches": False})

    # --- selection
    await s("sw_get_selection", {"doc": p})
    await s("sw_run_python", {"doc": p, "code": (
        "doc.ClearSelection2(True)\n"
        "ext = typed(doc.Extension, 'IModelDocExtension')\n"
        "r = []\n"
        "r.append(ext.SelectByRay(-0.035, 0.1, 0.01, 0, -1, 0, 0.0005, 2, True, 0, 0))\n"  # top face
        "r.append(ext.SelectByID2('Front Plane', 'PLANE', 0, 0, 0, True, 0, None, 0))\n"
        "r.append(ext.SelectByID2('Boss-Extrude1', 'BODYFEATURE', 0, 0, 0, True, 0, None, 0))\n"
        "r.append(ext.SelectByID2('Sketch1', 'SKETCH', 0, 0, 0, True, 0, None, 0))\n"
        "body = typed(typed(doc, 'IPartDoc').GetBodies2(0, True)[0], 'IBody2')\n"
        "sd = typed(typed(doc.SelectionManager, 'ISelectionMgr').CreateSelectData(), 'ISelectData')\n"
        "e = [x for x in typed_list(body.GetEdges(), 'IEdge') if typed(x.GetCurve(), 'ICurve').IsLine()][0]; r.append(typed(e, 'IEntity').Select4(True, sd))\n"
        "v = typed(e.GetStartVertex(), 'IVertex'); r.append(typed(v, 'IEntity').Select4(True, sd))\n"
        "cyl = [f for f in typed_list(body.GetFaces(), 'IFace2') if typed(f.GetSurface(), 'ISurface').IsCylinder()]\n"
        "r.append(typed(cyl[0], 'IEntity').Select4(True, sd) if cyl else 'nocyl')\n"
        "result = r")})
    await s("sw_get_selection", {"doc": p})
    # dimension + sketch segment selection
    await s("sw_run_python", {"doc": p, "code": (
        "doc.ClearSelection2(True)\n"
        "pd = typed(doc, 'IPartDoc')\nf = typed(pd.FeatureByName('Boss-Extrude1'), 'IFeature')\n"
        "dd = typed(f.GetFirstDisplayDimension(), 'IDisplayDimension')\n"
        "r = [typed(dd.GetAnnotation(), 'IAnnotation').Select2(True, 0)]\n"
        "sk = typed(typed(pd.FeatureByName('Sketch1'), 'IFeature').GetSpecificFeature2(), 'ISketch')\n"
        "seg = typed(sk.GetSketchSegments()[0], 'ISketchSegment')\n"
        "sd = typed(typed(doc.SelectionManager, 'ISelectionMgr').CreateSelectData(), 'ISelectData')\n"
        "r.append(seg.Select4(True, sd))\n"
        "pt = typed(sk.GetSketchPoints2()[0], 'ISketchPoint'); r.append(pt.Select4(True, sd))\n"
        "result = r")})
    await s("sw_get_selection", {"doc": p})
    await s("sw_run_python", {"doc": p, "code": "doc.ClearSelection2(True); result = 'cleared'"})
    await s("sw_screenshot", {"doc": p, "orientation": "isometric"})
    with open(s.tag + "_done.txt", "w") as fh:
        fh.write(json.dumps(s.docs))


async def dimtypes(s):
    p = await block(s, "i_dimtypes")
    await s("sw_hole", {"diameter": 10, "face_point": [25, 20, 0], "doc": p}, quiet=True)
    await s("sw_fillet", {"radius": 3, "edge_points": [[-50, 10, -30]], "doc": p}, quiet=True)
    await s("sw_create_sketch", {"plane": "Front Plane", "doc": p}, quiet=True)
    await s("sw_sketch_circle", {"cx": 0, "cy": 50, "radius": 8, "doc": p}, quiet=True)
    await s("sw_add_dimension", {"entity_point": [8, 50], "text_point": [20, 60], "doc": p}, quiet=True)
    await s("sw_close_sketch", {"doc": p}, quiet=True)
    await s("sw_run_python", {"doc": p, "code": (
        "out = []\n"
        "f = typed(doc.FirstFeature(), 'IFeature')\n"
        "while f is not None:\n"
        "    subs = [f]\n"
        "    s = typed(f.GetFirstSubFeature(), 'IFeature')\n"
        "    while s is not None:\n"
        "        subs.append(s); s = typed(s.GetNextSubFeature(), 'IFeature')\n"
        "    for g in subs:\n"
        "        dd = typed(g.GetFirstDisplayDimension(), 'IDisplayDimension')\n"
        "        while dd is not None:\n"
        "            dm = typed(dd.GetDimension2(0), 'IDimension')\n"
        "            out.append([g.Name, dm.Name, dm.FullName, dm.SystemValue, dd.GetType(), dd.Type2, dd.Diametric, dm.GetType()])\n"
        "            dd = typed(g.GetNextDisplayDimension(dd), 'IDisplayDimension')\n"
        "    f = typed(f.GetNextFeature(), 'IFeature')\n"
        "result = out")})
    await s("sw_list_dimensions", {"doc": p})


async def asm(s):
    p = await block(s, "i_asmpart")
    await s("sw_set_material", {"material": "ABS", "doc": p})
    await s("sw_save", {"doc": p}, quiet=True)
    r = await s("sw_new_document", {"doc_type": "assembly",
                                     "template": r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Assembly.asmdot"})
    a = str(s.docs[0]).replace("i_asmpart.SLDPRT", "i_asm.SLDASM")
    await s("sw_save_as", {"path": a, "doc": r["title"]}, quiet=True)
    s.docs.insert(0, a)  # close the assembly before the part
    await s("sw_insert_component", {"path": p, "doc": a}, quiet=True)
    await s("sw_insert_component", {"path": p, "x": 200, "y": 0, "z": 0, "doc": a}, quiet=True)
    await s("sw_get_feature_tree", {"doc": a})
    await s("sw_get_mass_properties", {"doc": a})
    await s("sw_get_bounding_box", {"doc": a})
    await s("sw_list_configurations", {"doc": a})
    await s("sw_list_dimensions", {"doc": a})
    await s("sw_set_custom_property", {"name": "Project", "value": "MCP", "doc": a})
    await s("sw_get_custom_properties", {"doc": a})
    await s("sw_get_material", {"doc": a}, expect_error=True)
    await s("sw_set_material", {"material": "ABS", "doc": a}, expect_error=True)
    await s("sw_get_equations", {"doc": a})
    await s("sw_run_python", {"doc": a, "code": (
        "doc.ClearSelection2(True)\n"
        "ext = typed(doc.Extension, 'IModelDocExtension')\n"
        "t = doc.GetTitle().split('.')[0]\n"
        "r = [ext.SelectByID2(f'i_asmpart-2@{t}', 'COMPONENT', 0, 0, 0, True, 0, None, 0)]\n"
        "r.append(ext.SelectByRay(0.2, 0.1, 0.0, 0, -1, 0, 0.0005, 2, True, 0, 0))\n"
        "result = r")})
    await s("sw_get_selection", {"doc": a})
    await s("sw_set_feature_suppression", {"feature": "i_asmpart-2", "suppressed": True, "doc": a})
    await s("sw_get_mass_properties", {"doc": a}, quiet=True)
    await s("sw_get_feature_tree", {"doc": a})
    await s("sw_set_feature_suppression", {"feature": "i_asmpart-2", "suppressed": False, "doc": a})
    await s("sw_run_python", {"doc": a, "code": "doc.ClearSelection2(True); result = 1"}, quiet=True)
    await s("sw_screenshot", {"doc": a, "orientation": "isometric"})


async def bad_inputs(s):
    await s("sw_get_mass_properties", {"doc": "definitely_not_open.SLDPRT"}, expect_error=True)
    p = await s.new_part("i_empty")
    await s("sw_get_mass_properties", {"doc": p}, expect_error=True)
    await s("sw_get_bounding_box", {"doc": p}, expect_error=True)
    await s("sw_get_feature_tree", {"doc": p})
    await s("sw_list_dimensions", {"doc": p})
    await s("sw_get_equations", {"doc": p})
    await s("sw_get_material", {"doc": p})
    await s("sw_get_selection", {"doc": p})
    await s("sw_set_dimension", {"full_name": "D1@Sketch1", "value": 5, "doc": p}, expect_error=True)
    await s("sw_set_feature_suppression", {"feature": "Front Plane", "suppressed": True, "doc": p},
            expect_error=True)
    r = await s("sw_new_document", {"doc_type": "drawing",
                                     "template": r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Drawing.drwdot"})
    dw = p.replace("i_empty.SLDPRT", "i_draw.SLDDRW")
    await s("sw_save_as", {"path": dw, "doc": r["title"]}, quiet=True)
    s.docs.append(dw)
    await s("sw_get_mass_properties", {"doc": dw}, expect_error=True)
    await s("sw_get_bounding_box", {"doc": dw}, expect_error=True)
    await s("sw_list_configurations", {"doc": dw}, expect_error=True)
    await s("sw_get_material", {"doc": dw}, expect_error=True)
    await s("sw_get_feature_tree", {"doc": dw})
    await s("sw_list_dimensions", {"doc": dw})
    await s("sw_get_custom_properties", {"doc": dw})
    await s("sw_status", {})



