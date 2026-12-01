---
name: fixture-dfm
description: Design, review or simplify a vibration / shaker-test fixture in SolidWorks for stiffness, fabrication feasibility (DFM) and tester ergonomics. Use whenever the user asks to design a test fixture, check whether a fixture or bracket can be fabricated cheaply, simplify a structure, convert a solid block into laser-cut welded plates, add weld beads or a weldment cut list, estimate or check a fixture's natural frequency / resonance, add shaker-table mounting holes, or check tool access to DUT bolts. Drives the `solidworks` MCP server.
---

# Fixture design & fabrication feasibility

Rules for shaker-test fixtures (DUT = device under test) and the way to apply them with the `sw_*` tools.
Formulas, tables and API snippets live in [reference.md](reference.md). Natural-frequency hand estimates come from
[scripts/fn_estimate.py](scripts/fn_estimate.py).

## 0. Inputs to collect first

Ask for these before designing anything. Don't guess them. Infer what you can from the open model and
confirm the rest in one question.

| Input | Why |
|---|---|
| Test spectrum: upper frequency f_max (Hz), peak g or PSD, axes | Sets the target first natural frequency |
| DUT: mass, CG location, mounting-hole pattern and bolt size | Load paths, tool access, f_n estimate |
| Shaker: table hole pattern (thread, pitch), rated force, armature mass | Base-plate holes, force budget |
| Fixture material (steel S275/S355, or aluminium 6061) | Weldability, mass, E/ρ |
| Available fab processes (laser, waterjet, MIG/TIG, CNC skim) | What's cheap at the user's vendor |

The default target is **f1 ≥ 1.5 × f_max**, and at minimum f1 must be outside the test band. Use the user's
own criterion if they give one.

## 1. Rules

### A. Vibration and resonance
1. **Minimise standoff height.** Put the DUT mounting plane as close to the base plate as clearances allow.
   Stiffness scales with 1/L³ for a cantilever, so lower is stiffer. A lower CG also cuts rocking moments.
2. **Direct load paths.** Place vertical ribs, webs and gussets directly under the high-mass DUT mounting
   points. No load should travel through plate bending if a web can take it in shear or in-plane.
3. **Symmetry.** Keep the fixture's CG and the DUT's CG on the shaker axis to avoid cross-axis rocking.
4. **Verify.** Hand-estimate f1 (reference.md §1). When it's available, run a SolidWorks Simulation
   frequency study. Report f1 against the target.

### B. DFM and cost (manufacturer's view)
1. **Welded plates, not hogged blocks.** Build the fixture from laser- or waterjet-cut flat plates that are
   welded together. Never machine it from one solid block. Flag any feature that needs 3-axis pocketing
   of thick stock.
2. **Simplified structure.** Use the fewest distinct plates and the fewest distinct thicknesses, all of
   them standard stock thicknesses (reference.md §3). Prefer straight cuts and right-angle joints. Use
   slot-and-tab joints so the plates self-locate without a jig.
3. **Lightweighting.** Cut pockets and lightening holes in low-stress areas: web centres and away from bolt
   holes, plate edges and weld lines. Keep a ≥ 2·t land around holes and edges. Re-check f1 afterwards,
   because mass removal helps only while stiffness is kept.
4. **Machine after welding only where needed.** Welding distorts the plates, so specify a skim cut on the
   DUT mounting face and the shaker interface face only. Every other surface stays as-cut.
5. **Laser-cut features.** Hole Ø ≥ plate thickness (smaller holes are drilled afterwards). Tapped holes
   are drilled and tapped after welding.

### C. Welding specification
1. Specify **5 mm fillet welds** along all plate joining edges. A 5 mm leg needs the thinner plate to be
   **≥ 6 mm** thick. Flag thinner plates.
2. Model it as a **multi-body weldment**: one solid body per plate (extrude with `merge=false`), a Weldment
   feature, and a cut list, so each plate appears as its own cut-list item.
3. Add **Weld Bead** features (Insert › Weldments › Weld Bead, size 5 mm) at every plate-to-plate joint
   so the weld callouts and bead lengths are tracked.
4. Aluminium welds need TIG and lose T6 strength in the HAZ. Mention this when aluminium is chosen.

