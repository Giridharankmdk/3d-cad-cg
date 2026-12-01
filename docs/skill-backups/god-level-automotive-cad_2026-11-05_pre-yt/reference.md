# Reference: god-level automotive CAD (SolidWorks 2018, 1:1 maximum detail)

Full procedures for the stages in [SKILL.md](SKILL.md). Merged from the user's god-level source spec and the
former `solidworks-photogrammetry` guide (both archived in `docs/`).

Status tags: **[verified]** means it worked in the M4/M5 builds. **[untested]** means it hasn't been tried on this
SolidWorks 2018 install yet: try it, and fall back if it fails. **[manual]** means it's a UI-only check for the user.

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

## 1. Blueprint calibration & multi-angle alignment

### 1.1 Canvas setup

1. New part in MMGS. Planes: Front (front view), Right (side view), Top (plan view), and an offset rear plane at
   the full vehicle length (for example 4,980 mm).
2. Insert a Sketch Picture on each plane (`Tools > Sketch Tools > Sketch Picture`). **[untested via API]**
   Fallback **[verified]**: overlay the blueprint images on screenshots in Python (`projects/bmw-m5/v2/overlay.py`).
3. Scale each canvas from known real-world dimensions:

       Scale (S) = Known Bumper-to-Bumper Length (mm) / Pixel Span across Side View (px)

   Cross-check S against the wheelbase, the overall width (body, and mirror to mirror) and the overall height.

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

## 2. Class-A surfacing & panel engineering

### 2.1 Main shell lofting & continuity

Continuity levels:
- **G0 (position):** the patches touch; a visible crease.
- **G1 (tangent):** smooth angle; reflections kink across the seam.
- **G2 (curvature):** the target for main body panels.
- **G3 (torsion):** for hood centrelines and flagship shoulders.

Procedure:
- **Section control:** 29+ stations along X. Use 5th- or 7th-degree Style Splines with minimal control points
  (`Insert > Curve > Style Spline`) **[untested via API]**. Fallback **[verified]**: through-point splines
  (`CreateSpline2`) from a sections table (`m5_sections.py`), with creased sections at character lines.
- **Continuity:** aim for G2 between adjoining patches (mirror plane, roof-to-fender, front/rear loft junction).
  The 2018 loft API has no "curvature to face" option, so lofts join with normal-to-profile = **G1 [verified]**.
  To reach G2, try a Boundary Surface with Curvature-to-Face conditions **[untested via API]**. If that fails,
  build G1, smooth the junction by placing the section rows well, and tell the user G2 is unmet.
- **Inspection [manual]:** Zebra Stripes (`View > Display > Zebra Stripes`). The bands must flow without breaks,
  pinches or sharp turns over the hood, pillars and fenders. Ask the user to check; don't claim it yourself.
  Automated proxy: shaded screenshots at grazing angles, checked for visible kinks.

### 2.2 Physical panel shut-lines & seals

Real cars are assemblies of stamped panels with depth, never 2D lines.

1. **Gap contour:** project the outline onto the body (`Insert > Curve > Projected`, or a 3D sketch).
2. **Split panels:** Split (`Insert > Features > Split`) or Trim Surface separates the shell into hood, fenders,
   doors, trunk and fuel door.
3. **Real gap: 3.0–4.0 mm.** Offset each adjoining edge 1.5–2.0 mm inward (Offset Surface or Swept Cut).
   Fallback **[verified]**: swept or pocket cuts along door, hood, trunk and fuel-cap outlines.
4. **Return flanges:** 90° inward flanges 8–12 mm deep, using Ruled Surface (`Insert > Surface > Ruled Surface`,
   Normal to Surface or Tapered to Vector) **[untested via API]**.
5. **Edge rolls:** a 0.8–1.2 mm constant-radius fillet on every cut panel edge. This creates the highlight rim
   seen on real cars.
6. **Weather strips:** a 1.0 mm black rubber seal set inside the gap channel.

## 3. Feature-by-feature detailing

### 3.1 Front fascia, grilles & air intakes

- **Kidney / front grille:**
  - An outer bezel trim (chrome or gloss black).
  - Real 3D pass-through pockets cut into the fascia, with a dark backing wall behind (no see-through to the void).
  - Individual 3D vertical slats in an array, and honeycomb mesh grids (1.5 mm strand thickness).
- **Air curtains & lower vents:** ducts that curve inward into the front wheel well, not blank flat face cuts.

### 3.2 Headlight & taillight optical clusters

Layer stack, outside to inside: outer lens (clear or tinted) → rubber surround seal → stepped bezel (matte black
or carbon) → DRL light guide (frosted acrylic) → LED projector (solid sphere) → reflector bowl (parabolic chrome).

- **Front headlamps:**
  1. **Recessed housing pocket:** 1.5–4.0 mm deep, cut into the fender or bumper behind the panel edge
     (Cut-Extrude or Surface Trim).
  2. **Outer lens:** an independent surface body matching the body envelope, thickened 2.0–2.5 mm inward,
     transparent polycarbonate, fitted flush to the panel lines.
  3. **Internal bezels:** tiered step housings with textured matte black and carbon areas.
  4. **Projector optics:** solid spherical projector lenses, with chrome reflector bowls behind them (a revolved
     parabola, y = ax²) and internal LED channels.
  5. **DRL light guides:** swept acrylic tubes along the upper housing edge, with internal micro-grooves (a linear
     pattern of swept cuts).
- **Rear taillights:** multi-piece assembly with L-shaped or geometric LED light guides, red-tinted outer lenses,
  smoked accent housings and clear reverse-light inserts.
- Lesson **[verified]**: give the lens a colour distinct from the body paint. On the M5, a red tail lens that
  matched the red paint made the lamp vanish, and only the screenshot check caught it.
- Note: lens internals only show when the lens appearance is transparent. With opaque painted glass, model them
  anyway (1:1 maximum detail), but the lens must then be transparent for the detail to be visible.

### 3.3 Windshield, windows, sunroof & carbon roof

- **Glass panels:** offset 1.5 mm inward from the outer bodywork.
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
- **Rear diffuser:** a functional lower valence with vertical splitter fins (2–3° draft) and a honeycomb centre
  insert. Cut pass-through openings with surround trim bezels for the exhaust.
- **Exhaust:** quad double-walled stainless or carbon-sleeved tips, hollow, passing through the diffuser openings
  with clearance and extending 10–15 mm past the diffuser plane, with inner perforation holes.

### 3.6 Wheel arches, wheels, tyres & brakes

- **Rolled arch lips:** a curve along the wheel opening, then a Swept or Ruled Surface 5–8 mm inward, a 3 mm
  transition fillet to the fender, and a dark molded plastic fender liner inside the arch to block the view into
  the empty body.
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
