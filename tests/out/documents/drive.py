"""Chained MCP calls for live-testing the documents module (titles of new docs feed later calls)."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from mcp import Client  # noqa: E402

from solidworks_mcp.server import mcp  # noqa: E402

OUT = Path(__file__).resolve().parent
TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates"

BOX = """
doc.ClearSelection2(True)
select(doc, "Front Plane", "PLANE")
sm = typed(doc.SketchManager, "ISketchManager")
sm.InsertSketch(True); sm.AddToDB = True
sm.CreateCenterRectangle(0, 0, 0, mm(25), mm(15), 0)
sm.AddToDB = False; sm.InsertSketch(True)
doc.ClearSelection2(True)
select(doc, "Sketch1", "SKETCH")
fm = typed(doc.FeatureManager, "IFeatureManager")
f = typed(fm.FeatureExtrusion2(True, False, False, 0, 0, mm(20), 0, False, False, False, False, 0, 0,
      False, False, False, False, True, True, True, 0, 0, False), "IFeature")
result = f.Name if f else None
"""


class Session:
    def __init__(self, client):
        self.c, self.n, self.failures = client, 0, []

    async def __call__(self, name, args=None, expect_error=False):
        args = args or {}
        r = await self.c.call_tool(name, args)
        err = bool(getattr(r, "is_error", False))
        text = "\n".join(getattr(b, "text", repr(b)) for b in r.content)
        tag = "ERROR" if err else "ok"
        print(f"=== [{self.n}] {name} {json.dumps(args)} -> {tag}{' (expected)' if err and expect_error else ''}")
        print(text[:3000])
        if err != expect_error:
            self.failures.append(f"[{self.n}] {name}: {'unexpected error' if err else 'expected an error'}")
        self.n += 1
        try:
            return json.loads(text)
        except ValueError:
            return text


async def main(scenario: str) -> int:
    async with Client(mcp, raise_exceptions=False) as client:
        s = Session(client)
        mine: list[str] = []
        try:
            await globals()[scenario](s, mine)
        finally:
            for t in mine:  # close everything we created, even on failure
                await s("sw_close_document", {"doc": t})
        print("\nFAILURES:", s.failures or "none")
        return 1 if s.failures else 0


if __name__ == "__main__":
    import scenarios  # noqa: E402  (scenario functions live next to this file)
    globals().update({k: v for k, v in vars(scenarios).items() if not k.startswith("_")})
    sys.exit(asyncio.run(main(sys.argv[1])))
