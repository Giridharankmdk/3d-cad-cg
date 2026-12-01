---
name: ultra-god-level-car-cad
description: "Generic car-body CAD skill for SolidWorks via the `solidworks` MCP server: build any car replica (sedan, coupe, SUV, hatchback, supercar, EV, classic) from scratch from blueprints or photos, at 1:1 with maximum detail. Covers blueprint calibration, curve networks, boundary/loft/fill surface patching (station lofts as fallback), knit and mirror, continuity, real panel gaps, vents and grilles, lamps, glass, mirrors, badges, wheels and assembly, interior, export, and photoreal Blender Cycles renders (studio, outdoor HDRI, interior) with .blend/.glb/.fbx hand-off. Superset of god-level-automotive-cad. Triggers on \"ultra god level\", \"ultra-god-level\", \"car replica\", \"model a car\", \"build a car\", \"build the car body\", \"car body surfacing\", \"blueprint to car\", \"car from blueprints\", \"photoreal render\", \"cycles render\", \"blender render of the car\". For a finish-only pass on an existing car model use god-level-automotive-cad."
---

# Ultra-god-level car CAD (SolidWorks 2018 via the `solidworks` MCP server)

Build car replicas at **1:1 and maximum detail**: Class-A-style surfacing, with every micro-feature (grille slat,
lug nut, tread block, light guide, badge letter) as real 3D geometry. A scaled print copy is a later, optional
step. Procedures, dimensions, API rules, materials and the checklist are in [reference.md](reference.md). Read
the matching section before each stage.

**Sources:**
- All of `god-level-automotive-cad` (the DB9 and Huracán walkthroughs, plus the verified M4/M5 builds).
- A 22-episode reference build (RB) of a full sports coupe, tagged **[RB, untested]** and cited `RB#N mm:ss`
  (source: the "Nissan GTR Car Design in SolidWorks" video series).
  It is silent, so it was read from frames and panel OCR. It was recorded in SW 2021/2025, but every feature it
  uses exists in 2018.
- The extractions are in `docs/yt-car-cad/learnings.md`.

**This skill is car-agnostic.** The sources are case studies; their methods apply to any car. Map them by
region shape (arch, sill strip, pillar, irregular leftover, opening, add-on), not by model. Take every number
from the target car's own blueprints and photos, never from a source car.

## Environment facts (reference.md §0, §4)

- **Check the real SolidWorks version first** (`sw_status` revision; 33.x = SW 2025 on this PC). The text below
  says 2018 because the MCP's type library is 2018; late-bound calls resolve against the live version (§4.4).

- **SolidWorks 2018 (API v26)**, not 2021 or 2025. Treat any newer-only option as unavailable until it's tested here.
- **Tool timeout stays at 180 s.** Don't raise `SW_TOOL_TIMEOUT`.
  - Run long builds inside `sw_run_python` with `exec(open(r"<build>.py").read(), dict(globals()))`.
  - Append progress to a log file, and poll the log.
- **Dev mode:** test new stages on the open part with `CAR_DEV=True` and `CAR_ONLY={...}`.
  - SolidWorks grows by about 4 GB per full build. Restart it between full builds, or a low-memory dialog blocks
    every tool.
- **No G2/G3 through the 2018 loft API.** Lofts join at G1. Boundary, Fill and Loft patches without a set condition
  join at G0/Contact; the reference build never sets more than that.
  - Zebra Stripes is a manual UI check. Never report G2 or Zebra as passed.
- **Surface and detail feature APIs are [untested] here.** That covers Boundary, Fill, Ruled, Projected Curve,
  Trim, Knit, Thicken, Dome, Surface Cut, Delete/Keep Body, Combine and Move/Copy Body.
  - Check each call in §4.3 with `sw_api_help` and probe it in dev mode.
  - Record the working signature in the car's `NOTES.md`.

## Workflow stages

Build in this order. Every tier is in scope; the order just makes sure the big shapes are right first. The reference-build
episode order is in reference §2.5.

1. **Blueprint calibration** (§1.1–1.2):
   - Sketch Pictures on the planes (**[verified]**, `InsertSketchPicture2`).
   - Pixel-to-mm scale, horizontal and vertical measured separately.
   - Cross-calibrate the side, plan, front and rear views.
   - Shortcut: crop each picture to the car's bounding box, type the true extents, use an origin convention.
2. **Curve network** (§1.3):
   - Trace every character line, arch edge, shut-line, DLO and lamp outline in **at least two views**.
   - Tie the curve ends together (Pierce/Coincident, shared Z stations).
   - Check against overlays before any surface.
3. **Tier 1: body shell, patch route** (§2.3–2.4; probe §2.3.1 first):
   - Build Boundary patches; use a Loft for long thin strips or when a Boundary errors, and a Fill for n-sided
     leftovers (§2.3.3).
   - Order: wheel arches → side/sill/door → fender top → rear quarter/deck → greenhouse (A-pillar, roof, sail) →
     nose/hood → bumpers.
   - Then trim openings, knit (with Gap Control, §2.3.5), mirror, and form the solid.
   - **[verified] fallback:** 29+ station lofts (§2.1). A hybrid is allowed if you state it.
