# Learnings from the car-CAD YouTube transcripts

Extracted 2026-11-05 for the `god-level-automotive-cad` skill. Sources (English auto-captions, so ASR errors
are corrected below where the intended SolidWorks term is clear):

- **DB9** = `vthQxhjcmwA`, "How it's Designed", Aston Martin DB9 Part 1 (61 min, design-tree walk-back).
- **HUR** = `tbZM5hW2uDI`, "How it's Designed", Lamborghini Huracán (30 min, design-tree breakdown, Part 1 of 8).
  Uploader chapters: blueprints 0:51, wheel wells 2:25, front fender 5:59, hood and front 12:18, windshield and
  trunk cuts 15:19, side panel 17:31, rear engine cover 23:12, headlights 26:33.
- `FC3c-QlDvcU` is music only and is not used. The rest of the playlist had no usable captions (see `README.md`).

Both videos replay an existing feature tree rather than modelling live. The speaker names features
("curve 14", "sketch 48") and points at the screen, so many steps say *what* feature was used but not the exact
geometry. Those places are marked **(vague)**.

ASR corrections used: "battery surface" / "surface boundary" = **Boundary Surface**; "project a 3d curve" /
"curves > project curve" = **Projected Curve** (sketch on sketch); "curve using our reference points" =
**Curve Through Reference Points**; "split line ... cut it through that surface" = **Split Line** (projection);
"surface trim ... remove selections" = **Trim Surface** (standard trim, Remove selections); "tangent driving" =
the spline handle's **Tangent Driving** option; "sideswipe" (HUR 4:09) = probably "side sketch" (unclear).

## 1. Blueprint setup

| # | Method | Source |
|---|---|---|
| 1.1 | Find blueprints by image search "<car> blueprint" (the-blueprints.com). You need top, front, back and side views. | DB9 0:57–1:16; HUR 1:02–1:33 |
| 1.2 | Put each view on its matching plane: side view on the Right plane, top view on the Top plane, front view on the Front plane. | DB9 1:22–2:39; HUR 2:03–2:16 |
| 1.3 | Add an extra plane at the back for the rear view ("another plane in the back set up"). | DB9 3:30 |
| 1.4 | Insert the image while in a sketch: Tools > Sketch Tools > Sketch Picture. | DB9 2:55–3:12 |
| 1.5 | Draw a rectangle at the overall length/height first, so each picture can be scaled to the overall dimensions. | HUR 1:36–1:40 ("draw our rectangle to get the overall dimensions"); DB9 1:55 ("getting the different overall dimensions") |
| 1.6 | Keep every view's picture switched on while you build. Later cross-sections (hood depth) need the front and top pictures at the same time. | DB9 1:37–1:46, 52:45 ("so important to have all the angles turned on") |
| 1.7 | Trace the car's contours with **through-point splines** over the pictures ("create multiple points ... curves through those points"). These traces become the curves that drive every surface. | DB9 3:45–4:45 |

The speakers give no calibration method beyond the overall-dimension rectangle. There's no pixel scale, no
cross-check between views and no ground line **(vague)**. The skill's §1 calibration stays stricter than the videos.

## 2. Core curve and surface method (used in every region)

| # | Method | Source |
|---|---|---|
| 2.1 | **Every 3D curve = Projected Curve (sketch on sketch)** from two orthographic sketches of the same edge, for example a front-view spline and a side-view arc. "Go to curves, project curve, select those two sketches." | DB9 5:03–5:52, 10:34; HUR 2:39–3:51 |
| 2.2 | **Connector curves = Curve Through Reference Points** between two existing vertices (ends of earlier curves or sketches). They close a patch's open sides. | DB9 6:38–6:53; HUR 5:13–5:31, 9:41–9:51, 13:22–14:06, 21:50–22:08, 24:37–24:46, 29:02–29:08 |
| 2.3 | **3D sketch splines** between picked points/vertices give a patch its cross-shape ("to give it that 3D effect", "outside curvature"). | DB9 33:06–33:22, 37:10–38:25, 42:45–43:09; HUR 17:40–17:59, 27:24–27:41 |
| 2.4 | **Patches = Boundary Surface** from 3–4 curves: Direction 1 = one pair of opposite boundaries, Direction 2 = the other pair. | DB9 6:55–7:26, 11:46–13:02, 19:53–20:34; HUR 5:50–6:01, 11:02–12:04, 14:24–15:01 |
| 2.5 | **Re-use the edges of finished patches** as boundaries of the next patch, so neighbouring patches share an edge (no gap). | DB9 12:53 ("this edge from this other surface"), 16:19–16:30 (edges of the wheel skirts), 24:17–24:24, 40:52; HUR 29:35–29:52 |
| 2.6 | **Merge tangent faces** option on the Boundary Surface. | DB9 7:16 |
| 2.7 | **Split Line** on an existing patch, from a sketch traced on the picture, to create the edge segment or vertex a new patch needs to start from. | DB9 10:57–11:16, 27:04–28:00, 45:44, 54:19–54:34, 56:45, 59:35 |
| 2.8 | **Trim Surface** with a sketch as the trim tool (standard trim, "remove selections") to open holes for lamps, glass, spoiler and grille. The opening is later refilled with its own patch. | DB9 26:11–26:44, 28:53, 31:07–31:12, 39:37–39:41, 47:26; HUR 15:21–16:14, 25:39–26:24 |
| 2.9 | **Offset reference planes at chosen stations** (front + 380 mm, wheel centre, over the rear wheel) carry section splines that act as Direction-2 curves. | DB9 23:02–23:14, 49:47–50:00, 55:22–55:42, 58:35, 59:39, 60:33 |
| 2.10 | Section sketches **stop exactly at the boundary edge** they meet ("stopping at the edge"). | DB9 52:15 |
| 2.11 | **Spline hygiene:** turn on *Tangent Driving* on a spline end so it leaves in a set direction, and **remove spline points** until the spline follows the picture line smoothly. | DB9 5:15, 45:05–45:13 |
| 2.12 | **Sequential naming:** curves are numbered (curve 1 … curve 30) and sketches stay as numbered features, so the tree reads region by region. | both videos throughout |
| 2.13 | **Build a patch only as far as its boundary is final.** "We don't want to get all the way up to the height of the door. Not quite yet." | DB9 24:35–24:43 |
| 2.14 | The whole body is built this way: "This body is entirely going to be on creating surfaces from curve lines. Once you get the concept down, it's going to be pretty easy." | DB9 13:18–13:28 |

