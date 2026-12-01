---
name: jcb-backhoe-project
description: "JCB backhoe loader SolidWorks build from an FS mod (projects/JCB BackHoe Loader/), S790-v3 style pipeline; user choices: front GP + 750 rear bucket, stowed pose, 1:32 print"
metadata:
  node_type: memory
  type: project
  originSessionId: fc2b2b2a-bdc3-4cdc-be95-7f2cb91c1cb6
  modified: 2026-11-16T16:50:54.079Z
---

Started 2026-11-16 in `projects/JCB BackHoe Loader/` (NOTES.md = status). User supplied `FS26_JCBBackhoeLoader.zip`
and asked for the same treatment as [[jd-s790-combine-project]]: decode, mod geometry as CAD, smooth, detail,
3D-printable. Save only in that folder.

**Why:** user treats the mod as the real vehicle, like the S790.
**How to apply:** user chose front GP bucket + 750 mm backhoe bucket, road/stowed pose, 1:32 print kit. Decoder needed
a fix (null byte after material names). Run autonomously ([[car-build-autonomous]]); renders only after approval
([[car-renders-need-permission]]).
