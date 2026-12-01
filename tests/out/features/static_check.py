import asyncio
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from mcp import Client  # noqa: E402
from solidworks_mcp.server import mcp  # noqa: E402

NAMES = ["sw_extrude", "sw_cut_extrude", "sw_revolve", "sw_fillet", "sw_chamfer", "sw_shell", "sw_hole",
         "sw_linear_pattern", "sw_circular_pattern", "sw_mirror", "sw_reference_plane", "sw_reference_axis",
         "sw_delete_feature", "sw_list_faces_edges"]


async def main():
    async with Client(mcp, raise_exceptions=False) as c:
        tools = {t.name: t for t in (await c.list_tools()).tools}
        missing = [n for n in NAMES if n not in tools]
        print("registered", len([n for n in NAMES if n in tools]), "missing", missing, "total", len(tools))
        sch = tools["sw_fillet"].input_schema["properties"]["edge_points"]
        print("fillet.edge_points", json.dumps(sch))
        print("axis.planes", json.dumps(tools["sw_reference_axis"].input_schema["properties"]["planes"]))
        print("cut.end_condition", json.dumps(tools["sw_cut_extrude"].input_schema["properties"]["end_condition"]))
        print("extrude.thin", json.dumps(tools["sw_extrude"].input_schema["properties"]["thin_thickness"]))
        for name, args in [("sw_fillet", {"radius": 1, "edge_points": [[1, 2]]}),
                           ("sw_fillet", {"radius": 1, "edge_points": [[1, 2, 3, 4]]}),
                           ("sw_fillet", {"radius": -1, "edge_points": [[1, 2, 3]]}),
                           ("sw_extrude", {"depth": 5, "thin_thickness": 0}),
                           ("sw_reference_axis", {"planes": ["a", "b", "c"]}),
                           ("sw_cut_extrude", {"end_condition": "both"})]:
            r = await c.call_tool(name, args)
            print(name, args, "->", "rejected" if r.is_error and "validation error" in r.content[0].text else
                  r.content[0].text[:120])


asyncio.run(main())

