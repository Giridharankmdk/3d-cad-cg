"""Build s5_python.json: count the bracket body's topology via sw_run_python (no dedicated tool for this)."""
import json
from pathlib import Path
from collections import Counter  # noqa: F401  (used inside CODE)

CODE = r'''
from collections import Counter
part = typed(doc, "IPartDoc")
bodies = part.GetBodies2(C.swSolidBody, True) or ()
b = typed(bodies[0], "IBody2")
faces = typed_list(b.GetFaces(), "IFace2")
kinds = Counter()
loops = 0
for f in faces:
    s = typed(f.GetSurface(), "ISurface")
    kinds["plane" if s.IsPlane() else "cylinder" if s.IsCylinder() else "other"] += 1
    loops += f.GetLoopCount()
F, E = b.GetFaceCount(), b.GetEdgeCount()
V = len(b.GetVertices() or ())
rings = sum(typed(e, "IEdge").GetStartVertex() is None for e in b.GetEdges() or ())   # closed circles: no vertex
shells = 1
genus = shells - (V + rings - E + 2 * F - loops) // 2     # Euler-Poincare, one virtual vertex per ring edge
result = {"document": doc.GetTitle(), "solid_bodies": len(bodies), "faces": F, "edges": E, "vertices": V,
          "ring_edges": rings, "loops": loops, "face_types": dict(kinds), "genus_through_holes": genus}
'''

steps = [["sw_run_python", {"code": CODE, "doc": "bracket"}]]
Path(__file__).with_name("s5_python.json").write_text(json.dumps(steps, indent=1), encoding="utf-8")

