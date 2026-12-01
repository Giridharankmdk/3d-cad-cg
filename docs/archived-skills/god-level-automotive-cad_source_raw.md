## name: car-body-cad
description: Build a 100% production-accurate, 3D-printable hyper-detailed car body in SolidWorks 2025 via COM/Python API from blueprints and reference photos. God-level detail covering micro-features, optical assemblies, badging, tire tread grooves, rim lug nuts, wheel center caps, tire sidewall branding, air intakes, grills, sunroof, and zero-defect STEP/3MF/STL export.

# Master Guide: God-Level Automotive CAD & 3D-Printable Surface Engineering (SolidWorks 2025)

This skill specification governs the automated and programmatic construction of hyper-realistic, production-grade automotive models in SolidWorks 2025. Every detail must be engineered to match the real production vehicle with zero geometric compromise, ensuring 100% fidelity for Class-A surfacing, photorealistic rendering, and precise scale 3D printing.

## 0. Standing Directives & Philosophy

1. **God-Level Fidelity ("Pakka Finish"):**
   * No flat-printed textures, split lines masquerading as panel gaps, or simplified low-poly features.
   * Every grill mesh, air curtain, DRL element, exhaust tip, caliper line, badging contour, wheel spoke, **tire tread block, rim lug nut, center logo cap, and tire sidewall lettering** must exist as physical 3D geometry.
   * Zero visible open surface boundaries (`Zero Surface Discontinuity`). The entire shell must thicken or knit into a manifold, water-tight solid body ready for FDM/SLA/SLS 3D printing.

2. **Dual-File Architecture (Full Scale & 300 mm Scale Model):**
   * Build the master part at full size in millimeter units (`MMGS`) adhering to blueprint dimensions.
   * Scale the entire multi-body model down to a precise $300\text{ mm}$ length scale model (`1:16` nominal scale).
   * Maintain zero wall-thickness violations ($>1.2\text{ mm}$ minimum wall thickness on the $300\text{ mm}$ scale model to ensure printable structural integrity).

3. **SolidWorks 2025 Target Environment:**
   * Uses SolidWorks 2025 API features (improved surface performance, advanced multi-body boolean operations, enhanced 3MF mesh export with native material/color mapping).
   * Timeout threshold set to `SW_TOOL_TIMEOUT=3600` for complex feature trees.

4. **Workspace Isolation & Privacy:**
   * Keep all assets, scripts, inputs, and intermediate outputs inside dedicated workspace directories (e.g., `secret - 3d cad car/`). Never publish artifacts or commit sensitive files outside the project root.

## 1. Blueprint Calibration & Multi-Angle Alignment

### 1.1 Precision Canvas Mapping

* Calculate pixel-to-millimeter ratio using the maximum bumper-to-bumper span:
  $$\text{Scale } (S) = \frac{\text{Known Bumper-to-Bumper Length (mm)}}{\text{Pixel Span across Side View (px)}}$$

* Cross-calibrate across four primary orthographic views:
  * **Side View:** Ground row ($Z = 0$), front bumper ($X = 0$), wheel centers ($Z_{\text{wheel}}$).
  * **Plan View:** Centerline ($H = 0$), maximum width including/excluding side mirrors.
  * **Front View:** Ground contact line, center column ($H = 0$), roof peak ($Z_{\text{max}}$).
  * **Rear View:** Diffuser ground line, center column ($H = 0$), track width ($H_{\text{track}}$).

## 2. Class-A Surfacing & Micro-Feature Engineering

### 2.1 Main Shell Lofting & G2/G3 Continuity

* **Section Control:** Construct 29+ longitudinal stations along the $X$-axis using 5-degree or 7-degree **Style Splines** controlled by minimum control points.
* **Continuity Enforcement:** Adjoining loft patches must be constrained with **G2 (Curvature Continuous)** or **G3 (Torsion Continuous)** constraints across mirrored planes and roof-to-fender junctions.
* **Inspection:** Verify reflection lines using Zebra Stripes (`View > Display > Zebra Stripes`). Reflection bands must sweep without breaks, pinches, or sudden sharp directional turns across all hood, pillar, and fender transitions.

```
          ROOF / A-PILLAR PROFILE
            /~~~~~~~~~~~~~~~~~~\
           /   G2/G3 Smooth     \
  FENDER  /    Continuity        \  FENDER
   _____-'                        `-_____
