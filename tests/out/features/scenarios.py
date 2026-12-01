"""Scenarios for drive.py. Each takes the S caller; every doc is addressed by path."""
import math


async def box(s, stem, w=100, d=60, h=20):
    p = await s.new_part(stem)
    await s("sw_create_sketch", {"plane": "Top Plane", "doc": p}, quiet=True)
    await s("sw_sketch_center_rectangle", {"cx": 0, "cy": 0, "width": w, "height": d, "doc": p}, quiet=True)
    await s("sw_close_sketch", {"doc": p}, quiet=True)
    await s("sw_extrude", {"depth": h, "doc": p})
    return p


async def vol(s, p, expect=None):
    r = await s("sw_get_mass_properties", {"doc": p}, quiet=True)
    v = r.get("volume_mm3") if isinstance(r, dict) else r
    print(f"VOLUME {v}" + (f"  expected {expect:.2f}  {'MATCH' if abs(v - expect) < 0.5 else 'MISMATCH'}" if expect else ""))
    return v


async def shot(s, p):
    await s("sw_screenshot", {"doc": p}, quiet=True)


def compact(r, keys=("faces", "edges")):
    for k in keys:
        for it in r.get(k, []):
            print("  ", k[:-1], it)


async def basic(s):
    p = await box(s, "f_basic")
    await vol(s, p, 120000)
    r = await s("sw_list_faces_edges", {"doc": p, "verify": True}, quiet=True)
    compact(r)


async def applied(s):
    p = await box(s, "f_applied")
    v = 120000
    await s("sw_fillet", {"radius": 5, "edge_points": [[-50, 10, -30]], "doc": p})  # hidden back edge
    v -= (1 - math.pi / 4) * 25 * 20
    await vol(s, p, v)
    await s("sw_chamfer", {"distance": 2, "edge_points": [[0, 20, 30]], "doc": p})
    v -= 0.5 * 2 * 2 * 100
    await vol(s, p, v)
    await s("sw_hole", {"diameter": 10, "face_point": [20, 20, 0], "doc": p})
    v -= math.pi * 25 * 20
    await vol(s, p, v)
    await s("sw_hole", {"diameter": 6, "face_point": [-20, 20, 10], "depth": 8, "doc": p})
    v -= math.pi * 9 * 8  # simple hole is flat-bottomed
    await vol(s, p, v)
    await s("sw_hole", {"diameter": 4, "face_point": [30, 0, -15], "depth": 5, "doc": p})  # hidden bottom face
    v -= math.pi * 4 * 5
    await vol(s, p, v)
    r = await s("sw_list_faces_edges", {"doc": p, "kind": "faces", "verify": True}, quiet=True)
    compact(r, ("faces",))
    await s("sw_get_feature_tree", {"doc": p}, quiet=True)
    await shot(s, p)
    # bad inputs
    await s("sw_fillet", {"radius": 1, "edge_points": [[0, 50, 0]], "doc": p}, expect_error=True)
    await s("sw_fillet", {"radius": 1, "doc": p}, expect_error=True)
    await s("sw_hole", {"diameter": 5, "face_point": [0, 0], "doc": p}, expect_error=True)
    await s("sw_chamfer", {"distance": 1, "edge_points": [[50, 20, 30]], "doc": p}, expect_error=True)  # vertex
    await s("sw_list_documents", {}, quiet=True)  # server survives


async def shell(s):
    p = await box(s, "f_shell")
    await s("sw_shell", {"thickness": 2, "face_points": [[0, 20, 0]], "doc": p})
    await vol(s, p, 120000 - 96 * 56 * 18)
    await shot(s, p)
    await s("sw_delete_feature", {"name": "Shell1", "doc": p})
    await s("sw_shell", {"thickness": 2, "doc": p})  # closed hollow
    await vol(s, p, 120000 - 96 * 56 * 16)
    await s("sw_shell", {"thickness": 50, "face_points": [[0, 20, 0]], "doc": p}, expect_error=True)


async def sk(s, p, plane=None, face_point=None, shapes=()):
    a = {"doc": p}
    if face_point:
        a["face_point"] = face_point
    else:
        a["plane"] = plane
    r = await s("sw_create_sketch", a, quiet=True)
    for tool, args in shapes:
        await s(tool, {**args, "doc": p}, quiet=True)
    await s("sw_close_sketch", {"doc": p}, quiet=True)
    return r


