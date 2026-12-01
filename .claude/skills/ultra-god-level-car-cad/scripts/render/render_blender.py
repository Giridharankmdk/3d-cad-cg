# Photoreal renders of a car in Blender Cycles (GPU) from the SolidWorks tessellation exported by
# export_mesh.py (OBJ per part, one material group per SolidWorks appearance) and the assembly transforms.
#   blender -b -P scripts/render_blender.py -- <config.json>
# config: {"parts": {"body": "...obj", "Wheel_F": "...obj", ...}, "instances": [[part, 4x4 SW matrix rows], ...],
#          "hdri": "...hdr", "out": "...dir", "shots": ["fl", ...], "samples": 256, "res": [2400, 1350], "blend": "..."}
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

cfg = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text())
OUT = Path(cfg["out"])
OUT.mkdir(parents=True, exist_ok=True)
# car frame (Blender): X rearward from the nose (0 .. length), car left = -Y, Z up, ground at Z 0.
CAR = cfg.get("car", {})                      # {"length": m, "width": m, "height": m} from the blueprint
CL, CH = CAR.get("length", 4.98), CAR.get("height", 1.47)
CX = CL / 2.0                                 # studio / floor / pivot centre
PREFIX = cfg.get("prefix", "car")             # image names: <prefix>_<shot>.png
NAME = cfg.get("name", "Car")                 # video / file stem

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


# ---------------------------------------------------------------- materials
def principled(name, base=(0.8, 0.8, 0.8), metal=0.0, rough=0.5, coat=0.0, coat_rough=0.03, trans=0.0, ior=1.5,
               emit=None, emit_strength=0.0, alpha=1.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coat_rough
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    return m


def lin(c):
    """sRGB 0-1 -> linear"""
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


LIB = {}


def lib(name, **kw):
    if name not in LIB:
        LIB[name] = principled(name, **kw)
    return LIB[name]


def paint():
    c = cfg.get("paint", [0.56, 0.018, 0.035])          # sRGB base of the clear-coated red
    if "CarPaint_CandyRed" in LIB or not cfg.get("flakes"):
        return lib("CarPaint_CandyRed", base=lin(tuple(c)), metal=0.12, rough=0.34, coat=1.0, coat_rough=0.012)
    # metallic flake: fine Voronoi cells perturb the base-layer normal and metalness under a smooth clear coat,
    # so highlights sparkle while the coat reflection stays mirror-sharp
    m = principled("CarPaint_CandyRed", base=lin(tuple(c)), metal=0.35, rough=0.3, coat=1.0, coat_rough=0.008)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = cfg.get("flake_scale", 2600.0)      # ~0.4 mm flakes
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.0002
    nt.links.new(vor.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.2
    mr.inputs["To Max"].default_value = 0.55
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Metallic"])
    coat_n = nt.nodes.new("ShaderNodeNewGeometry")
    nt.links.new(coat_n.outputs["Normal"], bsdf.inputs["Coat Normal"])      # coat stays smooth
    LIB["CarPaint_CandyRed"] = m
    return m


def carbon():
    """procedural carbon weave (6 mm checker cells at 45 deg) under a thick clear coat"""
    if "CarbonFibre" in LIB:
        return LIB["CarbonFibre"]
    m = principled("CarbonFibre", base=(0.02, 0.02, 0.022), metal=0.3, rough=0.32, coat=1.0, coat_rough=0.01)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (165.0, 165.0, 165.0)
    mp.inputs["Rotation"].default_value[2] = math.radians(45)
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value = (0.010, 0.010, 0.011, 1)
    ck.inputs["Color2"].default_value = (0.045, 0.046, 0.05, 1)
    ck.inputs["Scale"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])
    LIB["CarbonFibre"] = m
    return m


def gloss_black():
    return lib("GlossBlack", base=(0.008, 0.008, 0.009), rough=0.08, coat=0.6, coat_rough=0.02)


def satin_black():
    return lib("SatinBlack", base=(0.012, 0.012, 0.013), rough=0.48)


def leather(name, rgb, rough=0.5):
    """grained leather: fine noise bump + slight sheen"""
    if name in LIB:
        return LIB[name]
    m = principled(name, base=lin(rgb), rough=rough, spec=0.35)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.18
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    try:
        # a white 0.25 sheen washed black leather out to pale grey under the cabin lights: faint, leather-tinted
        bsdf.inputs["Sheen Weight"].default_value = 0.06
        bsdf.inputs["Sheen Tint"].default_value = (*lin(rgb), 1.0)
        bsdf.inputs["Sheen Roughness"].default_value = 0.35
    except Exception:
        pass
    LIB[name] = m
    return m


def display():
    """lit screen behind glossy glass: soft blue-grey gradient + a brighter band (dials / map) instead of a flat glow"""
    if "Display" in LIB:
        return LIB["Display"]
    m = principled("Display", base=(0.003, 0.004, 0.006), rough=0.02, coat=1.0, coat_rough=0.0)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 7.0
    wave.inputs["Distortion"].default_value = 0.3
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.004, 0.008, 0.02, 1)
    ramp.color_ramp.elements[1].color = (0.08, 0.16, 0.32, 1)
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.6
    LIB["Display"] = m
    return m