```

### 2.2 Physical 3D Panel Shut-Lines & Seals

* Do not rely on 2D split lines on the surface shell.
* **Cut Geometry:** Create $0.8\text{ mm} - 1.2\text{ mm}$ radius **Swept Cuts** along door, hood, trunk, and fuel-cap outlines.
* **Return Flanges:** Add $90^\circ$ inward sheet metal return flanges ($8\text{ mm} - 12\text{ mm}$ depth) using **Ruled Surface** (`Insert > Surface > Ruled Surface`).
* **Rubber Weather Strips:** Model a secondary $1.0\text{ mm}$ extruded black rubber seal inset inside the shut-line channel.

## 3. Comprehensive Feature-by-Feature Detailing

### 3.1 Front Fascia, Grills & Air Intakes

* **Kidney / Front Grille:**
  * Model primary outer bezel trim with chrome or gloss black appearance.
  * Cut real 3D pass-through pockets into the fascia.
  * Array individual 3D grille vertical slats and internal honeycomb mesh grids ($1.5\text{ mm}$ strand thickness).
* **Air Curtains & Lower Vents:**
  * Build functional air ducts that curve inward into the front wheel well rather than blank flat face cuts.

### 3.2 Headlight & Tail Light Optical Clusters

* **Front Headlamps:**
  1. **Recessed Cavity:** $2.0\text{ mm} - 4.0\text{ mm}$ deep stamped mounting pocket behind the fender edge.
  2. **Internal Bezels:** Tiered internal housings with textured matte black and chrome parabolic reflectors.
  3. **Projector Optics:** 3D spherical glass projector bulbs ($n = 1.49$) with internal LED light channels.
  4. **DRL Light Guides:** 3D swept acrylic light tubes running along the upper housing perimeter.
  5. **Outer Cover Lens:** Thickened ($2.0\text{ mm}$) transparent polycarbonate shell fitted flush to body panel lines.
* **Rear Taillights:**
  * Multi-piece assembly featuring L-shaped or geometric LED light guides, red tinted outer lenses, dark smoked accent housings, and reverse light clear inserts.

```
 [ Outer Lens (Clear / Tinted Glass) ]
   |-- [ Rubber Surround Seal (Black) ]
   |-- [ Step Bezel Structure (Matte Black / Carbon) ]
       |-- [ DRL Tube / Light Guide (Frosted Acrylic) ]
       |-- [ LED Projector Bulbs (Solid Sphere) ]
       |-- [ Reflector Bowl (Parabolic Chrome) ]
```

### 3.3 Windshield, Windows, Sunroof & Carbon Roof

* **Glass Panels:** Offset glass faces by $1.5\text{ mm}$ inward from outer bodywork.
* **Frits & Seals:** Model the perimeter black ceramic frit band ($15\text{ mm} - 20\text{ mm}$ border width) along windshield and rear glass edges. Add raised rubber window trim along beltlines and roof rails.
* **Sunroof / Panoramic Roof:**
  * Cut distinct roof opening with a $1.2\text{ mm}$ perimeter panel gap.
  * Model glass sunroof panel, rubber weatherstrip surround, and internal shade track recessed $2\text{ mm}$ into the roof structure.

### 3.4 Side Mirrors, Handles & Badging

* **Side Mirrors:** Multi-piece construction comprising lower mirror stalk, body-colored top housing cap, aerodynamic winglet trim, matte black base plate, and a $0.8\text{ mm}$ thick mirrored glass insert ($n = 2.5$).
* **Door Handles:** Model flush-fitting or recessed pull-type 3D handles with finger pockets cut into the door skin.
* **Emblems & Badging:**
  * Recreate 3D raised OEM logos (e.g., BMW roundel) using multi-tier extruded rings, center badge faces, and metallic lettering embossed by $0.5\text{ mm}$.

### 3.5 Aerodynamics, Spoiler & Rear Diffuser

* **Trunk Lip / Rear Spoiler:** Independent 3D body with a $0.8\text{ mm}$ gap channel or integrated G2 continuity flange attached to trunk lid.
* **Rear Diffuser:** Functional aerodynamic lower bumper valence with vertical splitter fins ($2^\circ$ draft angle) and honeycomb center mesh insert.
* **Exhaust Assembly:** Quad double-walled stainless steel or carbon-sleeved exhaust tips extending $12\text{ mm}$ past the diffuser plane, complete with inner perforation holes.

### 3.6 Hyper-Detailed Wheel, Tire & Brake Assemblies

* **3D Tire Tread Geometry:**
  * Model a revolved spline base tire body.
  * Cut real 3D longitudinal water channels ($3.0\text{ mm} - 4.5\text{ mm}$ depth).
  * Use **Circular Pattern** (`Insert > Pattern/Mirror > Circular Pattern`) to array 3D lateral tread blocks, sipes, and shoulder grooves around the full $360^\circ$ circumference.
* **Tire Sidewall Branding & Logos:**
  * Create arc-aligned text and brand logo sketches on a plane tangent to the tire sidewall.
  * Use the **Wrap Feature** (`Insert > Features > Wrap`) set to **Emboss** ($0.5\text{ mm}$ height) onto the curved sidewall surface (e.g., Michelin / Pirelli logo, tire sizing `275/35 ZR20`, radial specifications).
* **Rims & Lug Nuts:**
  * Deep concave multi-spoke wheel face with spoke edge fillets ($0.5\text{ mm}$).
  * Model 5 physical hexagonal lug nut bodies (M14 thread size equivalent) inset into counterbored lug holes on the wheel hub.
  * Model a distinct center hub cap disk embossed with the 3D brand emblem logo.
  * Add a physical $3\text{ mm}$ 3D valve stem body protruding from the inner rim barrel.
* **Brakes:** Ventilated cross-drilled rotor discs placed inside wheel drums, paired with multi-piston painted brake calipers featuring branded embossing.

```
           TIRE CROSS-SECTION & HUB DETAIL
     +-----------------------------------------+
     |   3D Tread Channel (4.5mm Extruded Cut) |
     |  |||   |||   |||   |||   |||   |||      |
     +--+ +---+ +---+ +---+ +---+ +---+ +------+
     |  Sidewall Embossed Logo & Size Text     |
     +-----------------------------------------+
       \   Concave Wheel Spoke Array          /
        \  [Lug Nut] [Center Logo Cap] [Valve] /
         |===================================|
         |    Ventilated Brake Rotor Disc    |