async def cuts(s):
    p = await box(s, "f_cuts")
    v = 120000
    await sk(s, p, "Top Plane", shapes=[("sw_sketch_circle", {"cx": 0, "cy": 0, "radius": 5})])
    await s("sw_cut_extrude", {"depth": 5, "doc": p})
    v -= math.pi * 25 * 5
    await vol(s, p, v)
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_rectangle", {"x1": 30, "y1": 5, "x2": 40, "y2": 15})])
    await s("sw_cut_extrude", {"end_condition": "through_all_both", "doc": p})
    v -= 10 * 10 * 60
    await vol(s, p, v)
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_rectangle", {"x1": -40, "y1": 5, "x2": -30, "y2": 15})])
    await s("sw_cut_extrude", {"end_condition": "through_all", "doc": p})
    v -= 10 * 10 * 30
    await vol(s, p, v)
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_circle", {"cx": 0, "cy": 10, "radius": 3})])
    await s("sw_cut_extrude", {"end_condition": "mid_plane", "depth": 20, "doc": p})
    v -= math.pi * 9 * 20
    await vol(s, p, v)
    r = await s("sw_reference_plane", {"reference": "Top Plane", "offset": 20, "doc": p})
    plane1 = r["feature"]
    await sk(s, p, plane1, shapes=[("sw_sketch_circle", {"cx": -20, "cy": -20, "radius": 4})])
    await s("sw_cut_extrude", {"end_condition": "through_all", "doc": p})
    v -= math.pi * 16 * 20
    await vol(s, p, v)
    # draft boss on Plane1 (= top face)
    await sk(s, p, plane1, shapes=[("sw_sketch_center_rectangle", {"cx": -25, "cy": 0, "width": 20, "height": 20})])
    await s("sw_extrude", {"depth": 10, "draft_angle": 5, "doc": p})
    a2 = 20 - 2 * 10 * math.tan(math.radians(5))
    v += 10 / 3 * (400 + a2 * a2 + 20 * a2)
    await vol(s, p, v)
    # mid-plane boss on the right side
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_rectangle", {"x1": 50, "y1": 0, "x2": 60, "y2": 10})])
    await s("sw_extrude", {"depth": 10, "end_condition": "mid_plane", "doc": p})
    v += 1000
    await vol(s, p, v)
    # two-direction boss on the left
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_rectangle", {"x1": -70, "y1": 0, "x2": -50, "y2": 10})])
    await s("sw_extrude", {"depth": 5, "depth2": 5, "doc": p})
    v += 2000
    await vol(s, p, v)
    # up-to-next boss from a flipped offset plane at z = -50
    r = await s("sw_reference_plane", {"reference": "Front Plane", "offset": 50, "flip": True, "doc": p})
    plane2 = r["feature"]
    await sk(s, p, plane2, shapes=[("sw_sketch_center_rectangle", {"cx": 0, "cy": 10, "width": 20, "height": 10})])
    r = await s("sw_extrude", {"depth": 0, "end_condition": "up_to_next", "doc": p}, expect_error=True)
    if not (isinstance(r, dict) and "feature" in r):
        await s("sw_extrude", {"depth": 0, "end_condition": "up_to_next", "reverse": True, "doc": p})
    v += 20 * 10 * 20
    await vol(s, p, v)
    await s("sw_get_bounding_box", {"doc": p}, quiet=True)
    await s("sw_get_feature_tree", {"doc": p}, quiet=True)
    await s("sw_screenshot", {"doc": p}, quiet=True)
    # bad inputs
    await s("sw_cut_extrude", {"end_condition": "blind", "doc": p}, expect_error=True)
    await s("sw_extrude", {"depth": 10, "sketch": "Boss-Extrude1", "doc": p}, expect_error=True)
    await s("sw_extrude", {"depth": 10, "doc": p}, expect_error=True)  # no unused sketch
    await s("sw_extrude", {"depth": 10, "end_condition": "sideways", "doc": p}, expect_error=True)
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_circle", {"cx": 200, "cy": 200, "radius": 5})])
    await s("sw_cut_extrude", {"depth": 5, "doc": p}, expect_error=True)
    await vol(s, p, v)


async def thin(s):
    p = await s.new_part("f_thin")
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_circle", {"cx": 0, "cy": 0, "radius": 20})])
    await s("sw_extrude", {"depth": 30, "thin_thickness": 2, "doc": p})
    v = await vol(s, p)
    print("outward", math.pi * (22 ** 2 - 400) * 30, "inward", math.pi * (400 - 18 ** 2) * 30)
    await sk(s, p, "Top Plane", shapes=[("sw_sketch_line", {"x1": 30, "y1": -10, "x2": 60, "y2": -10})])
    await s("sw_extrude", {"depth": 10, "thin_thickness": 3, "doc": p})
    await vol(s, p, v + 30 * 3 * 10)
    await s("sw_screenshot", {"doc": p}, quiet=True)