INTERIOR = {   # interior.py colours -> materials
    "1a1918": lambda: leather("LeatherBlack", (0.075, 0.072, 0.07), 0.48),
    "780e14": lambda: leather("LeatherRed", (0.47, 0.055, 0.075), 0.45),
    "b4b6ba": lambda: lib("BrushedAlu", base=(0.62, 0.63, 0.65), metal=1.0, rough=0.28),
    "08090c": lambda: display(),
    "141415": lambda: lib("Carpet", base=(0.02, 0.02, 0.021), rough=0.95, spec=0.1),
    "232325": lambda: lib("TrimPlastic", base=(0.03, 0.03, 0.032), rough=0.55),
    "c81419": lambda: lib("MButtonRed", base=lin((0.8, 0.06, 0.08)), rough=0.2, coat=0.6),
    "14328c": lambda: lib("MStripeDarkBlue", base=lin((0.08, 0.2, 0.55)), rough=0.4),
    "286eff_i": lambda: lib("MStripeBlue", base=lin((0.2, 0.45, 1.0)), rough=0.4),
    "0066b1": lambda: lib("RoundelBlue", base=lin((0.0, 0.4, 0.69)), rough=0.12, coat=1.0),
    "f5f5f2": lambda: lib("RoundelWhite", base=(0.85, 0.85, 0.84), rough=0.12, coat=1.0),
    "0c0c0e": lambda: gloss_black(),
    "c8cdd2": lambda: lib("MirrorGlass", base=(0.9, 0.92, 0.95), metal=1.0, rough=0.0),
    # chassis.py colours
    "808286": lambda: lib("CastAlloy", base=(0.5, 0.5, 0.52), metal=1.0, rough=0.45),
    "34363a": lambda: lib("DarkSteel", base=lin((0.2, 0.21, 0.23)), metal=0.9, rough=0.4),
    "19191c": lambda: lib("BootRubber", base=(0.012, 0.012, 0.013), rough=0.7),
    "0f0f10": lambda: lib("ChassisBlack", base=(0.01, 0.01, 0.011), rough=0.55),
}


