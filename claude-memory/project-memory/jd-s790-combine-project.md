---
name: jd-s790-combine-project
description: "John Deere S790 combine 1:1 SolidWorks build (projects/JD S790/): v3 = FS25 mod geometry decoded and imported as BREP; user calls the mod 'the real vehicle'"
metadata:
  node_type: memory
  type: project
  originSessionId: 6e8cd579-b9e4-4d9f-aa5d-9a56fd971dba
  modified: 2026-11-15T08:35:58.920Z
---

First non-car machine build: `projects/JD S790/` (NOTES.md = status and pipeline). v2 = our parametric parts
(`cad/S790.SLDASM`, wheelbase 3,840 from the user's AI-made sheets). On 2026-11-15 the user supplied an FS25 mod zip
(`input/FS25_johnDeereS790_EU.zip`); its decoded mesh is, in the user's words, "the real vehicle", and the user asked to
rebuild the CAD to match it, using the mesh details directly. v3 = `cad/S790_v3.SLDASM`: body, cab, tank, auger,
feederhouse, rear, axles and ladder imported from the mod as BREP bodies (`cad/fs25/FS_*`, per subsystem and colour),
decals turned into geometry, plus our tyres/rims at the mod wheel stations and our 635FD header (user: "header is so good").

**Why:** the mod geometry overrides the user's earlier sheets (wheelbase 3,530, not 3,840).
**How to apply:** treat the mod as the dimensional reference. Pipeline scripts are in `scripts/fs25/`. SolidWorks STL
import of about 30k triangles with many separate pieces takes about 6 min. With about 60 documents open, SolidWorks hits low
resources (load error 2097152): close windows and restart. Related: [[car-build-autonomous]],
[[cad-screenshot-verify-loop]], [[sw-restart-allowed]].