async def revolve(s):
    p = await s.new_part("f_revolve")
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_centerline", {"x1": 0, "y1": -10, "x2": 0, "y2": 50}),
                                          ("sw_sketch_rectangle", {"x1": 10, "y1": 0, "x2": 20, "y2": 40})])
    await s("sw_revolve", {"doc": p})
    v = math.pi * (400 - 100) * 40
    await vol(s, p, v)
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_centerline", {"x1": 0, "y1": 0, "x2": 0, "y2": 40}),
                                          ("sw_sketch_rectangle", {"x1": 15, "y1": 15, "x2": 25, "y2": 25})])
    await s("sw_revolve", {"cut": True, "doc": p})
    v -= math.pi * (400 - 225) * 10
    await vol(s, p, v)
    r = await s("sw_reference_axis", {"planes": ["Front Plane", "Right Plane"], "doc": p})
    ax = r["feature"]
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_rectangle", {"x1": 20, "y1": 0, "x2": 30, "y2": 5})])
    await s("sw_revolve", {"axis": ax, "angle": 180, "doc": p})
    v += math.pi * (900 - 400) * 5 / 2
    await vol(s, p, v)
    # axis given as a sketch line of the same sketch (no centerline -> explicit)
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_centerline", {"x1": 0, "y1": 45, "x2": 0, "y2": 60}),
                                          ("sw_sketch_centerline", {"x1": -5, "y1": 45, "x2": -5, "y2": 60}),
                                          ("sw_sketch_rectangle", {"x1": 5, "y1": 50, "x2": 12, "y2": 55})])
    tree = await s("sw_get_feature_tree", {"doc": p}, quiet=True)
    sk_name = [f["name"] for f in tree["features"] if f["type"] == "ProfileFeature"][-1]
    await s("sw_revolve", {"axis": f"Line1@{sk_name}", "doc": p})
    v += math.pi * (144 - 25) * 5
    await vol(s, p, v)
    await s("sw_screenshot", {"doc": p}, quiet=True)
    await s("sw_revolve", {"axis": "NoSuchAxis", "doc": p}, expect_error=True)


def cyl_faces(r):
    return [(f["axis_origin"][0], f["axis_origin"][2], f["radius"]) for f in r.get("faces", []) if f.get("type") == "cylinder"]


async def patterns(s):
    p = await box(s, "f_patterns")
    h = math.pi * 9 * 20
    await s("sw_hole", {"diameter": 6, "face_point": [-40, 20, -20], "doc": p})
    v = 120000 - h
    await s("sw_linear_pattern", {"features": ["Hole1"], "count": 4, "spacing": 20, "direction_point": [0, 20, 30],
                                  "count2": 2, "spacing2": 30, "direction2_point": [50, 20, 0], "doc": p})
    r = await s("sw_list_faces_edges", {"doc": p, "kind": "faces"}, quiet=True)
    print("HOLES", sorted(cyl_faces(r)))
    v -= 7 * h
    await vol(s, p, v)
    await s("sw_mirror", {"features": ["Hole1"], "plane": "Right Plane", "doc": p})
    v -= h
    await vol(s, p, v)
    r = await s("sw_list_faces_edges", {"doc": p, "kind": "faces"}, quiet=True)
    print("HOLES", sorted(cyl_faces(r)))
    await s("sw_reference_plane", {"reference_point": [0, 20, 0], "offset": 10, "doc": p})
    await s("sw_reference_plane", {"reference": "Right Plane", "offset": 0, "doc": p})
    await s("sw_reference_axis", {"edge_point": [0, 0, 30], "doc": p})
    await s("sw_mirror", {"features": ["Boss-Extrude1"], "plane_point": [50, 10, 0], "doc": p})
    await vol(s, p, v + 120000)
    await s("sw_get_bounding_box", {"doc": p}, quiet=True)
    await s("sw_screenshot", {"doc": p}, quiet=True)
    # bad inputs
    await s("sw_reference_axis", {"planes": ["Top Plane", "Plane1"], "doc": p}, expect_error=True)
    await s("sw_reference_axis", {"doc": p}, expect_error=True)
    await s("sw_reference_axis", {"planes": ["Top Plane"], "doc": p}, expect_error=True)
    await s("sw_linear_pattern", {"features": ["Hole1"], "count": 3, "spacing": 10, "doc": p}, expect_error=True)
    await s("sw_linear_pattern", {"features": ["NoSuch"], "count": 3, "spacing": 10, "direction": "Line1@Sketch1",
                                  "doc": p}, expect_error=True)
    await s("sw_mirror", {"features": ["Hole1"], "plane": "Right Plane", "plane_point": [50, 10, 0], "doc": p},
            expect_error=True)
    await s("sw_delete_feature", {"name": "NoSuchFeature", "doc": p}, expect_error=True)
    await s("sw_list_faces_edges", {"doc": p, "body_index": 5}, expect_error=True)
    await s("sw_list_faces_edges", {"doc": p, "body_index": 0, "max_items": 3}, quiet=True)


