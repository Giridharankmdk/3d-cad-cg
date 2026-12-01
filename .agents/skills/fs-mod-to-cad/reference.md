# fs-mod-to-cad: script reference and lessons

All paths are relative to the template project `projects/JD 8R/`.
- Python for mesh work: `C:\Users\Giridharan\AppData\Local\Programs\Python\Python310\python.exe` (numpy, scipy,
  trimesh, shapely, contourpy, PIL).
- SolidWorks scripts run INSIDE SolidWorks through `.venv` python:
  `& "C:\Users\Giridharan\Documents\CAD-3D\.venv\Scripts\python.exe" scripts\swrun.py <script.py> NAME=value ...`
  - globals available: `sw`, `typed`, `C`;
  - the .venv has no numpy, so SW scripts read JSON;
  - in PowerShell 5.1, quote list args: `'VIEWS=[iso_fr,left]'`.
- Blender 4.5 (`C:\Users\Giridharan\AppData\Local\Programs\Blender Foundation\blender-4.5.16-windows-x64\blender.exe -b --python x.py -- args`)
  is used for the print kit and for dissolve.
- Installing packages (e.g. OpenCASCADE) was refused by the permission system: everything is pure Python.

## Frame
- X lateral (+X = machine LEFT), Y up from the ground, Z forward; origin = ground under the front axle; mm.
- This PC's part template: Front Plane is normal to X, Right Plane normal to Y, Top Plane normal to Z, so model
  (x, y, z) = machine (X, Y, Z).
- The template "*Isometric" view is rotated. Use `views.set_view(g, "iso_fr")`.

## Stage scripts
| Script | Use | Notes |
|---|---|---|
| `scripts/fs/shapes_decode.py` | `.i3d.shapes` v10 decoder | Cipher from I3DCipher.cs. Vertex flag 0x40+0x100 = merge group: 1-byte bone index per vertex, vertex in the bone's local frame, hidden bone hides vertices. 0x40 alone = 4 weights + 4 indices. |
| `scripts/fs/build_reference_8r.py <VAR>` | reference npz + frame json | Configs in game order: inactive values of non-selected configs first, then the active one (default index 0). Node names resolve through `<i3dMappings>`; index paths count ReferenceNode/AudioSource/Dynamic nodes too. Colour = material `colorScale` (linear -> sRGB) + name rules. |
| `scripts/fs/export_subsystems_8r.py <VAR> <PRE>` | STL per subsystem x colour (old pipeline) | REMOVE env = masks of replaced triangles. |
| `scripts/fs/decals_8r.py <VAR> <PRE>` | decal plates | Texture per material id (`TEX_BY_MID`). HSV ink classes, binary opening, per-triangle atlas crop. Load npz members once (each access decompresses). |
| `scripts/fs/text_decals_8r.py` | badge text as 3D letters on the patch plane | Use when the atlas text is missing or garbled. |
| `scripts/finish/stripe_end_fix.py` | clean stripe tip | Some mod decal quads map to the WRONG atlas area (2019 stripe tip -> warning pictogram). Find them, drop them, continue the stripe band. Keeps a `.bak`. |
| `scripts/build_wheels_8r.py WHEELS=[...]` | tyres (R1W TM900 chevrons) + rims (SW features) | `FLAT=false` (default): round tyres. A flat patch at the mod hub height looked "cut like a plane". |
| `scripts/build_extras_8r.py` | top links, beacons, reflectors (SW features) | |
| `scripts/fs/extras_mesh_8r.py`, `tracks_8r.py`, `bolts_8r.py` | lamps / beacons, crawler tracks, hex bolts from bolt decals | Manifest sub `Extras`. `convert_8r.py --extras` smooths them. |
| `scripts/finish/round_params_8r.py <VAR> <PRE>` | runs the tube/prism detectors unchanged, dumps params JSON | Verifies the masks are identical. |
| `scripts/finish/sw_round_8r.py VAR= PRE= [ONLY=tubes/prisms]` | native round geometry | Prisms: `IModeler.CreateBodyFromCyl([c0, axis, r, L])` (8 values) / `CreateBodyFromCone([c0, axis, r0, r1, L])` + `CreateFeatureFromBody3`. Tubes: 3D-sketch spline (<= 40 pts) + `CreateDefinition(swFmSweep)` with `CircularProfile=True`, `CircularProfileDiameter`; the path sketch MUST be selected too. `sw_round_verify.py` checks the boxes (0.08 mm). |
| `scripts/finish/float_8r.py <VAR>` | floating pieces (port of S790 build_float) | cKDTree on 6 mm samples; pieces near the hubs exempt. |
| `scripts/nurbs/subd_patches.py` | `patches_from_mesh(T, crease_deg=55)` | Pairs triangles into quads; a CC split where triangles are left over. Exact CC limit for regular quads, fitted for irregular ones. Shared boundary curves bit-identical (watertight), G1 ~1e-6 deg, flat regions -> planes. 8-gon prism -> round within 0.06 %. |
| `scripts/nurbs/stepw.py` | `write_step(path, bodies)`, `validate`, `tessellate` | Pure-Python AP214: B-spline faces, planes, shared edges, open/closed shells, colours. |
| `scripts/nurbs/convert_8r.py <VAR> <PRE> [--extras] [--only ...]` | mod groups -> STEP | Same groups and masks as the old subdivision; vent groups -> black; each island becomes a body; bodies split into slabs of <= 600 faces (CHUNK). |
| `scripts/nurbs/sw_import_nurbs.py VAR= SKIP_EXISTING=` | STEP -> SLDPRT (colour, Shaded, iso view) | |
| `scripts/asm_8r.py VAR= NAME= PARTDIRS=[...] EXCLUDE=regex` | assembly at identity + wheels on the hub nodes | Close each part after adding it (SolidWorks crashed in AddComponent5 with many docs open). Delete stale `~$` locks. |
| `scripts/finish/set_shaded.py ASMS=[...] DIRS=[...]` | save docs in Shaded + iso view | |
| `scripts/snap.py DOC= VIEWS= OUT= [ZOOM=] [EDGES=1]` | tiled SaveBMP views | EDGES=1 shows facets (diagnostics). |
| `scripts/finish/run_print_kit.ps1 -VAR -ASM` | 1:32 kit | Assembly per-component STL with CUSTOM tessellation (pref 78=3, deviation 1 mm, angle 10 deg; "Fine" on NURBS gave 18 M tris and crashed Blender). `build_kit_8r.py` -> Blender `make_printable.py` (wall 0.8, voxel 0.22, adapt 0.35) -> `kit_3mf.py` -> zip. Tracked machines: body only. |

