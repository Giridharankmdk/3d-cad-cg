---
name: god-level-automotive-cad
description: "Finish and detailing pass for a car model in SolidWorks via the `solidworks` MCP server: take an existing or near-complete car body to showroom realism with real panel gaps and flanges, headlight/taillight optics, grilles and intakes, glass/frit/sunroof, mirrors/handles/badges, spoiler/diffuser/exhaust, wheels/tyres/brakes, render materials, and STEP/3MF/STL export. Triggers on \"god level finish\", \"pakka finish\", \"100% real\", \"photoreal car\", \"detail the car\", \"showroom finish\", or a 3D-printable car model. For building a car body from blueprints/photos use ultra-god-level-car-cad instead."
---

# God-level automotive CAD (SolidWorks 2018 via the `solidworks` MCP server)

Build car replicas at **1:1, maximum detail**: Class-A-style surfacing, and every micro-feature (grille slat,
lug nut, tread block, light guide, badge) as real 3D geometry. A scaled print copy is a later, optional step.
Full procedures, dimensions, API rules, the material table and the checklist are in
[reference.md](reference.md). Read the matching section before each stage.

This is the only car skill in this workspace. It replaces `solidworks-photogrammetry`, which was merged in and
archived in `docs/archived-skills/`. The expert surfacing method comes from two "How it's Designed" design-tree
walkthroughs (Aston Martin DB9, Lamborghini Huracán). It's extracted with timestamps in
`docs/yt-car-cad/learnings.md`.

## Environment facts (reference.md §0, §4)

- **SolidWorks 2018 (API v26)**, not 2025. Treat any 2025-only feature as unavailable until it's tested here.
- **Tool timeout stays at 180 s.** Don't raise `SW_TOOL_TIMEOUT`, because a modal dialog would then block for the
  whole timeout. Run long builds inside `sw_run_python` with
  `exec(open(r"<build>.py").read(), dict(globals()))`, append progress to a log file, and poll the log.
- **Dev mode:** test new stages on the open part with `CAR_DEV=True` and `CAR_ONLY={...}` instead of a full rebuild.
  SolidWorks grows by about 4 GB per full build. Restart it between full builds, or a low-memory Yes/No dialog
  blocks every tool.
- **G2/G3 is not available through the 2018 loft API** ("curvature to face" isn't in the enum). Lofts join
  at G1, and boundary patches without a set condition join at G0. Zebra Stripes is a manual UI check. Never
  report G2 or Zebra as passed unless the user checked it.
- **Surface-feature APIs (Boundary Surface, Projected Curve, Trim, Knit, Thicken…) are [untested] here.** Before
  first use, check the call in §4.3 with `sw_api_help`, probe it in dev mode, and record the working signature in
  the car's `NOTES.md`.

## Workflow stages

Build in this order. All tiers are in scope; the order makes sure the big shapes are right first.

1. **Blueprint calibration** (§1.1–1.2): Sketch Pictures on the planes (**[verified]**, `InsertSketchPicture2`),
   the pixel-to-mm scale (horizontal and vertical separately), and cross-calibration of side, plan, front and
   rear views.
2. **Curve network** (§1.3): trace every character line, arch edge, shut-line, DLO and lamp outline in **at least
   two views**, as point tables in car-frame mm. Check them with overlays before building any surface.
3. **Tier 1: body shell** (§2.3–2.4, main route): run the §2.3.1 patch probe first. If it passes, build the shell
   as Boundary Surface patches: two traces → one 3D curve, connectors between vertices, one 3–4-sided patch per
   region sharing its neighbours' edges, in the experts' order: **wheel arches first**, then side/sill/door, rear
   quarter and rear face, spoiler/deck, roof, nose/hood, and fender. Then trim openings, knit, mirror and form the
   solid. If the probe fails, use the **[verified] fallback**: 29+ station lofts (§2.1). A hybrid (a loft body with
   patch-rebuilt regions) is allowed; state the route in the report.
4. **Tier 1: panel shut-lines** (§2.2): real 3–4 mm gaps, return flanges, edge rolls and seals. In the patch route,
   panel boundaries sit on the shut-lines.
5. **Tier 2: major detail** (§3.1–3.3, §3.6): grilles and intakes, multi-layer lamps (the lens is its own patch
   in a trimmed opening), glass, frit and sunroof, wheel-arch lips, and the wheel/tyre/brake assemblies.
6. **Tier 3: micro-detail** (§3.4–3.5, plus the rest of §3.6): mirrors, handles, badges, spoiler, diffuser,
   exhaust, tread sipes, sidewall text, lug nuts, valve stem and caliper branding.
7. **Materials** (§5): appearances in the CAD (one paint appearance on the whole shell, lenses distinct from paint).
7b. **Photoreal renders:** use the Blender Cycles pipeline in `ultra-god-level-car-cad` (reference.md §5.1, scripts
   in `.claude/skills/ultra-god-level-car-cad/scripts/render/`): mesh export per appearance, material-group check,
   low-res test render, then 4K studio + outdoor HDRI (+ interior) sets and the `.blend` / `.glb` / `.fbx` package.
   PhotoView 360 / Visualize are not used on this PC (no RealView; SolidWorks runs on the iGPU).
   Before any finish work, read the "Always keep in mind" list in `ultra-god-level-car-cad/SKILL.md`: its
   lessons (skin-chunk gaps, lamp internals from the lens, both sides, assembly placement, API traps) apply here too.
8. **Export** (§6): STEP/STL/3MF at 1:1, and the scaled print copy only when asked.
9. **Quality report** (§7): every checklist item marked passed, skipped (with reason) or needs a manual check.

After **each** stage or batch, follow the screenshot-verify loop. Screenshot the front, side, rear, 3/4 and
close-up views, compare them with the reference photos and blueprint, name each difference, fix it, and take
the screenshots again. A clean build log is not proof.

## Rules

- Never fake a panel gap, grille, lamp internal or tread block with a flat sketch, split line or texture.
  Model the real depth given in reference.md. Split lines are for paint regions and for construction (creating
  the edge or vertex a new patch attaches to, or outlining a panel before its real gap is cut). A split line is
  never the finished gap.
- **Trace first, surface second.** No surface without its boundary curves traced in two views. Build a patch only
  as far as its boundary is final.
- Patches share edges: select a neighbour's edge by geometry (§4.2.6), never a copy of it or a generated name.
  Keep patches 3- or 4-sided; split larger regions.
- Openings (lamps, glass, grille, spoiler) are trimmed out of the body and refilled with their own bodies.
- Name every curve and patch by region and role, in build order, so a screenshot difference leads straight to
  the feature to fix.
- Every stamped-edge cut (shut-lines, arches, vents) gets a 0.8–1.2 mm edge fillet or roll.
- Keep all files inside the car's project folder (`projects/<car>/`). Never write outside the project root.
- When a reference.md technique fails on SolidWorks 2018, try the listed fallback. Then record the limitation
  under "Skillset feedback" in that car's `NOTES.md`, and say so in the quality report.