## 3. Wheel arches (built first, as anchors)

**DB9 front arch (3:28 chapter, speech 4:49–7:26):**
1. Curve 1: a front-view spline following the arch flare (Tangent Driving on), plus the arch arc on the side view.
   Projected curve gives the 3D outer arch curve (4:49–5:52).
2. Curve 2: the same method from the back view, through vertices on the *inner* wheel arc. Gives a second
   arch curve "similar to curve one" (5:52–6:22).
3. Curves 3 and 4: connector curves joining the bottom vertices of curves 1 and 2, front and rear end (6:38–6:53).
4. Boundary Surface from curves 1–4, Merge tangent faces on (6:55–7:26).

Result: the arch flare is one 4-sided patch, outer arch curve, inner arch curve and two short end connectors.

**DB9 rear arch (7:32–9:00):** the same recipe. Front-plane spline + side-plane arc → curve 5. Curve 6 "mirroring
curve two" (likely means "made like curve 2", not a Mirror feature, **(vague)**). Curves 7/8 are connectors like
3/4. Boundary Surface from the four curves.

**HUR wheel wells (2:39–12:04):** the same structure. Back-view spline + side-view sketch → projected curve 1;
curve 2 from the front; two vertices on the inner sketch → curves through reference points (curves 3, 4);
first surface from the four curves (5:54). Rear arch: a back-view profile "meeting at the top", a spline
"curving around towards the back", a construction line at the bottom (6:57–7:34), back + side → projected curves
for both halves of the arch (8:07–8:57), the inner arch from the front sketch (8:59–9:15), reference-point curves
from the vertices (9:41–10:19), then a Boundary Surface from the edges (11:02–12:04).

## 4. Side panel, sill and door (DB9 13:08 chapter, speech 9:11–20:47; HUR 17:31–23:03)

1. Curve 10: the plan-view outline traced on the Top plane, plus a side-plane sketch → projected curve
   (sketches 14 and 15) (9:14–10:41).
2. Split Line on that surface from the side-view sketch that matches a line on the car (10:57–11:16).
3. Curve 11, "the line above", made the same way (top + side sketches) (11:20–11:41).
4. Boundary Surface for the panel at the back of the side: sketch 20 on the side plane, the two curves below and
   an edge of another surface (11:46–13:09).
5. Lower door / sill: a side sketch for the bottom door panel, with "the 3D effect of this curve of the door"
   → curve 12 (13:34–13:49). A sill outline "connecting the wheel wells" and the bottom-of-body line (14:02–14:57).
   Curve 14 from sketches 28 + 29 (15:38–15:49).
6. Sill patch = Boundary Surface from curve 14, curve 12, the bottom curve and **the two edges of the wheel-arch
   patches** ("wheel skirts") (16:01–16:34).
7. Door: an upper curve (top of the door, curves 17 and 18 from the top and side views) and the "downward profile of
   the door" spline (16:47–18:28). Split Line through the surface along the door line (18:59). Curve 15 on the
   hinge side, where the door edge would be (19:17–19:44).