def material_for(key):
    """SolidWorks appearance key (export_mesh.py) -> Blender material"""
    if key.startswith("x_glass_clear"):
        return lib("ClearGlass", base=lin((0.86, 0.9, 0.9)), rough=0.0, trans=1.0, ior=1.52, spec=0.5)
    if key.startswith("x_carbon_trim"):
        return carbon()
    if key in (cfg.get("paint_keys") or ()):        # faces that lost their red appearance in SW (screen_dark undo)
        return paint()
    if key in (cfg.get("screen_dark_keys") or ()):  # screen_dark.py appearance (cabin walls + the roof top skin)
        return lib("ScreenDark", base=(0.012, 0.012, 0.013), rough=0.48)
    if key.startswith("rm_clear_glass_") and key.endswith(("_t95", "_t90")):      # windscreen (glass_fix2 / ws_cut)
        return lib("ClearGlass", base=lin((0.86, 0.9, 0.9)), rough=0.0, trans=1.0, ior=1.52, spec=0.5)
    if key.startswith("rm_clear_glass_") and key.endswith(("_t80", "_t85")):      # side / rear glass, lightly tinted
        return lib("TintedGlass", base=lin((0.33, 0.36, 0.38)), rough=0.0, trans=1.0, ior=1.52, spec=0.5)
    hx = key.split("_")[-2] if key.count("_") >= 2 else ""
    if hx in INTERIOR:
        return INTERIOR[hx]()
    if key.startswith("x_glass"):
        return lib("TintedGlass", base=lin((0.33, 0.36, 0.38)), rough=0.0, trans=1.0, ior=1.52, spec=0.5)
    if key.startswith("x_frit"):
        return lib("CeramicFrit", base=(0.006, 0.006, 0.007), rough=0.35)
    if key.startswith("x_carbon"):
        return carbon()
    parts = key.split("_")
    t = int(parts[-1][1:]) / 100.0 if parts[-1].startswith("t") else 0.0
    rgb_hex = parts[-2] if len(parts) >= 2 else "808080"
    try:
        rgb = tuple(int(rgb_hex[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    except ValueError:
        rgb = (0.5, 0.5, 0.5)
    stem = "_".join(parts[1:-2]) if key.startswith("rm_") else ""
    if stem == "candy_apple_red":
        return paint()
    if stem in ("black_high_gloss_plastic", "black") or (stem == "" and max(rgb) < 0.075 and t < 0.05 and rgb != (22 / 255, 22 / 255, 24 / 255)):
        if stem == "black":
            return lib("WheelGlossBlack", base=(0.01, 0.01, 0.011), metal=0.3, rough=0.12, coat=1.0)
        return gloss_black()
    if stem in ("black_satin_finish_plastic",) or rgb_hex in ("161618", "0a0a0b"):
        return satin_black()
    if stem == "matte_rubber" or rgb_hex in ("181819",):
        return lib("Rubber", base=(0.018, 0.018, 0.019), rough=0.82)
    if stem in ("chromium_plate",):
        if max(rgb) < 0.4 and max(rgb) > 0.0:
            return lib(f"DarkChrome_{rgb_hex}", base=lin(rgb), metal=1.0, rough=0.12)
        return lib("Chrome", base=(0.92, 0.92, 0.93), metal=1.0, rough=0.04)
    if stem == "mirror":
        return lib("MirrorGlass", base=(0.9, 0.92, 0.95), metal=1.0, rough=0.0)
    if stem == "polycarbonate" or (stem == "" and t > 0.5 and min(rgb) > 0.7):
        return lib("ClearLens", base=(1, 1, 1), rough=0.0, trans=1.0, ior=1.58)
    if stem == "red_high_gloss_plastic":
        if t > 0.1:
            return lib("TailLensRed", base=lin((0.75, 0.03, 0.03)), rough=0.04, trans=1.0, ior=1.5)
        return lib(f"RedGloss_{rgb_hex}", base=lin(rgb), rough=0.15, coat=0.5)
    if stem == "red_led":
        return lib("LED_Red", base=lin((0.9, 0.05, 0.05)), rough=0.3, emit=(1.0, 0.04, 0.03), emit_strength=6.0)
    if stem == "white_led" or (stem == "" and rgb_hex in ("f0f4ff", "ccd1ef")):
        return lib("LED_White", base=(1, 1, 1), rough=0.3, emit=(0.95, 0.97, 1.0), emit_strength=8.0)
    if stem == "blue_led" or (stem == "" and rgb_hex == "286eff"):
        return lib("LED_Blue", base=lin((0.1, 0.3, 1.0)), rough=0.3, emit=(0.1, 0.35, 1.0), emit_strength=6.0)
    if stem == "reflective_blue_glass":
        return lib("ProjectorLens", base=lin((0.55, 0.62, 0.8)), metal=0.3, rough=0.02, trans=0.6, ior=1.6)
    if stem in ("white_high_gloss_plastic",):
        return lib("WhiteGloss", base=(0.86, 0.86, 0.86), rough=0.15, coat=0.5)
    if stem == "blue_high_gloss_plastic":
        return lib(f"BlueGloss_{rgb_hex}", base=lin(rgb), rough=0.15, coat=0.5)
    if stem == "metallic_gold":
        return lib("CaliperGold", base=lin((0.78, 0.6, 0.28)), metal=0.7, rough=0.3, coat=0.8)
    if stem == "cast_carbon_steel":
        return lib("DiscSteel", base=lin((0.24, 0.24, 0.25)), metal=0.85, rough=0.5)
    if stem == "satin_finish_aluminum":
        return lib("SatinAlu", base=(0.42, 0.42, 0.43), metal=1.0, rough=0.38)
    if stem == "clear_glass" or (stem == "" and rgb_hex in ("181e26", "1e242c")):
        return lib("TintedGlass", base=(0.02, 0.025, 0.03), rough=0.0, ior=1.52, spec=1.0)
    # body paint by colour
    if abs(rgb[0] - 176 / 255) < 0.06 and rgb[1] < 0.12 and rgb[2] < 0.16:
        return paint()
    if t > 0.05:
        return lib(f"Tinted_{rgb_hex}_{int(t * 100)}", base=lin(rgb), rough=0.05, trans=min(1.0, t + 0.2), ior=1.5)
    if max(rgb) < 0.1:
        return gloss_black() if max(rgb) < 0.07 else satin_black()
    if min(rgb) > 0.6 and max(rgb) - min(rgb) < 0.08:
        return lib(f"Chromeish_{rgb_hex}", base=lin(rgb), metal=1.0, rough=0.08)
    return lib(f"Plastic_{rgb_hex}", base=lin(rgb), rough=0.25, coat=0.3)


# ---------------------------------------------------------------- geometry
SW2B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))     # SW (x, y up, z) -> Blender (x, -z, y)


def import_obj(path, coll_name):
    coll = bpy.data.collections.new(coll_name)
    bpy.context.scene.collection.children.link(coll)
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=str(path), forward_axis="NEGATIVE_Z", up_axis="Y")
    objs = [o for o in bpy.data.objects if o not in before]
    for o in objs:
        for c in o.users_collection:
            c.objects.unlink(o)
        coll.objects.link(o)
        for slot in o.material_slots:
            if slot.material is not None:
                slot.material = material_for(slot.material.name.split(".")[0])
        apply_face_rules(o)
    return coll, objs


