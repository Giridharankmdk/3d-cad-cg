"""Live test of the sw_tool timeout: a real SolidWorks message box blocks the COM thread.

    uv run python tests/out/core/blocked.py
"""
import asyncio
import os
import sys
import time
from pathlib import Path

os.environ["SW_TOOL_TIMEOUT"] = "6"
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import win32con  # noqa: E402
import win32gui  # noqa: E402
from mcp import Client  # noqa: E402

from solidworks_mcp import app as app_mod  # noqa: E402
from solidworks_mcp.server import mcp  # noqa: E402

MSG = "MCP timeout test - this box closes itself"


def text(r):
    return "\n".join(getattr(b, "text", repr(b)) for b in r.content)


def print(*a):  # sw_run_python redirects sys.stdout while its (blocked) code runs
    sys.__stdout__.write(" ".join(map(str, a)) + "\n")
    sys.__stdout__.flush()


def dismiss() -> int:
    hits = []

    def cb(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "#32770":
            kids = []
            win32gui.EnumChildWindows(hwnd, lambda c, _: kids.append(c) or True, None)
            if any(MSG in t for c in kids if win32gui.GetClassName(c) == "DirectUIHWND" for t in app_mod._acc_texts(c)):
                hits.append(hwnd)
        return True

    win32gui.EnumWindows(cb, None)
    for h in hits:
        win32gui.PostMessage(h, win32con.WM_COMMAND, win32con.IDOK, 0)
    return len(hits)


async def main():
    async with Client(mcp, raise_exceptions=False) as c:
        t = time.time()
        r = await c.call_tool("sw_run_python", {"doc": "bracket.SLDPRT",
                                                "code": f"result = sw.SendMsgToUser2({MSG!r}, C.swMbInformation, C.swMbOk)"})
        print(f"[1] after {time.time() - t:.1f}s is_error={r.is_error}\n{text(r)}\n")
        t = time.time()
        r = await c.call_tool("sw_status", {})
        print(f"[2] after {time.time() - t:.1f}s is_error={r.is_error}\n{text(r)}\n")
        print("dismissed:", dismiss())
        for _ in range(20):
            await asyncio.sleep(0.5)
            if app_mod._stuck is None or app_mod._stuck[2].done():
                break
        r = await c.call_tool("sw_status", {})
        print(f"[3] is_error={r.is_error}\n{text(r)[:300]}")


asyncio.run(main())
