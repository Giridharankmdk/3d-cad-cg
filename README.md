# SolidWorks ↔ Claude

An MCP server that lets Claude (in Claude Code) operate **SolidWorks 2018** on this PC through the
SolidWorks COM API. Claude can create and edit parts, assemblies and drawings, read and change dimensions,
properties and materials, export files, and look at the model through screenshots.

## Requirements

- Windows with SolidWorks 2018 (tested on SP1, installed at `D:\Apps\SOLIDWORKS`).
- [uv](https://docs.astral.sh/uv/). It provides Python 3.12 and the dependencies (`mcp`, `pywin32`, `pillow`).
- Claude Code (VS Code extension or CLI).

## Setup

1. `uv sync` in this folder (already done on this PC).
2. Open this folder in Claude Code. It reads [.mcp.json](.mcp.json) and asks once to enable the
   **solidworks** server. Approve it. (In VS Code: reload the window if you just added it. Run `/mcp`
   to check the server shows as connected.)
3. Start SolidWorks yourself, or ask Claude to "connect to SolidWorks and start it". The server never
   starts SolidWorks without an explicit `sw_connect(launch=true)`.

If SolidWorks is installed elsewhere, change `SW_INSTALL_DIR` in `.mcp.json`.

## Example prompts

- "Make a 120×80×10 mm plate with four Ø8 through holes 10 mm from the corners, fillet the vertical
  edges R5, set material to 6061 Alloy, and show me an isometric screenshot."
- "What's the mass and bounding box of the open part?"
- "Change D1@Sketch1 to 75 mm and tell me how the volume changed."
- "Set custom properties PartNo=BRK-001 and Description=Mounting bracket."
- "Create an A3 drawing of bracket.SLDPRT with 3 views + iso and export it to PDF."
- "Insert shaft.SLDPRT into a new assembly, put it concentric in the front-left hole and check interference."
- "Export the active part as STEP and STL into D:\exports."
- "Open vendor_part.step and save it as a SolidWorks part."
- "I've selected an edge in SolidWorks. Chamfer it 1 mm."

## Tools (87)

| Area | Tools |
|---|---|
| Connection | `sw_connect`, `sw_status` |
| Documents | `sw_new_document`, `sw_open_document` (also STEP/IGES/Parasolid import), `sw_save`, `sw_save_as` (SLDPRT/ASM/DRW, STEP, IGES, STL, 3MF, Parasolid, PDF, DXF/DWG, eDrawings, JPG/TIF), `sw_close_document`, `sw_close_all`, `sw_list_documents`, `sw_activate_document`, `sw_rebuild` |
| Sketch | `sw_create_sketch`, `sw_edit_sketch`, `sw_close_sketch`, `sw_sketch_line` / `_centerline` / `_polyline` / `_rectangle` / `_center_rectangle` / `_circle` / `_arc` / `_three_point_arc` / `_polygon` / `_slot` / `_point` / `_spline` / `_fillet`, `sw_add_dimension`, `sw_add_sketch_relation`, `sw_delete_sketch_entity`, `sw_get_sketch_info` |
| Features | `sw_extrude`, `sw_cut_extrude`, `sw_revolve`, `sw_fillet`, `sw_chamfer`, `sw_shell`, `sw_hole`, `sw_linear_pattern`, `sw_circular_pattern`, `sw_mirror`, `sw_reference_plane`, `sw_reference_axis`, `sw_delete_feature`, `sw_list_faces_edges` |
| Inspection | `sw_get_feature_tree`, `sw_get_mass_properties`, `sw_get_bounding_box`, `sw_list_dimensions`, `sw_set_dimension`, `sw_get_custom_properties`, `sw_set_custom_property`, `sw_delete_custom_property`, `sw_list_configurations`, `sw_activate_configuration`, `sw_get_equations`, `sw_add_equation`, `sw_get_material`, `sw_set_material`, `sw_set_feature_suppression`, `sw_get_selection` |
| Assembly | `sw_insert_component`, `sw_list_components`, `sw_list_component_faces_edges`, `sw_add_mate`, `sw_list_mates`, `sw_fix_component`, `sw_suppress_component`, `sw_move_component`, `sw_check_interference` |
| Drawing | `sw_create_drawing`, `sw_add_drawing_view`, `sw_list_drawing_views`, `sw_move_drawing_view`, `sw_set_sheet`, `sw_add_note`, `sw_insert_model_dimensions` |
| View | `sw_screenshot`, `sw_screenshot_views`, `sw_set_view`, `sw_rotate_view`, `sw_zoom_to_fit`, `sw_set_display_mode`, `sw_hide_show` |
| Scripting | `sw_run_python` (any API call), `sw_api_help` (searches API signatures and enums), `sw_run_macro` (.swp) |

Units are **mm** and **degrees** everywhere. Sketch tools take 2D sketch-plane coordinates. Feature,
face/edge and mate points are 3D model coordinates.

## Skills

- **fixture-dfm** ([.claude/skills/fixture-dfm/](.claude/skills/fixture-dfm/SKILL.md)): designs or reviews
  shaker-test fixtures for stiffness and resonance, fabrication feasibility (welded laser-cut plates instead
  of hogged blocks, 5 mm fillet welds, weldment cut list), simplified structure and tester ergonomics.
  It includes a natural-frequency estimator (`scripts/fn_estimate.py`). Try "review the open fixture for
  fabrication feasibility; the test goes to 500 Hz".

## Safety behaviour

- Never overwrites an existing file unless `overwrite=true`.
- Never discards unsaved changes on close unless `save=true` or `discard_changes=true`.
- An ambiguous document name (e.g. `bracket` when bracket.SLDPRT and bracket.SLDDRW are both open)
  is an error listing the candidates. It never guesses.
- If SolidWorks shows a modal dialog, tools fail after `SW_TOOL_TIMEOUT` (180 s) with the dialog's
  title and text, so Claude can ask you to close it. Later calls fail fast until it's gone.
- A dimension change or equation that breaks the rebuild is rolled back automatically.
- `sw_run_python` / `sw_run_macro` run arbitrary code inside SolidWorks. Claude Code asks permission before calling them.

## Known limitations

- `sw_create_drawing` picks a conservative scale. Auto-inserted model dimensions can overlap, so arrange
  them in SolidWorks or with `sw_move_drawing_view`.
- A concentric mate's alignment can't be flipped after creation. Delete the mate, move the component, re-mate.
- Points from `sw_list_faces_edges` / `sw_list_component_faces_edges` go stale after a feature, mate or move; re-list them.
- Untested: nested sub-assemblies, lightweight components, multi-sheet drawing creation.
- A macro that shows a MsgBox/UserForm blocks SolidWorks until someone clicks it (reported via the dialog timeout).
- Importing a STEP file filled the empty *Tools › Options › Default Templates › Assembly* setting with
  `Assembly.asmdot`. Clear it there if you want it empty again.

## Development

- Architecture, COM rules and live-tested API quirks: [docs/DEV_NOTES.md](docs/DEV_NOTES.md).
- Try any tool exactly as Claude calls it:
  `uv run python tests/mcp_call.py --list` / `tests/mcp_call.py sw_status` / `--script steps.json`.
- Build history and status: [PROGRESS.md](PROGRESS.md). End-to-end outputs are in `tests/out/e2e/`.