```

## 4. SolidWorks 2025 API Scripting & Automation Protocol

### 4.1 Execution Standard (COM / Runner)

Execute builds through the SolidWorks 2025 COM runner (`swrun.py`) under controlled single-session environments.

```powershell
# SolidWorks 2025 Extended Timeout & Keepalive Settings
$env:SW_TOOL_TIMEOUT="3600"
uv run python ..\..\fixtures\ZB\analysis\_work\swrun.py build_car2.py
uv run python ..\..\fixtures\ZB\analysis\_work\swrun.py repaint.py
uv run python ..\..\fixtures\ZB\analysis\_work\swrun.py export2.py
uv run python shot.py v11 fl fr rr low side front rear top
```

### 4.2 Critical Scripting Rules & API Safeguards

1. **Split Line Feature Rules:**
   * Sketch must be selected at **Mark 4**, face targets selected at **Mark 1**.
   * Always verify that the last created feature is of type `PLine`.

2. **Multi-Body Mirroring:**
   * Pass bodies at **Mark 256** and mirroring plane at **Mark 2** into `InsertMirrorFeature2`.

3. **Face Selection & Ray Painting:**
   * Do not rely on `IFace2.GetBox` alone as it may return untrimmed surface boxes. Use tessellation triangle vertices (`GetTessTriangles`) to construct tight face bounding boxes.
   * Filter ray hits against exact body targets (`SelectByRay`) to prevent paint bleeding between adjacent components.

4. **Scale Model Conversion:**
   * Pre-select **ALL** solid and surface bodies before executing `InsertScale`.
   * Scaling factor formula:
     $$S_{\text{scale}} = \frac{300.0\text{ mm}}{\text{Overall Union Length (mm)}}$$

## 5. 3D Print Preparation & Manifold Solid Validation

To ensure 0-difference physical printing capability:

1. **Solid Body Knitting:** Knit all external skin surfaces (`Insert > Surface > Knit`) with **Try to Form Solid** enabled.
2. **Min Wall Thickness Guard:** Verify that no body section falls below $1.2\text{ mm}$ wall thickness on the $300\text{ mm}$ scale model.
3. **Internal Cavity Clearance:** Ensure light housings, wheel wells, and grill cavities are solid or have clean internal backing walls to prevent hollow mesh errors.
4. **Water-Tight STEP, 3MF & STL Export:**
   * Export scale model to binary STL with fine angle ($<5^\circ$) and deviation ($<0.005\text{ mm}$) parameters.
   * Export to **3MF** format (`.3mf`) with native SolidWorks 2025 color and multi-material body data embedded for multi-color 3D printers (e.g., Bambu Lab / Prusa / Stratasys).
   * Export high-precision STEP (`AP214` or `AP242` standard) for CNC/industrial production.

## 6. Master Quality Inspection Checklist

Prior to finalizing any vehicle build, confirm every quality standard:

* \[ \] **G2/G3 Curvature Surfaces:** Zero reflection breaks or pinch lines under Zebra Stripe evaluation across hood, roof, and side panels.
* \[ \] **Physical Panel Gaps:** Hood, doors, trunk, and fuel door feature real $1\text{ mm}$ swept cut gaps with rounded highlight edges.
* \[ \] **Complete Light Optics:** Transparent lenses disclose internal 3D projector bulbs, DRL light tubes, and chrome reflector bowls.
* \[ \] **Full Aerodynamics & Grills:** Grilles feature physical 3D mesh patterns, and rear diffuser displays functional vertical fins and 3D exhaust tubes.
* \[ \] **3D Tires & Lug Nuts:** Tires feature arrayed $360^\circ$ tread block cuts, embossed sidewall logos/text, physical hex lug nuts, and center cap emblems.
* \[ \] **Window & Glass Seals:** Windows include ceramic frit borders, rubber trim seals, and detailed side mirrors.
* \[ \] **Water-Tight Solid Body:** Model converts into a single manifold solid or cleanly fitted multi-body assembly ready for 3D printing (STL/3MF/STEP) without non-manifold edge errors.