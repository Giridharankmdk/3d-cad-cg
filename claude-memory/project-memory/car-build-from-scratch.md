---
name: car-build-from-scratch
description: "For a new car build with the car skills, derive everything from the user's blueprint/photos; don't reuse an earlier project's sections, calibration or scripts"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 712a397c-3718-4e51-b08f-dd8bcd5bfe3f
  modified: 2026-11-06T08:11:34.668Z
---

When the user asks for a new car model with the ultra-god-level-car-cad (or god-level) skill, build it from scratch
following the skill: calibrate the blueprint from its own dimension lines, trace the curves yourself, write fresh
scripts in the new project folder. Do not copy section tables, calibration constants or helper scripts from an earlier
project (for example `projects/bmw-m5/v2`), even when the blueprint is identical.

**Why:** in the Ultra BMW session (2026-11-06) the user stopped me mid-task: "dont take reference from v2.2, design
and better start from scratch for this skill set follows". They want each skill run to be an independent build that
shows the skill's method, not a port of an older result.

**How to apply:** read old projects only to learn about the PC/environment if needed, never as a data source. Say in
the notes that everything was derived in the new project. Related: [[cad-car-replica-projects]], [[cad-screenshot-verify-loop]].
