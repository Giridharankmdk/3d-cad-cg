export const meta = {
  name: 'solidworks-mcp-build',
  description: 'Build, live-test, review and E2E-verify the SolidWorks 2018 MCP tool modules',
  phases: [
    { title: 'Build', detail: 'one agent per tool module, static checks only (parallel)' },
    { title: 'Live test', detail: 'serialized live SolidWorks testing + fixing per module' },
    { title: 'Review', detail: 'adversarial static review across lenses' },
    { title: 'Fix', detail: 'apply verified review findings, serialized live retest' },
    { title: 'E2E', detail: 'realistic end-to-end scenarios through MCP' },
  ],
}

const ROOT = 'C:\\Users\\giridharan.m\\Documents\\Solidworks- claude integration'

const COMMON = `
You are working on a Python MCP server that lets Claude drive SolidWorks 2018 (API v26, SP1) over COM.
Project root: ${ROOT}  (Windows, PowerShell. Run Python ONLY via "uv run python ..." from the project root.)

READ FIRST: docs/DEV_NOTES.md, solidworks_mcp/swcom.py, solidworks_mcp/app.py, solidworks_mcp/tools/connection.py (reference module style), tests/mcp_call.py.

Conventions (mandatory):
- Each tool is a plain SYNC function decorated with @sw_tool() from ..app; name starts with "sw_". The docstring is the tool description Claude sees: first line = crisp summary; then say when to use it, units, and what it returns. Use typing.Annotated[..., pydantic.Field(description=...)] for any non-obvious parameter. Use Literal[...] for enumerated choices (e.g. end conditions, orientations).
- Public units: millimetres and degrees. Convert with swcom.mm()/to_mm() and math.radians at the boundary. Return JSON-serializable dicts/lists (convert COM tuples to lists, round floats sensibly, report lengths in mm).
- Wrap EVERY object SolidWorks returns with swcom.typed(obj, "IInterfaceName") before using it. Verify EVERY method signature, arg count/order, and method-vs-property against the makepy file .gen_py/83A33D31-27C5-11CE-BFD4-00400513BB57x0x26x0.py (grep "class IXxx" then "def Method"; properties are in _prop_map_get_/_prop_map_put_). Enum values come from swcom.C (swconst; grep .gen_py/4687F359-55D0-4CD3-B6CF-2EB42C11F989x0x26x0.py). ByRef out params (16387 in the type tuple) take a placeholder and return in a tuple. Pass None for VBA Nothing.
- Use swcom helpers (app, active_doc, doc_by_name, select, typed, mm, to_mm, C, SolidWorksError). Raise swcom.SolidWorksError with actionable messages when SolidWorks returns None/False (feature creation failed, selection failed, etc). Many tools take an optional "doc: str | None = None" (title or path) targeting a specific open doc; default active doc.
- Clear the selection (doc.ClearSelection2(True)) before doing your own selections for a feature.
- Do NOT edit swcom.py, app.py, server.py, or other agents' modules unless your instructions explicitly allow it. If you need a shared helper, put a private helper in your own module and mention it in your report.
- Keep code idiomatic, compact, with comment density similar to swcom.py.
`

const LIVE_RULES = `
LIVE SolidWorks rules (SolidWorks is running on this PC and is visible to the user):
- The user has their own unsaved document "Part1" open. NEVER modify, save, or close it, and never close documents you did not create.
- Create your own throwaway documents, and close every document you create (sw.CloseDoc(title) closes without prompting) before finishing, even on failure.
- Save files ONLY under tests/out/<your-module-name>/ (create the folder).
- Test through the real MCP path: write a JSON steps file under tests/out/<module>/ and run "uv run python tests/mcp_call.py --script <file>" (or single calls). For quick API probes you may also use swcom.call_com(fn) in a scratch script under tests/out/<module>/.
- If a call hangs more than ~2 minutes, SolidWorks probably raised a modal dialog: report it, and avoid that API path.
- Verify results by checking the returned data (feature names, mass/volume numbers, counts) AND by looking at sw_screenshot images (Read the PNG written to tests/out/) once the view module exists.
`

