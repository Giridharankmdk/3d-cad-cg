---
name: cad-parametric-not-mesh
description: "For FS-mod vehicles the user wants the S790 way (mod geometry kept with ALL details, then smoothed/finished); a parametric redesign that loses mod details is not wanted"
metadata:
  node_type: memory
  type: feedback
  originSessionId: b4301fd0-24c2-492a-b8d7-eb58e6c5f391
  modified: 2026-11-28T08:04:48.408Z
---

On 2026-11-28 (JD 8R 2019) the user complained that the mesh-import CAD showed triangles and was not printable, and
asked for a "redesign with the mesh as reference". I built a smooth lofted hood pilot, but it had lost the vents, grille
and lamps. The user then said: "go back to the chat of JD S790, you did a great job of adding all details; do it the
same here, finish everything perfect". Asked directly, they chose the "S790 way" over a full parametric redesign.

**Why:** every detail of the mod pack must survive. The user judges by completeness plus a smooth, clean finish.
**How to apply (S790 v3 recipe):**
- mod geometry as CAD;
- crease-aware subdivision of curved panels;
- limited dissolve of flat facets;
- tubes -> round sweeps, prisms -> true cylinders;
- floating-piece removal;
- crisp decals;
- watertight 1:32 print kit (Blender solidify + voxel);
- gallery; renders only on approval.
Don't switch to a from-scratch redesign unless the user asks for that explicitly. Confirm the direction when their
wording is ambiguous before starting multi-hour work. Related: [[jd-s790-combine-project]], [[jd-8r-pack-project]].
