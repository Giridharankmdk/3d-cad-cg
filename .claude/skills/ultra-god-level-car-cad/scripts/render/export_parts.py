# SolidWorks side of the photoreal pipeline (reference §5.1): export every part of the car to OBJ (one material group
# per appearance, via export_mesh.py) and read the assembly placements into <MESH_DIR>/instances.json.
# Run inside sw_run_python (the parts and the assembly must be open):
#   g = dict(globals()); g.update(PARTS=[("body", r"...\cad\Car_body.SLDPRT"), ("Wheel_F", r"...\Wheel_F.SLDPRT"), ...],
#                                 MESH_DIR=r"...\renders\mesh", ASM_PATH=r"...\cad\Car.SLDASM")
#   exec(open(r"<skill>\scripts\render\export_parts.py").read(), g)
# Small parts first, the big body last. The call returns at the 180 s tool limit while SolidWorks keeps going:
# poll <MESH_DIR>/export_log.txt until "done". Optional: ONLY=[keys], OVERRIDES={key: {body_name: material_key}}.
import json
import time
from pathlib import Path

MESH = Path(globals()["MESH_DIR"])
MESH.mkdir(parents=True, exist_ok=True)
LOG = MESH / "export_log.txt"
RENDER_DIR = Path(globals().get("SKILL_RENDER_DIR") or
                  r"C:\Users\Giridharan\Documents\CAD-3D\.claude\skills\ultra-god-level-car-cad\scripts\render")
SRC = (RENDER_DIR / "export_mesh.py").read_text()             # exec() has no __file__, so the path is explicit
PARTS = list(globals()["PARTS"])
only = globals().get("ONLY")


def log(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + msg + "\n")


log("start")
# 1. placements: identity components = "static" (already in the car frame), others = instances (wheels, brakes)
asm = globals().get("ASM_PATH")
if asm:
    a = typed(sw.GetOpenDocumentByName(asm), "IModelDoc2")
    by_stem = {Path(p).stem.lower(): k for k, p in PARTS}
    inst, static = [], set()
    for c in typed(typed(a, "IAssemblyDoc"), "IAssemblyDoc").GetComponents(True) or ():
        c = typed(c, "IComponent2")
        if c.IsSuppressed():
            continue
        key = by_stem.get(Path(c.GetPathName()).stem.lower())
        if key is None:
            continue
        d = typed(c.Transform2, "IMathTransform").ArrayData   # rows of R (row-vector convention), then T, scale
        R = [[d[j * 3 + i] for j in range(3)] for i in range(3)]          # column-vector rotation = transpose
        T = d[9:12]
        ident = all(abs(R[i][j] - (i == j)) < 1e-9 for i in range(3) for j in range(3)) and max(map(abs, T)) < 1e-6
        if ident:
            static.add(key)
        else:
            inst.append([key, [R[0] + [T[0]], R[1] + [T[1]], R[2] + [T[2]], [0, 0, 0, 1]]])
    (MESH / "instances.json").write_text(json.dumps({"instances": inst, "static": sorted(static - {"body"})}, indent=1))
    log(f"placements: {len(inst)} instances, static {sorted(static)}")
# 2. meshes
for key, path in sorted(PARTS, key=lambda kp: kp[0] == "body"):
    if only and key not in only:
        continue
    t0 = time.time()
    g = dict(globals())
    g.update(MESH_OUT=str(MESH / f"{key}.obj"), DOC_PATH=str(path), TESS_DEV=globals().get("TESS_DEV"),
             KEY_OVERRIDE=(globals().get("OVERRIDES") or {}).get(key, {}))
    try:
        exec(SRC, g)
        log(f"{key} ok {round(time.time() - t0)} s {g['result']['triangles']} tris groups {len(g['result']['groups'])}")
    except Exception as exc:
        log(f"{key} FAILED {exc!r}")
log("done")
