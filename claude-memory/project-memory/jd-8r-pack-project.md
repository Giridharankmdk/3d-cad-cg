---
name: jd-8r-pack-project
description: "JD 8R pack (projects/JD 8R/): three FS25 tractors (8R 2019, 8R 2022, 8RX tracks) built one by one as S790-style CAD; NOTES.md has the pipeline and decoder lessons"
metadata:
  node_type: memory
  type: project
  originSessionId: b4301fd0-24c2-492a-b8d7-eb58e6c5f391
  modified: 2026-11-28T09:35:35.355Z
---

Started 2026-11-28. User supplied `FS25_JohnDeere_8R_Pack` and asked for 1:1 SolidWorks CAD of all three tractors, one at
a time, with the mod's detailing, then "as like jd s790 do proper smoothening and detailing". Same treatment as
[[jd-s790-combine-project]] and [[jcb-backhoe-project]]; `projects/JD 8R/NOTES.md` is the status file.

**Why:** the user treats FS mods as the real vehicle; the look follows the store images.
**How to apply (lessons for any FS25 mod):** resolve XML node names through `<i3dMappings>` (index paths count
ReferenceNodes too); decode merge-group meshes (vertex flag 0x40+0x100 = 1-byte bone index, vertex in bone-local frame,
hidden bone hides vertices); base-game textures (`$data/...`) are not in mods: draw stand-ins or ask the user for them;
game-library parts (tyres, hubs, top links, lamps, beacons, crawler tracks) must be modelled. Restart SolidWorks between
machines (it reached 35 GB committed after ~2 h of STL imports). Drive SW over COM with `scripts/swrun.py` when the MCP
server is down. STL import hygiene: run `scripts/stl_clean.py` (drops degenerate facets) before `LoadFile4`, or
SolidWorks stops on a "facet normal problem" dialog. Never split Loop-subdivided output by index (its faces are corner-
ordered, so islands shatter into thousands of bodies); chunk by whole islands. Save mesh-derived parts and assemblies in plain "Shaded" (`scripts/finish/set_shaded.py`). In "Shaded With Edges" the
user sees every facet and judges the model as "only mesh". 2019 v3 (S790-way finish + 1:32 print kit) done
2026-11-28. Status 2026-11-28: all three assemblies
done, gallery `analysis/gallery/8R_pack_all.png`. Related: [[car-build-autonomous]], [[sw-restart-allowed]], [[car-renders-need-permission]].
