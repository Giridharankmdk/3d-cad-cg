"""Live test driver for the features module: real MCP Client calls, chained with Python.

uv run python tests/out/features/drive.py <scenario>
"""
from __future__ import annotations

import asyncio
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from mcp import Client  # noqa: E402

from solidworks_mcp.server import mcp  # noqa: E402

OUT = Path(__file__).resolve().parent
TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates\Part.prtdot"


class S:
    def __init__(self, client, tag):
        self.c, self.tag, self.n, self.docs = client, tag, 0, []

    async def __call__(self, name, args=None, expect_error=False, quiet=False):
        args = args or {}
        r = await self.c.call_tool(name, args)
        err = bool(getattr(r, "is_error", False))
        text = []
        for i, b in enumerate(r.content):
            if b.type == "text":
                text.append(b.text)
            elif b.type == "image":
                p = OUT / f"{self.tag}_{self.n:02d}_{name}.png"
                p.write_bytes(base64.b64decode(b.data))
                text.append(f"[image {p}]")
        self.n += 1
        flag = ("EXPECTED-ERR" if expect_error else "!!ERROR") if err else ("!!UNEXPECTED-OK" if expect_error else "ok")
        body = "\n".join(text)
        print(f"=== {name} {json.dumps(args)} -> {flag}")
        print(body if not quiet else body[:600])
        try:
            return json.loads(body)
        except Exception:
            return body

    async def new_part(self, stem):
        r = await self("sw_new_document", {"doc_type": "part", "template": TPL})
        title = r["title"]
        path = str(OUT / f"{stem}.SLDPRT")
        await self("sw_save_as", {"path": path, "doc": title})
        self.docs.append(path)
        return path

    async def close_all(self):
        for p in self.docs:
            await self("sw_close_document", {"doc": p})


async def main(scenario):
    import scenarios  # noqa
    async with Client(mcp, raise_exceptions=False) as client:
        s = S(client, scenario)
        try:
            await getattr(scenarios, scenario)(s)
        finally:
            await s.close_all()


if __name__ == "__main__":
    sys.path.insert(0, str(OUT))
    asyncio.run(main(sys.argv[1]))
