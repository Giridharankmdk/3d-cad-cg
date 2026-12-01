# SolidWorks ↔ Claude integration: progress

_Last updated: 2026-10-14. **Build complete**; next step is real use from Claude Code._

## Skill added 2026-11-28: `fs-mod-to-cad`
- `.claude/skills/fs-mod-to-cad/` (`SKILL.md` + `reference.md`): FS mod pack -> finished SolidWorks CAD (all mod
  detail, smooth NURBS surfaces via a pure-Python Catmull-Clark -> STEP pipeline, native round tubes/cylinders, decals,
  round tyres, 1:32 print kit). The template toolkit is `projects/JD 8R/scripts/`. Saved at the user's request after
  the JD 8R 2019 v4 result.

## Status

| Piece | State |
|---|---|
| Core (`swcom.py`, `app.py`, `server.py`) + `.mcp.json` | Done; verified over the real stdio launch (87 tools) |
| 9 tool modules (connection, documents, sketch, features, inspection, assembly, drawing, view, scripting) | Built, live-tested, reviewed, fixed |
| Review findings (25) | 31 fixes applied across files, 5 rejected with reasons (see the workflow journals) |
| End-to-end scenarios (bracket, revolved shaft, drawing to PDF, assembly with mates and interference, scripting) | All 5 PASS; outputs in `tests/out/e2e/` |
| README | Done |

Day 1 (2026-10-13): built and live-tested all modules, then the static review (`docs/workflow_build.js`).
Day 2 (2026-10-14): fixed the findings and ran E2E (`docs/workflow_fix_e2e.js`).

## Next steps