async def circular(s):
    p = await s.new_part("f_circular")
    await sk(s, p, "Top Plane", shapes=[("sw_sketch_circle", {"cx": 0, "cy": 0, "radius": 40})])
    await s("sw_extrude", {"depth": 10, "doc": p})
    h = math.pi * 9 * 10
    v = math.pi * 1600 * 10
    r = await s("sw_list_faces_edges", {"doc": p, "verify": True}, quiet=True)
    compact(r)
    await s("sw_hole", {"diameter": 6, "face_point": [25, 10, 0], "doc": p})
    r = await s("sw_reference_axis", {"face_point": [40, 5, 0], "doc": p})
    await s("sw_circular_pattern", {"features": ["Hole1"], "count": 6, "axis": r["feature"], "doc": p})
    v -= 6 * h
    await vol(s, p, v)
    await s("sw_hole", {"diameter": 4, "face_point": [15, 10, 0], "doc": p})
    r = await s("sw_circular_pattern", {"features": ["Hole2"], "count": 4, "axis_point": [40, 5, 0], "doc": p})
    if isinstance(r, dict):
        v -= 4 * math.pi * 4 * 10
    else:
        v -= math.pi * 4 * 10
    await vol(s, p, v)
    r = await s("sw_list_faces_edges", {"doc": p, "kind": "faces"}, quiet=True)
    print("HOLES", sorted((round(a, 2), round(b, 2), c) for a, b, c in cyl_faces(r)))
    await s("sw_screenshot", {"doc": p}, quiet=True)
    await s("sw_circular_pattern", {"features": ["Hole1"], "count": 3, "angle": 90, "equal_spacing": False,
                                    "axis": "Axis1", "reverse": True, "doc": p})
    await s("sw_delete_feature", {"name": "Hole1", "delete_children": True, "doc": p})
    v += 6 * h
    await vol(s, p, v)
    await sk(s, p, "Top Plane", shapes=[("sw_sketch_circle", {"cx": 0, "cy": 0, "radius": 5})])
    c = await s("sw_cut_extrude", {"end_condition": "through_all", "doc": p})
    await s("sw_delete_feature", {"name": c["feature"], "doc": p})  # absorbed sketch goes too
    await sk(s, p, "Top Plane", shapes=[("sw_sketch_circle", {"cx": 0, "cy": 0, "radius": 5})])
    c = await s("sw_cut_extrude", {"end_condition": "through_all", "doc": p})
    await s("sw_chamfer", {"distance": 1, "edge_points": [[5, 10, 0]], "doc": p})
    await s("sw_delete_feature", {"name": c["feature"], "delete_absorbed": False, "doc": p})  # chamfer kept
    await vol(s, p, v)
    t = await s("sw_get_feature_tree", {"doc": p}, quiet=True)
    print("TREE", [(f["name"], f.get("has_error"), f.get("error_code")) for f in t["features"]])
    await s("sw_delete_feature", {"name": "Chamfer1", "doc": p})
    await s("sw_delete_feature", {"name": "Axis1", "doc": p})
    await s("sw_delete_feature", {"name": "Hole2", "doc": p})  # CirPattern2 is removed by SolidWorks anyway
    t = await s("sw_get_feature_tree", {"doc": p}, quiet=True)
    print("TREE", [(f["name"], f.get("has_error")) for f in t["features"]])


async def lp2(s):
    p = await box(s, "f_lp2")
    await s("sw_hole", {"diameter": 6, "face_point": [-40, 20, -20], "doc": p})
    for rev2 in (False, True):
        r = await s("sw_linear_pattern", {"features": ["Hole1"], "count": 2, "spacing": 20, "direction_point": [0, 20, 30],
                                          "count2": 2, "spacing2": 30, "direction2_point": [50, 20, 0],
                                          "reverse2": rev2, "doc": p})
        f = await s("sw_list_faces_edges", {"doc": p, "kind": "faces"}, quiet=True)
        print("HOLES rev2", rev2, sorted(cyl_faces(f)))
        await s("sw_delete_feature", {"name": r["feature"], "doc": p})
    # direction by name: an edge-less reference -> sketch line / axis / plane
    await s("sw_reference_axis", {"planes": ["Top Plane", "Front Plane"], "doc": p})  # X axis
    r = await s("sw_linear_pattern", {"features": ["Hole1"], "count": 3, "spacing": 15, "direction": "Axis1",
                                      "count2": 2, "spacing2": 25, "direction2": "Front Plane", "doc": p})
    f = await s("sw_list_faces_edges", {"doc": p, "kind": "faces"}, quiet=True)
    print("HOLES named", sorted(cyl_faces(f)))