def apply_face_rules(o):
    """cfg face_rules: re-material faces by position/normal, e.g. the carbon roof inlay inside the gloss-black group.
    rule = {"from": "GlossBlack", "to": "carbon", "zmin": 1.38, "ymax": 0.58, "nz": 0.85} (Blender car frame, m)"""
    rules = cfg.get("face_rules") or ()
    if o.type != "MESH" or not rules:
        return
    mw = o.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    for r in rules:
        src = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name == r["from"]]
        if not src:
            continue
        tgt = carbon() if r["to"] == "carbon" else LIB[r["to"]]
        if tgt.name not in [s.material.name for s in o.material_slots if s.material]:
            o.data.materials.append(tgt)
        ti = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name == tgt.name][0]
        n_done = 0
        for p in o.data.polygons:
            if p.material_index not in src:
                continue
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            if c.z >= r.get("zmin", -1e9) and abs(c.y) <= r.get("ymax", 1e9) and n.z >= r.get("nz", -2):
                p.material_index = ti
                n_done += 1
        print("face rule", r["from"], "->", r["to"], o.name, n_done, flush=True)


cars = bpy.data.collections.new("Car")
scene.collection.children.link(cars)
body_coll, _ = import_obj(cfg["parts"]["body"], "body_src")
scene.collection.children.unlink(body_coll)
cars.children.link(body_coll)
part_colls = {}
for name, path in cfg["parts"].items():
    if name == "body":
        continue
    coll, _ = import_obj(path, f"{name}_src")
    scene.collection.children.unlink(coll)
    part_colls[name] = coll
for name in cfg.get("static", []):              # parts already in the car frame (the interior)
    cars.children.link(part_colls[name])
