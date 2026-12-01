# Reference: ultra-god-level car CAD (SolidWorks 2018, 1:1 maximum detail)

This file holds the full procedures for the stages in [SKILL.md](SKILL.md). It contains all of the
`god-level-automotive-cad` reference, with every [verified] item unchanged. That reference was itself merged from
the user's god-level source spec and the former `solidworks-photogrammetry` guide, both archived in `docs/`.

It adds the methods from a 22-episode reference build (RB) of a full sports coupe, the "Nissan GTR Car Design in
SolidWorks" series (local videos,
`docs/yt-car-cad/local_videos/`):
- They are tagged **[RB, untested]** and cited "RB#N mm:ss" (episode number, time).
- The series is silent, so the methods were read from frames and OCR of the panels.
- The extraction, with every "not read" gap, is in `docs/yt-car-cad/learnings.md` (2026-11-05 run 2).
- The author used SW 2021 (#22: SW 2025) at about 1:4.4 scale. Every feature used exists in SW 2018. RB
  dimensions are given at the author's scale and are only examples of proportion. For any car, take real
  dimensions from that car's blueprints; use RB numbers only as a sanity check (×4.4 for 1:1).
- The methods are generic: apply them to whatever car is being built, region by region.

**Ultra BMW lessons (2026-11-06 to 11-12)** are folded in, tagged **[verified, Ultra BMW]**: the skin-chunk gap
method (§2.2 step 7a), flat loft caps and section hygiene (§2.1), lamp internals (§3.2), assembly placement and the
interior round (§3.6.1–3.6.2), API traps (§4.2 item 6), speed and the history-free part (§4.4), and the Blender
Cycles photoreal pipeline with its scripts (§5.1, `scripts/render/`). Project log: `projects/Ultra BMW/NOTES.md`.

Status tags: **[verified]** means it worked in the M4/M5 builds. **[untested]** means it hasn't been tried on this
SolidWorks 2018 install yet: try it, and fall back if it fails. **[manual]** means it's a UI-only check for the user.

Expert surfacing methods come from two "How it's Designed" design-tree walkthroughs: the Aston Martin DB9
(`vthQxhjcmwA`, cited as "DB9 mm:ss") and the Lamborghini Huracán (`tbZM5hW2uDI`, cited as "HUR mm:ss"). The full
extraction, with every timestamp and the parts that were too vague to use, is in `docs/yt-car-cad/learnings.md`.
Everything taken from the videos is **[untested]** here unless the M5 code already does it.

## 0. Standing directives

1. **God-level fidelity ("god level finish" / "pakka finish"):**
   - No flat-printed textures, no split lines pretending to be panel gaps, no simplified low-poly features.
   - Every grille mesh, air curtain, DRL element, exhaust tip, caliper line, badge contour, wheel spoke, tyre
     tread block, lug nut, centre cap and sidewall letter is physical 3D geometry.
   - No visible open surface boundaries or zero-thickness edges. Surfaces must thicken or knit into closed solids.
2. **1:1 first.** Build the master part at full size in MMGS, to the blueprint dimensions, at maximum detail. A
   scaled print copy (§6.2) is a later, optional derivative. Don't simplify the 1:1 master for printing.
3. **Environment:** SolidWorks 2018 (API v26) through the `solidworks` MCP server. Keep the 180 s tool timeout;
   long builds use the log-file pattern (§4.1).
4. **Workspace isolation:** keep all assets, scripts, inputs and outputs inside the car's project folder
   (`projects/<car>/`). Never publish or commit files outside the project root.
5. **Build order (tiers):** shell and surfacing first, then shut-lines, then major detail, then micro-detail.
   Every tier is in scope. The order only makes sure that early, cheap screenshot checks catch shape errors
   before detail gets built on top of them.
6. **Shell route:** the patch-based curve-network route (§2.3) is the main route for the body shell, because both
   expert walkthroughs build the whole body that way and it handles shapes station lofts can't (concave rear
   faces, arch flares, spoiler lips, lamp openings). It's **[untested via API]**, so it starts with the §2.3.1
   probe. If the probe fails, build the shell with the **[verified]** station-loft route (§2.1). A hybrid (loft
   body plus local patches) is allowed and must be stated in the quality report.

## 1. Blueprint calibration & multi-angle alignment

### 1.1 Canvas setup

1. New part in MMGS. Planes: Front (front view), Right (side view), Top (plan view), and an offset rear plane at
   the full vehicle length (for example 4,980 mm). The experts set up the extra back plane too (DB9 3:30).
2. Insert a Sketch Picture on each plane (`Tools > Sketch Tools > Sketch Picture`, DB9 2:55). **[verified]** in M5
   v2.2 (`projects/bmw-m5/v2/blueprint_pics.py`): `SketchManager.InsertSketchPicture2(png, True)`, then
   `SetOrigin`, `SetSize` and `SetTransparency(1, 0, 0, 0)` (PNG alpha). Put each picture plane between the car and
   that view's camera (side H 1300, plan Z 1700, front X −400, rear X 5300 on the M5), pre-rotate the PNGs so image
   right/up = sketch +x/+y, and name the sketches `BP_<view>`. Second check **[verified]**: overlay the blueprint
   on screenshots in Python (`projects/bmw-m5/v2/overlay.py`).
3. Scale each canvas from known real-world dimensions:

       Scale (S) = Known Bumper-to-Bumper Length (mm) / Pixel Span across Side View (px)

   Cross-check S against the wheelbase, the overall width (body, and mirror to mirror) and the overall height.
   Measure horizontal and vertical scale separately: the M5 blueprint was 1.609 mm/px horizontally and 1.574 mm/px
   vertically, about 2% taller than its own height label **[verified]**. When the drawing and its labels disagree,
   treat the labels as authoritative.
4. An overall-dimension rectangle (length × height, length × width) sketched at true size is a quick visual check
   that every picture is scaled and placed right (HUR 1:36). Keep it as a construction sketch.
5. Keep all four pictures visible while tracing. Cross-sections such as the hood depth need the front and plan
   pictures at the same time (DB9 52:45).