8. Door patch = Boundary Surface. **Direction 2 = curves 15 and 16 (the door's width); Direction 1 = the upper edges
   (the door's height and depth)** (19:53–20:34).

HUR side panel above the wheel well (17:33–23:03): a 3D sketch picks a point as the end point (17:40–18:05).
Curve 15 follows the line on the front plane; a top-view sketch follows the line (18:09–19:13). The next curve
"connects the dots" to the 3D-sketch point (19:13–19:53) → curve 17. Reference-point curves join two points of
the curves just made. Boundary Surface "direction one, direction two" (21:42–22:45). The exact boundaries aren't
named **(vague)**.

## 5. Rear body panels (DB9 21:03–28:27)

1. Curve 19: a side profile + a top-view trace → projected curve (21:13–21:46).
2. A back-view spline for the shape; plane 2 is created **over the rear wheel** to carry sketch 46, which gives the
   panel "that slanted shape" (22:34–23:14).
3. Boundary Surface (23:49–26:04): Direction 1 (left to right) = an existing surface edge, sketch 43 on the far
   side, curve 20; Direction 2 (top to bottom) = curve 19 and the edges at the bottom. The speaker also "selects that
   surface edge for 3D sketch", probably converting an edge into a 3D sketch to use it as a curve **(vague)**. The
   patch stops below the door height on purpose (24:35).
4. Tail lamps: Trim Surface with sketch 48 traced around the lights, using "these trim boundaries" (26:11–26:44).
5. Area above the licence plate: Split Line from a sketch, then a Boundary Surface from **the two edges just made by
   the split** and sketch 50 (27:04–28:00).

## 6. Spoiler and fuel-cap panel (DB9 30:52 chapter, speech 28:47–41:25)

1. Spoiler base: Trim Surface with sketch 52 (28:47–29:02).
2. Two spoiler sketches: a side-view spline and a top-view trace "following the top spoiler direction" (29:23–29:57).
3. Spoiler surface from those edges, "front to back, side to side", meaning a two-direction Boundary Surface
   (30:06–30:28).
4. Trim Surface on sketch 56 (31:07–31:12). Upper spoiler curve: side spline + top curve = the upper lip
   (31:24–32:13).
5. Lip patch = Boundary Surface: a side sketch, a 3D sketch through vertices of the curve just made (Direction 2),
   curve 21 at the bottom, the 3D sketch at the top (32:13–33:50).
6. Upper panel "where the gas cap goes" (34:13–38:41): sketch 60 (upper line), a top spline following the line,
   the upper portion repeated as a curve, side sketch 64 "to close out the back", a side spline and two 3D sketches.
   "Use the 3D sketches and direction two to give it that outside curvature", and the top and bottom curves in
   Direction 1.
7. Rear spoiler end: Trim Surface with sketch 66, a curve through two selected points, then a Boundary Surface
   from two edges and that curve (39:37–40:59).

The fuel cap itself (outline, gap, flap) is **not shown**. Only the surrounding panel is built **(vague)**.

## 7. Roof (DB9 41:44 chapter, speech 41:25–44:12)

1. Two roof curves, from sketches 67 and 72 → projected curve (41:50–42:31).
2. A 3D sketch spline from one point to another "to give it that 3D effect" (42:45–43:09).
3. Boundary Surface: the 3D-sketch splines act as "constraint curves" (the cross direction) and the existing
   edges as the boundary (43:30–44:12).

Which edges bound the roof (windshield header, side rails, rear glass) isn't said **(vague)**.

## 8. Nose, hood and front fender

**DB9 nose (44:38–47:01):** a front-view spline, with spline points removed so it follows the picture line
(45:00–45:13). A top-view curve to a vertex, then a Split Line "right here" (45:24–45:44). Another curve at the
top from the top view, then a Boundary Surface from those two curves and the edges (45:58–46:24). Sketch 79 sits
"right in the middle" of the front (46:54–47:01).

**DB9 grille opening (47:26–49:39):** trimming for the inlet grille. Curve 30 on the hood follows the dashed line on
the blueprint (splines) (47:52–48:33). A 3D sketch with two points; "all we're doing is project curve" (48:49–49:39).

**DB9 hood (49:47–54:00):**
1. Offset planes from the front, **380 mm** (49:55–50:00).
2. Boundary Surface: Direction 1 = the curves from "when we sketched below the windshield" (the cowl line) and the
   front; Direction 2 = cross-section sketches on the offset planes, **"line one, spline two, spline three"**,
   each stopping at the edge, giving "the depth of the hood" (51:12–52:27).
3. Sketch 82 down the centre for the hood centreline (53:45–53:52).

**DB9 fender over the wheel (54:19–60:33):** a Split Line above the centre of the wheel (54:19–54:23). Plane 6 at
the wheel centre carries a section spline (55:22–55:42). Boundary Surface: one direction = an edge + a curve, the
other = that sketch + an edge (56:06–56:17). Another Split Line and more curves (56:45–56:54). Plane 7 + spline →
patch bounded by an edge in the sketch and two curves (58:35–59:09). Split, plane 8, another spline, another plane
on sketch 102 (59:35–60:33). The transcript ends there (the "Finalizing details" chapter at 60:36 has no speech).

**HUR front fender and hood (12:18–15:01):** curve 12 = a side-view spline for the front arc of the hood + a sketch
on another plane at the top, from the outer hood to the front → projected (12:27–13:09). Reference-point curves:
a vertex to the front, and curve 12's start point to a point on sketch 20 (13:22–14:06). Boundary Surface:
Direction 1 = sketch 22 (the outer curve); Direction 2 = the reference-point curves (14:24–15:01).

**HUR windshield and trunk cuts (15:19–17:12):** on the plan plane ("bottom plane"), a spline from the centre to the
edge, following the picture lines, and a second spline below it. Trim Surface with sketch 23 through the surface,
Remove selections (15:21–16:14). Then a Split Line outlining the front trunk lid ("before the hood flips up ... at
the trunk, because the engine's in the back"), sketched on the plan plane from an edge out to the curve and split
through the face just surfaced (16:30–17:18).

## 9. Huracán-specific

- **Rear engine cover (23:12–25:26):** a spline "all along this path" on the plan plane plus a front sketch →
  projected curve. Reference-point curve from two vertices. "Fill in that surface": front to back = two edges, left
  to right = the curve, so it's most likely a Boundary Surface, not a Fill Surface **(vague)** (23:16–25:26).
- **Rear trim (25:39–26:24):** Trim Surface with a sketch on the Front plane following lines "like the taillights";
  select the base surface, remove. The exact opening isn't clear **(vague)**.
- **Headlight (26:33–29:59):** curve from sketches 33 and 34 (a side-view spline tracing the headlamp + a front-view
  line) → projected. A 3D sketch with vertices "drawn on these corners" to connect for the second curve. Sketch 35
  on the front. Curve through reference points vertex 1 → vertex 2 using the 3D sketch. **Boundary Surface from the
  opening edge and the curves.** So the lens is its own patch, separate from the body (26:35–29:52).
- Huracán order: arches → front fender / hood front → windshield trim + frunk split → side panel above the wheel →
  engine cover → rear trim → headlights.

## 10. What's not in the transcripts

These are needed to finish a body but weren't said in either video (Part 1 / design-tree replay only):
Knit, Mirror of the half body, Thicken, Fill Surface, Offset Surface, Surface Extend, Delete Face, fillets,
any continuity condition (tangency or curvature to face) on boundary edges, Zebra or curvature checks, panel
gaps, flanges, and the fuel-cap flap. The skill keeps these as standard SolidWorks practice tagged **[untested]**
and doesn't attribute them to the videos. Neither video says whether the body is half-modelled and mirrored.

Places where the speech was too vague to extract a method: the exact edges bounding the roof, HUR side panel and
fender patches; the meaning of "curve six mirroring curve two"; the "surface edge for 3D sketch" step (DB9 24:21);
which HUR rear opening sketch 25:39 trims; the spline option at DB9 45:05 (Simplify Spline or manual point
deletion); the numeric value of anything except the 380 mm hood plane offset.

## 11. General workflow pattern (synthesis)

1. **Pictures on all planes, all on**, scaled to the overall dimensions.
2. **Trace first, surface second.** Every character line, arch edge, shut line and silhouette is traced as a
   through-point spline in at least two views.
3. **Two 2D traces → one 3D curve** (Projected Curve). **Two vertices → one connector** (Curve Through Reference
   Points). **3D sketch splines** add cross-shape where the views can't.
4. **Wheel arches first.** They are the fixed hard points, and the sill, door, quarter and fender patches attach
   to their edges.
5. **One Boundary Surface per 3–4-sided region**, bounded by curves *and the edges of already-built neighbours*.
   Direction 1 = the long boundaries; Direction 2 = the cross curves (section splines on offset planes at meaningful
   stations: wheel centre, a fixed offset from the front).
6. **Split Line to create the edge a new patch needs; Trim Surface to open lamp, glass, grille and spoiler holes**,
   then refill each opening with its own patch (lens, spoiler lip).
7. Move around the car: arches → side/sill/door → rear quarter → rear face and lamp trims → spoiler and deck →
   roof → nose → hood (stations) → fender over the wheel → lamps.
8. Grow patches only as far as their boundary is final, and number every curve so the tree stays readable.

---

# 2026-11-05 run 2: Nissan GT-R series (22 local videos) for `ultra-god-level-car-cad`

Sources: `docs/yt-car-cad/local_videos/# N Nissan GTR Car Design in SolidWorks [<id>]` (#3 is spelled "Nishan", #22
is .webm), playlist order #1→#22 (the .m3u lists them reversed). Cited as **GTR#N mm:ss**.

- **No narration.** Whisper found 0–1 segments per video (music only). Everything below comes from frames.
- Pipeline for silent videos: `process_local.py` frames (scene change ≥ 4 s, at least every 20 s), then Windows
  OCR (`winocr`) of the left panel of every frame (`local_out/<stem>/panel_ocr.txt`) and a first-appearance list
  of every OCR'd line (`panel_firsts.txt`). The first-appearance list shows when each feature or dialog option
  first appears, so frames can be picked by event instead of by chapter.
- The author uses **SolidWorks Premium 2021 SP0** (status bar). Our target is 2018, so options are flagged where
  they may be newer.
- The author models at about **1:4.4** (side picture 1081 × 312 mm; the real R35 is about 4710 × 1370). Ground is
  at Y = 0, the nose is at Z = 0 and the car runs toward −Z. Only the right half (+X) is built until the mirror.
  Each episode is saved as its own part ("Part2", "1", "2", "3" …).

## GTR#1: Blueprint setup (no bodies)

1. Sketch1 on Front Plane → Sketch Picture. Untick *Lock aspect ratio* and type the size: width 474, height 312,
   X = −237 (−W/2, centred), Y = 0 (image bottom on the ground), angle 0. Transparency *Full image* 0.50. Rename
   it "Front Image" (0:49–2:05).
2. Sketch2 on Right Plane: 1081 × 312, X = 0, Y = 0, so the lower-left corner (nose, ground) is at the origin.
   Rename it "Side Image" (2:22–3:10).
3. Sketch3 on Top Plane: 474 × 1081, X = −237, Y = 0 (nose at the origin). Rename it "Top Image" (3:30–4:08).
4. Plane from Front Plane, offset **1081** (the car length) = "Back Plane" (4:28–4:48). Sketch4 on it: 474 × 312,
   X = −237, Y = 0, Full image 0.50, "Back Image" (5:28–6:12).
5. Move the four picture sketches into a tree folder "Image" (6:32–6:52).

Method: each image is cropped tight to the car's bounding box. Then every picture is forced onto three shared
extents (height for front/side/back, width for front/top/back, length for side/top), accepting a ≤ 1 % stretch.
Cross-alignment comes from the origin convention alone. The *Enable scale tool* checkbox stays ticked by default
but isn't used. Where the numbers come from isn't shown **(vague)**.

## GTR#2: Hood half-surface and hood vent (end: 1 surface body)

1. Curve1 = Projected Curve, *Sketch on sketch*, from a Top spline (hood side edge) and a Right spline (side
   profile) (0:15–2:52).
2. Curve2 (hood front edge) from Top + Front splines. The spline end gets **Pierce/Coincident** to Curve1, so the
   corners meet (3:08–5:00).
3. Curve3 (centreline): a straight Top line on the centreline plus a Right crown spline (5:19–7:26).
4. Curve4 (cowl edge): a Top spline with a **Horizontal** relation at the centreline end, so it meets the mirror
   plane square. Plus a Front line from the centreline point to Curve1 (Pierce) (8:18–9:54).
5. **Boundary-Surface1**: Dir1 = Curve4, Curve2; Dir2 = Curve3, Curve1; influence Global; all tangency **None**
   (10:34).
6. Hood vent: Sketch9 on Top, a closed leaf shape made from two splines traced on the vent outline (11:00–12:45).
   **Surface-Trim7** (Standard, with Sketch9 as the tool, removing the inside) (13:05). **3DSketch5**: one 3D spline
   from tip to tip, dipped below the hood in the Right view (13:12–13:56). **Boundary-Surface7** = the recess, from
   the hole edges and 3DSketch5 (14:16). **Surface-Knit3** joins the hood and the recess. **Fillet2** (constant,
   symmetric, tangent propagation, circular; the radius isn't readable) on the vent lip (14:36–14:44).
- Feature numbers jump (Trim7, Knit3), so earlier attempts were redone off camera.

## GTR#3: Wheel-arch lips and the front fender fill (end: 4 bodies)

1. Front arch: Sketch10 on Top, a straight line along Z at the outermost fender line (334 mm long) →
   **Surface-Extrude1** vertical, giving a flat sheet at the half-width (0:19–0:46). Sketch11 on Right: a closed
   **arch band** (arc + tangent splines, inner and outer), **12 mm** wide (1:06–2:12). **Surface-Trim8**: Standard,
   with Sketch11 as the tool, *Remove selections* on the outer region, giving a flat arch lip ring (2:38).
2. Rear arch: Sketch12 on Back Plane, a near-vertical spline following the rear fender section →
   **Surface-Extrude2** along Z, giving a curved side sheet (3:24–4:24). Sketch13 on Right: an arc R 93.18 (Fixed)
   with a tangent spline, a 12 mm band → **Surface-Trim9** (4:28–6:48).
3. Side curves Curve5–7: sill line, fender top / character line and bumper corner. Each pairs a Right sketch with a
   Top sketch whose spline ends on a **horizontal construction "station" line** at the Z of the first sketch's
   end, so both span the same Z range (7:21–22:54).
4. Fender fill: 3DSketch11–16 are made by **Convert Entities** (select chain) of band edges and curves, plus 3D
   splines and fixed points (26:10–27:50). Then **Fill Surface**: Patch boundary = three or four 3D sketches, all
   **Contact**, *Optimize surface* on, *Fix up boundary* off, no constraint curves (28:30) → Surface-Fill1 (28:50).

## GTR#4: Rear quarter (the Fill dialog is open at the end)

- Curve12 (shoulder/waist line), Curve13 (rear door shut line, a straight diagonal on Right + a short Top spline
  with Pierce) and Curve14 (rear corner/taillight edge, Right + Back) (0:29–14:21).
- 3DSketch11: a line from the rear band to the bumper corner with an *Along Z* relation. 3DSketch12: Convert
  Entities of band edges (14:54–18:54).
- **Fill Surface**: 3DSketch11/12/13 + Curve13, all **Contact**, Optimize on (19:14). This is the rear quarter
  patch between the door shut line, shoulder, sill and arch band.
- The tree at 1:10 already differs from the end of #3 (rework off camera).

Continuity, #1–#4: Boundary uses tangency None, Fill uses Contact everywhere; no Tangency/Curvature To Face seen.

## GTR#5–#8: Side, fender top, rear deck, greenhouse (bodies 5 → about 24, all separate surfaces)

Feature numbers with gaps are cancelled previews or deleted features; SolidWorks uses up the number either way.

- **#5, sill and door:**
  - **Surface-Trim10** cuts the quarter patch tip exactly to the crease (3:04). It is a Standard trim with a
    Right-plane spline as the tool, Remove, Natural.
  - 3DSketch21/22 are Convert Entities of the neighbours' edges.
  - Sill band: a Boundary attempt failed with "Error 3DSketch23" and was cancelled, then rebuilt as
    **Surface-Loft2** (8:48–9:40). Profiles = the two long rails, guides = the short end curves, *To Next Guide*.
  - Boundary-Surface8 is the lower sill strip.
  - Curve17 (the fender trailing edge running into the door crease) → Boundary-Surface10, the fender-vent scoop
    strip (14:42–25:44).
  - The door-front-edge spline has its **tangent handles dimensioned**: 97 mm at 83°, 82 mm at 75° (27:11–30:50).
  - Boundary-Surface11 is the door panel. It was rebuilt after the handles were edited.
  - A 3D-sketch "On Edge" relation went Invalid/Unsolvable. It was repaired by deleting relations (31:50–35:23).
- **#6, fender top and front bumper side.** The Fills all have every edge **Contact**, *Optimize surface* on, *Fix
  up boundary* on and *Merge result* off:
  - Fill3: fender top, between the hood edge and the shoulder (9:20).
  - Fill5: fender side band (20:44).
  - Fill7: wedge at the headlamp corner (21:09).
  - Fill9: beltline strip (38:43).
  - Boundary-Surface13 is the bumper side ahead of the arch (30:23); its sketch fillet is R20.
  - The author saves a copy, "6 again", before a risky step (21:42).
- **#7, rear:**
  - Boundary-Surface15 (the tail corner) uses a planar Back-plane sketch directly plus a quarter edge (9:00). It
    shades dark, so its normal is probably reversed.
  - Boundary-Surface16, 18 and 19 are the haunch, the deck corner and the deck strip (20:35–23:02).
  - Boundary-Surface20 is the C-pillar foot (30:16).
- **#8, greenhouse:**
  - Surface-Loft6 is the long tapering sail/C-pillar strip (11:47).
  - Boundary-Surface26 (the upper rear roof side) replaced Boundary-Surface25.
  - **Surface-Loft11 is the A-pillar strip** (16:56–18:04). Profiles = the short end lines; guides = the
    windshield-side curve and the roof rail; To Next Guide.
  - Boundary-Surface28 is the roof (19:56–24:02).
  - Surface-Loft15 is the window-sill strip (25:19).
  - An over-defined spline was fixed with a Tangent relation (8:49).
- **Rule seen for choosing the feature:**
  - **Boundary** is the default for 4-sided patches.
  - **Loft** is used when a Boundary errors, and for long thin tapering strips (rails as guides, To Next Guide).
  - **Fill** is used for irregular n-sided regions bounded by converted edges.
- Continuity: every boundary curve is None, every loft guide None, every fill edge Contact.

## GTR#9–#12: Windows, rear end, exhaust, front bumper (OCR + key frames only)

- **#9:**
  - The side and quarter window openings are trimmed with Remove selections. *Mutual* is offered but not used
    (17:33, 19:57).
  - Split Line (Projection) on the body (14:10).
  - The rear wing begins.
  - End state: 29 surface bodies, the full right-half shell with open window holes (21:47).
- **#10, rear and twin exhaust:**
  - The tips are Boss-Extrudes with Chamfer1/2 and Fillet3–5 (Multi Radius, Tangent propagation).
  - The second tip is made with **Body-Move/Copy, Translate Z = 50 mm, Copy on** (19:39–20:39). A rotate (X 347.5°,
    Y 159.5°) is also used.
  - **SurfaceCut2** with **Surface-Offset1** cuts the solids to the bumper surface. **Body-Delete/Keep 1** then
    removes the tool surface (33:28).
  - Spline Tangent and Equal Curvature relations appear (9:24); the dialog wasn't read.
- **#11:** rear bumper and diffuser patches, Boundary-Surface38–42 (details not read).
- **#12, front bumper and nose:**
  - Surface-Extrude4/5 with Trim18/19.
  - A Body-Move/Copy copy. The on-screen caption says "Z = −17 mm, make sure the copy box is checked" (9:29).
  - Surface-Loft16; **Ruled Surface1** (12:32).
- **First mirror (26:09):** Mirror about the Right Plane with Bodies to Mirror, and both *Merge solids* and *Knit
  surfaces* **off**. That leaves 48 surface bodies and 2 solid bodies, and the two halves stay separate.

## GTR#13–#16: Diffuser mesh, exhaust shroud, tail lamps, grille, headlamps (OCR + 12 key frames)

- **#13, diffuser and exhaust:**
  - Diffuser opening return wall, in one feature (10:27): **Ruled Surface, Normal to Surface, 18 mm**, on six
    chained opening edges, with *Trim and knit* and *Connecting surface* on.
  - Exhaust shroud (18:39): **Thicken** of Surface-Extrude6, **10 mm**, Merge result, Selected bodies. An on-screen
    note says the other thicken side was chosen later.
  - **Diffuser mesh:**
    1. Two crossed sets of bars (Boss-Extrude + pattern; *Instances to Skip* seen).
    2. **Combine, Common** with an envelope body (24:23).
    3. **SurfaceCut** with **Surface-Offset5** trims the lattice to the bumper contour (28:30).
    4. Body-Delete/Keep removes the tools.
  - Knit with Merge entities and Gap Control (28:38).
- **#14, round tail lamps** (20:59–29:27):
  - Cut-Extrude1 and SurfaceCut7/8 open the lamp holes; Mirror4.
  - **Surface-Loft23–26** are the reflector rings inside the tube.
  - Offset/Fill pairs (Offset8 + Fill12 … Offset11 + Fill15) step the inner rings. All Contact, Merge result.
  - **Dome1–9** (4 mm and 1 mm) are the LED/lens bulbs on faces.
  - Thicken2–5 are the lens shells.
  - Mirror with Merge solids and Knit surfaces off (14:57).
- **#15, front grille and hood:**
  - The second hood vent comes from the mirror.
  - Split Line3/4, Boss-Extrude7/8, Surface-Knit6, Body-Move/Copy5, SurfaceCut10/11, Thicken6.
  - **Combine2, Subtract** (23:48).
  - A Fill with Contact on 8 edges, Merge result (0:37–1:05).
  - End: the full body with a grille mesh (25:42).
- **#16, headlamps:**
  - Lamp housing wall (8:58–10:38): **Ruled Surface3, Sweep type, 10 mm**, on a chain of 16 edges, then
    Surface-Knit7 (Merge entities, Gap Control).
  - Projector tubes: Boss-Extrude with Chamfer3–5 and Fillet6–9.
  - Projector lens (21:09): **Dome, Elliptical, 3 mm** on the tube end face.
  - Boss-Extrude13, Body-Move/Copy9, SurfaceCut12 and Body-Delete/Keep 5 (23:36–24:05).
  - Mirror5/9/10 (40:51).

## GTR#17–#19: Shut lines, mirror, intakes, liners, wing (an agent read #17/#18; #19 is mostly from OCR)

- **#17, shut lines (the author's method is cosmetic):**
  - Steps:
    1. Sketch the door edges on the Right plane.
    2. **Offset Entities 1.30 mm** gives a 1.3 mm band (4:45–6:51).
    3. **Split Line, Projection, "Single direction" off**, so one feature splits both car sides (Split Line7–12).
    4. Paint the band faces **black**, face by face (7:27).
  - There is no real gap, flange or roll.
  - The door handle is a slot in the same split sketch (13:06). The rear quarter line has a sketch fillet R5.
  - Sliver gaps between patches: trim with a sketch tool, fill with a Boundary Surface on Open Groups, then mirror
    (1:08–3:31).
  - Fender strake (29:50–33:38): Split Line13, Boundary-Surface57 between the two split edges, Surface-Loft27 to
    close the pointed end, Knit8, Mirror12.
- **#18, side mirror (solid):**
  - Stalk (0:36–7:38): a Ø13 Split Line circle on the door top and a Ø10 circle on an offset plane (Y 216), with
    3DSketch guides between them. **Boundary Boss (solid)** joins them. A Loft was tried first.
  - Housing = **intersection of two views** (8:34–13:34): Boss-Extrude15 from the front outline (Blind 536), then
    Cut-Extrude6 from the plan outline.
  - Then a glass recess cut, **Fillet 0.5 mm**, **Combine Add**, a side-profile cut, **Fillet 1.0 mm**, and Mirror
    bodies.
- **#18, lower intakes (20:09–25:21):**
  1. Trim the opening (sketch R5, mirrored).
  2. **Ruled Surface Sweep, 3–5 mm, direction = Front Plane**, for straight walls back along Z.
  3. Loft/Fill the back (Contact, Optimize on).
  4. Knit with Merge entities; surface fillet on the pocket edges.
- **#18, DRL strip (26:00–30:20):**
  1. Slot boss Up To Surface (Merge off).
  2. SurfaceCut by an offset of the pocket face; Delete/Keep.
  3. Offset Entities 3 mm, then Cut-Extrude 2 mm From Face for the lens cavity.
  4. LED dot bosses.
  5. Fill lens + Thicken.
- **#18, knit gaps (34:51):** **Surface-Knit17 needed Gap Control**. Tolerance 0.027 mm; gaps of 0.005–0.02 mm were
  found.
- **#18, hood-scoop vents (36:40–38:54):** trim a triangle, **Ruled Normal to Surface** walls, a Fill floor, Knit, a
  face fillet (about 0.5–1 mm), and Mirror.
- **#18, inner wheel-arch liners (39:22–41:34):** Ruled Surface8/9 inward from the arch lip edges, 3D-sketch end
  lines, Fill27/28 (Contact), Knit19/20.
- **#19 (OCR + 2 frames; details not read):** rear wing on Plane2/3 (Sketch189, 60/265 mm), Loft1 (solid), Delete
  Face, Surface-Offset 0 mm (a copy surface), **Thicken9/10 3 mm**, Surface-Extrude8 6 mm with SurfaceCut19,
  Fillets21–29 (0.5/0.3/0.2 mm), Knit22–28 and Mirror19 (up to 35:45).

## GTR#20–#22: Badges, wheel/tyre/brake, assembly

- **#20, badges** (separate solids, Merge off):
  - **Ring emblem:**
    1. Ø17 circle + Offset 2 mm on Back Plane → Boss-Extrude **Up To Surface** (the body knit), Selected bodies,
       Merge off (3:04).
    2. A planar cutting sheet (Surface-Extrude of a 110° line) → **SurfaceCut** the badge → Body-Delete/Keep
       (4:13–5:39).
    3. Fillet 1 mm; a Chamfer 0.5 × 45° added later by rollback.
  - **Engraved "NISSAN":** Sketch Text on a construction line → Cut-Extrude (10:52–11:42).
  - **Raised "GT-R"** (13:05–18:22):
    1. Sketch Text in Engravers MT 24 pt (about 5.9 mm) on two construction lines 6.2 mm apart.
    2. Boss-Extrude Up To Surface.
    3. **SurfaceCut by an Offset Surface of the body face**, so the letters keep a constant height on the curved
       panel.
    4. Delete/Keep, then Fillet 0.1 mm.
  - The front badge is the same, on a 1.5 mm offset of the grille strip (19:06–24:40). Appearances go on faces
    (28:08).
- **#21, wheel (new part):**
  - Rim (0:32–2:56): the section is an open polyline (width 80, lip R66). Offset with Cap ends, then Revolve 360.
  - **Spokes** (3:16–10:51):
    1. Y-spokes sketched on the face + a sketch circular pattern.
    2. Boss-Extrude both directions, 15 mm.
    3. **Cut-Revolve** of a 3-point-arc profile to dish the face.
    4. Cut-Revolve of the converted rim lines to trim the blades to the barrel.
  - Tyre (11:11–14:41): a mirrored half profile (OD 2 × 83, width 80, sidewall R52, shoulder R5). **Revolve-Thin**
    makes it a separate body.
  - **Tread** (15:01–26:24):
    1. A 5 × 12 block, Cut-Extrude From the tread face, 15 mm.
    2. **CirPattern**, then an **LPattern of the CirPattern** (3 rows).
    3. 0.8 mm angled sipes: Cut 1 mm From Face, CirPattern × 40.
  - Brake disc (26:36–35:12): a Ø70/Ø40 ring, 10 mm; vanes Up To Surface, CirPattern × 50; chamfer 0.5; Ø1.5
    cross-drill arcs in a CirPattern; a Cut-Revolve groove; a 5 mm hat.
  - Caliper (35:12–end, OCR only): Boss-Extrude 10 mm with auto-fillet corners, then Mirror.
- **#22, assembly** (**recorded in SolidWorks Premium 2025 SP1.2**, per the status bar at 7:34):
  - The car part "20" is mated Coincident to the assembly Front/Top/Right planes.
  - The wheel "21" is placed with **Distance mates** (Distance1–6) to the car planes and between wheel instances.
  - The other side is done with **Mirror Components**.
  - The window openings show dark (black appearance), not glass.

## GT-R synthesis (new vs `god-level-automotive-cad`)

**Already covered:**
- Sketch pictures on 4 planes
- Projected Curve, sketch on sketch
- Boundary Surface patches
- Shared neighbour edges
- Split Line to make edges
- Trim Surface for openings
- Half body + mirror

**New:**
1. Picture calibration by typed size plus an origin convention.
2. Pierce relations and Z-station construction lines, so a curve's two traces span the same range.
3. **Fill Surface (Contact, Optimize) for irregular n-sided patches** bounded by 3D sketches converted from the
   neighbours' edges.
4. **Loft as the fallback when a Boundary errors, and for long thin strips** (sill, A-pillar, sail).
5. Dimensioned spline tangent handles.
6. Arch lip = an extruded side sheet trimmed by a 12 mm band.
7. Vents and scoops = trim + Ruled Normal-to-Surface walls + Fill floor + knit + fillet.
8. Intake walls = **Ruled Surface Sweep along a plane direction**.
9. Diffuser return = Ruled Normal to Surface with Trim and knit.
10. Meshes = crossed bars → Combine Common → SurfaceCut by an offset surface.
11. Solids fitted to a curved body = Up To Surface boss + **SurfaceCut** by an offset or planar sheet +
    **Body-Delete/Keep**.
12. Mirror housing = two-view intersection extrudes; stalk = a Boundary Boss between a split circle and a top circle.
13. Projector lens = **Dome (elliptical)**; LED dots = Domes or small bosses.
14. Raised badge text at constant height.
15. Knit **Gap Control** for 0.005–0.03 mm gaps.
16. Mirror with Merge and Knit off keeps the halves separate.
17. Wheel spokes dished by Cut-Revolve; tread from an LPattern of a CirPattern.
18. Wheels placed by assembly mates + Mirror Components.

**Conflicts with our rules:**
- The author's shut lines are **cosmetic**: a 1.3 mm split band painted black. Our skill requires real 3–4 mm
  gaps, so the GT-R band is used only as the construction outline for the §2.2 cut.
- The author models at about 1:4.4; we stay 1:1.
- The author sets no tangency or curvature conditions anywhere (None/Contact), which matches the DB9/HUR
  observation.

**Version notes:**
- Recorded in SW 2021 (#1–#21) and SW 2025 (#22).
- Every feature used exists in SW 2018: Boundary, Fill with Optimize, Ruled Surface (including Sweep), elliptical
  Dome, Surface Cut, Delete/Keep Body, Combine, Knit Gap Control, Mirror Components, Revolve-Thin and Sketch Text.
- Still to check on 2018: the Sketch Picture *Enable scale tool* (unused here) and the Convert Entities inner-loop
  options.
- Selecting Open Groups (sub-chains) is interactive only. In the API, make each rail its own 3D sketch.
