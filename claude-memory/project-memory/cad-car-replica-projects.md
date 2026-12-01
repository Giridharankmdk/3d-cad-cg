---
name: cad-car-replica-projects
description: "User builds near-photoreal 1:1 car replicas in SolidWorks via the MCP server and car skills; projects live in projects/<car>/"
metadata:
  node_type: memory
  type: user
  originSessionId: c4546256-aaf4-4467-8fe7-79e9336cd931
  modified: 2026-11-11T20:02:01.150Z
---

Besides vibration fixtures, the user builds car-body replicas in SolidWorks through the `solidworks` MCP server and
expects close-to-real detailing (lamps, grilles, badges, wheels, tyre tread, panel gaps). They supply blueprints and
photos and expect the model to follow them; exterior dimensions must match the blueprint labels.

Car skills: `ultra-god-level-car-cad` (build a car from scratch) and `god-level-automotive-cad` (finish pass). The user
wants 1:1 maximum detail by default; a print copy comes later and only on request. New builds start from scratch
([[car-build-from-scratch]]). Earlier projects: `secret - 3d cad car/` (M4), `projects/bmw-m5/` (M5 v2.2),
`projects/M5/` (300 mm display model), `projects/Ultra BMW/` (M5, ultra skill, 2026-11-06: skin-chunk gaps/inlays,
wheels + brakes as separate parts in an assembly).

Operational lessons: SolidWorks memory grows fast on long builds (4 GB per loft build on 2026-11-05; 27 GB during the
Ultra BMW detail stages) and a low-memory dialog blocks every tool, so restart SolidWorks between heavy batches. The
MCP tool call returns after 180 s while SolidWorks keeps working: log to a file and wait on the log. See
[[cad-screenshot-verify-loop]].

Speed (user asked on 2026-11-06 why a day went by): the slow part was SolidWorks on a 2 GB full-history body
(10-18 min saves, 34 GB memory), not the MCP. Once the shell is final, work on a history-free Parasolid re-import
(Ultra BMW: 64 MB, ~20 s saves) and copy colours across by face matching. For photoreal renders the user wants
more than SolidWorks screenshots (no RealView: SW uses the Intel iGPU). Photoreal pipeline: portable Blender 4.2.23
in `CAD-3D/tools/` (user approved running it on 2026-11-06). Since 2026-11-12 the car-agnostic scripts live in the
skill: `.claude/skills/ultra-god-level-car-cad/scripts/render/` (export_parts -> make_render_config -> render_blender
-> export_package), documented in its reference §5.1. No Blender MCP needed. The user judged the black-void studio
renders "not like Cycles"; the outdoor HDRI road set (shadow catcher, per-shot HDRI rotation) is what reads as a
photo. They also want .blend (all parts) + single-object .fbx hand-offs. The user likes cinematic
videos and "wonderful finish" 4K stills as final deliverables. Follow-on rounds (such as the interior, started
2026-11-11) must leave the final model untouched and work on copies (`cad/interior/` in Ultra BMW).