async def misc(s):
    p = await box(s, "f_misc")
    v = 120000
    # a boss on top to fillet all its edges via `features`
    await sk(s, p, "Top Plane", shapes=[("sw_sketch_center_rectangle", {"cx": 0, "cy": 0, "width": 20, "height": 20})])
    await s("sw_extrude", {"depth": 10, "reverse": True, "doc": p})  # -Y: below the box
    v += 20 * 20 * 10
    await vol(s, p, v)
    r = await s("sw_fillet", {"radius": 1, "features": ["Boss-Extrude2"], "doc": p})
    print("fillet items", r)
    await vol(s, p)
    # fillet by face (all 4 edges of the right end face x=50), no tangent propagation
    r = await s("sw_fillet", {"radius": 2, "face_points": [[50, 10, 0]], "tangent_propagation": False, "doc": p})
    await vol(s, p)
    # distance-distance chamfer on two edges of the left end
    r = await s("sw_chamfer", {"distance": 2, "distance2": 4, "edge_points": [[-50, 20, 0], [-50, 0, 0]], "doc": p})
    await vol(s, p)
    # chamfer all edges of the front face (z = 30)
    f = await s("sw_list_faces_edges", {"doc": p, "kind": "faces"}, quiet=True)
    front = [x for x in f["faces"] if x.get("normal") == [0.0, 0.0, 1.0] or x.get("normal") == [-0.0, -0.0, 1.0]]
    print("front", front)
    r = await s("sw_chamfer", {"distance": 1, "face_points": [front[0]["point"]], "doc": p})
    await vol(s, p)
    # separate body, merge=False
    await sk(s, p, "Front Plane", shapes=[("sw_sketch_circle", {"cx": 100, "cy": 0, "radius": 10})])
    await s("sw_extrude", {"depth": 10, "merge": False, "doc": p})
    r = await s("sw_list_faces_edges", {"doc": p, "body_index": 1, "verify": True}, quiet=True)
    compact(r)
    await s("sw_screenshot", {"doc": p}, quiet=True)
    await s("sw_fillet", {"radius": 30, "edge_points": [[0, 20, -30]], "doc": p}, expect_error=True)
    await s("sw_chamfer", {"distance": 1, "edge_points": [[0, 20, -30]], "doc": "Part1xx"}, expect_error=True)


async def asm(s):
    r = await s("sw_new_document", {"doc_type": "assembly",
                                    "template": r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Assembly.asmdot"})
    path = str(__import__("drive").OUT / "f_asm.SLDASM")
    await s("sw_save_as", {"path": path, "doc": r["title"]})
    s.docs.append(path)
    await s("sw_reference_plane", {"reference": "Top Plane", "offset": 15, "doc": path})
    await s("sw_reference_axis", {"planes": ["Top Plane", "Right Plane"], "doc": path})
    await s("sw_delete_feature", {"name": "Plane1", "doc": path})
    await s("sw_extrude", {"depth": 5, "doc": path}, expect_error=True)
    await s("sw_list_faces_edges", {"doc": path}, expect_error=True)


async def coplanar(s):
    p = await box(s, "f_coplanar")
    await sk(s, p, "Top Plane", shapes=[("sw_sketch_center_rectangle", {"cx": -30, "cy": 0, "width": 20, "height": 20}),
                                        ("sw_sketch_center_rectangle", {"cx": 30, "cy": 0, "width": 20, "height": 20})])
    await s("sw_extrude", {"depth": 30, "doc": p})
    r = await s("sw_list_faces_edges", {"doc": p, "kind": "faces", "verify": True}, quiet=True)
    compact(r, ("faces",))
    await s("sw_hole", {"diameter": 5, "face_point": [30, 30, 0], "depth": 5, "doc": p})
    await s("sw_hole", {"diameter": 5, "face_point": [-30, 30, 0], "depth": 5, "doc": p})
    await s("sw_hole", {"diameter": 5, "face_point": [0, 30, 0], "depth": 5, "doc": p}, expect_error=True)
    await s("sw_shell", {"thickness": 1, "face_points": [[0, 30, 0]], "doc": p}, expect_error=True)