const MODULES = [
  { key: 'documents', file: 'solidworks_mcp/tools/documents.py', spec: `
Document lifecycle tools:
- sw_new_document(doc_type: Literal["part","assembly","drawing"], template: str|None=None, paper_size? for drawings (default A3 landscape or the template's own)) -> {title, type}. Default template from sw.GetUserPreferenceStringValue(C.swDefaultTemplatePart/Assembly/Drawing).
- sw_open_document(path, read_only=False, configuration=None) -> uses sw.OpenDoc6 with type inferred from extension (.sldprt/.sldasm/.slddrw); report errors/warnings bitmasks decoded to names where possible (swFileLoadError_e / swFileLoadWarning_e).
- sw_save(doc=None) (Save3 with silent options; error if doc never saved -> tell to use sw_save_as).
- sw_save_as(path, doc=None, as_copy=False) -> IModelDocExtension.SaveAs with swSaveAsCurrentVersion, swSaveAsOptions_Silent (+Copy). Format chosen by extension: native (.sldprt/.sldasm/.slddrw), .step/.stp, .igs/.iges, .stl, .x_t, .x_b, .pdf, .dxf, .dwg, .3mf?, .jpg/.tif, .eprt/.easm/.edrw. Create parent folder. Return {path, size_bytes, errors, warnings}. Fail clearly if file not produced.
- sw_close_document(doc=None, save=False) (save first if requested), sw_close_all(save=False, include Part1? -> NO: by default skip... actually expose exclude list param; default closes all - document that it is destructive). 
- sw_list_documents() -> titles, paths, types, dirty, active flag, visible.
- sw_activate_document(doc) -> uses swcom.activate.
- sw_rebuild(doc=None, force=False) -> EditRebuild3 / ForceRebuild3(False); report rebuild errors if available (e.g. features with errors via IFeature.GetErrorCode2).
`},
  { key: 'inspection', file: 'solidworks_mcp/tools/inspection.py', spec: `
Model inspection & parameters:
- sw_get_feature_tree(doc=None, include_hidden_folders=False, include_sketches=True) -> ordered list of features {name, type (GetTypeName2), suppressed, has_error, children (sub-features e.g. sketches under extrusions)}. Skip system folders (Comments, Favorites, History, Selection Sets, Sensors, Design Binder, Annotations, bodies folders, Lights/Cameras, Equations folder) unless include_hidden_folders.
- sw_get_mass_properties(doc=None) -> mass (kg), volume (mm^3), surface area (mm^2), density (kg/m^3), center of mass (mm), principal moments if easy; use IModelDocExtension.CreateMassProperty / IMassProperty. Investigate units: a 100x60x20 block with no material reported Mass 0.00012 — determine why (default density?) and report correctly.
- sw_get_bounding_box(doc=None) -> mm extents & size (IPartDoc.GetPartBox / assembly via GetBox).
- sw_list_dimensions(doc=None, feature: str|None=None) -> each dimension {full_name like "D1@Sketch1", value (mm or deg), type linear/angular, driven/reference}; iterate features -> IFeature.GetFirstDisplayDimension/GetNextDisplayDimension -> IDisplayDimension.GetDimension2(0) -> IDimension (FullName, GetSystemValue3/ SystemValue, GetType?).
- sw_set_dimension(full_name: str, value: float, doc=None, rebuild=True) -> via doc.Parameter(full_name) (IDimension) SetSystemValue3(value_m_or_rad, swSetValue_InThisConfiguration or all configs, None) then EditRebuild3; angular dims in degrees. Return old/new values.
- sw_get_custom_properties(doc=None, configuration: str|None=None) -> name, type, value, resolved value (ICustomPropertyManager via doc.Extension.CustomPropertyManager(config or "")); GetAll3 or GetNames+Get6.
- sw_set_custom_property(name, value, configuration=None, doc=None) (Add3 with swCustomPropertyReplaceValue, type text), sw_delete_custom_property(name, configuration=None, doc=None).
- sw_list_configurations(doc=None) / sw_activate_configuration(name, doc=None) (ShowConfiguration2).
- sw_get_equations(doc=None) / sw_add_equation(equation e.g. '"D1@Sketch1" = 2 * "D2@Sketch1"' or global variable '"Width" = 50', doc=None) via IEquationMgr.
- sw_get_material(doc=None) / sw_set_material(material: str e.g. "AISI 304", "6061 Alloy", "ABS", database="SOLIDWORKS Materials", configuration=None) via IPartDoc.GetMaterialPropertyName2 / SetMaterialPropertyName2 (parts only).
- sw_set_feature_suppression(feature: str, suppressed: bool, doc=None) via select + EditSuppress2/EditUnsuppress2 (or IFeature.SetSuppression2).
- sw_get_selection(doc=None) -> what the user currently has selected in the UI (ISelectionMgr: count, types (swSelectType_e names), names where available, and for faces/edges a point). Very useful so Claude can act on "this edge I selected".
`},
  { key: 'sketch', file: 'solidworks_mcp/tools/sketch.py', spec: `
Sketching tools (2D). All coordinates in mm in the SKETCH's coordinate system (document this precisely after confirming live how SketchManager.Create* interprets coordinates on Front/Top/Right planes and on faces — model space vs sketch space).
- sw_create_sketch(plane: str|None="Front Plane", face_point: list[float]|None=None (x,y,z mm point on a planar face to sketch on), doc=None) -> opens a new sketch, returns its name (doc.GetActiveSketch2 -> IFeature name).
- sw_edit_sketch(name, doc=None), sw_close_sketch(doc=None) (exits sketch; return sketch name & entity count & whether fully defined if cheap).
- Entities (each requires an active sketch; raise clear error otherwise; use AddToDB=True during creation then restore previous value): sw_sketch_line(x1,y1,x2,y2, construction=False), sw_sketch_centerline(...), sw_sketch_polyline(points: list[[x,y]], closed: bool=True), sw_sketch_rectangle(x1,y1,x2,y2) corner rectangle, sw_sketch_center_rectangle(cx,cy,width,height), sw_sketch_circle(cx,cy,radius), sw_sketch_arc(cx,cy,x1,y1,x2,y2,direction: Literal["ccw","cw"]) center-point arc, sw_sketch_three_point_arc, sw_sketch_polygon(cx,cy,radius,sides,inscribed=True), sw_sketch_slot(x1,y1,x2,y2,width) straight slot, sw_sketch_point(x,y), sw_sketch_spline(points), sw_sketch_fillet(radius, at vertex point) optional.
- sw_add_dimension(entity_point: [x,y] point on a sketch entity, text_point: [x,y], value: float|None=None (mm, sets the dimension), second_point optional for distance between two entities) -> select the entity by point (SelectByID2 with "" and type "SKETCHSEGMENT"/"EXTSKETCHPOINT"... figure out the coordinate space for selection which is MODEL space, so convert sketch->model using the sketch's ModelToSketchTransform inverse (ISketch.ModelToSketchTransform -> IMathTransform)), then doc.AddDimension2 (or IModelDocExtension.AddDimension), then set value via IDisplayDimension.GetDimension2(0).SetSystemValue3. MUST disable the "input dimension value" popup during the call: sw.SetUserPreferenceToggle(C.swInputDimValOnCreate, False) and restore it afterwards (it is True on this PC; leaving a modal popup would hang everything).
- sw_add_sketch_relation(relation: Literal["horizontal","vertical","coincident","tangent","equal","parallel","perpendicular","concentric","midpoint","fix","collinear"], points: list of [x,y] sketch points identifying entities) -> doc.SketchAddConstraints("sgHORIZONTAL2D" etc.).
- sw_get_sketch_info(name: str|None=None, doc=None) -> entities (lines with endpoints mm, arcs/circles center radius), constrained status (ISketch.GetConstrainedStatus), plane.
Provide a private helper for sketch<->model coordinate transforms using ISketch.ModelToSketchTransform (IMathTransform, .Inverse(), IMathUtility via sw.GetMathUtility() -> CreatePoint -> MultiplyTransform).
`},
  { key: 'features', file: 'solidworks_mcp/tools/features.py', spec: `
3D feature tools (parts). Always clear selection, select required inputs with swcom.select, call FeatureManager, check return, report the new feature name.
- sw_extrude(depth: float mm, sketch: str|None=None (default: last sketch in tree), end_condition: Literal["blind","through_all","mid_plane","up_to_next"]="blind", reverse=False, depth2: float|None (second direction), draft_angle: float=0, merge=True, thin_thickness: float|None=None optional) -> FeatureExtrusion2 (23 args, proven in docs/DEV_NOTES.md). Mid-plane = swEndCondMidPlane.
- sw_cut_extrude(depth, sketch=None, end_condition incl "through_all","through_all_both","blind","mid_plane", reverse=False, flip_side=False) -> FeatureCut4 (verify arg count from makepy; maybe 27 args) or FeatureCut3.
- sw_revolve(sketch=None, axis: str|None (name of a centerline/axis; if None uses the sketch centerline), angle=360, cut=False) -> FeatureRevolve2.
- sw_fillet(radius, edge_points: list[[x,y,z]]|None (mm points on edges), face_points optional, feature: str|None (fillet all edges of that feature's faces?) ) -> FeatureFillet3 or SimpleFillet / FeatureManager.FeatureFillet3 (verify signature; many array args — pass None/empty properly). Simplest robust route acceptable: select edges by point then doc.FeatureFillet / IFeatureManager.FeatureFillet3.
- sw_chamfer(distance, edge_points, angle=45) -> FeatureManager.InsertFeatureChamfer.
- sw_shell(thickness, face_points: list of points on faces to remove) -> FeatureManager.InsertFeatureShell or doc.InsertFeatureShell.
- sw_hole(diameter, depth|through_all, face_point/position) simple: create sketch circle on face + cut is acceptable, OR Hole Wizard (HoleWizard5) if feasible. Keep it reliable.
- sw_linear_pattern(features: list[str], direction_edge_point or direction ref name, spacing, count, second direction optional) -> FeatureLinearPattern4/5 (verify), sw_circular_pattern(features, axis name/edge point, count, angle=360, equal_spacing=True) -> FeatureCircularPattern4/5, sw_mirror(features, plane) -> InsertMirrorFeature2.
- sw_reference_plane(reference: plane name or face point, offset mm, flip=False) -> InsertRefPlane with swRefPlaneReferenceConstraint_Distance; sw_reference_axis optional.
- sw_delete_feature(name, doc=None) (select + EditDelete or Extension.DeleteSelection2 with absorbed features option).
- sw_list_faces_edges(doc=None, body_index=0, max_items=200) -> faces {index, area mm^2, normal (for planar), a point ON the face (use IFace2.GetClosestPointOn or tessellation / GetBox center projected), surface type}, edges {index, length mm, midpoint mm (ICurve.Evaluate at mid param via IEdge.GetCurveParams3/ GetCurve + GetEndParams), type line/circle, radius}. These points feed edge_points/face_points of other tools — make sure the returned points actually select the intended entity via SelectByID2 ("FACE"/"EDGE" types).
`},
  { key: 'assembly', file: 'solidworks_mcp/tools/assembly.py', spec: `
Assembly tools (IAssemblyDoc):
- sw_insert_component(path: str (part/assembly file), x=0,y=0,z=0 mm, configuration: str|None, doc=None) -> ensure component doc is loaded (sw.OpenDoc6 silently, may be invisible) then IAssemblyDoc.AddComponent5 (verify signature) ; return component name like "Bracket-1".
- sw_list_components(doc=None, top_level_only=False) -> name, path, suppressed, fixed, configuration, transform origin (mm) from IComponent2.Transform2 (IMathTransform ArrayData: rotation 9 + translation 3 (m) + scale...).
- sw_add_mate(mate_type: Literal["coincident","concentric","distance","angle","parallel","perpendicular","tangent"], entity1: str, entity2: str, entity_type1/2 (e.g. "PLANE","FACE","AXIS","EDGE"), value (mm or deg) for distance/angle, alignment: Literal["aligned","anti_aligned","closest"]="closest", flip=False). Entities are SelectByID2 names, e.g. "Front Plane@Bracket-1@Assem1" for component planes; also support selecting faces by model point (entityN_point [x,y,z] mm with type "FACE"). Use IAssemblyDoc.AddMate5 (verify signature, 2018 has AddMate5) — mark=1 not needed for AddMate5 (check). Return mate name & error code decoded (swAddMateError_e).
- sw_fix_component(name, fixed: bool) (FixComponent/UnfixComponent after select "COMPONENT"), sw_move_component? (set IComponent2.Transform2 via math utility) optional, sw_suppress_component(name, suppressed).
- sw_check_interference(doc=None) -> IAssemblyDoc.InterferenceDetectionManager: GetInterferences count and volumes, list of component pairs.
- sw_list_mates(doc=None) -> mates in MateGroup with type and entities (IMate2).
Live test: create 2 simple parts with the existing API via swcom/call_com or other modules' tools if available (documents/sketch/features modules might not exist yet when you build; in live test they will), save them to tests/out/assembly/, build an assembly, mate them, list, check interference.
`},
  { key: 'drawing', file: 'solidworks_mcp/tools/drawing.py', spec: `
Drawing tools (IDrawingDoc):
- sw_create_drawing(model_path: str (saved part/assembly), template: str|None=None, paper: Literal["A4","A3","A2","A1","A0","A","B","C","D"]="A3" landscape, views: Literal["standard_3","front_only","3_plus_iso"]="3_plus_iso", scale: float|None (e.g. 0.5 = 1:2; None = auto), insert_dimensions: bool=True (InsertModelAnnotations3 for marked/importable dimensions), projection third/first angle from template) -> returns drawing title & view names. Use sw.NewDocument(drawing template, swDwgPaperSizes_e, w, h) then IDrawingDoc.Create3rdAngleViews2(model_path) (or Create1stAngleViews2) and CreateDrawViewFromModelView3(model_path, "*Isometric", x, y, 0) for iso. Model file must be saved; error if not.
- sw_add_drawing_view(model_path, orientation: Literal["*Front","*Top","*Right","*Isometric","*Back","*Bottom","*Left","*Trimetric","*Dimetric"], x_mm, y_mm on sheet, scale optional, doc=None).
- sw_list_drawing_views(doc=None) -> sheets & views (name, referenced model, orientation, scale, position mm, outline).
- sw_set_sheet(scale, paper size?) optional; sw_add_note(text, x_mm, y_mm, doc=None) -> InsertNote + position via IAnnotation.SetPosition2.
- sw_auto_dimension_views? optional; sw_export_drawing_pdf is covered by documents.sw_save_as(.pdf) — do NOT duplicate; just mention in docstring.
Live test: build a simple part (via swcom.call_com scratch script or via existing tool modules), save to tests/out/drawing/, create the drawing, list views, save drawing as .slddrw and .pdf (Extension.SaveAs), close everything you opened.
`},
  { key: 'view', file: 'solidworks_mcp/tools/view.py', spec: `
Viewing & screenshots — this is how Claude SEES the model, make it excellent:
- sw_screenshot(doc=None, orientation: Literal["current","isometric","front","back","top","bottom","left","right","trimetric","dimetric"]="current", zoom_to_fit: bool=True, width=1280, height=960, hide_sketches_and_planes: bool=False?) -> returns an MCP image. Import Image from mcp.server.mcpserver (Image(data=png_bytes, format="png")); verify how MCPServer converts an Image return (look at .venv/Lib/site-packages/mcp/server/mcpserver/utilities/types.py and func_metadata.convert_result) and whether returning [Image, text-dict] list works to also include a caption (doc title, orientation). Mechanism: IModelDoc2.SaveBMP to a temp file, then Pillow -> PNG (keep under ~1.5 MB; downscale/quantize if needed). Works for parts, assemblies and drawings (for drawings, ViewZoomtofit2 and SaveBMP of sheet). Restore the user's view orientation? (not needed if orientation="current").
- sw_set_view(orientation, doc=None, zoom_to_fit=True) -> ShowNamedView2("*Isometric", swStandardViews_e value) & ViewZoomtofit2.
- sw_set_display_mode(mode: Literal["shaded_with_edges","shaded","wireframe","hidden_lines_removed","hidden_lines_visible"], doc=None) -> IModelDocExtension / IModelView.DisplayMode or doc.ViewDisplayShaded etc.
- sw_zoom_to_fit(doc=None), sw_rotate_view? optional (IModelView.RotateAboutCenter radians).
- sw_hide_show(item: Literal["sketches","planes","axes","origins","all_annotations"], visible: bool, doc=None) via user preference toggles swDisplayPlanes/swDisplaySketches etc. or doc.SetUserPreferenceToggle / Extension.SetUserPreferenceToggle(swUserPreferenceToggle_e.swDisplayPlanes,...). 
`},
  { key: 'scripting', file: 'solidworks_mcp/tools/scripting.py', spec: `
Escape hatch & API discovery (lets Claude do ANYTHING the API supports):
- sw_run_python(code: str, doc: str|None=None) -> exec code on the COM thread in a namespace with: sw (ISldWorks), doc (active or named IModelDoc2 or None), swcom, C (constants), typed, typed_list, mm, to_mm, select, math, and a "result" variable the code may set. Capture stdout/stderr (contextlib.redirect_stdout) with size cap (~20k chars). Return {"stdout", "result" (JSON-safe: try json.dumps else repr), "error" with traceback if raised}. Docstring must teach the essential rules from docs/DEV_NOTES.md (wrap objects with typed(), mm units vs metres, ByRef tuples, None for Nothing).
- sw_api_help(query: str, interface: str|None=None, max_results=40) -> search the makepy module (swcom.swmod()) for interfaces/methods/properties whose names match the query (case-insensitive substring or regex): return "IFeatureManager.FeatureExtrusion2(Sd, Flip, Dir, ...)" signatures (use inspect.signature param names) + docstring + return type hint comments in makepy ("# Result is of type IFeature"), and properties (get/put). Also search swconst enums (swcom._constmod().constants — find enum grouping if the module records it; otherwise list matching constant names and values). This lets Claude write sw_run_python code correctly.
- sw_run_macro(path: str (.swp), module: str, procedure: str) -> sw.RunMacro2(path, module, proc, swRunMacroOption_e.swRunMacroUnloadAfterRun, errors) report error decoded.
Live test: run a snippet that reads doc title & volume, a snippet raising an exception (error returned cleanly, server keeps working), sw_api_help for "FeatureExtrusion", "SelectByID2", "swEndCond". Optionally create a tiny .swp? (skip if not possible to author; just test error path with missing file).
`},
]

