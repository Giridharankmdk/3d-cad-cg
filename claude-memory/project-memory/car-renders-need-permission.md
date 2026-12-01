---
name: car-renders-need-permission
description: "Car builds — never run Blender/photoreal renders without the user's explicit go-ahead; finish the CAD first"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7e35d01b-53a9-4433-84ed-63e5e469204c
  modified: 2026-11-12T04:54:05.441Z
---

Do not run the render stage (Blender Cycles, export_parts for renders, test renders) on a car build until the user
explicitly approves it. The CAD must be complete and match the reference images first; renders are planned together
afterwards.

**Why:** On HellCat (2026-11-12) I went into test renders while the CAD still had sharp creased surfaces, a wrong
logo and wobbly window outlines; the user said "without my permission dont do the render part, once complete cad is
ready, will plan for that".

**How to apply:** In [[car-build-autonomous]] runs, stop the autonomous pipeline after the CAD + screenshot-verify
loop and ask before §5.1 renders. Spend the effort on CAD fidelity to the reference photos/blueprint instead
(see [[cad-screenshot-verify-loop]]).
