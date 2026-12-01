---
name: komatsu-930e-project
description: "Komatsu 930E-5 mining truck CAD from FS25_MCE mod (projects/FS25_MCE_Komatsu_930E5/), fs-mod-to-cad skill; 1.64M-tri mod needed path-paired NURBS"
metadata:
  node_type: memory
  type: project
  originSessionId: 8c5ce113-6e7e-4e57-922c-51effb41eddb
  modified: 2026-11-28T20:36:57.899Z
---

Started 2026-11-29. User: "refer to skill file of fs mod to cad, then do the complete CAD model" for
`projects/FS25_MCE_Komatsu_930E5` (mod pack in the project root). NOTES.md there is the status file.

**Why:** same treatment as the JD 8R ([[fs-mod-to-cad-skill]], [[jd-8r-pack-project]]): all mod detail, smooth NURBS,
native round tubes, Shaded, 1:32 kit; renders only after approval ([[car-renders-need-permission]]).
**How to apply / lessons:**
- The mod is 10x the 8R (1.64 M triangles). The 16 GB PC cannot take the 8R face ratio (2.4 NURBS faces per
  triangle). `scripts/nurbs/pathpair.py` (leftover triangles joined through quad strips) brings it to about 0.7.
  Use crease 30 deg on high-poly CAD-style mods.
- SolidWorks reached 12 GB committed after about 2,000 round features and then thrashed. Restart it between batches
  ([[sw-restart-allowed]]).
- The mod ships its own tyres and rims (rear duals 1,710 mm apart), so they are converted like the body.
- Store-image decals (blue KOMATSU, 930E badges) are missing in the mod. The mod atlas says 830E; the decals were
  synthesized.
- Delivered 2026-11-29 evening:
  - 12 full-detail sub-assemblies, plus a top assembly with all of them suppressed. The whole truck needs about 64 GB in SolidWorks.
  - The user chose to SKIP a simplified "light" whole truck. Merge, SpeedPak, LDR and decimation each cut memory by 20 % at most.
  - The 1:32 kit zip is done.
- SolidWorks memory on huge NURBS imports does not follow the face count. Don't re-test face merge or SpeedPak for this.
- PowerShell pitfall: `"$^"` inside a double-quoted argument expands, so a regex like `^$^` turned into "match all".
- Renders, all formats and STEP were approved and delivered 2026-11-29 19:05 in exports/deliverables/Komatsu_930E5 (16 renders, GLB/FBX/OBJ/USDZ/DAE/STL, 90-file STEP set in the truck frame, Parasolid per sub-assembly).
- 2026-11-30: the user then asked for a LITE whole truck that opens on this 16 GB laptop (outer look, engine not needed) and chose "clean smooth surfaces". Delivered in deliverables/Komatsu_930E5/cad/SolidWorks_K930E5_LITE: 99.5k faces, 79 components. Fresh open takes about 80 s, with a 3-7 GB working set; it works but is sluggish.
- Lite lessons (details in NOTES):
  - SolidWorks memory follows display triangles plus B-rep.
  - Simplified meshes give folded or sliver patches that SolidWorks tessellates 10x denser. Fix: Coons-blend the inner control points.
  - Parallel DispatchEx instances kill each other. Read NOTES before repeating that mistake.
  - The assembly's own image quality matters: Coarse means 93 mm on a 17 m truck and hides faces, so use a custom 30 mm.
  - Wheel parts are in the WHEEL frame: never use the truck box on them.
- 2026-11-30 evening: the user REJECTED lite v2 (holes in the dump bed/canopy, "cabin missing", wanted the engine's outer casing). Cause: CAD-tessellation slivers become degenerate patches; SolidWorks draws them with 0 triangles (holes) or 30k each. My own v2 snapshot already showed the canopy hole and I missed it: check the bed/canopy from above before delivering.
- LITE v3 (delivered 2026-11-30 21:30, same deliverables folder): scripts/k930/regionfit.py = ONE trimmed B-spline height-field (or plane) face per smooth CAD region of the ORIGINAL mesh, plus outside-visibility culling (Blender ray pass) that keeps the engine casing. 27.6k faces, opens in ~45-60 s at ~6-7 GB, 331 tiny undrawn faces in total. This region-fit method suits any CAD-derived mod mesh; candidate for the fs-mod-to-cad skill.
