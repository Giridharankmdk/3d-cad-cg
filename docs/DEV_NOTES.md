# Developer notes: SolidWorks 2018 COM from Python

Verified live against SolidWorks 2018 SP1 (`RevisionNumber() == "26.1.0"`, install `D:\Apps\SOLIDWORKS`).

## Architecture

- `solidworks_mcp/swcom.py` – COM plumbing. One dedicated COM thread (`run_com` / `call_com`), connection
  (`app()`), typed wrappers (`typed(obj, "IModelDoc2")`), doc lookup (`active_doc`, `doc_by_name`,
  `open_documents`, `activate`), selection (`select`), units (`mm()`, `to_mm()`), constants (`C.swDocPART`).
- `solidworks_mcp/app.py` – the `MCPServer` instance and the `@sw_tool()` decorator. Tool bodies are plain
  **sync** functions; the decorator runs them on the COM thread and converts errors into `ToolError`s.
  A call that takes longer than `SW_TOOL_TIMEOUT` (default 180 s) returns an error naming any visible
  SolidWorks dialog (task-dialog text is read via MSAA), and later calls fail fast until it finishes.
- `swcom.app()` never launches SolidWorks (only `sw_connect(launch=True)` does). `swcom.doc_by_name(name,
  doc_type=...)` ranks path > title > file name > stem/drawing base title, prefers `doc_type` and visible
  docs, and raises on a tie. Titles repeat (bracket.SLDPRT and bracket.SLDASM are both "bracket"), so
  `CloseDoc`/`ActivateDoc3` go by path first, and "is it active?" compares paths, not titles.
  `swcom.activate` is a no-op when the doc is already active and handles drawing titles ("Draw1 - Sheet1").
- `solidworks_mcp/tools/*.py` – one module per domain; registration happens at import
  (`server.load_tools()` imports every module in the package).
- `tests/mcp_call.py` – drives the in-process server through a real MCP `Client`
  (`--list`, single call, or `--script steps.json`). Images are written to `tests/out/`.

## Type library reference (authoritative signatures)

makepy output lives in `.gen_py/`:

- `.gen_py/83A33D31-27C5-11CE-BFD4-00400513BB57x0x26x0.py`: sldworks.tlb (all interfaces)
- `.gen_py/4687F359-55D0-4CD3-B6CF-2EB42C11F989x0x26x0.py`: swconst.tlb (all enums)

Look up a method by grepping `class IFeatureManager` and then `def FeatureExtrusion2`. Look up whether a
member is a **property** (in `_prop_map_get_` / `_prop_map_put_`) or a **method** (`def`).

## Rules that bite

1. **Wrap every object** SolidWorks returns: `typed(doc.FeatureManager, "IFeatureManager")`. Raw objects
   are dynamic dispatch with no type info, so zero-arg methods silently become property reads.
2. **Methods vs properties**: `doc.GetTitle()`, `doc.FirstFeature()`, `feat.GetNextFeature()` are methods;
   `doc.Extension`, `doc.SketchManager`, `doc.FeatureManager`, `feat.Name`, `sw.Visible`,
   `sm.AddToDB` are properties.
3. **ByRef out params** (VT_BYREF, `16387` in the signature tuple) take a placeholder value and come back
   in a tuple: `doc, errors = sw.ActivateDoc3(title, False, 0, 0)`,
   `ok, errs, warns = ext.SaveAs(path, 0, 1, None, 0, 0)`.
4. **VBA `Nothing`** for an IDispatch argument → pass `None` (`swcom.nothing()`).
5. **Units**: the API uses metres and radians. Tools take mm and degrees and convert at the boundary.
6. **Sketching**: set `sm.AddToDB = True` while creating entities (no snapping or inference) and restore it
   afterwards. `sm.InsertSketch(True)` toggles the sketch open or closed.
   `CreateCenterRectangle(cx, cy, cz, cornerx, cornery, cornerz)` takes the *corner*, not half-sizes.
7. **Feature calls** need their sketch/entities selected first (`swcom.select(doc, "Sketch1", "SKETCH")`)
   and return `None` on failure. Always check for that and raise `SolidWorksError` with a helpful message.
8. **Never leave dialogs**: `sw.CloseDoc(title)` closes without prompting. Avoid APIs that open modal UI.
9. Templates: `sw.GetUserPreferenceStringValue(C.swDefaultTemplatePart / ...Assembly / ...Drawing)`;
   this machine: `C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot` etc.
10. **Double arrays into a `variant` property/arg** (e.g. `IComponent2.MaterialPropertyValues`) must be
    `VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [floats])`. A plain tuple is marshalled as an array of
    variants and SolidWorks misreads it: an (R, G, B, ...) colour came back as (0, R, 0, ...), so every
    component turned green.

## Proven sequence (live)

```python
sw = swcom.app()
doc = typed(sw.NewDocument(sw.GetUserPreferenceStringValue(C.swDefaultTemplatePart), 0, 0, 0), "IModelDoc2")
swcom.select(doc, "Front Plane", "PLANE")
sm = typed(doc.SketchManager, "ISketchManager")
sm.InsertSketch(True); sm.AddToDB = True
sm.CreateCenterRectangle(0, 0, 0, mm(50), mm(30), 0)   # 100 x 60 mm
sm.AddToDB = False; sm.InsertSketch(True)
swcom.select(doc, "Sketch1", "SKETCH")
fm = typed(doc.FeatureManager, "IFeatureManager")
feat = typed(fm.FeatureExtrusion2(True, False, False, C.swEndCondBlind, C.swEndCondBlind, mm(20), 0,
      False, False, False, False, 0, 0, False, False, False, False, True, True, True,
      C.swStartSketchPlane, 0, False), "IFeature")          # -> "Boss-Extrude1"
doc.ShowNamedView2("*Isometric", 7); doc.ViewZoomtofit2()
doc.SaveBMP(path_bmp, 800, 600)                              # works; convert with Pillow
mp = typed(typed(doc.Extension, "IModelDocExtension").CreateMassProperty(), "IMassProperty")
mp.Volume  # 1.2e-4 m^3
sw.CloseDoc(doc.GetTitle())
```
