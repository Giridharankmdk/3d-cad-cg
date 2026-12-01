---
name: solidworks-photogrammetry
description: Build a 100% hyper-realistic, production-grade automotive CAD model in SolidWorks from photo/blueprint reference, or finish an existing block-out car model to "pakka finish" photoreal quality. Use whenever the user wants to set up photogrammetry blueprint alignment for a car body, achieve Class-A surface continuity (G1/G2/G3), model real panel shut-lines and door gaps, build multi-layer headlight/taillight optics, add rolled wheel-arch lips and wheel/brake detail, model a volumetric exhaust/diffuser, set photorealistic render materials, or run a final quality pass on a car replica. Drives the `solidworks` MCP server.
---

# SolidWorks photogrammetry & photoreal car finishing

> **Secondary skill.** `god-level-automotive-cad` is the first-priority skill for car work. Use it first;
> use this skill only for details it doesn't cover (e.g. the material parameter table in reference.md §6).

Step-by-step workflow for turning calibrated reference images and a CAD block-out into a photoreal
automotive model in SolidWorks. Full procedures, ASCII diagrams and the material parameter table live in
[reference.md](reference.md) — read the relevant section there before doing the corresponding step.

Use alongside the `cad-screenshot-verify-loop` approach: after each stage below, screenshot the model and
compare against the reference photos before moving to the next stage.

## Workflow stages

1. **Blueprint setup & camera alignment** (reference.md §1) — create Front/Right/Top/offset-Rear planes,
   insert and scale Sketch Pictures against known real-world dimensions (wheelbase, width, height), and
   align all views to a common ground plane and character lines.
2. **Class-A surface continuity** (reference.md §2) — rebuild hood/roof/fender surfaces with Style Splines
   and Boundary Surface, holding perimeter edges to G2 (curvature-continuous) or G3 minimum. Verify with
   Zebra Stripes before proceeding — do not move on with visible pinching or breaks.
3. **Panel shut-lines & door gaps** (reference.md §3) — split the single outer shell into real panel bodies,
   cut 3–4 mm gaps with inward offset, add 90° return flanges (8–12 mm), and fillet every cut edge
   (0.8–1.2 mm).
4. **Headlights & tail lights** (reference.md §4) — recessed housing pocket, separate clear outer lens
   (thickened, transparent material), internal bezel housings, projector/reflector geometry, DRL light bars.
5. **Wheel arches, wheels & exhaust** (reference.md §5) — rolled inward lip (5–8 mm) with transition fillet
   and inner fender liner; concave wheel rim with hub/spoke detail, brake rotor + caliper clearance,
   embossed sidewall text; volumetric double-walled exhaust tips through diffuser cutouts.
6. **Materials & rendering** (reference.md §6) — apply the material/roughness/parameter table per element
   (paint, glass, light lenses, brake rotors, trim, exhaust) in PhotoView 360 / SolidWorks Visualize.
7. **Final quality pass** (reference.md §7) — run the 8-point "pakka finish" checklist before calling the
   model done.

## Rules

- Never treat panel seams, shut-lines or light clusters as flat 2D sketches on the body surface — model
  the real depth (flanges, cavities, layered housings) described in reference.md.
- Hold G2 minimum on all main body panel boundaries; use G3 only where reference.md specifies (hood
  centerlines, flagship shoulders). Re-check with Zebra Stripes after any surface edit.
- Every stamped-edge cut (shut-lines, arches, vents) gets a small constant-radius fillet (0.8–1.2 mm) —
  mathematically sharp edges are not acceptable on finished panels.
- Don't skip ahead to rendering (stage 6) with unresolved Class-A or shut-line issues from stages 2–3.
- Before marking the model complete, go through the full checklist in reference.md §7 explicitly and report
  which items pass.
