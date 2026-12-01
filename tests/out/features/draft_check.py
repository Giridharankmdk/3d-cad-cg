"""Live check of sw_extrude draft direction / optional depth through the MCP client.

uv run python tests/out/features/draft_check.py
"""
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from mcp import Client  # noqa: E402

from solidworks_mcp.server import mcp  # noqa: E402

CASES = [  # (label, extrude args)
    ("default_draft", {"depth": 20, "draft_angle": 5}),
    ("outward_draft", {"depth": 20, "draft_angle": 5, "draft_outward": True}),
    ("thin_default_draft", {"depth": 20, "draft_angle": 5, "thin_thickness": 2}),
    ("through_all_no_depth", {"end_condition": "through_all"}),
    ("blind_no_depth_should_fail", {}),
]


async def call(client, name, args):
    res = await client.call_tool(name, args)
    text = "\n".join(b.text for b in res.content if getattr(b, "type", "") == "text")
    if getattr(res, "is_error", False):
        raise RuntimeError(f"{name}: {text}")
    return json.loads(text) if text.strip().startswith(("{", "[")) else text


async def main():
    async with Client(mcp, raise_exceptions=False) as client:
        for label, args in CASES:
            title = (await call(client, "sw_new_document", {"doc_type": "part"}))["title"]
            try:
                await call(client, "sw_create_sketch", {"plane": "Top Plane", "doc": title})
                await call(client, "sw_sketch_center_rectangle", {"cx": 0, "cy": 0, "width": 40, "height": 40, "doc": title})
                await call(client, "sw_close_sketch", {"doc": title})
                if label == "through_all_no_depth":
                    # through_all needs material: make a base, then a second sketch through it
                    await call(client, "sw_extrude", {"depth": 10, "doc": title})
                    await call(client, "sw_create_sketch", {"plane": "Top Plane", "doc": title})
                    await call(client, "sw_sketch_circle", {"cx": 0, "cy": 0, "radius": 30, "doc": title})
                    await call(client, "sw_close_sketch", {"doc": title})
                try:
                    r = await call(client, "sw_extrude", {**args, "doc": title})
                except RuntimeError as exc:
                    print(label, "EXTRUDE ERROR", exc)
                    continue
                lf = await call(client, "sw_list_faces_edges", {"doc": title, "kind": "faces"})
                planes = [(f["area_mm2"], f.get("normal")) for f in lf["faces"] if f["type"] == "plane"
                          and f.get("normal") and abs(f["normal"][1]) > 0.99]
                print(label, r["feature"], "horizontal faces (area, normal):", planes)
                if label in ("default_draft", "thin_default_draft"):
                    shot = await client.call_tool("sw_screenshot", {"doc": title})
                    for b in shot.content:
                        if getattr(b, "type", "") == "image":
                            import base64
                            p = Path(__file__).parent / f"{label}.png"
                            p.write_bytes(base64.b64decode(b.data))
                            print("screenshot", p)
            finally:
                print("close", await call(client, "sw_close_document", {"doc": title}))


asyncio.run(main())