// --- serialize live SolidWorks access across agents (one active doc!) ---
let lockChain = Promise.resolve()
function withLiveLock(fn) {
  const run = lockChain.then(fn)
  lockChain = run.catch(() => {})
  return run
}

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    tools: { type: 'array', items: { type: 'string' }, description: 'tool names implemented' },
    notes: { type: 'string', description: 'risks, unverified assumptions, helpers added' },
  },
  required: ['tools', 'notes'],
}
const LIVE_SCHEMA = {
  type: 'object',
  properties: {
    passing: { type: 'array', items: { type: 'string' } },
    failing: { type: 'array', items: { type: 'string' }, description: 'tools still broken + why' },
    fixes: { type: 'string', description: 'what you changed' },
    api_learnings: { type: 'string', description: 'non-obvious SolidWorks API behavior discovered live (useful to other modules)' },
  },
  required: ['passing', 'failing', 'fixes', 'api_learnings'],
}

phase('Build')
const learnings = []
const results = await pipeline(
  MODULES,
  m => agent(`${COMMON}
YOUR TASK: implement ${m.file} (module "${m.key}").
${m.spec}
In THIS step do NOT call SolidWorks live (other agents are building concurrently and SolidWorks has a single active document). Do only static verification: check every API call against the makepy files, then run
  uv run python -c "import solidworks_mcp.tools.${m.key} as t; print('ok')"
and confirm your tools register (e.g. uv run python -c "from solidworks_mcp.app import mcp; import solidworks_mcp.tools.${m.key}; import asyncio; print([t.name for t in asyncio.run(mcp.list_tools())])" — adapt if list_tools differs in this mcp 2.x version).
Return the tool list and notes on anything you could not verify statically.`,
    { label: `build:${m.key}`, phase: 'Build', schema: BUILD_SCHEMA }),
  (built, m) => withLiveLock(() => agent(`${COMMON}
${LIVE_RULES}
YOUR TASK: live-test and fix module "${m.key}" (${m.file}) against the running SolidWorks 2018.
The builder reported tools: ${JSON.stringify(built && built.tools)}; notes: ${built ? built.notes : '(builder failed — inspect the file; implement what is missing per the spec below)'}
Spec for reference:
${m.spec}
Learnings from modules tested before you (apply them): ${learnings.join('\n---\n') || '(none yet)'}
Exercise EVERY tool in the module through tests/mcp_call.py with realistic inputs, including at least one bad-input case (clear error, server survives). Fix bugs in ${m.file}. You MAY make small backward-compatible fixes to solidworks_mcp/swcom.py if a core helper is wrong (describe them precisely). Other modules that have already been live-tested may be used to set up test geometry. Close all documents you created. Report honestly what passes and what still fails.`,
    { label: `live:${m.key}`, phase: 'Live test', schema: LIVE_SCHEMA })
    .then(r => { if (r && r.api_learnings) learnings.push(`[${m.key}] ${r.api_learnings}`); return { module: m.key, built, live: r } })),
)