for k, (name, rows) in enumerate(cfg["instances"]):
    R = Matrix(rows)                              # SW component transform (column vectors, metres)
    inst = bpy.data.objects.new(f"{name}_{k}", None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = part_colls[name]
    inst.matrix_world = SW2B @ R @ SW2B.inverted()
    cars.objects.link(inst)

# ---------------------------------------------------------------- studio
PRESET = cfg.get("preset", "light")
world = bpy.data.worlds.new("Studio")
scene.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
env = wn.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(cfg["hdri"])
mapping = wn.new("ShaderNodeMapping")
coord = wn.new("ShaderNodeTexCoord")
mapping.inputs["Rotation"].default_value[2] = math.radians(cfg.get("hdri_rot", 120))
wl.new(coord.outputs["Generated"], mapping.inputs["Vector"])
wl.new(mapping.outputs["Vector"], env.inputs["Vector"])
bg = wn["Background"]
bg.inputs["Strength"].default_value = cfg.get("hdri_strength", 0.9)
wl.new(env.outputs["Color"], bg.inputs["Color"])
if PRESET == "dark":
    # the camera sees a dark backdrop; reflections and light still come from the HDRI
    dark = wn.new("ShaderNodeBackground")
    dark.inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
    lp = wn.new("ShaderNodeLightPath")
    mix = wn.new("ShaderNodeMixShader")
    wl.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    wl.new(bg.outputs["Background"], mix.inputs[1])
    wl.new(dark.outputs["Background"], mix.inputs[2])
    wl.new(mix.outputs["Shader"], wn["World Output"].inputs["Surface"])

bpy.ops.mesh.primitive_plane_add(size=80, location=(CX, 0, 0))
floor = bpy.context.active_object
floor.name = "Floor"
if PRESET == "outdoor":
    # outdoor HDRI plate: the HDRI is the only light and the visible background; the ground is a shadow catcher,
    # so the car's shadow and occlusion land on the photographed road
    fm = principled("Ground", base=(0.1, 0.1, 0.1), rough=0.8)
    floor.is_shadow_catcher = True
    LIGHTS = []
elif PRESET == "dark":
    fm = principled("ShowroomFloor", base=(0.018, 0.018, 0.02), rough=0.22, spec=0.6)
    LIGHTS = [("StripTopC", (CX, 0.0, 4.2), (0, 0, 0), (8.0, 0.25), 650),
              ("StripTopL", (CX, -1.45, 4.0), (math.radians(12), 0, 0), (8.0, 0.25), 600),
              ("StripTopR", (CX, 1.45, 4.0), (math.radians(-12), 0, 0), (8.0, 0.25), 600),
              ("StripSideL", (CX, -5.2, 1.9), (math.radians(78), 0, 0), (8.5, 0.6), 500),
              ("StripSideR", (CX, 5.2, 1.9), (math.radians(-78), 0, 0), (8.5, 0.6), 500),
              ("RimRear", (9.5, 0.0, 2.4), (0, math.radians(70), 0), (4.0, 1.2), 450),
              ("FillFront", (-5.5, 0.0, 1.8), (0, math.radians(-75), 0), (3.5, 1.0), 160)]
else:
    fm = principled("StudioFloor", base=lin((0.32, 0.32, 0.33)), rough=0.35, spec=0.4)
    LIGHTS = [("SoftboxTop", (CX, 0, 6.0), (0, 0, 0), (6.0, 1.4), 1500),
              ("SoftboxLeft", (CX, -7.0, 3.0), (math.radians(65), 0, 0), (6.0, 2.0), 900),
              ("SoftboxRight", (CX, 7.0, 3.0), (math.radians(-65), 0, 0), (6.0, 2.0), 700),
              ("RimFront", (-6.0, 0, 2.5), (0, math.radians(-70), 0), (3.0, 2.0), 250)]
if cfg.get("floor_var"):
    # polished concrete: large soft roughness variation so reflections break up like a real showroom floor
    fnt = fm.node_tree
    fb = fnt.nodes["Principled BSDF"]
    fnz = fnt.nodes.new("ShaderNodeTexNoise")
    fnz.inputs["Scale"].default_value = 0.9
    fnz.inputs["Detail"].default_value = 8.0
    fmr = fnt.nodes.new("ShaderNodeMapRange")
    fmr.inputs["To Min"].default_value = 0.12
    fmr.inputs["To Max"].default_value = 0.34
    fnt.links.new(fnz.outputs["Fac"], fmr.inputs["Value"])
    fnt.links.new(fmr.outputs["Result"], fb.inputs["Roughness"])
floor.data.materials.append(fm)
for name, loc, rot, size, power in LIGHTS:
    power *= cfg.get("light_scale", 1.0)
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size
    ld.energy = power
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = rot
    scene.collection.objects.link(lo)
    if PRESET == "dark" and not name.startswith("StripTop"):
        try:
            lo.light_linking.receiver_collection = cars
        except Exception as exc:
            print("light linking unavailable", exc)

# ---------------------------------------------------------------- render settings
scene.render.engine = "CYCLES"
cprefs = bpy.context.preferences.addons["cycles"].preferences
dev_ok = False
for dtype in ("OPTIX", "CUDA"):
    try:
        cprefs.compute_device_type = dtype
        cprefs.get_devices()
        gpus = [d for d in cprefs.devices if d.type == dtype]
        if gpus:
            for d in cprefs.devices:
                d.use = d.type == dtype
            dev_ok = True
            break
    except Exception:
        pass
scene.cycles.device = "GPU" if dev_ok else "CPU"
scene.cycles.samples = cfg.get("samples", 256)
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = "OPTIX" if dev_ok else "OPENIMAGEDENOISE"
except Exception:
    pass
scene.cycles.max_bounces = 10
scene.cycles.transmission_bounces = 10
scene.cycles.glossy_bounces = 6
scene.render.resolution_x, scene.render.resolution_y = cfg.get("res", [2400, 1350])
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
# AgX pulls saturated bright reds towards salmon / orange: a neutral PBR transform keeps the paint colour
for vt in (cfg.get("view", "Khronos PBR Neutral"), "Filmic", "AgX"):
    try:
        scene.view_settings.view_transform = vt
        break
    except Exception:
        pass
if cfg.get("look"):
    try:
        scene.view_settings.look = cfg["look"]            # e.g. "AgX - Punchy"
    except Exception as exc:
        print("look unavailable", exc)
if cfg.get("denoiser"):
    try:
        scene.cycles.denoiser = cfg["denoiser"]           # OPENIMAGEDENOISE keeps more detail than OptiX
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        scene.cycles.denoising_prefilter = "ACCURATE"
        scene.cycles.denoising_quality = "HIGH"
        scene.cycles.denoising_use_gpu = True
    except Exception as exc:
        print("denoiser setting", exc)
scene.view_settings.exposure = cfg.get("exposure", 0.0)
scene.cycles.sample_clamp_indirect = cfg.get("clamp_indirect", 8.0)
scene.cycles.blur_glossy = 0.6
try:
    scene.cycles.adaptive_threshold = 0.005
except Exception:
    pass

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# default shots are framed for a ~5 m car; make_render_config.py writes shots_def scaled to the real car
SHOTS = {
    "fl": ((-3.4, -4.6, 1.35), (2.1, 0.0, 0.62), 50),
    "fr": ((-3.4, 4.6, 1.35), (2.1, 0.0, 0.62), 50),
    "rl": ((8.6, -4.6, 1.35), (2.9, 0.0, 0.62), 50),
    "rr": ((8.6, 4.6, 1.35), (2.9, 0.0, 0.62), 50),
    "side": ((CX, -10.5, 0.8), (CX, 0.0, 0.68), 70),
    "rside": ((CX, 10.5, 0.8), (CX, 0.0, 0.68), 70),
    "front": ((-8.5, 0.0, 0.9), (0.0, 0.0, 0.7), 85),
    "rear": ((13.5, 0.0, 0.95), (4.98, 0.0, 0.7), 85),
    "low": ((-2.6, -3.2, 0.32), (1.6, 0.0, 0.58), 32),
    "top34": ((-2.6, -5.0, 4.4), (2.4, 0.0, 0.45), 45),
    "cu_headlamp": ((-0.95, -1.55, 0.92), (0.22, -0.66, 0.69), 85),
    "cu_grille": ((-1.9, -0.75, 0.95), (0.06, 0.0, 0.58), 85),
    "cu_wheel": ((0.95, -3.1, 0.5), (0.89, -0.86, 0.35), 70),
    "cu_gill": ((0.55, -2.35, 1.05), (1.33, -0.93, 0.78), 85),
    "cu_mirror": ((1.05, -2.25, 1.38), (1.93, -0.96, 1.04), 85),
    "cu_tail": ((6.9, -2.3, 1.05), (4.85, -0.6, 0.86), 70),
    "cu_exhaust": ((6.9, -1.7, 0.45), (4.95, -0.45, 0.38), 60),
}


for k, v in (cfg.get("shots_def") or {}).items():
    SHOTS[k] = tuple(v)

cut = cfg.get("cutaway")
if cut:
    # interior reveal: everything of the body above Z cut["z"] (roof, glass, upper doors) removed by a boolean
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(CX, 0.0, cut["z"] + 2.0))
    cutter = bpy.context.active_object
    cutter.name = "Cutaway"
    cutter.scale = (8.0, 4.0, 4.0)
    cutter.hide_render = True
    cutter.hide_viewport = True
    for o in body_coll.objects:
        if o.type == "MESH":
            md_ = o.modifiers.new("Cutaway", "BOOLEAN")
            md_.operation = "DIFFERENCE"
            md_.solver = "FAST"
            md_.object = cutter