4. **Tier 1: panel shut-lines** (§2.2): real 3–4 mm gaps, return flanges, edge rolls and seals. A cosmetic 1.3 mm
   black split band is only the outline for the real cut (§2.2 step 8).
5. **Tier 2: major detail** (§3.1–3.3, §3.6):
   - Openings: vents and scoops, intakes, grilles and diffuser mesh.
   - Lamps: multi-layer, with projector domes and reflector rings.
   - Glass, frit and sunroof.
   - Arch lips and liners.
   - The wheel/tyre/brake parts.
6. **Tier 3: micro-detail** (§3.4–3.5, plus the rest of §3.6):
   - Body add-ons: mirrors, handles, badges and raised letters (§2.3.4 method), spoiler, diffuser, exhaust.
   - Wheels and tyres: tread and sipes, sidewall text, lug nuts, valve stem, caliper branding.
7. **Assembly** (§3.6.1): the car part plus wheel/brake parts, placed by mates and mirrored components.
8. **Materials** (§5): appearances in the CAD. One paint appearance on the whole shell; lenses distinct from paint.
8b. **Photoreal renders** (§5.1, scripts in `scripts/render/`): export meshes per appearance → check the material
   groups → test render and look → 4K studio + outdoor (+ interior) sets in Blender Cycles → package
   `.blend` / `.glb` / `.fbx`. SolidWorks screenshots are checks, not deliverables.
9. **Export** (§6): STEP/STL/3MF at 1:1. Make the scaled print copy only when asked.
10. **Quality report** (§7): mark every checklist item passed, skipped (with the reason) or needs a manual check.

After **each** stage or batch, run the screenshot-verify loop. Screenshot the front, side, rear, 3/4 and close-up
views, compare them with the reference photos and blueprint, name each difference, fix it, and screenshot again.
A clean build log is not proof.

## Always keep in mind (lessons that cost hours on the Ultra BMW; details in reference.md)

1. **Verify by looking, every time.** Screenshot or test-render after each stage and compare with the photos. A
   clean log, a non-None API return or a "DONE" line is not proof (§4.2 item 6: features can silently not exist).
2. **Count features, don't trust returns:** `GetFeatureCount()` before/after every feature; Combine ADD needs all
   bodies at Mark 2; bodies get renamed by fillets/cuts/combines, so track them by role.
3. **Never cap a loft with a full-width section** (flat nose/tail plate). Resample and smooth sections; fit
   smooth curves to pixel traces (§2.1).
4. **Real gaps on a curved solid = skin chunks** (§2.2 step 7a); batch edge rolls per panel, never 800 edges at once.
5. **Lamp internals are built from the lens, and checked with the lens hidden** (§3.2). Lamp outlines include the
   wrap-around end.
6. **Both sides:** anything built on the left (cavities, seats, trims, colours) must be checked on the right;
   Mirror Bodies does not copy colours, combines drop the body colour.
7. **Car-frame parts sit at the identity transform** in the assembly; AddComponent5 box-centres them (§3.6.1).
8. **Go history-free once the shell is final** (Parasolid round trip, §4.4); restart SolidWorks between heavy
   batches; long jobs and long reads log to a file.
9. **Interior / later rounds work on copies**; ray scans that repaint faces must be checked with outward rays
   (§3.6.2).
10. **Renders:** check mesh material groups before rendering; Khronos PBR Neutral (never AgX for red paint); an
    outdoor HDRI with a shadow catcher and per-shot rotation beats a black void; leather sheen ≤ 0.06; no
    EllipseMask vignette; test at low res and look before any 4K run (§5.1).
11. **Say what a format can't carry:** FBX loses procedural textures; G2 / Zebra is a manual check.

## Rules

- **Never fake** a panel gap, grille, lamp internal or tread block with a flat sketch, split line, black paint or
  texture. Model the real depth.
  - Split lines are for paint regions and construction: they create the edge a patch attaches to, or outline a
    panel before its real gap is cut.
- **Trace first, surface second.** No surface without its boundary curves traced in two views. Build a patch only
  as far as its boundary is final.
- **Patches share edges.** Select a neighbour's edge by geometry (§4.2.6), never a copy or a generated name. Keep
  patches 3- or 4-sided; give n-sided leftovers to a Fill.
- **Openings** (lamps, glass, grille, vents, spoiler) are trimmed out of the body, walled (Ruled Surface), and
  refilled or backed with their own bodies.
- **Detail solids** that sit on curved panels (badges, lamp bezels, exhaust tips) are built oversize, then
  Surface Cut to an offset of the body face. Delete the helper surface afterwards (§2.3.4).
- **Naming:** name every curve and patch by region and role, in build order, so a screenshot difference leads
  straight to the feature to fix.
- **Edge rolls:** every stamped-edge cut (shut-lines, arches, vents) gets a 0.8–1.2 mm edge fillet or roll.
- **Files:** keep everything inside the car's project folder (`projects/<car>/`). Never write outside the project
  root.
- **When a technique fails on SolidWorks 2018,** try the listed fallback, record the limitation under "Skillset
  feedback" in that car's `NOTES.md`, and say so in the quality report.