phase('Review')
const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    findings: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, line: { type: 'number' }, severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      problem: { type: 'string' }, fix: { type: 'string' } }, required: ['file', 'problem', 'severity', 'fix'] } },
  },
  required: ['findings'],
}
const LENSES = [
  { key: 'api-correctness', prompt: 'COM/SolidWorks API correctness: wrong arg counts/order vs the makepy signatures, method-vs-property mistakes, unwrapped COM objects (missing typed()), ByRef handling, wrong enum constants, unit conversion mistakes (mm/m, deg/rad, mm^2/mm^3), selection mistakes (wrong type strings, missing ClearSelection2, Append/Mark misuse), wrong return value checks.' },
  { key: 'robustness', prompt: 'Robustness & safety: anything that can hang SolidWorks with a modal dialog (dimension input popup, save prompts, rebuild error dialogs), state left changed after errors (AddToDB, user preference toggles, open sketches, selections) — require try/finally restore, thread-safety (all SolidWorks access must be inside @sw_tool functions / call_com), crashing on None returns, operating on the wrong document, destructive defaults (closing/overwriting user files).' },
  { key: 'llm-usability', prompt: 'Usability for Claude as the caller: are tool names/docstrings/parameter descriptions clear and consistent across modules (units, coordinate systems, naming of doc/sketch/feature params, Literal choices), are return values informative (names of created features, values in mm), are error messages actionable, are there gaps that would block common CAD workflows (e.g. no way to find an edge to fillet, no way to target a face), inconsistencies with app.py INSTRUCTIONS tool names. Also check app.py INSTRUCTIONS mentions only tools that exist.' },
]
const reviews = await parallel(LENSES.map(l => () => agent(`${COMMON}
YOUR TASK: adversarial STATIC review (do not call SolidWorks, do not edit files) of the whole package solidworks_mcp/ (all tools/*.py, swcom.py, app.py) through this lens:
${l.prompt}
Live-test status per module: ${JSON.stringify(results.filter(Boolean).map(r => ({ module: r.module, failing: r.live && r.live.failing })))}
Only report REAL problems you have verified by reading code and the makepy signatures; give file, line, severity and a concrete fix. No style nits.`,
  { label: `review:${l.key}`, phase: 'Review', schema: FINDINGS_SCHEMA })))