### D. Tester ergonomics
1. **Tool access.** Every DUT bolt needs a clear cylinder around its axis that fits a socket or hex key,
   plus straight-line access along the axis (reference.md §4). Fixture webs must not block it.
2. **Base mounting.** Put through holes or counterbores on the shaker table's grid pattern (M10/M12 class,
   with the pitch taken from the shaker spec), or use a welded base flange. The bolt heads must also be
   reachable once the DUT is installed, or the mounting order must be documented.
3. **Force budget.** (DUT + fixture + armature mass) × peak acceleration must be ≤ the shaker's rated force.

## 2. Workflow: review an existing fixture (feasibility audit)

Read only. Never modify, save or close the user's documents. Work on a `sw_save_as` copy if changes are wanted.

1. `sw_list_documents` / `sw_get_feature_tree`. Identify bodies, plates and features. Note any hogged-block
   features (one big extrude followed by deep cut-extrudes or pockets).
2. `sw_get_bounding_box`, `sw_get_mass_properties` (check that a material is assigned), and
   `sw_list_dimensions` for plate thicknesses and standoff height.
3. `sw_screenshot_views` to see the structure. Check load paths under the DUT mounting points.
4. `sw_run_python`: list the solid bodies and the cut list, and check `IsWeldment()` (reference.md §5).
5. For assemblies, `sw_check_interference` with tool-access envelopes (reference.md §4).
6. Run the f1 hand estimate with `scripts/fn_estimate.py`, and a Simulation frequency study if it's licensed.
7. **Report** in this format: one row per rule, with status ✅ Pass / ⚠️ Risk / ❌ Fail / ❔ Not checked,
   evidence (numbers), and the recommended change. End with the 3 changes that matter most, ranked by
   effect on f1 and on cost.

## 3. Workflow: design a new fixture

1. Collect the inputs (§0). Sketch the concept in text first: base plate, webs and DUT plate, with the
   standoff height and plate thicknesses. Have the user confirm it before modelling.
2. Base plate: `sw_new_document(part)` → sketch → `sw_extrude`. Shaker holes: one `sw_hole` plus
   `sw_linear_pattern` on the shaker grid.
3. Webs and gussets: sketch each on its plane and extrude with **`merge=false`** so each is its own body.
   Place them under the DUT mounting points.
4. DUT plate: extrude with `merge=false`. Add the DUT holes (`sw_hole` with the tapped size noted, or the
   clearance Ø).
5. Lightening: `sw_cut_extrude` pockets in the webs, keeping the ≥ 2·t land.
6. `sw_set_material`. Insert the Weldment feature and weld beads, and update the cut list (reference.md §5).
7. Verify: mass, bounding box (standoff height), f1 estimate, a frequency study if licensed, and tool access.
   Screenshot the result.
8. Export: `sw_save_as` `.sldprt`, then DXF of each plate's flat face for laser cutting if the user asks.

## 4. Design checklist (use as the final gate)

- [ ] Height: DUT-to-base standoff is the minimum the clearances allow (value stated)
- [ ] Load paths: a web or gusset sits under each high-mass DUT mount
- [ ] Construction: multi-body plates, no hogged block, standard thicknesses, ≤ 3 distinct thicknesses
- [ ] Welds: 5 mm fillet weld beads on every joint; thinnest welded plate ≥ 6 mm
- [ ] Cut list: Weldment feature present, one cut-list item per plate
- [ ] Lightweighting: pockets only in low-stress zones, ≥ 2·t land kept
- [ ] Machining: skim only on the DUT and shaker faces, called out
- [ ] Ergonomics: tool-access interference check passes for every DUT bolt
- [ ] Base: holes match the shaker grid; force budget OK
- [ ] Modal: f1 (hand estimate and/or FEA) ≥ target, stated against f_max

## Notes

- Points from `sw_list_faces_edges` go stale after every feature. Re-list them before selecting.
- The weldment and weld-bead calls go through `sw_run_python` and are **not yet live-tested** in this
  project. Check signatures with `sw_api_help` first, and screenshot after each step.
- If the frequency study can't run (no licence, or the add-in won't load), say so plainly. Report the hand
  estimate and its assumptions instead of claiming that FEA was done.
