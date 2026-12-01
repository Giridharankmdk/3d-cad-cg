# Package a rendered car scene for hand-off:
#   <out>/<name>_parts.blend  : every part a separate, named mesh object (wheel/brake instances made real),
#                                    collections per part, all materials, packed HDRI, cameras + world kept
#   <out>/<name>.fbx                 : the whole car joined into ONE object (material slots kept)
#   blender -b <scene.blend> -P export_package.py -- <out_dir> <name>
import sys
from pathlib import Path

import bpy

_a = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(_a[0])
NAME = _a[1] if len(_a) > 1 else "Car"          # car name: <NAME>_parts.blend, <NAME>.fbx, joined object name
OUT.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
cars = bpy.data.collections["Car"]


def deselect():
    for o in bpy.context.view_layer.objects:
        o.select_set(False)


# 1. make the wheel / brake collection instances real objects, one collection per instance
for inst in [o for o in cars.objects if o.instance_type == "COLLECTION"]:
    src = inst.instance_collection
    coll = bpy.data.collections.new(inst.name)            # e.g. Wheel_F_0
    cars.children.link(coll)
    for o in src.objects:
        c = o.copy()
        c.data = o.data                                   # share mesh data (same part)
        c.matrix_world = inst.matrix_world @ o.matrix_world
        c.name = f"{inst.name}__{o.name}"
        coll.objects.link(c)
    bpy.data.objects.remove(inst)
for name in [c.name for c in bpy.data.collections if c.name.endswith("_src") and c.name not in
             [ch.name for ch in cars.children]]:
    src = bpy.data.collections[name]
    for o in list(src.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(src)

# 2. readable names for the body / interior / chassis objects (part__material)
for ch in cars.children:
    part = ch.name.replace("_src", "")
    ch.name = part
    for o in ch.objects:
        if "__" not in o.name:
            o.name = f"{part}__{o.name}"

car_objs = [o for o in cars.all_objects if o.type == "MESH"]
print("PARTS", len(cars.children), "objects", len(car_objs), flush=True)
try:
    bpy.ops.file.pack_all()
except Exception as exc:
    print("pack failed", exc)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{NAME}_parts.blend"), compress=True)
print("SAVED parts blend", flush=True)

# 3. one object: real copies of every mesh (shared data -> single user), join, export FBX
deselect()
for o in car_objs:
    o.data = o.data.copy()
    o.select_set(True)
bpy.context.view_layer.objects.active = car_objs[0]
bpy.ops.object.join()
one = bpy.context.view_layer.objects.active
one.name = one.data.name = NAME
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
print("JOINED", one.name, len(one.data.polygons), "faces", len(one.material_slots), "materials", flush=True)
deselect()
one.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(OUT / f"{NAME}.fbx"), use_selection=True, object_types={"MESH"},
                         apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", path_mode="COPY",
                         embed_textures=True, use_mesh_modifiers=True)
print("FBX done", flush=True)