1. Enable the `solidworks` MCP server in Claude Code (reload VS Code in this folder, approve it, check `/mcp`).
2. Use it on real Ather parts; collect what's awkward.
3. Candidate improvements (from E2E/fix reports):
   - Drawing: better auto-scale, a tool to arrange or align dimensions, keep dimensions out of the title block.
   - Flip a concentric/coincident mate's alignment after creation.
   - `sw_get_sketch_info` should list relations; add a `sw_undo` tool (documents.py, EditUndo2).
   - `sw_add_equation` still exits an open sketch (EditRebuild3).
   - `sw_run_python` redirects stdout process-wide; make the redirect local to the COM thread.
   - `sw_close_all` after the CloseDoc(path) change is not live-tested (risk to the user's open docs).
   - Untested: nested sub-assemblies, lightweight components, multi-sheet drawing creation.
   - `tests/mcp_call.py` image names collide between runs.

## Skills

- 2026-10-14: added `.claude/skills/fixture-dfm` (fixture design and fabrication feasibility). Only the f1
  estimator has been run. Still to live-test: the workflows on a real fixture, the weldment and weld-bead `sw_run_python`
  snippets (`InsertWeldmentFeature`, `InsertCosmeticWeldBead2`) and driving the Simulation frequency study
  through the API. Candidate: turn them into dedicated `sw_weldment` / `sw_weld_bead` / `sw_frequency_study` tools.
- 2026-11-05: added `.claude/skills/god-level-automotive-cad` (SKILL.md + reference.md) from the user's
  `god_level_automotive_cad_skill_file.md`, which is kept unchanged as `_source_raw.md`. It is the first-priority
  skill for car work; `solidworks-photogrammetry` is now marked secondary. Not yet live-tested: the 300 mm
  scale model, 3MF export, Wrap sidewall text, and G2 loft continuity (not exposed in the API, see bmw-m5 NOTES).
- 2026-11-05: audited and reworked `god-level-automotive-cad`:
  - Retargeted from SolidWorks 2025 to 2018 (API v26). Kept the 180 s timeout and use the log-file + dev-mode
    (`CAR_DEV`/`CAR_ONLY`) pattern instead of `SW_TOOL_TIMEOUT=3600`. Replaced the nonexistent `swrun.py` with the
    real `sw_run_python` exec command.
  - G2/Zebra are now marked manual/untested. Each technique is tagged verified, untested or manual, with fallbacks.
  - 1:1 maximum detail is the default; the 300 mm print copy is optional. Build order is tiers.
  - Gaps unified at 3–4 mm with 0.8–1.2 mm edge rolls. Refractive indices moved to the render material table.
  - The checklist now reports passed / skipped (with reason) / needs manual check, plus the screenshot-verify loop.
  - Merged `solidworks-photogrammetry` into it (sketch-picture setup, continuity definitions, shut-line procedure,
    arch lips and liner, material table). The old skill and `_source_raw.md` were moved to `docs/archived-skills/`.
  - 2026-11-05: YouTube-mined update (DB9 `vthQxhjcmwA`, Huracán `tbZM5hW2uDI`; extraction in
    `docs/yt-car-cad/learnings.md`; backup in `docs/skill-backups/`): patch-based Boundary Surface surfacing is now the
    main shell route behind a dev-mode probe (§2.3–2.4), station lofts stay the verified fallback, plus a 2018
    surfacing API map (§4.3, untested), curve-network tracing (§1.3) and new checklist items.
- 2026-11-05: added `.claude/skills/ultra-god-level-car-cad` as a superset of `god-level-automotive-cad`.
  - The old skill is unchanged; its base snapshot is `docs/skill-backups/god-level-automotive-cad_2026-11-05_base-for-ultra/`.
  - Source: the silent 22-part Nissan GT-R series, mined from frames and Windows OCR of the panels
    (`docs/yt-car-cad/learnings.md`, run 2).
  - It adds Boundary/Loft/Fill patch choice, Surface Cut + Delete/Keep detail solids, Ruled Surface walls for vents
    and intakes, meshes by Combine Common, Dome lenses, knit Gap Control, wheel/tyre/brake parts and assembly mates.
  - Everything new is tagged [GTR, untested].
  - The old skill may now be retired or narrowed.
- 2026-11-12: car skills updated with every Ultra BMW correction (user request). Backups:
  `docs/skill-backups/{ultra-god-level-car-cad,god-level-automotive-cad}_2026-11-12_pre-ultrabmw-lessons/`.
  - `ultra-god-level-car-cad/SKILL.md`: "Always keep in mind" list (11 points), version check, stage 8b photoreal
    renders, render triggers in the description.
  - `reference.md`: §2.1 flat loft caps + section hygiene, §2.2 step 7a skin-chunk gaps, §3.2 lamp internals from the
    lens / wrap-around / mirror the cavity, §3.6.1 AddComponent5 box-centre placement, §3.6.2 interior round,
    §4.2 item 6 API traps (Combine ADD Mark 2, silent Knit/Thicken, renamed bodies, MoveCopy rotation axes,
    appearance quirks), §4.4 speed and the history-free part, §5.1 Blender Cycles pipeline, 7 checklist items.
  - New `scripts/render/`: `export_parts.py` (SW: meshes + assembly placements), `export_mesh.py`,
    `make_render_config.py` (car-agnostic shots from L/H, per-shot outdoor HDRI rotation), `render_blender.py`
    (car-agnostic copy: CAR dims, prefix/name), `hdri_probe.py`, `export_package.py` (parts .blend + one-object FBX).
    Tested on the M5i meshes (`projects/Ultra BMW/renders/skilltest/`): studio + outdoor renders OK, HDRI rotations
    equal the hand-tuned ones. `export_parts.py` placement reading not yet run live (SolidWorks was closed).
  - `god-level-automotive-cad/SKILL.md`: stage 7b points to the pipeline and the keep-in-mind list.
- 2026-11-05: added the `skill-learner` subagent (`.claude/agents/skill-learner.md`, Opus, high effort). It mines
  YouTube, local videos and docs into a skill, backs up first, and keeps a ledger, pipeline notes and lessons in
  `.claude/agent-memory/skill-learner/MEMORY.md`. `docs/yt-car-cad/fetch.py` now takes `--out DIR` and URLs.

## Real-use log (gaps found in fixture chats)

- 2026-10-26 (ZB fixture): the `solidworks` MCP server was not connected in the chat (no `sw_*` tools).
  Workaround: `fixtures/ZB/analysis/_work/swx.py` calls the plain tool functions through `swcom.call_com`
  (`tests/mcp_call.py` does the same job).
- 2026-10-26 (ZB fixture): `sw_open_document` could not import an NX 2406 AP214 STEP (32 MB, 1 product,
  2 solid bodies). `LoadFile4` returned swGenericError, with or without `GetImportFileData`, and a file
  name with `[ ]` characters also failed. `OpenDoc6` returned swFileRequiresRepairError. **`ISldWorks.LoadFile2(path, "")`
  worked** and gave a part. Fix candidate: fall back to `LoadFile2` when `LoadFile4` fails.

- 2026-10-27 (ZB fixture): workarounds and tooling built in the fixture's `analysis/_work/` that are candidates for the skillset:
  - `swrun.py` runs a .py file through `sw_run_python`; `fixlib.py` `Builder` creates plate bodies between two offsets on the
    standard planes (offset-start extrude conventions verified). A cut-extrude needs the direction flipped versus a boss.
  - Rule checks as asserts inside the build scripts caught real errors (gusset overhanging a plate, a socket line blocked, a boss
    off the wall, a yoke hitting the DUT). Candidate: a `fixture_rules` helper in the fixture-dfm skill.
  - `fe_zb.py`: STEP(s) → gmsh OCC fragment (bonded) → scikit-fem P2 tets → eigsh. The DUT is a rigid body tied exactly to the lug
    pad faces. Gives random response per axis (cross-axis matrix via `fe_report.py`) and the strain-energy share per body. A `bare`
    option skips the DUT. **Validated** against cantilever theory within 1 % (`fe_validate.py`). gmsh `healShapes()` deletes
    SolidWorks STEP solids (don't use it), and relative STEP paths fail (resolve them first).
  - Z-up screenshots: `shotz.py` sets `IModelView.Orientation3`. The standard SolidWorks views are Y-up.
  - Launching SolidWorks through COM from a short-lived script doesn't keep it running; start `SLDWORKS.exe` directly.
- Lesson for the fixture-dfm skill: for a tall upright DUT on a small table, compute the physical ceiling of the loaded f1 (stiffness
  available inside the table footprint) before iterating designs. ZB needed 12 iterations to show it.

- 2026-11-02 (ZB fixture): FE lessons:
  - Bodies separated by an assembly clearance (e.g. 0.5 mm sliding gap) are UNCONNECTED in the gmsh-fragment FE. Bolted joints
    across a gap must be closed in an FE copy, or the modes are wrong (ZB L5: a spurious 539 Hz mode plus X→Y coupling).
  - `fe_zb.py` random-vibration stress option (ZB_STRESS=1) added. CAD-detail models (about 100 holes) take about 60–75 min at h 25–30;
    gmsh meshing is the slowest step, and the SuperLU eigen-solve is single-threaded. A Pardiso solver would cut this; not set up yet.
  - Long FE jobs: launch via WMI `Win32_Process.Create` with `ShowWindow=0` so they survive session restarts and can't be Ctrl+C'd.

## Side effect on this PC

Tools › Options › Default Templates › Assembly was empty and is now
`C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Assembly.asmdot` (set by the STEP-import fix; the
API can't set it back to empty).

## Testing rules

- Test via `uv run python tests/mcp_call.py --script steps.json`. It stops at the first error, and steps marked `"always"` still run.
- Never modify, save or close the user's own documents. Close every test document you open. Write files only under `tests/out/<label>/`.
- Live-test one session at a time; SolidWorks has a single active document.
- 2026-11-05: ultra-god-level-car-cad made car-agnostic (GT-R wording → generic; [GTR] tag → [RB] reference build; GT-R triggers removed; car-agnostic rule added). Backup: docs/skill-backups/ultra-god-level-car-cad_2026-11-05_pre-generic/
