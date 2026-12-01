---
name: cad-screenshot-verify-loop
description: "After each modelling step in SolidWorks, screenshot the result and compare it with the reference photos/blueprint before moving on"
metadata:
  node_type: memory
  type: feedback
  originSessionId: c4546256-aaf4-4467-8fe7-79e9336cd931
  modified: 2026-11-04T20:16:47.098Z
---

After finishing each piece of CAD work (a feature group, a stage, a fix), take screenshots of the relevant views and
compare them against the user's reference photos and blueprint. If something does not match or looks poor, correct
it before moving on, then screenshot again.

**Why:** the user asked for this explicitly (BMW M5 v2 session, 2026-11-05), saying it helps recorrection and gives
better output. In that session the screenshot checks caught a tail-lamp colour that matched the paint, a plate pierced
by the bumper and an oversized spoiler. Build logs alone said "ok" for all three.

**How to apply:** in any SolidWorks/car or fixture modelling chat, follow each build stage or batch with views (front,
side, rear, 3/4 and close-ups where detail matters). Name the specific differences from the photos and fix them.
Don't report a stage as done on the strength of a clean build log alone. Related: [[cad-car-replica-projects]].
