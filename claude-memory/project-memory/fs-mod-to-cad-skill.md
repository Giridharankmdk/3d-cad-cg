---
name: fs-mod-to-cad-skill
description: "When the user says \"make a CAD from the mod pack\" (any FS mod), follow the project skill .claude/skills/fs-mod-to-cad"
metadata:
  node_type: memory
  type: feedback
  originSessionId: b4301fd0-24c2-492a-b8d7-eb58e6c5f391
  modified: 2026-11-28T14:15:01.502Z
---

On 2026-11-28 the user approved the JD 8R 2019 v4 result ("awesome, this output was great") and asked to save the
method so that later they can just say "make a CAD from the mod pack".

The recipe is the project skill `.claude/skills/fs-mod-to-cad/` (SKILL.md + reference.md):
- all mod detail kept;
- every mod surface converted to smooth NURBS (`projects/JD 8R/scripts/nurbs/`), with no visible facets;
- native round tubes and cylinders;
- round tyres; vents black, clean stripe ends;
- saved in Shaded;
- 1:32 print kit.
The toolkit to copy is `projects/JD 8R/scripts/`.

**Why:** the user spent 10+ hours iterating to reach this quality and does not want to repeat the corrections
(triangles visible, faceted tubes, flat-cut tyres, grey vents, ragged stripe end, "Shaded With Edges").
**How to apply:** load the skill first, run the stages autonomously, show one variant and then do the rest.
Related: [[cad-parametric-not-mesh]], [[jd-8r-pack-project]], [[car-renders-need-permission]].