if cfg.get("cabin_light"):
    # under the headliner over the front and rear rows (default 53 % / 67 % of the length, 93 % of the height)
    cab = cfg.get("cabin_lights") or [["CabinFront", [0.53 * CL, 0.0, 0.93 * CH], 1.0],
                                      ["CabinRear", [0.67 * CL, 0.0, 0.925 * CH], 0.7]]
    for nm_, loc_, size_, pw_ in ((n_, tuple(l_), (0.5, 0.9), cfg["cabin_light"] * f_) for n_, l_, f_ in cab):
        ld = bpy.data.lights.new(nm_, "AREA")
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = size_
        ld.energy = pw_
        lo = bpy.data.objects.new(nm_, ld)
        lo.location = loc_
        scene.collection.objects.link(lo)
        try:
            lo.visible_camera = False
            lo.visible_glossy = False
        except Exception:
            pass


def aim(loc, target, lens, fstop=None):
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens
    cam_data.dof.use_dof = fstop is not None
    if fstop is not None:
        cam_data.dof.focus_distance = d.length
        cam_data.dof.aperture_fstop = fstop
    cam_data.clip_start = 0.05
    cam_data.clip_end = 200


if cfg.get("glare_stills"):
    # stills: soft bloom on LEDs / speculars + a light vignette (lens falloff)
    scene.use_nodes = True
    nt = scene.node_tree
    rl, comp = nt.nodes["Render Layers"], nt.nodes["Composite"]
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "HIGH"
    gl.threshold = 1.2
    gl.size = 7
    gl.mix = -0.85
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    # (an EllipseMask vignette was tried here: the mask came out as a small central ellipse that left a bright disc
    #  on the car and darkened the rest of the frame by 35 % - removed)
    nt.links.new(gl.outputs["Image"], comp.inputs["Image"])

