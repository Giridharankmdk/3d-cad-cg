"""Live test of the sw_tool timeout when SolidWorks is just slow (no dialog)."""
import asyncio
import os
import sys
from pathlib import Path

os.environ["SW_TOOL_TIMEOUT"] = "4"
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from mcp import Client  # noqa: E402

from solidworks_mcp.server import mcp  # noqa: E402


def out(*a):
    sys.__stdout__.write(" ".join(map(str, a)) + "\n")
    sys.__stdout__.flush()


async def main():
    async with Client(mcp, raise_exceptions=False) as c:
        r = await c.call_tool("sw_run_python", {"doc": "bracket.SLDPRT", "code": "import time; time.sleep(8)"})
        out("[1]", r.is_error, r.content[0].text)
        r = await c.call_tool("sw_status", {})
        out("[2]", r.is_error, r.content[0].text)
        await asyncio.sleep(5)
        r = await c.call_tool("sw_status", {})
        out("[3]", r.is_error, r.content[0].text[:60])


asyncio.run(main())
