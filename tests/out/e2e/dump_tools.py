"""Dump full tool descriptions + input schemas (what Claude sees) to tests/out/e2e/tools.txt."""
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from mcp import Client  # noqa: E402

from solidworks_mcp.server import mcp  # noqa: E402


async def main():
    async with Client(mcp, raise_exceptions=False) as c:
        tools = (await c.list_tools()).tools
        out = []
        for t in tools:
            props = (t.input_schema or {}).get("properties", {})
            out.append(f"## {t.name}\n{t.description}\nPARAMS: {json.dumps(props)}\n")
        Path(__file__).with_name("tools.txt").write_text("\n".join(out), encoding="utf-8")
        print(len(tools))


asyncio.run(main())