const allFindings = reviews.filter(Boolean).flatMap(r => r.findings)
const byFile = {}
for (const f of allFindings) {
  const k = f.file.replace(/\\/g, '/').replace(/^.*solidworks_mcp\//, 'solidworks_mcp/')
  ;(byFile[k] = byFile[k] || []).push(f)
}
log(`${allFindings.length} review findings across ${Object.keys(byFile).length} files`)

phase('Fix')
const fixes = await parallel(Object.entries(byFile).map(([file, fs]) => () => withLiveLock(() => agent(`${COMMON}
${LIVE_RULES}
YOUR TASK: process these review findings for ${file}. For each: verify it is real (read the code and makepy signatures; when in doubt, reproduce live). Fix real ones; reject false positives with a one-line reason. You may edit ${file}; edits to swcom.py/app.py only if the finding is in that file. After fixing, re-run a live smoke test of the affected tools through tests/mcp_call.py. Keep changes minimal.
Findings:
${JSON.stringify(fs, null, 1)}
Return a short report: fixed / rejected (with reason) / still open.`,
  { label: `fix:${file.split('/').pop()}`, phase: 'Fix' }))))

phase('E2E')
const e2e = await withLiveLock(() => agent(`${COMMON}
${LIVE_RULES}
YOUR TASK: act as Claude using this MCP server for real engineering work. Using ONLY MCP tools via tests/mcp_call.py --script (module name for outputs: e2e), complete these scenarios and fix any defects you hit in the tool modules (minimal fixes, then re-run):
1. Mounting bracket: new part; 120x80 mm base plate 10 mm thick; four 8 mm through holes 10 mm from each corner; a 60x10 mm upright wall 50 mm tall along one long edge; 5 mm fillet on the inner wall-base edge (find it with sw_list_faces_edges); material 6061 Alloy; custom properties PartNo=BRK-001, Description; check mass properties are physically plausible (6061 density ~2700 kg/m^3; compute the expected volume by hand and compare); change a dimension with sw_set_dimension and confirm volume changes; screenshots from iso and front — Read the PNGs and confirm geometry looks right; save as .sldprt and export .step and .stl under tests/out/e2e/.
2. Revolved part: a shaft/pulley via sw_revolve around a centerline; screenshot.
3. Drawing of the bracket with 3 views + iso, export PDF.
4. Assembly: insert bracket + pulley/shaft, mate them (concentric + coincident or distance), list components/mates, interference check, screenshot.
5. sw_api_help + sw_run_python for something without a dedicated tool (e.g. count faces of the bracket body).
Finally run "uv run python tests/mcp_call.py --list" and verify all tools register. Close every document you created (not the user's Part1). Report: scenario results, defects found & fixed, remaining limitations, and the final tool count.`,
  { label: 'e2e', phase: 'E2E' }))

return { modules: results, reviewFindings: allFindings.length, fixes, e2e }