6. **Typed-extent placement [RB, untested]** (RB#1 0:49–6:52). This is a fast alternative to pixel scaling.
   Cross-check it with step 3, because it accepts a stretch of up to about 1 %.
   1. Crop each image tight to the car's bounding box.
   2. Untick *Lock aspect ratio* and type the true extents: the side gets length × height, the plan gets
      width × length, and the front and rear get width × height.
   3. Place the pictures by an origin convention: front/plan/rear X = −width/2, image bottom on the ground (Y = 0),
      nose on the Front Plane.
   4. Put the rear view on a "Back Plane" offset from the Front Plane by the car length. The offset
      ref plane is **[verified]**.
   5. Transparency *Full image* 0.50.
   6. Group the four picture sketches in a tree folder "Image" and hide them when they aren't needed (RB#20 1:00).

   API: `ISketchPicture.SetSize`/`SetOrigin` **[verified]**; tree folders: confirm with sw_api_help
   (`FeatureManager.InsertFeatureTreeFolder2`). The *Enable scale tool* option seen in 2021 may not exist in 2018,
   and isn't needed.

### 1.2 Multi-angle alignment

Cross-calibrate the four orthographic views:
- **Side view:** ground line (Z = 0), front bumper (X = 0), wheel centres (Z_wheel).
- **Plan view:** centreline (H = 0), maximum width with and without mirrors.
- **Front view:** ground contact line, centre column (H = 0), roof peak (Z_max).
- **Rear view:** diffuser ground line, centre column (H = 0), track width (H_track).

Line up the ground plane with the tyre contact patches in every view, and line up the character lines (A-pillar
base, beltline, rocker lower edge) across the side, front and rear views.

Car frame used by the M4/M5 builds **[verified]**: X rearward from the front bumper, Z up from the ground,
H lateral (+H = SolidWorks +Z = left side).

### 1.3 Tracing the curve network

Before any surface exists, trace the lines that will bound the surfaces (DB9 3:45–4:45, "trace first, surface
second"):

- In **each view**, trace every character line, wheel-arch edge (outer flare and inner lip), shut-line, beltline,
  DLO, lamp outline, roof rail, cowl line and silhouette as a through-point spline. Each line needs a trace in
  **at least two views** (side + plan, or side + front/rear), because a 3D curve is made from two 2D traces (§2.3).
- **Few points:** remove spline points until the spline follows the picture line with no wiggle (DB9 45:05). Where
  a curve must leave a vertex in a set direction (arch flare, sill), set that end's tangent (the spline handle's
  Tangent Driving, DB9 5:15).
- **Script form [verified for 2D traces]:** store traces as point tables in car-frame mm (like
  `m5_sections.py`), measured from the calibrated pixels. Keep one table per view per line, for example
  `TRACE["arch_f_outer"] = {"side": [...], "front": [...]}`. Plot them over the blueprint with `overlay.py` before
  building.
- **Name every curve** by region and role (`C_FArch_Out`, `C_Sill_Lo`, `C_Door_Top`) in build order, the way
  the experts number "curve 1 … curve 30". A readable tree is how you find the curve to fix after a screenshot
  check.
- **Tie the two traces of one curve together [RB, untested]:**
  - In the second view, draw a **construction "station" line** at the X/Z station of the first trace's end point,
    and end the spline on it. Both traces then span the same range, and the projected curve doesn't come out short
    (RB#3 7:21–12:05, RB#4 0:29).
  - Give each curve end a **Pierce** or Coincident relation to the curve it meets, so patch corners close
    (RB#2 4:25, 9:06).
  - Where a curve meets the mirror plane, give it a **Horizontal/Perpendicular** relation, so the two halves meet
    square (RB#2 8:23).
  - In the script route this is automatic when both trace tables share their station rows and their end points.
- **Dimension spline tangent handles [RB, untested]:** the author fixes the handle length and angle at a curve
  end (97 mm at 83°, 82 mm at 75°; RB#5 27:11–30:50) rather than dragging it. In the API, try
  `ISketchSpline.GetSplineHandles` (confirm with sw_api_help). The fallback is the extra near-end point.
- **Sketch-solver pitfalls seen (RB#4 3:49, RB#5 33:21, RB#8 8:49):**
  - "Item is Unsolvable / Over defined" on 3D-sketch splines with On Edge relations. Fix it by deleting the
    conflicting relation, or by replacing it with Tangent.
  - In scripts, prefer fixed coordinates over relations.

## 2. Class-A surfacing & panel engineering

Two routes build the Tier-1 shell (see §0.6):

- **Main route: patch-based surfacing (§2.3–§2.4) [untested via API].** 3D curves from two-view traces, then one
  Boundary Surface per 3–4-sided region, then trim, knit, mirror and solidify. This is how both expert walkthroughs
  build the whole body (DB9 13:18: "this body is entirely going to be on creating surfaces from curve lines").
- **Fallback: station lofts (§2.1) [verified]**, the M4/M5 pipeline. Use it when the §2.3.1 probe fails, or for a
  fast first silhouette.

The continuity levels and the inspection rules below apply to both routes.

### 2.1 Station-loft route ([verified] fallback) & continuity

Continuity levels:
- **G0 (position):** the patches touch; a visible crease.
- **G1 (tangent):** smooth angle; reflections kink across the seam.
- **G2 (curvature):** the target for main body panels.
- **G3 (torsion):** for hood centrelines and flagship shoulders.

Procedure:
- **Section control:** 29+ stations along X. Use 5th- or 7th-degree Style Splines with minimal control points
  (`Insert > Curve > Style Spline`) **[untested via API]**. Fallback **[verified]**: through-point splines
  (`CreateSpline2`) from a sections table (`m5_sections.py`), with creased sections at character lines.
- **Loft [verified]:** select the section sketches in order at Mark 1, each picked at the same corner (the M5 picks
  the right sill corner, so the loft connectors line up), then
  `FeatureManager.InsertProtrusionBlend2(False, True, False, 1.0, start, end, 1.0, 1.0, True, True, False, 0, 0, 0,
  True, True, True, 0)` (`build_m5.body`). Two lofts join at the roof peak (`JUNC`), and the junction section is
  drawn twice (`SEC2900`, `SEC2900b`).
- **Known limits [verified]:** vertical-section lofts can't make a concave step (the M5 boot face, which recesses
  around the plate on the real car, came out convex), wheel-arch flares and spoiler lips need separate features, and the arches are plain
  circle cuts. In a hybrid build, rebuild those regions as patches (§2.4): Delete Face (`InsertDeleteFace2`) or Trim
  the loft region, build the patch, then Knit back with "Try to form solid" **[untested]**.
- **Continuity:** aim for G2 between adjoining patches (mirror plane, roof-to-fender, front/rear loft junction).
  The 2018 loft API has no "curvature to face" option, so lofts join with normal-to-profile = **G1 [verified]**.
  To reach G2, try a Boundary Surface with Curvature-to-Face conditions **[untested via API]**. If that fails,
  build G1, smooth the junction by placing the section rows well, and tell the user G2 is unmet.
- Patch seams (§2.3) have the same limit: the experts set no tangency or curvature condition on any boundary,
  only "Merge tangent faces" (DB9 7:16). A patch seam without a condition is **G0** unless the curves happen to
  line up. Report seam continuity honestly.
- **Never start or end the loft with a full-width closed section [verified, Ultra BMW 2026-11-06].** The loft caps
  it with a FLAT PLATE and a crease all round (the M5 nose read as a pale flat panel under the kidneys). Start from a
  small section, or close the end with a domed patch / a trim to the traced plan curve. Check the plan profile with
  rays at several heights: a run of identical X values is a flat plate.
- **Section hygiene [verified]:** a through-point spline through sparse, uneven section points overshot by 130 mm.
  Resample every section every ~40 mm on a centripetal curve and clamp it to the traced width; give every station
  the same point structure (no rule switches between stations, which ripple the shoulder) and smooth key points
  over +-180 mm of X.
- **Traced outlines come in pixel steps** (1.6 mm on a 3184 px blueprint): fit a smooth curve before using a trace as
  a trim profile. A scaled staircase made the first nose trim wavy; noisy polylines gave striped facets.
- **Inspection [manual]:** Zebra Stripes (`View > Display > Zebra Stripes`). The bands must flow without breaks,
  pinches or sharp turns over the hood, pillars and fenders. Ask the user to check; don't claim it yourself.
  Automated proxy: shaded screenshots at grazing angles, checked for visible kinks.

### 2.2 Physical panel shut-lines & seals

Real cars are assemblies of stamped panels with depth, never 2D lines.

1. **Gap contour:** project the outline onto the body (`Insert > Curve > Projected`, or a 3D sketch).
   In the patch route, put **patch boundaries on the real shut-lines** wherever you can (the DB9 door patch is
   bounded by the hinge-side curve and the door top/bottom curves, DB9 17:16–20:34), so the gap edges already
   exist. Elsewhere, Split Line the patch along the traced shut-line: the DB9 door line (18:59), the Huracán front
   trunk lid (HUR 16:30). The experts stop at that split line. Here it is only a construction edge: steps 3–6
   still turn it into a real gap.
2. **Split panels:** Split (`Insert > Features > Split`) or Trim Surface separates the shell into hood, fenders,
   doors, trunk and fuel door.
3. **Real gap: 3.0–4.0 mm.** Offset each adjoining edge 1.5–2.0 mm inward (Offset Surface or Swept Cut).
   Fallback **[verified]**: swept or pocket cuts along door, hood, trunk and fuel-cap outlines.
4. **Return flanges:** 90° inward flanges 8–12 mm deep, using Ruled Surface (`Insert > Surface > Ruled Surface`,
   Normal to Surface or Tapered to Vector) **[untested via API]**.
5. **Edge rolls:** a 0.8–1.2 mm constant-radius fillet on every cut panel edge. This creates the highlight rim
   seen on real cars.
6. **Weather strips:** a 1.0 mm black rubber seal set inside the gap channel.
7. **Panel-shell option (patch route) [untested]:** with each panel as its own trimmed surface patch, offset the
   shut-line edges back 1.5–2.0 mm with Trim Surface or Offset Curve, Thicken each panel inward 1.0–1.5 mm
   (`FeatureBossThicken`), add the return flange (step 4) and the roll (step 5). The gap is then real air between
   separate panel bodies, as on the car.
7a. **Skin-chunk gaps on a doubly-curved SOLID shell [verified, Ultra BMW; the method to use on a loft shell].**
   A blind cut from a flat plane cannot follow a surface curved both ways. Instead:
   `groove = (shell ∩ gap-band prism) − (shell moved 18 mm inward ∩ the same prism)`, subtracted from the shell.
   - Result: a 3.5 mm groove whose depth follows the surface, and whose walls are the 90° return flanges (18 mm).
   - The same "skin chunk / inlay" trick makes every opening and trim on the shell: kidney bezels, grille and intake
     pockets, lamp lenses (the lens IS the shell's own skin, so it fits exactly), glass seats, carbon roof inlay,
     arch liner tubs. Only verified ops: Intersect (Combine COMMON), Move/Copy Body, Combine SUBTRACT.
   - Cost: each chunk keeps two full-shell copies in the history (1.08 GB part, SolidWorks 27 GB). After the first
     few, work on **local shell pieces per region**, and move to a history-free part (§4.4) once the shell is final.
   - Network the doors as ONE gap sketch (shared B-pillar line), so both doors get the same 3.5 mm everywhere.
   - Rolls: one `FeatureFillet3` over ~800 lip edges ran > 20 min without finishing; batch per panel (2–7 s each)
     by persistent reference. Edges at gap T-junctions can't take a roll: leave them sharp and report the count.
8. **Cosmetic shut-line outline [RB, untested], used as construction only** (RB#17 4:45–34:52).
   - **What the author does:**
     1. Sketch the door, hood, deck and bumper lines on the side, top or back plane.
     2. Offset Entities **1.3 mm** (about 5.7 mm at 1:1) to get a band.
     3. Split Line, Projection, with **Single direction off**, so one feature splits both car sides.
     4. Paint the band faces black.
     - The door handle is a slot in the same sketch. A sketch fillet (R5) rounds the line corners.
   - **This is a fake gap, and our rules forbid it as the finish.** Use the band only as the outline: take its two
     split edges as the offset edges in step 3 (cut, or trim the band out), then add the step 4 flanges, the step 5
     rolls and the step 6 seal.
   - Splitting both sides at once is useful wherever the body is already mirrored and knitted.

### 2.3 Patch-based surfacing workflow (from expert walkthroughs) [untested via API]

The main shell route (§0.6). Every 3D curve is made from two 2D traces, and every surface is a 3–4-sided
Boundary Surface bounded by those curves and by the edges of patches already built. API names are in §4.3.

#### 2.3.1 Probe first (gate for the route)

Before committing a build to patches, run one dev-mode stage (`CAR_DEV`, `CAR_ONLY={"probe_patch"}`) on a scratch
part that builds the front wheel-arch flare (§2.4.1) end to end:

1. Two 3D curves from trace pairs (projected curve, or the 3D-sketch fallback in step 2 below).
2. Two connector curves between their end vertices.
3. One Boundary Surface from the four curves. Check `GetTypeName2()` of the new feature and that a surface body
   exists.
4. A second patch sharing one edge of the first (selected by coordinate). Knit the two
   (`InsertSewRefSurface`), and check that the knit body has one fewer free edge loop.
5. Thicken the knit 2 mm (`FeatureBossThicken`) to prove a solid can be made.

If all five pass, record the working call signatures and selection marks in the car's `NOTES.md` (and the
"Skillset feedback" section), and switch §4.3 entries to **[verified]**. If the Boundary Surface step fails and
sw_api_help gives no working call, use the §2.1 station-loft route and say so in the quality report.

#### 2.3.2 Steps (both videos, every region)

1. **Traces** (§1.3): every boundary line is traced in two views.
2. **3D curves = Projected Curve, sketch on sketch:** select the two traces of one line (for example the front-view
   spline of the arch flare and the side-view arch arc) and project; the result is their spatial intersection
   (DB9 5:03–5:52; HUR 3:47 "curves > project curve, select those two sketches").
   Script fallback, exact by construction: for each sample X, take Z from the side trace and H from the plan trace
   (or H and Z from the front/rear trace at the matching Z) and draw a **3D sketch spline** through those car-frame
   points (`Insert3DSketch`, `CreateSpline2` with model coordinates). This needs no feature-selection API and
   keeps all geometry in the build's point tables.
3. **Connector curves = Curve Through Reference Points** between two existing vertices, to close a patch's open
   sides (DB9 6:38; HUR 5:13, 9:41, 13:22, 21:50, 29:02). Script fallback: a 3D sketch line or spline whose end
   points are the known vertex coordinates (the same table points, so they coincide exactly).
4. **Cross-shape curves:** a 3D sketch spline from one vertex to another, with interior points pushed outward,
   gives a patch its crown (the roof "3D effect", DB9 42:45; the fuel-cap panel's "outside curvature", DB9 38:18).
   Or use **section splines on offset planes at meaningful stations**: a fixed offset from the front (DB9 hood,
   380 mm, 50:00), the wheel centre (DB9 plane 6, 55:22), over the rear wheel for the slanted quarter (DB9 plane 2,
   23:02). Each section must **end exactly on the boundary curves it crosses** ("stopping at the edge", DB9 52:15).
   The §2.1 sections table already holds such sections, so reuse its stations as Direction-2 curves.
5. **Boundary Surface per region:** Direction 1 = the two long boundaries (for example top and bottom), Direction
   2 = the cross boundaries plus any interior section curves (DB9 door: Direction 2 = the door-width curves 15/16,
   Direction 1 = the height/depth edges, 20:23–20:34). Turn on **Merge tangent faces** (DB9 7:16). Where a
   boundary is an edge of an existing patch, **select that edge, not a copy of it**, so the patches share it
   exactly (DB9 12:53, 16:19, 24:17, 40:52). Where the API exposes it, set *Tangency to face* (or *Curvature to
   face*) on shared edges; otherwise the seam is G0 (§2.1).
6. **Split Line to make the edge you need:** when a new patch must start part-way along an existing patch, Split
   Line that patch with a traced sketch first. The split creates the vertex and edge segment the new patch attaches
   to (DB9 10:57, 27:04–28:00 "using those two edges that we just split", 45:44, 54:19, 56:45, 59:35). The M5
   split-line code (§4.2.1) is **[verified]** for this on solid faces; on surface bodies it's untested.
7. **Trim Surface for openings:** trim with a traced sketch (standard trim, Remove selections) for lamps, glass,
   grille inlets and the spoiler (DB9 26:11, 28:53, 31:07, 39:37, 47:26; HUR 15:21, 25:39). Then **refill each
   opening with its own patch or body** (spoiler lip DB9 32:13; headlight lens HUR 26:35–29:52). This is also how
   §3.2 lens bodies and §3.1 grille pockets start.
8. **Only build a patch as far as its boundary is final** (DB9 24:35, the rear quarter stopped below door height
   until the door patch existed). A patch that overruns gets trimmed later, and that costs a feature and a seam.
9. **Completion (standard practice; the videos stop before it) [untested]:** knit all patches of the half body
   (`InsertSewRefSurface`), mirror the knit about the centre plane (§4.2.2, bodies at Mark 256), knit both halves
   with *Try to form solid*. If no solid forms, close the remaining gaps: underbody floor (planar surface or Fill
   Surface `InsertFillSurface2`), wheel-well tubs, glass patches. Fallback: Thicken panels (§2.2 step 7). Then
   §2.2 gaps and §6.1 integrity.

**Script helpers to add to the car's own `carlib.py` copy** (don't edit the M5 one for another car):
`sketch3d(name, splines, lines)` (3D sketch in model coordinates), `edge_near(body, p)` (the edge whose midpoint is
closest to car-frame point p, via `IBody2.GetEdges` and `IEdge.GetCurveParams3`/tessellation), `boundary(name,
dir1, dir2, tangent_edges=())`, `trim_by_sketch(name, sketch, keep_point)`, and `knit(name, bodies,
form_solid)`. Assert after each one (`GetTypeName2()`, body count, free edges), as `carlib.Car.split` does.

**Pitfalls (general SolidWorks behaviour, untested here):** Boundary Surface fails when its Direction-1 and
Direction-2 curves don't intersect or touch (build connector end points from the same table points); 5- or
6-sided regions twist (split them into 4-sided patches with a Split Line or an extra connector); very short
connectors make pinched corners (move the patch corner); a trace in only one view gives a planar curve (always use
two views).

#### 2.3.3 Patch type per region: Boundary, Loft or Fill [RB, untested]

A full coupe shell (RB#2–#12) is about 50 surface patches. The author picks the feature by the shape of the region:

| Region shape | Feature | Examples (reference build) | Settings seen |
| :--- | :--- | :--- | :--- |
| 4-sided, two clear directions | **Boundary Surface** (default) | hood (BS1, RB#2 10:34), door (BS11, RB#5 35:23), bumper side (BS13), deck (BS16–19), roof (BS28) | Dir1/Dir2 curves, edges or *Open Groups*; every tangency **None**; Merge tangent faces on |
| Long thin tapering strip, or a Boundary that errors | **Surface Loft** | sill band (Loft2, after "Error 3DSketch23", RB#5 8:48–9:40), sail/C-pillar (Loft6), A-pillar (Loft11, RB#8 16:56), window sill (Loft15) | profiles = short end curves, guides = long rails, *To Next Guide*, guide tangency None |
| Irregular, 3–n-sided leftover between finished patches | **Fill Surface** | front fender (Fill1, RB#3 28:30), rear quarter (RB#4 19:14), fender top (Fill3), headlamp wedge (Fill7), beltline (Fill9) | every edge **Contact**, *Optimize surface* on, *Fix up boundary* on, *Merge result* off, no constraint curves |

- **Fill boundaries come from neighbour edges.** Build a 3D sketch with **Convert Entities** of the finished
  patches' edges and curves (plus 3D splines or fixed points to close the loop), and use it as the Fill boundary.
  The Fill then shares those edges exactly (RB#3 26:10–27:50).
- Script form: copy the edge geometry by coordinates (`edge_near`, §2.3.2 script helpers) into a 3D-sketch spline.
  Alternatively, select the model edges directly with the Fill's boundary marks, which are to be confirmed.
- **Continuity:** like DB9/HUR, the author never sets Tangency or Curvature To Face. The seams are G0/Contact, and
  the smoothness comes from the curve network. If the API exposes *Tangent* or *Curvature* per Fill edge in 2018,
  try it on fender-to-hood seams and report the result. Otherwise report G0.
- **Pitfalls seen:**
  - Cancelled previews still use up feature numbers, so a gap in the numbering means nothing.
  - A Boundary Surface whose normal comes out reversed shades dark (BS15, RB#7 9:00). Check it, and flip it if
    needed before the knit.
  - Save a copy before a risky step (RB#6 21:42, "6 again").

#### 2.3.4 Detail solids on a curved body: Up To Surface + Surface Cut + Delete/Keep [RB, untested]

The author uses one pattern for every add-on solid that sits on or in a curved panel: exhaust tips (RB#10 33:28),
the DRL strip (RB#18 26:00), lamp bezels (RB#16 23:36) and badges/letters (RB#20 3:04–24:40).

1. Sketch the outline on a datum plane. Extrude it **Up To Surface** (the body knit) or oversize, with **Merge
   result off** and Feature scope = Selected bodies. It becomes a separate solid.
2. Make the cutting face:
   - an **Offset Surface** of the body face, at the wanted standoff (constant-height letters, flush bezels); or
   - a **planar sheet** (Surface-Extrude of a sketch line) for a flat-topped badge.
3. **Surface Cut** the solid with that face (Selected bodies only, Auto-select off).
4. **Delete/Keep Body** deletes the helper surface.
5. Fillet the visible edges (0.1–1.0 mm at 1:4.4) or chamfer them (0.5 × 45°).

Related tools the author uses:
- **Combine** Add, to join a mirror stalk and housing (RB#18), and Subtract (RB#15 23:48). Common is in §3.1.
- **Body-Move/Copy** with *Copy* on, to duplicate a part: the second exhaust tip at Translate Z 50 mm (RB#10 20:39),
  and Z −17 mm (RB#12 9:29).

#### 2.3.5 Knit, mirror and gap control [RB, untested]

- **The author's mirror** (RB#12 26:09, RB#14 14:57, RB#17 33:27): Mirror about the Right Plane (the centre
  plane), *Bodies to Mirror*, with **Merge solids off and Knit surfaces off**.
  - The halves stay separate bodies, and the end state is hundreds of bodies (141 surface + 88 solid in RB#20).
  - For our §6.1 water-tight goal, knit after mirroring instead: mirror, then Knit both halves with *Try to form
    solid* (§2.3.2 step 9), or tick *Knit surfaces* in the Mirror where the API offers it. Keep the separate-body
    approach only for add-on detail solids.
  - The 2018 call (`InsertMirrorFeature2`, bodies Mark 256) is **[verified]**. The knit flag is to be confirmed.
- **Knit Gap Control:** Surface-Knit17 needed *Gap Control* to close 0.005–0.02 mm gaps between patches, at a
  knitting tolerance of 0.027 mm (RB#18 34:51). Knits of hand-built patches often have such micro-gaps.
  - If a knit leaves free edges, retry it with gap control and a tolerance just above the largest reported gap.
  - Never use a tolerance near the panel-gap size.
  - API: the `InsertSewRefSurface` arguments for this are to be confirmed with sw_api_help.
- **Sliver repair** (RB#17 1:08–3:31): when two patches leave a sliver, trim the sliver region with a sketch tool,
  refill it with a Boundary Surface between the two open edges, and mirror it.

### 2.4 Region recipes (patch route) [untested via API]

Build order, taken from both walkthroughs: **wheel arches first** (fixed hard points; the sill, door, quarter and
fender patches attach to their edges), then side/sill/door, rear quarter, rear face and lamp trims, spoiler and
rear deck, roof, nose, hood, fender over the wheel, and lamp openings and lenses. Build one side (+H); mirror at
completion.

#### 2.4.1 Wheel-arch flares (DB9 3:28–9:00; HUR 2:25–12:04)

1. Outer arch curve: a front-view (or rear-view) spline of the flare silhouette, with an end tangent set, plus the
   side-view arch arc → 3D curve (DB9 curve 1, 4:49–5:52; HUR 2:39–3:51).
2. Inner arch curve: the same method through the inner wheel-arc vertices (DB9 curve 2, 5:52–6:22).
3. Two connectors joining the bottom ends of the outer and inner curves, front and rear (DB9 curves 3/4, 6:38–6:53).
4. Boundary Surface from the four curves, Merge tangent faces on (DB9 6:55–7:26).
5. Rear arch: the same four-curve recipe (DB9 curves 5–8, 7:32–9:00). The Huracán rear arch traces a back-view
   profile meeting at the top, a spline curving to the back and a construction line at the bottom, and builds the
   arch in two halves (HUR 6:57–8:57).
6. Then the §3.6 rolled lip and liner work on these patch edges.

#### 2.4.2 Side panel, sill and door (DB9 9:11–20:47, chapter 13:08; HUR 17:31–23:03)

1. Upper side curve: plan-view outline + side-view sketch → 3D curve (DB9 curve 10, 9:14–10:41). Split Line the
   surface along the matching side-view line (10:57).
2. "The line above" made the same way (DB9 curve 11, 11:20).
3. Side panel behind the door: Boundary Surface from a side-plane sketch, the two curves below it, and an edge of
   the neighbouring patch (DB9 11:46–13:09).
4. Sill / lower door: a side sketch with the door's lower 3D curve (curve 12), the sill outline "connecting the wheel
   wells", the bottom-of-body line, and a curve from two sketches (curve 14). Boundary Surface from curves 14, 12,
   the bottom curve and **the two wheel-arch patch edges** (DB9 13:34–16:34).
5. Door: top-of-door curves from the top and side views (curves 17/18), the door's downward profile spline, a Split
   Line along the door, the hinge-side curve (15). Boundary Surface with Direction 2 = door width (curves 15/16),
   Direction 1 = height/depth edges (DB9 16:47–20:34). The door's patch edges are the shut-lines (§2.2).
6. Huracán side panel over the wheel: a 3D sketch point as the end point, curves "connecting the dots" to it,
   reference-point connectors, a two-direction Boundary Surface (HUR 17:40–22:45).

#### 2.4.3 Rear quarter and rear face (DB9 21:03–28:27)

1. Quarter profile: side profile + top trace → 3D curve (curve 19). Back-view spline for the shape. An offset plane
   **over the rear wheel** carries a section that gives the quarter its slant (DB9 21:13–23:14).
2. Boundary Surface: Direction 1 = an existing patch edge, the far-side sketch and curve 20; Direction 2 = curve 19
   and the bottom edges. Stop below door height (DB9 23:49–26:04).
3. Tail-lamp opening: Trim Surface with a sketch traced around the lamps (DB9 26:11–26:44). The lens goes back in as
   its own body (§3.2).
4. Panel above the licence plate: Split Line from a sketch, then a Boundary Surface from **the two split edges** and
   a closing sketch (DB9 27:04–28:00). A recessed plate area like the M5 boot face is built this way: a set-back
   patch between split edges, which a loft can't do.

#### 2.4.4 Rear deck, spoiler and fuel-cap panel (DB9 28:47–41:25)

See §3.5 for the spoiler steps. The upper rear panel where the fuel cap sits is a Boundary Surface with the top and
bottom curves in Direction 1 and 3D-sketch splines in Direction 2 for the outward curvature (DB9 34:13–38:41). The
cap itself isn't shown in the video: cut it per §2.2 (real gap, flange, roll).

#### 2.4.5 Roof (DB9 41:44–44:12)

Two roof curves from two-view sketches, plus a 3D sketch spline from one vertex to another for the crown "3D
effect". Boundary Surface with the 3D-sketch splines as the cross curves and the surrounding patch edges
(windshield header, rails, rear glass) as the boundary. The video doesn't name the edges; take them from the DLO
and glass traces (§3.3).

#### 2.4.6 Nose, hood and front fender (DB9 44:38–60:33; HUR 12:18–17:18)

1. Nose: a front-view spline with points removed until it follows the line, a top-view curve to a vertex, a Split
   Line there, a top curve, then a Boundary Surface from the two curves and the edges. A centre sketch at the front
   middle (DB9 44:38–47:01).
2. Huracán front: a side-view spline for the hood's front arc + a top-plane sketch from the outer hood to the front
   → curve 12. Reference-point curves to the front vertex and to a point on the next sketch. Boundary Surface:
   Direction 1 = the outer curve, Direction 2 = the reference-point curves (HUR 12:27–15:01).
3. Grille / inlet opening: trace the opening on the hood/nose (the blueprint's dashed line), make the 3D curve,
   Trim (DB9 47:26–49:39). Then §3.1.
4. Hood: offset planes from the front (DB9 used 380 mm). Section sketches on them, "line one, spline two, spline
   three", each ending at the boundary edge, as Direction 2; the cowl line "below the windshield" and the front as
   Direction 1. Then a centreline sketch down the middle of the hood (DB9 49:47–53:52). Model the hood to the
   centreline so the mirror seam lies on it.
5. Windshield cut: plan-plane splines from the centre to the edge, Trim Surface, Remove selections (HUR 15:21–16:14).
6. Front trunk / hood lid outline: Split Line on the plan plane from the edge to the curve (HUR 16:30–17:18), then
   a real gap per §2.2.
7. Fender over the wheel, in strips: a Split Line above the wheel centre; a plane at the wheel centre with a
   section spline; a Boundary Surface from an edge + curve one way and the section + an edge the other; repeat with
   the next split, plane and spline (DB9 planes 6, 7, 8: 54:19–60:33). Each strip is a 4-sided patch between two
   stations.
8. **Hood with vent recess [RB, untested]** (RB#2 0:15–14:44):
   1. Build four curves: side edge, front edge, centreline and cowl edge.
      - The centreline is a straight Top line plus a Right crown spline.
      - The cowl spline is Horizontal at the centreline.
   2. Boundary-Surface: Dir1 = cowl + front edge, Dir2 = centreline + side edge, all None.
   3. Make the vent opening: a closed leaf-shaped Top sketch, then Trim (Standard, remove inside).
   4. Draw one 3D spline from tip to tip, dipped below the hood, as the recess spine.
   5. Boundary-Surface the recess from the hole edges and that spine.
   6. Knit, then fillet the lip.
   - The second vent comes from the mirror (RB#15 25:42).

#### 2.4.7 Wheel-arch lip band (alternative to §2.4.1) [RB, untested]

RB#3 0:19–6:48:
1. Extrude a side sheet at the arch:
   - front: a straight Top-plane line at the outermost fender line, extruded vertically;
   - rear: a Back-plane spline following the quarter section, extruded along the car.
2. On the side plane, sketch a closed **arch band**: the arch arc (rear R 93.18 at 1:4.4) plus tangent splines,
   inner and outer, **12 mm** wide (about 50 mm at 1:1).
3. Trim the sheet with the band (Standard, Remove selections on the outside). This leaves a flat lip ring.
4. The fender, sill and quarter patches (Fill/Boundary) then attach to the band's outer edge.
5. The inner arch liner is a Ruled Surface inward from the lip edge, plus 3D-sketch end lines, a Fill (Contact) and
   a knit (RB#18 39:22–41:34). That is the §3.6 liner.

Use this when the car's arch has a distinct flat lip ring. For a flared arch, use the §2.4.1 four-curve flare.

#### 2.4.8 Greenhouse strips (A-pillar, sail, sill, window sill) [RB, untested]

RB#5, #8:
- Long thin strips are **Surface Lofts** with the long rails as guides and the short end curves as profiles:
  - the A-pillar along the windshield (Loft11), and the sail/C-pillar from the B-pillar to the deck (Loft6);
  - the sill band between the arches (Loft2), and the window-sill strip (Loft15).
- The roof is one Boundary Surface (BS28) between the header, the rails and the rear strip.
- Window openings are trimmed out (RB#9 17:33), not surfaced over. The glass goes in later as its own bodies
  (§3.3).

### 2.5 Reference build order (22 episodes) and how it maps to this skill [RB]

| RB episode(s) | Content | Skill stage / section |
| :--- | :--- | :--- |
| #1 | Blueprint pictures, Back Plane, Image folder | 1 / §1.1 step 6 |
| #2 | Hood half + vent recess | 3 / §2.4.6 step 8 |
| #3–#4 | Arch lip bands, front fender Fill, rear quarter Fill | 3 / §2.4.7, §2.3.3 |
| #5–#6 | Sill (Loft), door, fender-vent strip, fender top, headlamp corner, bumper side, beltline | 3 / §2.3.3, §2.4.2 |
| #7–#8 | Rear quarter corner, deck, C-pillar, sail, A-pillar, roof, window sill | 3 / §2.4.3–2.4.5, §2.4.8 |
| #9 | Window openings, Split Lines, wing start | 3, 5 / §3.3 |
| #10–#11 | Rear bumper, twin exhaust tips, rear patches | 6 / §3.5 |
| #12 | Front bumper and nose, then **mirror** | 3 / §2.3.5 |
| #13 | Diffuser return (Ruled), exhaust shroud (Thicken), diffuser mesh | 5, 6 / §3.1, §3.5 |
| #14 | Round tail lamps (loft rings, offset/fill steps, domes, thicken lenses) | 5 / §3.2 |
| #15 | Front grille mesh, hood second vent, Combine Subtract | 5 / §3.1 |
| #16 | Headlamps (Ruled Sweep housing, projector tubes, dome lenses) | 5 / §3.2 |
| #17 | Shut-line split bands, door handle slot, fender strake, sliver repair | 4 / §2.2 step 8, §2.3.5 |
| #18 | Side mirrors (solid), lower intakes + DRL, hood-scoop vents, inner arch liners | 5, 6 / §3.1, §3.2, §3.4, §2.4.7 |
| #19 | Rear wing, thickened parts, small fillets | 6 / §3.5 |
| #20 | Badges and raised/engraved lettering | 6 / §2.3.4, §3.4 |
| #21 | Wheel, tyre, brake disc, caliper (separate parts) | 5, 6 / §3.6 |
| #22 | Assembly: car + wheels by mates + Mirror Components | 7 / §3.6.1 |

Differences from our order:
- The author starts with the hood, not the arches. Both work, as long as every patch attaches to final edges.
- He mirrors before the detail work and never knits the whole body.
- His shut lines are cosmetic (§2.2 step 8), and he works at about 1:4.4.
- We keep: arches as the hard points, real gaps, a knitted solid at 1:1.

## 3. Feature-by-feature detailing

### 3.1 Front fascia, grilles & air intakes

- **Kidney / front grille:**
  - An outer bezel trim (chrome or gloss black).
  - Real 3D pass-through pockets cut into the fascia, with a dark backing wall behind (no see-through to the void).
  - Individual 3D vertical slats in an array, and honeycomb mesh grids (1.5 mm strand thickness).
- **Air curtains & lower vents:** ducts that curve inward into the front wheel well, not blank flat face cuts.
- **Opening outline (patch route) [untested]:** trace the inlet outline on the nose/hood (follow the blueprint's
  dashed line), turn it into a 3D curve and Trim the surface with it (DB9 47:26–49:39). Close the opening with a
  recessed backing patch or surface (offset 30–60 mm inward, Offset Surface `InsertOffsetSurface` or a Boundary
  Surface from the trimmed edge to a set-back curve), so the pocket has real depth and no see-through. In the loft
  route, use pocket cuts **[verified]** (M5 kidneys and intakes).

- **Vents and scoops in a panel [RB, untested]:**
  1. Trim the opening with a sketch (Standard, Remove).
  2. Walls = **Ruled Surface, Normal to Surface**, off the opening edges, downward/inward.
  3. Floor = Fill Surface (Contact).
  4. Knit the floor, the walls and the panel.
  5. Face fillet about 0.5–1 mm at 1:4.4 on the lip.
  6. Mirror.
  - Examples: hood-scoop vents (RB#18 36:40–38:54); the hood recess vent (§2.4.6 step 8).
- **Lower intakes [RB, untested]** (RB#18 20:09–25:21):
  1. Trim the opening (sketch corners R5, mirrored).
  2. Walls = **Ruled Surface, Sweep type, 3–5 mm, direction = Front Plane**, so they run straight back along the
     car.
  3. Close the back with a Loft/Fill (Contact, Optimize).
  4. Knit with Merge entities, then fillet the pocket edges.
  - Add our backing wall or mesh behind it so there's no see-through.
- **Diffuser opening return [RB, untested]:** **Ruled Surface, Normal to Surface, 18 mm** (1:4.4), with *Trim and
  knit* + *Connecting surface* on, over the six chained opening edges. That makes the whole return wall in one
  feature (RB#13 10:27).
- **Mesh grilles and diffuser lattice [RB, untested]** (RB#13 24:23–28:30, RB#15):
  1. Model two crossed sets of bars as solid extrudes, patterned (use *Instances to Skip* to clear gaps).
  2. **Combine, Common** with an envelope solid of the opening, which clips the lattice to the opening outline.
  3. **Surface Cut** with an Offset Surface of the bumper face, which clips the lattice to the curved contour.
  4. Delete/Keep Body deletes the tools.
  - This gives real bars with depth, as §0.1 requires. Hex mesh is the same idea with a hex cell pattern.
- **Fender strake / crease insert [RB, untested]** (RB#17 29:50–33:38): split the two strake lines, then a
  Boundary Surface between the split edges, a Surface Loft to close the pointed end, a knit, and a mirror.

### 3.2 Headlight & taillight optical clusters

Layer stack, outside to inside: outer lens (clear or tinted) → rubber surround seal → stepped bezel (matte black
or carbon) → DRL light guide (frosted acrylic) → LED projector (solid sphere) → reflector bowl (parabolic chrome).

- **Front headlamps:**
  1. **Recessed housing pocket:** 1.5–4.0 mm deep, cut into the fender or bumper behind the panel edge
     (Cut-Extrude or Surface Trim).
  2. **Outer lens:** an independent surface body matching the body envelope, thickened 2.0–2.5 mm inward,
     transparent polycarbonate, fitted flush to the panel lines.
     Expert method (HUR 26:35–29:52) **[untested]**: trim the lamp opening out of the body patch (§2.3.2 step 7),
     then build the lens as its own Boundary Surface. Its curves: a 3D curve from the side-view spline of the lamp
     outline + the front-view line (sketches 33/34), a 3D sketch with vertices on the lamp corners, a curve through
     reference points between those vertices, and the opening's own edge. Thicken it inward (`FeatureBossThicken`).
     Built from the opening edge, the lens is automatically flush with the body. Loft-route fallback **[verified]**: M5
     `lamp_unit` intersects a copy of the body with the extruded lamp outline, then subtracts that chunk moved 4 mm
     inward, leaving a thin lens shell as its own transparent body, with the black pocket behind it.
  3. **Internal bezels:** tiered step housings with textured matte black and carbon areas.
  4. **Projector optics:** solid spherical projector lenses, with chrome reflector bowls behind them (a revolved
     parabola, y = ax²) and internal LED channels.
  5. **DRL light guides:** swept acrylic tubes along the upper housing edge, with internal micro-grooves (a linear
     pattern of swept cuts).
- **Rear taillights:** multi-piece assembly with L-shaped or geometric LED light guides, red-tinted outer lenses,
  smoked accent housings and clear reverse-light inserts.
  Opening: Trim Surface the rear patch with a sketch traced around the lamps (DB9 26:11–26:44; HUR 25:39–26:24),
  then the lens patch as for the headlamps. Where the boot shut-line crosses the lamp, split the lens with it
  (M5 v2.2 **[verified]**).
- **Build lamp internals relative to the LENS, never clip them to the shell after the cavity is cut [verified,
  Ultra BMW].** The shell's front face becomes the cavity's back wall, so clipped internals end up ~12 mm inside
  the body (the M5 DRL guides showed only as a reversed hook). Rebuild: each guide = its front-view prism ∩ the lens
  moved 8–12 mm back. Check every lamp in a close-up **with the lens hidden**.
- **The lamp outline must include the part that wraps onto the nose / tail.** The side-view outline missed the
  headlamp's inner end (covered by body); check the inner end in a front 3/4 close-up.
- **Mirror the cavity too.** The right lamps had lens + internals mirrored but the cavity cut only on the left.
  After any left-only stage, ray-check the right side (glass seats, lamp cavities, trims) at the mirrored H.
- Lesson **[verified]**: give the lens a colour distinct from the body paint. On the M5, a red tail lens that
  matched the red paint made the lamp vanish, and only the screenshot check caught it.
- Note: lens internals only show when the lens appearance is transparent. With opaque painted glass, model them
  anyway (1:1 maximum detail), but the lens must then be transparent for the detail to be visible.

- **Lamp recipes [RB, untested]:**
  - **Headlamp housing wall** (RB#16 8:58–10:38): **Ruled Surface, Sweep type, 10 mm**, on the chained edges of the
    lamp opening (16 edges), then Knit with *Merge entities* + *Gap Control*.
  - **Projector tubes** (RB#16 21:09):
    1. A Boss-Extrude cylinder with chamfers and fillets.
    2. The lens is a **Dome, Elliptical, 3 mm** (1:4.4) on the tube's end face. That is a quick, real lens solid
       for our projector-sphere item.
  - **Round tail lamps** (RB#14 20:59–29:27):
    1. Cut the lamp holes (Cut-Extrude + Surface Cut).
    2. Reflector rings inside the tube are Surface Lofts.
    3. Step the inner rings down with Offset Surface + Fill pairs (Contact).
    4. LED/lens bulbs are **Domes** (4 mm and 1 mm) on faces.
    5. Lens shells are Thicken.
    6. Mirror.
  - **DRL strip in a bumper pocket** (RB#18 26:00–30:20):
    1. A slot sketch → Boss-Extrude Up To Surface (Merge off) → Surface Cut by an offset of the pocket face → delete
       the tool (§2.3.4).
    2. Offset the slot face's outline 3 mm and Cut-Extrude 2 mm From Face for the lens cavity.
    3. LED dot bosses.
    4. The lens is a Fill over the cavity rim, then Thicken.
  - The author only colours the lens faces. Keep our rule: lenses are separate transparent bodies in a colour
    distinct from the paint (M5 lesson **[verified]**).

### 3.3 Windshield, windows, sunroof & carbon roof

- **Glass panels:** offset 1.5 mm inward from the outer bodywork.
- **Openings (patch route) [untested]:** trim the windshield opening out of the cowl/hood patch with plan-view
  splines from the centreline to the edge (HUR 15:21–16:14, Trim Surface, Remove selections). The roof is its own
  Boundary Surface between the header, rails and rear-glass edges, with a 3D-sketch crown spline as the cross curve
  (DB9 41:44–44:12, §2.4.5). Build the glass as separate patches from the same opening edges, then offset them
  1.5 mm inward (`InsertOffsetSurface`).
- **Frits & seals:** a black ceramic frit band 15–20 mm wide around the windshield and rear glass. Raised rubber
  trim along the beltlines and roof rails.
- **Sunroof / panoramic roof:**
  - A roof opening with a 1.2 mm perimeter gap.
  - The glass panel, a rubber weatherstrip surround, and an internal shade track recessed 2 mm into the roof.

### 3.4 Side mirrors, handles & badging

- **Side mirrors:** multi-piece: lower stalk, body-colour top cap, aero winglet trim, matte black base plate, and
  a 0.8 mm mirror-glass insert.
- **Door handles:** flush or recessed pull-type 3D handles, with finger pockets cut into the door skin.
- **Emblems & badging:** raised 3D OEM-style logos built from multi-tier extruded rings, a centre badge face and
  metallic lettering embossed 0.5 mm.

- **Side mirror, solid [RB, untested]** (RB#18 0:36–19:19):
  1. Stalk:
     - Put a Split Line circle (Ø13 at 1:4.4) on the door top, and a smaller circle (Ø10) on an offset plane at the
       housing bottom.
     - Add 3D-sketch spline guides between them.
     - **Boundary Boss/Base (solid)**: Dir1 = the two circles, Dir2 = the guides. A Loft failed there first.
  2. Housing = **the intersection of two views**:
     - Boss-Extrude the front-view outline through (Blind 536, Selected bodies).
     - Cut-Extrude the plan-view outline from it.
     - Cut the side profile.
  3. Glass recess: a cut, then **Fillet 0.5 mm** and **1.0 mm** on the housing edges.
  4. **Combine Add** joins the stalk and the housing. Mirror the bodies.
  5. Add our multi-piece split (cap, base, 0.8 mm glass insert) on top of this.
- **Door handle:** the reference build's handle is a slot in the shut-line split sketch (RB#17 13:06). Build our real pull
  pocket (finger recess cut, handle body) on that outline.
- **Badges and lettering [RB, untested]** (RB#20), the §2.3.4 method:
  - **Ring emblem:** circle + 2 mm offset ring → Up To Surface boss, Merge off → Surface Cut by a planar sheet →
    Fillet 1 mm, Chamfer 0.5 × 45°.
  - **Engraved word:** Sketch Text on a construction line on the bar face → Cut-Extrude.
  - **Raised letters:** Sketch Text (Engravers MT 24 pt, two construction lines 6.2 mm apart) → Up To Surface boss
    → **Surface Cut by an Offset Surface of the body face**, for a constant letter height → Fillet 0.1 mm.
  - Font choice is a dialog setting. In the API, set the text format (`InsertSketchText`, confirm with
    sw_api_help).

### 3.5 Aerodynamics, spoiler, diffuser & exhaust

- **Trunk lip / spoiler:** a separate body with a 0.8 mm gap channel, or a flange blended into the trunk lid.
  Expert sequence for a lip blended into the deck (DB9 28:47–41:25) **[untested]**:
  1. Trim the rear deck with a sketch where the spoiler starts (sketch 52).
  2. Spoiler top: a side-view spline + a top-view curve "following the top spoiler direction"; Boundary Surface
     "front to back, side to side" from those edges.
  3. Trim again (sketch 56); upper-lip curve from a side spline + a top curve.
  4. Lip patch: Boundary Surface with a side sketch and curve 21 at the bottom, and a 3D sketch through vertices of
     the lip curve as Direction 2.
  5. Spoiler end: Trim (sketch 66), a curve through two picked points, Boundary Surface from two edges and that curve.
  For a separate spoiler body, build the same patches as their own body and keep the 0.8 mm gap channel.
- **Rear diffuser:** a functional lower valence with vertical splitter fins (2–3° draft) and a honeycomb centre
  insert. Cut pass-through openings with surround trim bezels for the exhaust.
- **Exhaust:** quad double-walled stainless or carbon-sleeved tips, hollow, passing through the diffuser openings
  with clearance and extending 10–15 mm past the diffuser plane, with inner perforation holes.

- **Exhaust and wing [RB, untested]:**
  - **Exhaust tips** (RB#10):
    1. Boss-Extrude the tip with chamfers and multi-radius fillets.
    2. Make the second tip with **Body-Move/Copy, Translate 50 mm, Copy on**.
    3. **Surface Cut** with an Offset Surface of the bumper so the tips end on its contour, then Delete/Keep the
       tool.
    - Keep our hollow, double-walled rule: shell the tips, or Cut-Extrude their bore.
  - **Exhaust shroud:** Thicken the surrounding surface 10 mm, Merge result (RB#13 18:39).
  - **Rear wing** (RB#19, details not read): sketches on offset planes Plane2/3, a solid Loft, Delete Face, a
    0 mm Offset Surface (face copy), Thicken 3 mm, small fillets (0.2–0.5 mm), Mirror. The §3.5 DB9 lip sequence
    stays the main recipe for a lip spoiler.

### 3.6 Wheel arches, wheels, tyres & brakes

- **Rolled arch lips:** a curve along the wheel opening, then a Swept or Ruled Surface 5–8 mm inward, a 3 mm
  transition fillet to the fender, and a dark molded plastic fender liner inside the arch to block the view into
  the empty body.
  - **Arch flare first (patch route) [untested]:** the flare is a 4-sided Boundary Surface between the outer
    arch 3D curve, the inner arch curve and two end connectors (§2.4.1; DB9 3:28–9:00, HUR 2:25–12:04). The lip
    hangs off the inner-curve edge, and the liner tub follows the same edge.
  - Loft route **[verified]**: circle arch cuts (r 390 on the M5), an R6 fillet on the arch edges, and the cut faces
    painted black as liners. It gives a lip, but not the flared arch profile.
- **Tyre tread:**
  - A revolved spline tyre body (sized to the spec, for example 275/35 R20 ≈ 700 mm outer diameter).
  - Real longitudinal water channels, 3.0–4.5 mm deep.
  - Circular Pattern for the lateral tread blocks, sipes and shoulder grooves around the full 360°.
- **Sidewall branding:** arc-aligned text and logo sketches on a plane tangent to the sidewall, then Wrap
  (`Insert > Features > Wrap`), Emboss 0.5 mm, for the size text (for example `275/35 ZR20`) and the radial
  specification **[untested via API]**. Fallback: extruded text on a flat sidewall band.
- **Rims & lug nuts:**
  - A deep concave multi-spoke face, with 0.5 mm fillets on the spoke edges.
  - 5 hexagonal lug nuts (M14 size) set into counterbored holes.
  - A separate centre cap disk with an embossed emblem.
  - A 3 mm valve stem body sticking out of the inner barrel.
- **Brakes:** ventilated, cross-drilled rotors inside the wheel barrel, with multi-piston calipers carrying
  embossed branding, and 3–5 mm clearance to the rim.

- **Wheel, tyre and brake parts [RB, untested]** (RB#21; dimensions at 1:4.4). Build each as its own part.
  - **Rim** (0:32–2:56): an open polyline half-section (width 80, lip R66, bead seats, drop well) → Offset Entities
    with Cap ends for the wall → Revolve 360°.
  - **Spokes** (3:16–10:51):
    1. Y-spokes sketched on the face (branch angle 63°) + a sketch circular pattern → Boss-Extrude in both
       directions (15 mm) as oversize blades.
    2. **Cut-Revolve** of a 3-point-arc profile dishes the spoke face, giving the concave wheel face.
    3. **Cut-Revolve** of the rim's converted outer lines trims the blades to the barrel.
  - **Tyre** (11:11–14:41): a mirrored half profile (OD 166, width 80, sidewall R52, shoulder R5) → **Revolve-Thin**
    as a separate body.
  - **Tread** (15:01–26:24):
    1. A 5 × 12 block, Cut-Extrude *From* the tread face (Blind).
    2. **CirPattern** around the axis, then an **LPattern of that CirPattern** across the width (3 rows).
    3. 0.8 mm angled sipes, Cut 1 mm From Face, CirPattern × 40.
    - This meets our 360° tread item. Add the 3–4.5 mm water channels at 1:1.
  - **Brake disc** (26:36–35:12): a ring Boss-Extrude, vanes Up To Surface + CirPattern × 50, Chamfer 0.5,
    cross-drill hole arcs in a CirPattern, a Cut-Revolve groove, and the hat.
  - **Caliper:** extrude + auto-fillet corners + Mirror (OCR only).
  - **Lug nuts and valve stem:** none seen. Keep the items above.

#### 3.6.1 Assembly of car and wheels [RB, untested]

RB#21 35:12 onward, #22 0:15–7:34 (recorded in SW 2025):
1. Begin an assembly and insert the car part. Mate its Front/Top/Right planes Coincident to the assembly planes.
2. Insert the wheel, disc and caliper parts.
   - Place the wheel with **Distance mates** from its planes to the car planes (axle station, ground height, track).
   - Place disc and caliper with Concentric, Coincident and Width mates.
3. Make the other side with **Mirror Components** about the centre plane.

- API: `AddComponent5` and `AddMate5` (the MCP `sw_insert_component` / `sw_add_mate` tools). Mirror Components:
  confirm with sw_api_help.
- Keep each part's 1:1 master separate. Export STEP from the assembly.
- **[verified, Ultra BMW] `AddComponent5` places a part by its BOX CENTRE, not its origin.** Car-frame parts (body,
  interior, chassis) landed 334 mm rearward and 130 mm high ("parts peeping out": visors through the roof, B-pillar
  trims behind the pillar). Set each car-frame component's `Transform2` to the identity (MathUtility
  `CreateTransform([1,0,0, 0,1,0, 0,0,1, 0,0,0, 1, 0,0,0])`) and Fix it; wheels/brakes then follow by mates.
- Mirrored-side wheels: insert the same part again and mate it rotated 180° about the car X axis (the calliper stays
  behind the axle). Mirror Bodies / mirrored parts do NOT copy colours: re-colour the right twins.

#### 3.6.2 Interior and cabin round [verified, Ultra BMW 2026-11-11]
- **Work on copies** of the final body (`cad/interior/`), never on the delivered exterior.
- Hollow the cabin with a lofted tool (~20 stations of ray-sampled outer sections inset by the wall thickness) minus
  floor, bulkhead and wheel-well blocks. Then open the glass: windscreen / back glass by thickening the INNER glass
  face 150–160 mm into the cabin and subtracting it (straight X prisms cut the cowl and boot deck); side glass by an
  H prism of the face's exact loop outline (Thicken fails on those faces). Ray-check every corner afterwards: a
  separate wall face behind the windscreen's right corner was missed by the first cut.
- Paint every newly exposed inner face of the shell dark (the red A-pillar inner face showed through the screen),
  but a ray scan for "inner" faces also catches exterior faces: verify with **outward-normal rays** and re-paint
  wrongly darkened exterior faces. After such a repaint, re-export and check the material groups (§5.1 step 3):
  on the M5i 518 faces had lost their paint and the carbon roof skin carried the dark appearance.
- Interior parts in the car frame: seats (11-station lofts with bolsters), dash (9-station loft), screens, console,
  steering wheel (tilted ~24°), pedals, door cards, belts, visors, mirror, parcel shelf; chassis part with hubs,
  knuckles, shafts, arms, dampers/springs, diffs, gearbox, props. Keep visors and handles clear of the pillars and
  side glass (they showed as floating bars in the windows).

## 4. SolidWorks 2018 API scripting protocol

### 4.1 Execution standard

The working pattern **[verified]** (the M5 v2 build):

```python
# inside sw_run_python
exec(open(r"C:\Users\Giridharan\Documents\CAD-3D\projects\<car>\v2\build_<car>.py").read(), dict(globals()))
```

- The build appends progress to `build_log.txt`. The tool call returns at the 180 s busy limit, but the build
  keeps running, so poll the log (Monitor or a background wait) until `DONE`.
- **Dev mode:** set `CAR_DEV=True` and `CAR_ONLY={"stage", ...}` in the globals to run only those stages on the
  already-open part. Use `CAR_STOP_AFTER` to end a full build early. Prefer dev mode while testing new stages.
- **Memory:** each full build adds about 4 GB to SLDWORKS. Restart SolidWorks before another full build, or a
  "critically low on memory" dialog blocks every tool.
- Repaint separately (`repaint.py`) after geometry changes. Screenshots and views come from `view.py` /
  `renders.py` or `sw_screenshot_views`.

### 4.2 Critical scripting rules

1. **Split lines** **[verified]** (`carlib.Car.split`): select the sketch at Mark 4 and the target faces at Mark 1,
   call `InsertSplitLineProject(False, False)`, then check that the last feature's `GetTypeName2()` is `PLine`.
2. **Multi-body mirror** **[verified]** (`build_m5.mirror_left_to_right`): bodies at Mark 256, the mirror plane at
   Mark 2, then `InsertMirrorFeature2(True, False, False, False, 0)`.
3. **Face selection & ray painting** **[verified]**:
   - `IFace2.GetBox` can return loose, untrimmed boxes. For tight bounds, use the tessellation vertices
     (`GetTessTriangles`), or keep generous filter margins.
   - `SelectByRay`, then reject hits whose body isn't the target (`carlib.Car.ray_face`), so paint doesn't bleed
     onto neighbouring bodies.
4. **Scale copy** **[untested]**: pre-select all solid and surface bodies before `InsertScale`. The selection
   mark it needs wasn't recorded; probe it with `secret - 3d cad car/_work/exp_scale.py`. Factor:
   `S_scale = 300.0 mm / overall union length (mm)`.
5. **Sketch errors** **[verified]**: if drawing raises inside a sketch, exit the sketch before re-raising
   (`carlib.Car.sketch` try/except). Otherwise the next stage's `InsertSketch` closes it instead of opening its own.
   Sketch contours must not touch or overlap (shared centre points and overlapping quads failed on the M5).
6. **API traps found on this PC [verified, Ultra BMW; SolidWorks 2025 rev 33.1.1 behind the 2018 type library]:**
   - **Combine ADD needs every body at Mark 2** (like INTERSECT). With the main body at Mark 1 (the SUBTRACT
     convention) `InsertCombineFeature(ADD)` returns None and nothing merges: every ADD in one build silently failed.
   - **Knit / Thicken / Ruled Surface can return a non-None object without creating a feature.** Knit and Thicken
     need Mark 1 on the surface *feature* (selecting the body does nothing). Always compare `GetFeatureCount()`
     before and after every feature call.
   - **Body names don't survive:** a fillet, cut or combine renames its result body after the feature, and
     `IBody2.Name =` on such a body does not persist. Track the main body by role (largest solid / a stored
     reference refreshed after each feature), never by a name collected earlier. Move/Copy Body renames bodies to
     `Body-Move/CopyN[k]`.
   - **`InsertMoveCopyBody2` rotation names are wrong:** RotAngleX turns about SW Z, RotAngleY about SW Y, RotAngleZ
     about SW X. Test a rotation sign on a probe bar first.
   - A cut that misses the model returns None (not an empty feature): allow that only on purpose.
   - **A combine drops the body-level colour/appearance**: re-apply the shell paint after every combine.
   - **Appearances:** `IRenderMaterial` has no RemoveEntity (use RemoveAllEntities and re-add). Changing an applied
     appearance's Transparency in place turns glass opaque black: create a new appearance instead. Keep ONE paint
     appearance on the whole shell (a reflective-vs-plain red mix shows as a pale patch in dead-on views).
   - Sketch text on a side plane runs along car Z with up = −X; `ITextFormat` has no line angle. Turn the extruded
     letters; for the other side copy them 180° about a vertical axis (a mirror copy reads backwards).
   - Print-capture SaveAs frames a different area than the window; use window screenshots for close-ups.
   - A COM call can't be cancelled: never launch one fillet/feature over hundreds of edges in one call.
7. **Edge picking for patches** **[untested]**: select neighbour-patch edges by geometry, never by generated
   names (they change on rebuild). Walk `IBody2.GetEdges`, compare each edge's end points or midpoint (car frame)
   with the expected point within 0.5 mm, and select it with `IEntity.Select4` at the required mark
   (`carlib.Car.sel_ent`). Assert exactly one match.

### 4.3 Surfacing API map (SolidWorks 2018)

The UI features the experts use (§2.3), with the likely 2018 API call. Everything except the rows marked
**[verified]** is **[untested]**: before first use, run `sw_api_help` on the name, test it in a dev-mode probe
(§2.3.1), and record the working signature and selection marks in the car's `NOTES.md`. Marks given as "probably"
follow the loft convention (profiles Mark 1, guides Mark 2) and must be confirmed.

| UI feature (menu) | Likely API call | Selection / notes | Status | Fallback |
| :--- | :--- | :--- | :--- | :--- |
| Sketch Picture | `SketchManager.InsertSketchPicture2` | in an open sketch; `SetOrigin`/`SetSize`/`SetTransparency` | **[verified]** | `overlay.py` |
| Offset ref plane | `FeatureManager.InsertRefPlane` | base plane selected; distance flag | **[verified]** | – |
| Through-point spline (2D) | `SketchManager.CreateSpline2` | sketch coordinates via `carlib.to_sk` | **[verified]** | – |
| 3D sketch + spline | `SketchManager.Insert3DSketch(True)`, then `CreateSpline2` / `CreateLine` | model coordinates (m), not sketch coordinates | [untested] | – |
| Spline end tangent (Tangent Driving) | `ISketchSpline.GetSplineHandles` → `ISplineHandle.TangentDriving` (API call to confirm with sw_api_help) | – | [untested] | an extra near-end point that sets the direction |
| Simplify spline / remove points | API call to confirm with sw_api_help | – | [untested] | fewer table points (the M5 way) |
| Projected Curve, sketch on sketch (Insert > Curve > Projected) | `IModelDoc2.InsertProjectedSketch2` or `CreateFeatureData` for a projection curve (API call to confirm with sw_api_help) | both sketches selected | [untested] | 3D sketch spline through the combined trace points (§2.3.2 step 2) |
| Curve Through Reference Points | API call to confirm with sw_api_help | vertices selected in order | [untested] | 3D sketch line/spline between the vertex coordinates |
| Curve Through XYZ Points | `IModelDoc2.InsertCurveFileBegin` / `InsertCurveFilePoint` / `InsertCurveFileEnd` (to confirm) | – | [untested] | 3D sketch spline |
| Composite Curve | `IModelDoc2.InsertCompositeCurve` | edges/curves selected | [untested] | one 3D sketch spline |
| Boundary Surface | `FeatureManager.InsertBoundarySurface` or `CreateFeatureData(swFmBoundarySurface)` + `IBoundarySurfaceFeatureData` (API call to confirm with sw_api_help) | Direction 1 curves probably Mark 1, Direction 2 probably Mark 2; options: Merge tangent faces, per-curve tangency type | [untested] | surface loft (`InsertLoftRefSurface2`, to confirm) with guide curves; else the §2.1 solid loft |
| Lofted surface | `FeatureManager.InsertLoftRefSurface2` (to confirm) | profiles Mark 1, guides Mark 2 | [untested] | solid loft `InsertProtrusionBlend2` **[verified]** |
| Split Line (projection) | `IModelDoc2.InsertSplitLineProject(False, False)` | sketch Mark 4, faces Mark 1; check `PLine` | **[verified]** on solid faces | – |
| Trim Surface (standard, Remove selections) | API call to confirm with sw_api_help (search "TrimSurface") | trim tool = sketch; pieces to remove picked by point | [untested] | Split Line, then Delete Face on the piece |
| Knit Surface (+ Try to form solid) | `FeatureManager.InsertSewRefSurface` | surface bodies selected; form-solid flag | [untested] | Thicken each patch |
| Thicken | `FeatureManager.FeatureBossThicken` | one surface body; direction, thickness | [untested] | offset copy + Ruled Surface sides |
| Offset Surface | `FeatureManager.InsertOffsetSurface` | faces selected; distance, reverse | [untested] | M5 `copy_body` moved copy **[verified]** for small offsets along one axis |
| Fill Surface | `FeatureManager.InsertFillSurface2` | boundary edges selected; contact/tangent per edge | [untested] | Boundary Surface with a connector |
| Surface Extend | `IModelDoc2.InsertExtendSurface` (to confirm) | edge selected; distance | [untested] | redraw the trace longer |
| Delete Face (delete / delete and patch) | `FeatureManager.InsertDeleteFace2` | faces selected; option | [untested] | Trim Surface |
| Ruled Surface | API call to confirm with sw_api_help | edges selected | [untested] | swept cut (§2.2) |
| Mirror bodies | `FeatureManager.InsertMirrorFeature2(True, …)` | bodies Mark 256, plane Mark 2 | **[verified]** | – |
| Ruled Surface (Normal to Surface / Sweep, Trim and knit) [RB] | API call to confirm with sw_api_help (search "Ruled") | edges selected; type, distance, direction reference | [untested] | Boundary Surface from the edge to an offset 3D-sketch copy |
| Dome (elliptical) [RB] | `FeatureManager.InsertDome` (height, reverse, elliptical; confirm with sw_api_help) | one planar face | [untested] | Revolve of an arc on the face |
| Surface Cut (Cut With Surface) [RB] | `FeatureManager.InsertCutSurface` (confirm args) | cutting surface; feature scope = selected bodies | [untested] | Split + Delete/Keep Body, or Cut-Extrude Up To Surface |
| Delete/Keep Body [RB] | `FeatureManager.InsertDeleteBody2` (confirm) | bodies selected; keep/delete flag | [untested] | hide the body |
| Combine (Add/Subtract/Common) [RB] | `FeatureManager.InsertCombineFeature` (confirm) | main body and tool bodies at their marks | [untested] | Cut-Extrude / Boss with merge |
| Move/Copy Body (Translate/Rotate, Copy) [RB] | `FeatureManager.InsertMoveCopyBody2` (confirm) | bodies selected; dx/dy/dz, angles, copies | [untested] | build the copy from shifted table points |
| Boundary Boss/Base (solid) [RB] | `FeatureManager.InsertProtrusionBlend`-family or `CreateFeatureData(swFmBoundaryBoss)` (confirm) | profiles Dir1, guides Dir2 | [untested] | solid loft `InsertProtrusionBlend2` **[verified]** |
| Revolve-Thin [RB] | `FeatureManager.FeatureRevolve2` with the thin flag (confirm) | sketch + axis | [untested] | revolve two offset profiles, Combine Subtract |
| Sketch Text [RB] | `IModelDoc2.InsertSketchText` (confirm) | in an open sketch; curve for baseline | [untested] | trace letters as sketch splines |
| Knit with Gap Control [RB] | `FeatureManager.InsertSewRefSurface` (gap-control args to confirm) | surface bodies; tolerance just above the largest gap | [untested] | rebuild the offending patch from shared edge points |
| Mirror Components (assembly) [RB] | API call to confirm with sw_api_help | components + mirror plane | [untested] | insert the component again and mate it mirrored |

### 4.4 Speed, memory and the history-free part [verified, Ultra BMW]
- **Check the real SolidWorks version first** (`sw_status` revision: 33.x = 2025). The skill/API text says 2018 and
  `sw_api_help` searches the 2018 type library, but late-bound calls resolve against the live version.
- The slow part of a long car build is SolidWorks on a huge full-history body, not the MCP: 2.1 GB part, 10–18 min
  saves, 34 GB RAM and a low-memory dialog that blocks every tool. Restart SolidWorks between heavy batches.
- **Once the shell is final, export it to Parasolid (5 s) and re-import a history-free part** (64 MB, ~20 s saves).
  Keep the history part as the archive. Colours survive only roughly: copy them by matching faces (area + box) and
  remove coincident duplicate bodies. Continue all later stages on the history-free part (`BODYPART_OVERRIDE`).
- The tool call returns at 180 s while SolidWorks keeps working: log to a file and wait on the log (background
  `until grep -q done log` loop); never poll the busy server in a tight loop. Long reads (face scans of a big part)
  must also write their result to a file, or the result is lost at the timeout.
- Failed stages must roll back their own features, so no half-built bodies get saved.
- SolidWorks uses the laptop's Intel iGPU here (no RealView); photoreal output goes through Blender (§5.1).

## 5. Materials & rendering

CAD appearances go through `MaterialPropertyValues` on bodies and faces **[verified]**. Give every element its own
colour, distinct from the paint. Render parameters (refractive index, flake, anisotropy) aren't CAD geometry: they
apply in the renderer. On this PC the renderer is Blender Cycles (§5.1); PhotoView 360 / Visualize are not used.
The table gives the targets; §5.1 lists the Blender values that were checked on a render.

| Element | Base material | Roughness / gloss | Key parameters |
| :--- | :--- | :--- | :--- |
| Body paint | Metallic automotive paint | Clearcoat gloss 100% | Base colour, metallic flake 0.03 mm, Fresnel n = 1.50 |
| Outer glass | Glass / polycarbonate | Roughness 0% | n = 1.52, cast shadows on, specular tint |
| Light lenses | Optical acrylic | Roughness 0% | Transparency 95%, n = 1.49, dispersion (Abbe) 58 |
| Projector lens | Glass sphere | Roughness 0% | n = 1.49 |
| Mirror glass | Mirror | Roughness 0% | n = 2.5 |
| Brake rotors | Cast iron / ceramic | Brushed radial | Circular anisotropic texture, metallic specular |
| Diffuser / trim | ABS / EPDM | Matte / molded | Bump map 0.15 mm, specular 5% |
| Exhaust tips | Polished stainless | Specular 95% | Longitudinal anisotropic brush, chrome reflection |

### 5.1 Photoreal renders: Blender Cycles pipeline [verified, Ultra BMW 2026-11-06 / 11-12]

SolidWorks screenshots never read as photos. The deliverable renders come from **Blender Cycles on the GPU**
(portable Blender 4.2 in `tools/blender-4.2.23-windows-x64/`, RTX 4060 OptiX; no Blender MCP needed). Scripts in
`scripts/render/` of this skill:

| Script | Runs in | Does |
| :--- | :--- | :--- |
| `export_parts.py` (+ `export_mesh.py`) | `sw_run_python` | every part → OBJ with one material group per SW appearance (`rm_<appearance>_<rgb>_t<transparency>` / `col_<rgb>_t<n>`), assembly placements → `instances.json` |
| `make_render_config.py <car.json>` | python | configs `render_test/studio/outdoor(_test)/interior.json`, shots scaled to the car's L/H, per-shot outdoor HDRI rotation |
| `render_blender.py -- <config>` | `blender -b -P` | the scene: materials, studio or outdoor, cameras, renders, `.blend`, `.glb` |
| `hdri_probe.py -- <in.hdr> <preview.png>` | `blender -b -P` | HDRI preview + sun direction (u, v) |
| `export_package.py -- <out_dir> <name>` | `blender -b <scene.blend> -P` | `<name>_parts.blend` (all parts, named, packed) + `<name>.fbx` (whole car as ONE object) |

Steps:
1. **Export** (car assembly + parts open): `g.update(PARTS=[(key, path), ...], MESH_DIR=..., ASM_PATH=...)`,
   `exec(export_parts.py)`; wait on `export_log.txt` (body ~8 min for 280k triangles). Keys: `body` for the shell,
   `Wheel_F/R`, `Brake_F/R`, `interior`, `chassis`. Identity components become `static`, others `instances`.
   The placement reader is checked only on axis-aligned wheels: with camber/steer, confirm one wheel in a test render.
2. **Config:** write `car.json` (name, prefix, L/W/H from the blueprint, mesh_dir, out, paint sRGB, HDRIs, close-up
   cameras from CAD coordinates in the Blender frame = SW (x, −z, y), metres). Run `make_render_config.py`.
3. **Check the material groups before rendering** (`<part>.json` lists them). Every group must map to an intended
   material in `material_for()`; an unexpected `col_808080_t0` (no colour) or a stray appearance means the CAD lost a
   colour. Fix in config: `paint_keys` (render as paint), `screen_dark_keys` + `face_rules` (re-material faces by
   height / normal, e.g. a carbon roof), or `KEY_OVERRIDE` per body at export. Extend `material_for()` / the
   `INTERIOR` colour map for a new car's colours (seat leather, trims, chassis metals).
4. **Test** (`render_test.json`, 1600×900, 96 spp, ~35 s for 3 shots): LOOK at every image against the photos
   before the 4K run. Then `render_studio.json` / `render_outdoor.json` (4K, 512–768 spp, ~2–3 min per frame).
5. **Package** for hand-off with `export_package.py` and state what the FBX cannot carry (below).

Look rules (each one was a visible defect):
- **Outdoor beats a black void.** Paint reads as real only through what it reflects. Best set: an outdoor HDRI
  (Poly Haven, CC0; download into `tools/hdri/<name>/`) as light + background, ground = **shadow catcher**, and
  **per-shot HDRI rotation so the camera looks down the photographed road with the sun ~30–40° off the camera**
  (`make_render_config.py` computes it from `hdri_probe.py`'s sun u and the road u). Without it the car sits on
  the verge / grass. The studio (`dark`) preset stays for showroom shots.
- **View transform: Khronos PBR Neutral.** AgX turns saturated reds salmon/orange (confirmed twice).
- **Paint:** clear coat 1.0, coat roughness ~0.01, base metallic flake (`flakes`: fine Voronoi bump + metalness
  under a smooth coat normal). Glass: windscreen clear (transmission 1, IOR 1.52), side/rear lightly tinted.
- **Leather: sheen ≤ 0.06 and tinted with the leather colour.** A white 0.25 sheen made black seats look pale grey.
- **Interior shots:** cabin area lights hidden from camera and glossy; exposure ~0.4, cabin light ~70 W per row.
  Too bright turns black leather beige; too dark hides the cabin.
- **No compositor vignette via EllipseMask**: it rendered a bright central disc on the car and darkened the rest
  35 %. Glare (fog glow, threshold 1.2, mix −0.85) only.
- Denoiser: OIDN high quality with albedo + normal passes for finals (keeps fine detail; OptiX for quick tests).
- Mesh quality = SW display tessellation. For hero close-ups set `TESS_DEV` (finer deviation) at export.
- Exposure (Khronos neutral): studio −0.25, outdoor +0.3, interior +0.4.
- **FBX limits:** one joined object keeps material slots with base colour / metal / roughness only. Procedural
  carbon, flake, leather grain and screens need UV unwrap + texture bake to travel (offer it, ~1 h). The `.blend`
  keeps everything; the `.glb` keeps PBR basics.
- Deliver: 4K stills (studio set + outdoor set + interior set), contact sheet, `.blend` (packed), `.glb`, `.fbx`;
  optional cinematic MP4 (`cinematic` config: shots with camera/target paths, motion blur, DOF, LED bloom, fades).

## 6. Export & optional print derivative

### 6.1 Solid integrity (1:1)

1. **Knit:** knit all external skin surfaces (`Insert > Surface > Knit`) with "Try to form solid" on.
   Patch route: knit the half body, mirror, then knit both halves (§2.3.2 step 9). If the knit stays a surface
   body, list its open edges (edges with one face) and close each loop: underbody floor, wheel tubs, glass. A
   loft-route body is already solid **[verified]**.
2. **Internal cavities:** lamp housings, wheel wells and grille cavities are solid or have clean backing walls.
3. **Export [verified for STEP/STL]:** `SaveAs` in copy mode (`ext.SaveAs(path, 0, 1 | 2, None, 0, 0)`). Use STEP
   AP214 (or AP242) for CNC/production, and binary STL with a fine angle (< 5°) and deviation. 3MF with colour
   **[untested on 2018]**: try `.3mf`, and if it fails, export STL plus a colour map and say so.

### 6.2 Scaled print copy (only when the user asks)

- Scale per §4.2.4 to 300 mm (about 1:16) in a separate file. Keep the 1:1 master untouched.
- Check the minimum wall (≥ 1.2 mm at print scale). Many 1:1 micro-features (0.5 mm embosses, 3–4 mm gaps,
  1.5 mm strands) go below print resolution at this scale. Report which ones, and let the user decide whether
  to exaggerate or drop them.
- STL at fine angle (< 5°) and deviation (< 0.005 mm); 3MF with multi-material body data for multi-colour
  printers (Bambu Lab, Prusa, Stratasys) **[untested]**.

## 7. Master quality checklist

Before calling a build done, report **every** item as one of: **passed** (with the screenshot/check that shows it),
**skipped** (with the reason, for example an API limit or the user's choice), or **needs manual check** (the user
must look in the UI). Never mark an item passed on the strength of a clean build log alone.

- [ ] **Surface continuity [manual]:** no Zebra breaks or pinches across the hood, roof and side panels (G2 target;
      state when lofts are only G1).
- [ ] **Shell route stated:** patch, station-loft or hybrid, with the §2.3.1 probe result (or why it wasn't run).
- [ ] **Curve network:** every boundary curve was built from traces in at least two views, and the curves sit on
      the blueprint lines in the side, plan, front and rear overlays.
- [ ] **Patch layout (patch route):** patch boundaries follow the real shut-lines, character lines and arch
      edges; every patch is 3- or 4-sided with no twisted or pinched corners; neighbours share edges, so the knit
      leaves no free edges except intended openings.
- [ ] **Seam continuity:** each patch seam and loft junction reported as G0, G1 (tangency set) or unknown. Never
      claim G2 without the user's Zebra check.
- [ ] **Openings refilled:** lamp, glass, grille and spoiler openings were trimmed and refilled with their own
      lens, glass or backing bodies, not painted onto the body.
- [ ] **Silhouette:** the side, plan, front and rear overlays match the blueprint.
- [ ] **Physical panel gaps:** the hood, doors, trunk and fuel door have real 3–4 mm gaps, 90° return flanges
      and 0.8–1.2 mm edge rolls.
- [ ] **Rolled arch lips:** every wheel arch has a 5–8 mm inward lip and a dark fender liner.
- [ ] **Complete light optics:** the lenses are separate thickened bodies over the bezels, projectors, DRL tubes
      and reflector bowls. Lamp colours are distinct from the paint.
- [ ] **Grilles & aero:** the grilles have physical 3D mesh or slats with backing walls. The diffuser has fins;
      the exhaust tips are hollow and pass through the cutouts.
- [ ] **Tyres, wheels & brakes:** 360° tread cuts, sidewall text, hex lug nuts, centre caps, valve stem,
      rotors and calipers with clearance.
- [ ] **Glass & trim:** frit borders, rubber seals, sunroof, multi-piece mirrors, handles, badges.
- [ ] **Patch type and knit (RB additions):** every Loft/Fill patch shares its neighbours' edges; the knit
      closed with no free edges except intended openings (Gap Control tolerance stated if used); patch normals
      consistent (no dark reversed faces).
- [ ] **Openings walled:** vents, scoops, intakes and the diffuser have real walls (Ruled Surface or equivalent)
      and floors/backing, not just holes.
- [ ] **Add-on solids fitted:** badges, lamp bezels, DRL strips and exhaust tips meet the curved body (Surface
      Cut to an offset face), with all helper surfaces deleted.
- [ ] **Water-tight solids:** no open boundaries or zero-thickness geometry. Exports open cleanly.
- [ ] **Screenshot-verify loop:** the final front, side, rear, 3/4 and close-up views have been compared with the
      reference photos, with the remaining differences listed.
- [ ] **Both sides built:** every left-only stage (lamp cavities, glass seats, trims) ray-checked on the right side.
- [ ] **Lamp internals visible:** a close-up with the lens hidden shows the guides / projectors in front of the
      cavity wall; the lamp's wrap-around end is not covered by body.
- [ ] **No flat end caps:** nose and tail plan profiles ray-checked (no run of identical X).
- [ ] **Assembly placement:** car-frame components at the identity transform (not box-centred), wheels by mates.
- [ ] **Material groups clean:** the mesh export shows no unexpected `col_808080` / stray appearance group; paint,
      glass, lamps, carbon, rubber each map to an intended render material.
- [ ] **Photoreal renders (§5.1):** test renders inspected before the 4K run; studio + outdoor (+ interior) 4K sets,
      Khronos PBR Neutral, no compositor artefacts, black leather reads black; package `.blend` / `.fbx` / `.glb`
      delivered with the FBX limits stated.