done = []
res_full = cfg.get("res", [2400, 1350])
res_cu = cfg.get("res_cu", res_full)
for name in cfg.get("shots", list(SHOTS)):
    loc, tgt, lens = SHOTS[name][:3]
    if len(SHOTS[name]) > 3:                       # per-shot HDRI rotation (outdoor: camera looks down the road)
        mapping.inputs["Rotation"].default_value[2] = math.radians(SHOTS[name][3])
    cu = name.startswith("cu_")
    aim(loc, tgt, lens, cfg.get("fstop_cu", 4.0) if cu else cfg.get("fstop", None))
    scene.render.resolution_x, scene.render.resolution_y = res_cu if cu else res_full
    scene.cycles.samples = cfg.get("samples_cu", 384) if cu else cfg.get("samples", 256)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(OUT / f"{PREFIX}_{name}.png")
    bpy.ops.render.render(write_still=True)
    if cfg.get("jpg", True):
        img = bpy.data.images.load(str(OUT / f"{PREFIX}_{name}.png"))
        scene.render.image_settings.file_format = "JPEG"
        scene.render.image_settings.quality = 93
        img.save_render(str(OUT / f"{PREFIX}_{name}.jpg"), scene=scene)
        bpy.data.images.remove(img)
        scene.render.image_settings.file_format = "PNG"
    done.append(name)
    print("RENDERED", name, flush=True)

tt = cfg.get("turntable")
if tt:
    pivot = bpy.data.objects.new("TurntablePivot", None)
    pivot.location = (CX, 0.0, 0.42 * CH)
    scene.collection.objects.link(pivot)
    cam.location = (CX - tt.get("radius", 8.2), 0.0, tt.get("height", 1.45))
    cam.parent = pivot
    cam.matrix_parent_inverse = pivot.matrix_world.inverted()
    con = cam.constraints.new("TRACK_TO")
    con.target = pivot
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    cam_data.lens = tt.get("lens", 45)
    cam_data.dof.use_dof = False
    n = tt.get("frames", 120)
    scene.frame_start, scene.frame_end = 1, n
    scene.render.fps = tt.get("fps", 24)
    pivot.rotation_euler = (0, 0, math.radians(-30))
    pivot.keyframe_insert("rotation_euler", frame=1)
    pivot.rotation_euler = (0, 0, math.radians(330))
    pivot.keyframe_insert("rotation_euler", frame=n + 1)
    for fc in pivot.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    scene.render.resolution_x, scene.render.resolution_y = tt.get("res", [1920, 1080])
    scene.cycles.samples = tt.get("samples", 96)
    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.filepath = str(OUT / f"{NAME}_turntable.mp4")
    bpy.ops.render.render(animation=True)
    print("TURNTABLE", scene.render.filepath, flush=True)

