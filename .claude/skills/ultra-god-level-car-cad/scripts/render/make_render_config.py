# Writes render_blender.py configs for any car (reference §5.1): test, studio (dark showroom), outdoor (HDRI road plate)
# and optional interior, with camera shots scaled to the car's own length / height.
#   python -I make_render_config.py <car.json>
# car.json:
# {"name": "Car", "prefix": "car",                      # file names <name>_*.blend/.fbx, images <prefix>_<shot>.jpg
#  "car": {"length": 4.98, "width": 1.90, "height": 1.47},   # metres, from the blueprint
#  "mesh_dir": "...\\renders\\mesh",                    # export_parts.py output (body.obj, <part>.obj, instances.json)
#  "out": "...\\renders",                               # configs + images go below this
#  "paint": [0.56, 0.018, 0.035],                       # sRGB base of the clear-coated paint
#  "studio_hdri": "...\\tools\\hdri\\studio_small_09_4k.hdr",
#  "outdoor_hdri": "...\\tools\\hdri\\outdoor\\rural_asphalt_road_4k.hdr",
#  "outdoor_road_u": 0.5, "outdoor_sun_u": 0.6,         # from hdri_probe.py: u of the road direction and of the sun
#  "material": {"paint_keys": [], "screen_dark_keys": [], "face_rules": []},   # per-car material fixes
#  "closeups": {"cu_headlamp": [[x,y,z],[x,y,z],lens], ...},   # car-specific, from CAD coordinates (Blender frame)
#  "interior_shots": {"i_driver": [[...],[...],lens], ...}}    # optional
import json
import math
import sys
from pathlib import Path

car = json.loads(Path(sys.argv[1]).read_text())
L, W, H = car["car"]["length"], car["car"]["width"], car["car"]["height"]
M = Path(car["mesh_dir"])
OUT = Path(car["out"])
pl = json.loads((M / "instances.json").read_text())
parts = {p.stem: str(p) for p in M.glob("*.obj")}
static = [k for k in pl["static"] if k in parts]


def mirror(s):
    (c, t, lens) = s
    return [[c[0], -c[1], c[2]], [t[0], -t[1], t[2]], lens]


# exterior shots as fractions of length / height (tuned on a 4.98 m saloon; Blender frame: X rearward from the nose,
# car left = -Y, Z up)
ext = {
    "fl":    [[-0.68 * L, -0.92 * L, 0.92 * H], [0.42 * L, 0, 0.42 * H], 50],
    "rl":    [[1.73 * L, -0.92 * L, 0.92 * H], [0.58 * L, 0, 0.42 * H], 50],
    "side":  [[0.5 * L, -2.1 * L, 0.54 * H], [0.5 * L, 0, 0.46 * H], 70],
    "front": [[-1.7 * L, 0, 0.61 * H], [0, 0, 0.48 * H], 85],
    "rear":  [[2.71 * L, 0, 0.65 * H], [L, 0, 0.48 * H], 85],
    "low":   [[-0.52 * L, -0.64 * L, 0.22 * H], [0.32 * L, 0, 0.39 * H], 32],
    "top34": [[-0.52 * L, -1.0 * L, 3.0 * H], [0.48 * L, 0, 0.31 * H], 45],
}
ext["fr"], ext["rr"], ext["rside"] = mirror(ext["fl"]), mirror(ext["rl"]), mirror(ext["side"])
ext.update(car.get("closeups", {}))
outdoor = {
    "o_fr":    [[-0.52 * L, 0.88 * L, 0.78 * H], [0.46 * L, 0, 0.42 * H], 40],
    "o_rside": [[0.24 * L, 1.53 * L, 0.68 * H], [0.52 * L, 0, 0.44 * H], 45],
    "o_front": [[-0.84 * L, 0.32 * L, 0.31 * H], [0.2 * L, 0, 0.41 * H], 30],
    "o_rr":    [[1.65 * L, 0.78 * L, 0.82 * H], [0.56 * L, 0, 0.44 * H], 40],
    "o_top":   [[-0.6 * L, 1.0 * L, 2.45 * H], [0.48 * L, 0, 0.27 * H], 35],
}
# per-shot HDRI rotation: the photographed road runs along the view direction and the sun stays near the camera.
# Blender equirect: texture direction angle a = (0.5 - u) * 360; a mapping rotation r shows it at world angle a - r.
a_road = (0.5 - car.get("outdoor_road_u", 0.5)) * 360
a_sun = (0.5 - car.get("outdoor_sun_u", 0.6)) * 360
for k, (c, t, lens) in outdoor.items():
    th = math.degrees(math.atan2(t[1] - c[1], t[0] - c[0]))          # view azimuth
    best = None
    for r in (a_road - th, a_road - th + 180):                       # either end of the road
        sun = a_sun - r
        d = abs((sun - (th + 180) + 180) % 360 - 180)                 # sun angle from the camera direction
        if best is None or d < best[0]:
            best = (d, r % 360)
    outdoor[k] = [c, t, lens, round(best[1], 1)]

common = dict(parts=parts, instances=pl["instances"], static=static, car=car["car"], name=car["name"],
              prefix=car.get("prefix", "car"), paint=car.get("paint", [0.56, 0.018, 0.035]), jpg=True,
              flakes=True, glare_stills=True, fstop_cu=2.8, **car.get("material", {}))
studio = dict(common, preset="dark", hdri=car["studio_hdri"], hdri_rot=120, hdri_strength=0.22, floor_var=True,
              view="Khronos PBR Neutral", light_scale=0.5, exposure=-0.25, cabin_light=18, samples=512,
              samples_cu=640, res=[3840, 2160], res_cu=[3840, 2160], shots_def=ext, out=str(OUT / "studio"),
              shots=list(ext), blend=str(OUT / "studio" / f"{car['name']}_studio.blend"),
              glb=str(OUT / "studio" / f"{car['name']}.glb"))
cfgs = {"render_test": dict(studio, samples=96, samples_cu=96, res=[1600, 900], res_cu=[1600, 900],
                            out=str(OUT / "test"), shots=["fl", "rr", "side"], blend=None, glb=None),
        "render_studio": studio}
if car.get("outdoor_hdri"):
    od = dict(common, preset="outdoor", hdri=car["outdoor_hdri"], hdri_rot=0, hdri_strength=1.0,
              view="Khronos PBR Neutral", exposure=0.3, cabin_light=0, denoiser="OPENIMAGEDENOISE", samples=768,
              res=[3840, 2160], shots_def=outdoor, shots=list(outdoor), out=str(OUT / "outdoor"),
              blend=str(OUT / "outdoor" / f"{car['name']}_outdoor.blend"))
    cfgs["render_outdoor"] = od
    cfgs["render_outdoor_test"] = dict(od, samples=64, res=[1280, 720], out=str(OUT / "outdoor" / "test"), blend=None)
if car.get("interior_shots"):
    cfgs["render_interior"] = dict(studio, exposure=0.4, cabin_light=70, shots_def=dict(ext, **car["interior_shots"]),
                                   shots=list(car["interior_shots"]), out=str(OUT / "interior"), blend=None, glb=None)
for n, c in cfgs.items():
    c = {k: v for k, v in c.items() if v is not None}
    (OUT / f"{n}.json").write_text(json.dumps(c, indent=1))
    print(OUT / f"{n}.json", len(c.get("shots", [])), "shots")
