---
name: fs-mod-to-cad
description: Turn a Farming Simulator (FS22/FS25) mod pack (tractor, combine, loader, implement) into a finished 1:1 SolidWorks CAD model with every mod detail, true smooth NURBS surfaces (no visible mesh), native round tubes/cylinders, crisp decals, round tyres and a watertight 1:32 3D-print kit. Use whenever the user gives a mod pack / .i3d / FS mod folder and asks for CAD, "make a CAD from the mod pack", "like the JD 8R / S790", or asks to smooth, detail, finish or print a mod-derived model.
---

# FS mod pack -> perfect SolidWorks CAD

Proven end to end on the JD 8R 2019 (2026-11-28; the user's verdict: "awesome, this output was great"). The template
project is `projects/JD 8R/`. Its `NOTES.md` has the full history; [reference.md](reference.md) lists every script,
how to call it, and the lessons.

## What the user expects (non-negotiable)
1. **Every detail of the mod is kept.** The mod geometry IS the vehicle ("real vehicle"). Never replace it with a
   from-scratch redesign that loses detail (a parametric redesign was tried and rejected for exactly this reason).
2. **No visible mesh, at any zoom, and none in a print.** The final surfaces are smooth NURBS (Catmull-Clark limit
   bicubic patches, written to STEP), not faceted STL bodies. Subdividing STL only makes facets smaller, which
   was rejected.
3. **Tubes and cylinders are truly round.** Detected hoses and rails become SolidWorks circular sweeps; detected
   prisms become analytic cylinders and cones. Low-poly cylinders inside the mesh are made round by the NURBS step
   (crease threshold 55 deg).
4. **Tyres fully round**, modelled by us (R1W chevrons, real sizes). No flat contact patch.
5. **Finish details from the store image:** vents black where the store image shows them black; stripe ends clean;
   decals crisp and raised; badge text readable.
6. Save every document in plain **Shaded** display (never "Shaded With Edges") with a front 3/4 view. Mesh-derived
   edges look like "only mesh".
7. **Renders (Blender) only after the user approves.** Work autonomously between stages. Do one variant fully, show
   it, then the others.

## Pipeline (per variant)
Layout: `projects/<Name>/` with `input/` (mod pack, store images), `scripts/`, `analysis/`, `cad/<variant>/`,
`exports/`, `NOTES.md`. Copy `projects/JD 8R/scripts/` as the starting toolkit and replace the hard-coded project
path (search for `projects\JD 8R`).

| # | Stage | Script(s) (in the JD 8R toolkit) |
|---|---|---|
| 1 | Decode the mod: shapes (cipher, merge-group bones), i3d scene, XML configs (default config, i3dMappings) | `scripts/fs/shapes_decode.py`, `build_reference_8r.py`, `variants_8r.json` |
| 2 | Reference npz (triangles, colour class, material id, path, group) in OUR frame | `build_reference_8r.py <VAR>` |
| 3 | Decals as raised 0.6 mm plates from the decal atlas (vectorised), badge text as 3D text, stand-in atlas if the base-game texture is missing | `decals_8r.py`, `text_decals_8r.py`, `make_atlas_2022.py` |
| 4 | Library parts the mod references but does not contain: tyres + rims, top links, lamps, beacons, tracks, bolts | `build_wheels_8r.py` (SW), `build_extras_8r.py` (SW), `extras_mesh_8r.py`, `tracks_8r.py`, `bolts_8r.py` |
| 5 | Tube and prism detection; parameters for native round geometry | `build_tubes_8r.py`, `build_prisms_8r.py`, then `scripts/finish/round_params_8r.py <VAR> <PRE>` |
| 6 | Floating pieces removed | `scripts/finish/float_8r.py <VAR>` |
| 7 | **Mesh -> smooth NURBS STEP** for every remaining mod group plus mesh-built extras (vents recoloured) | `scripts/nurbs/convert_8r.py <VAR> <PRE> --extras` (uses `subd_patches.py` + `stepw.py`) |
| 8 | SolidWorks: native round tubes and prisms | `scripts/finish/sw_round_8r.py VAR= PRE=` -> `cad/<VAR>/v3/<PRE>N_*` |
| 9 | SolidWorks: NURBS import | `scripts/nurbs/sw_import_nurbs.py VAR=` -> `cad/<VAR>/v4/<PRE>S_*` |
| 10 | Assembly: v4 + v3 + decals + extras + wheels at the hub nodes | `scripts/asm_8r.py VAR= NAME= PARTDIRS=[v4,v3,fs,extras] EXCLUDE=...` |
| 11 | Display + check: Shaded save, views, close-ups versus the store image | `scripts/finish/set_shaded.py`, `scripts/snap.py`, `as_opened.py` |
| 12 | 1:32 print kit (watertight, 3MF + zip) | `scripts/nurbs/run_kits_parts.ps1` (smooth-surface tessellation + per-part exports; edit its JOBS list). Avoid whole-assembly STL export on big models (it crashes SolidWorks). |

| 13 | Renders, only after approval (the user chose GLOSSY realistic for the 8R): Blender Cycles OptiX, studio + outdoor HDRI, 10 + 6 shots at 2560x1440 (about 25 s each on the RTX 4060) | `scripts/render/prep_render_8r.py` (tess n=4 + parts + wheels at the hubs) -> `blend_scene_8r.py` -> `run_render.ps1` |
| 14 | All file types: GLB / FBX / OBJ / USDZ / DAE / STL from the .blend; Parasolid `.x_t` of the whole assembly (works, ~1.7 GB); STEP as a PER-PART set (whole-assembly STEP export crashes SolidWorks) + README with wheel placements | `export_formats_8r.py`, `scripts/render/run_cad.ps1` -> `exports/deliverables/<TAG>/{renders,models,cad,print}` |

One-shot runner for stages 5-11 once stages 1-4 exist: `scripts/nurbs/run_v4.ps1 -VAR <variant> -PRE <prefix> -NAME <asm>`.

## Verification loop (every stage)
Snapshot the same views as the reference (`snap.py` with `ZOOM` boxes for close-ups) and compare with the store
image and the mod render (`render_ref.py` / `scripts/cad/refview.py`). Close-ups must cover the spots the user
inspects: hood sides, stripe ends, roof receiver, tyre bottoms, hoses. Fix the class of error in the script, then
re-run. Never hand-patch one part. Keep `NOTES.md` current.

## Time budget (JD 8R 2019 on this PC)
- decode + reference: about 1 h
- decals: about 30 min
- NURBS conversion: 15 s (292k faces)
- SolidWorks NURBS import: about 30 min (bodies chunked to <= 600 faces)
- assembly + checks: 15 min
- print kit: 10 min

Restart SolidWorks between variants. It grows to tens of GB over long import runs.
