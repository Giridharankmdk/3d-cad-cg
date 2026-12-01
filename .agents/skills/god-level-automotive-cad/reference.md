# Reference: god-level automotive CAD (SolidWorks 2018, 1:1 maximum detail)

Full procedures for the stages in [SKILL.md](SKILL.md). Merged from the user's god-level source spec and the
former `solidworks-photogrammetry` guide (both archived in `docs/`).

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
- Lesson **[verified]**: give the lens a colour distinct from the body paint. On the M5, a red tail lens that
  matched the red paint made the lamp vanish, and only the screenshot check caught it.
- Note: lens internals only show when the lens appearance is transparent. With opaque painted glass, model them
  anyway (1:1 maximum detail), but the lens must then be transparent for the detail to be visible.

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
6. **Edge picking for patches** **[untested]**: select neighbour-patch edges by geometry, never by generated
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

## 5. Materials & rendering

CAD appearances go through `MaterialPropertyValues` on bodies and faces **[verified]**. Give every element its own
colour, distinct from the paint. Render parameters (refractive index, flake, anisotropy) only apply in PhotoView
360 / Visualize. They aren't CAD geometry.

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
- [ ] **Water-tight solids:** no open boundaries or zero-thickness geometry. Exports open cleanly.
- [ ] **Screenshot-verify loop:** the final front, side, rear, 3/4 and close-up views have been compared with the
      reference photos, with the remaining differences listed.