cin = cfg.get("cinematic")
if cin:
    scene.render.use_persistent_data = True
    scene.render.use_motion_blur = cin.get("motion_blur", True)
    scene.render.motion_blur_shutter = cin.get("shutter", 0.5)
    scene.render.fps = cin.get("fps", 24)
    frame, first_cam, shot_cams = 1, None, []
    for k, sh in enumerate(cin["shots"]):
        cd = bpy.data.cameras.new(f"Shot{k + 1}_{sh.get('name', '')}")
        co = bpy.data.objects.new(cd.name, cd)
        scene.collection.objects.link(co)
        tg = bpy.data.objects.new(f"{cd.name}_Target", None)
        scene.collection.objects.link(tg)
        cd.lens = sh.get("lens", 50)
        cd.clip_start, cd.clip_end = 0.03, 200
        con = co.constraints.new("TRACK_TO")
        con.target = tg
        con.track_axis = "TRACK_NEGATIVE_Z"
        con.up_axis = "UP_Y"
        if sh.get("fstop"):
            cd.dof.use_dof = True
            cd.dof.focus_object = tg
            cd.dof.aperture_fstop = sh["fstop"]
        n = sh["frames"]
        for path, ob in ((sh["cam"], co), (sh["tgt"], tg)):
            for i, pnt in enumerate(path):
                f = frame + (round(i * (n - 1) / (len(path) - 1)) if len(path) > 1 else 0)
                ob.location = pnt
                ob.keyframe_insert("location", frame=f)
        m = scene.timeline_markers.new(f"S{k + 1}", frame=frame)
        m.camera = co
        shot_cams.append((frame, frame + n - 1, co))
        first_cam = first_cam or co
        frame += n
    scene.frame_start, scene.frame_end = 1, frame - 1
    scene.camera = first_cam
    # fade in / out through the exposure
    e0 = scene.view_settings.exposure
    fade = cin.get("fade", 14)
    for f, e in ((1, -8.0), (fade, e0), (frame - 1 - fade, e0), (frame - 1, -8.0)):
        scene.view_settings.exposure = e
        scene.view_settings.keyframe_insert("exposure", frame=f)
    # compositor: soft bloom on the LEDs + a light vignette
    if cin.get("glare", True):
        scene.use_nodes = True
        nt = scene.node_tree
        rl, comp = nt.nodes["Render Layers"], nt.nodes["Composite"]
        gl = nt.nodes.new("CompositorNodeGlare")
        gl.glare_type = "FOG_GLOW"
        gl.quality = "HIGH"
        gl.threshold = 1.0
        gl.size = 7
        gl.mix = -0.8
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        last = gl.outputs["Image"]
        nt.links.new(last, comp.inputs["Image"])
    scene.render.resolution_x, scene.render.resolution_y = cin.get("res", [1920, 816])
    scene.cycles.samples = cin.get("samples", 64)
    try:
        scene.cycles.adaptive_threshold = cin.get("adaptive", 0.02)
    except Exception:
        pass
    if cin.get("preview_frames"):
        scene.render.image_settings.file_format = "PNG"
        for f in cin["preview_frames"]:
            scene.frame_set(f)
            for a, b, co in shot_cams:
                if a <= f <= b:
                    scene.camera = co
            scene.render.filepath = str(OUT / f"preview_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print("PREVIEW", f, flush=True)
    else:
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"
        scene.render.filepath = str(OUT / cin.get("file", f"{NAME}_cinematic.mp4"))
        bpy.ops.render.render(animation=True)
        print("CINEMATIC", scene.render.filepath, flush=True)

if cfg.get("blend"):
    try:
        bpy.ops.file.pack_all()
    except Exception as exc:
        print("pack failed", exc)
    bpy.ops.wm.save_as_mainfile(filepath=cfg["blend"], compress=True)
    print("SAVED", cfg["blend"], flush=True)
if cfg.get("glb"):
    for o in list(cars.objects):
        if o.instance_type == "COLLECTION":
            bpy.ops.object.select_all(action="DESELECT")
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.duplicates_make_real()
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != "Floor" and o.visible_get():
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=cfg["glb"], export_format="GLB", use_selection=True, export_apply=True)
    print("GLB", cfg["glb"], flush=True)
print("DONE", done, "device", scene.cycles.device, flush=True)
