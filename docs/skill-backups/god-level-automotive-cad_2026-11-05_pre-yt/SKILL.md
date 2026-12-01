---
name: god-level-automotive-cad
description: The single skill for car-body CAD in SolidWorks via the `solidworks` MCP server. Use for any car replica build or detailing pass from blueprints/photos — blueprint calibration, body lofts and surface continuity, real panel gaps and flanges, headlight/taillight optics, grilles and intakes, glass/frit/sunroof, mirrors/handles/badges, diffuser/exhaust, wheels/tyres/brakes, render materials, and STEP/3MF/STL export. Triggers on "god level finish", "pakka finish", "100% real", "photoreal car", "car replica", "detail the car", or a 3D-printable car model.
---

# God-level automotive CAD (SolidWorks 2018 via the `solidworks` MCP server)

Build car replicas at **1:1, maximum detail**: Class-A-style surfacing, and every micro-feature (grille slat,
lug nut, tread block, light guide, badge) as real 3D geometry. A scaled print copy is a later, optional step.
Full procedures, dimensions, API rules, the material table and the checklist are in
[reference.md](reference.md). Read the matching section before each stage.

This is the only car skill in this workspace. It replaces `solidworks-photogrammetry`, which was merged in and
archived in `docs/archived-skills/`.

## Environment facts (reference.md §0, §4)

- **SolidWorks 2018 (API v26)**, not 2025. Treat any 2025-only feature as unavailable until it's tested here.
- **Tool timeout stays at 180 s.** Don't raise `SW_TOOL_TIMEOUT`, because a modal dialog would then block for the
  whole timeout. Run long builds inside `sw_run_python` with
  `exec(open(r"<build>.py").read(), dict(globals()))`, append progress to a log file, and poll the log.
- **Dev mode:** test new stages on the open part with `CAR_DEV=True` and `CAR_ONLY={...}` instead of a full rebuild.
  SolidWorks grows by about 4 GB per full build. Restart it between full builds, or a low-memory Yes/No dialog
  blocks every tool until the user answers it.
- **G2/G3 is not available through the 2018 loft API** ("curvature to face" isn't in the enum). Lofts join
  at G1. Zebra Stripes is a manual UI check. Never report G2 or Zebra as passed unless the user checked it.

## Workflow stages

Build in this order. All tiers are in scope; the order makes sure the big shapes are right first.

1. **Blueprint calibration** (§1): Sketch Pictures on the planes, the pixel-to-mm scale, and cross-calibration
   of side, plan, front and rear views.
2. **Tier 1: body shell and surfacing** (§2.1): 29+ station lofts, character lines, and the silhouette
   matched to the blueprint overlays.
3. **Tier 1: panel shut-lines** (§2.2): real 3–4 mm gaps, return flanges, edge rolls and seals.
4. **Tier 2: major detail** (§3.1–3.3, §3.6): grilles and intakes, multi-layer lamps, glass, frit and sunroof,
   wheel-arch lips, and the wheel/tyre/brake assemblies.
5. **Tier 3: micro-detail** (§3.4–3.5, plus the rest of §3.6): mirrors, handles, badges, spoiler, diffuser,
   exhaust, tread sipes, sidewall text, lug nuts, valve stem and caliper branding.
6. **Materials** (§5): appearances in the CAD, and render parameters for PhotoView 360 / Visualize.
7. **Export** (§6): STEP/STL/3MF at 1:1, and the scaled print copy only when asked.
8. **Quality report** (§7): every checklist item marked passed, skipped (with reason) or needs a manual check.

After **each** stage or batch, follow the screenshot-verify loop. Screenshot the front, side, rear, 3/4 and
close-up views, compare them with the reference photos and blueprint, name each difference, fix it, and take
the screenshots again. A clean build log is not proof.

## Rules

- Never fake a panel gap, grille, lamp internal or tread block with a flat sketch, split line or texture.
  Model the real depth given in reference.md. Split lines are only for paint regions.
- Every stamped-edge cut (shut-lines, arches, vents) gets a 0.8–1.2 mm edge fillet or roll.
- Keep all files inside the car's project folder (`projects/<car>/`). Never write outside the project root.
- When a reference.md technique fails on SolidWorks 2018, try the listed fallback. Then record the limitation
  under "Skillset feedback" in that car's `NOTES.md`, and say so in the quality report.