## Lessons (each cost time once)
- SolidWorks "facet normal problem" modal dialog blocks the import. Run `scripts/stl_clean.py` on every STL first
  (drops zero-area slivers, rewrites normals). `sw_dialog_ok.py` is the backup clicker.
- Never cut Loop-subdivided output into chunks by index (faces are corner-ordered, so islands shatter into
  thousands of bodies). Chunk by whole islands.
- SolidWorks STEP import time grows steeply with BODY size: the hood (12k faces in 3 bodies) took 606 s; 7.7k faces
  in 189 bodies took 38 s. Keep bodies <= ~600 faces.
- STL import: SolidWorks makes one face per triangle (import type 2). An OBJ with n-gons keeps planar n-gons but
  splits concave ones and leaves slivers. Not worth it: go to NURBS.
- The user inspects in "Shaded With Edges". Mesh bodies then show every facet. Save docs in plain Shaded.
- FS base-game textures (`$data/...`) are not in mods. Draw a stand-in atlas from the store image, or ask the user for
  the file.
- Merge-group (skinned) meshes appear metres away until decoded with bone frames.
- SolidWorks reached 35 GB committed after ~2 h of imports. Restart it between variants (allowed). A COM
  "remote procedure call failed" means SolidWorks died: restart and rerun (the scripts are restart-safe with
  SKIP_EXISTING).
- Whole-assembly STL export crashes SolidWorks on heavy v4 assemblies (RPC failed, 0 files), even in a fresh instance
  (2022: 371k faces + bolts). PREFERRED print-kit route: `scripts/nurbs/run_kits_parts.ps1`. It needs no assembly
  export:
  - body = `convert_8r.py --extras --tess 3` (smooth-surface mesh, 3x3 samples per patch) + tube/prism STLs +
    SolidWorks extras exported one part at a time (`export_parts_stl.py`);
  - `build_kit_parts.py` -> Blender `make_printable.py`.
  The 2022 body came out at 3.2 M tris and was watertight in 16 s.
- PowerShell variables are case-insensitive: `foreach ($j in $J)` overwrites the list `$J`, so a second loop over
  `$J` silently skipped the 2019. Use distinct names (`$JOBLIST` / `$job`).
- Glossy render materials:
  - paint: roughness 0.22, clear coat 1.0, coat roughness 0.04;
  - chrome: metallic 1, roughness 0.06;
  - silver: metallic 0.85, roughness 0.28;
  - rubber: roughness 0.82;
  - interior: satin;
  - glass: transmission.
  The mod green reads lime under glossy studio light, so use JD green (47,118,40). Studio exposure -1.3, outdoor -0.6
  (Standard view transform).
- PowerShell 5.1: `Where` on ConvertFrom-Json arrays can match everything. Read files written by PowerShell with
  utf-8-sig (BOM).
- A from-scratch parametric redesign (lofts through measured sections) gives clean surfaces but LOSES mod detail.
  The user rejected it. Use it only if the user explicitly asks for a redesign.
