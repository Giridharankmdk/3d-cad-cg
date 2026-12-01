"""The shared MCP server instance and the ``sw_tool`` decorator.

Tool modules import ``sw_tool`` and write plain *synchronous* functions; the
decorator runs them on the dedicated COM thread (see ``swcom``) and turns
SolidWorks/COM failures into readable tool errors.
"""

from __future__ import annotations

import asyncio
import functools
import os
import time
import traceback
from typing import Any, Callable

import pywintypes
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from . import swcom

INSTRUCTIONS = """\
Tools for driving a running SolidWorks 2018 instance through its COM API.

Conventions:
- All lengths are millimetres and all angles are degrees, unless a parameter says otherwise.
  (The server converts to the metres/radians SolidWorks uses internally.)
- Most tools act on the active document; many accept an optional `doc` (title or full path)
  to target another open document.
- Feature/sketch/plane names are the ones shown in the FeatureManager tree, e.g. "Front Plane",
  "Sketch1", "Boss-Extrude1". Use sw_get_feature_tree to discover them.
- Coordinates: sw_sketch_* and sw_add_dimension points are 2D (x, y) in the open sketch's own plane
  coordinates; points for features, faces/edges and mates (sw_fillet edge_points, sw_hole face_point,
  sw_add_mate entityN_point, ...) are 3D MODEL coordinates in mm.
- Typical part workflow: sw_new_document(part) -> sw_create_sketch(plane) -> sw_sketch_* (rectangle,
  circle, line, ...) / sw_add_dimension -> sw_close_sketch -> sw_extrude / sw_cut_extrude / sw_revolve ->
  sw_list_faces_edges (points that pick each face/edge) -> sw_fillet / sw_chamfer / sw_hole ->
  sw_screenshot to check -> sw_save_as (.sldprt, then .step/.stl/... exports).
  Fix sketch mistakes with sw_delete_sketch_entity (entities, dimensions or relations) instead of redrawing.
- Assemblies: sw_insert_component (saved parts) -> sw_list_component_faces_edges (assembly-coordinate points
  per face/edge) -> sw_add_mate (entityN = component name, entityN_point = that point; or plane/axis names).
- sw_screenshot returns an image of the current view; use it to verify geometry visually.
- sw_run_python is an escape hatch for any API call not covered by a dedicated tool.
- If SolidWorks shows a modal dialog it stops answering; tools then fail with the dialog's text until
  the user closes it. SolidWorks is never started implicitly: call sw_connect(launch=True) if needed.
"""

mcp = MCPServer(name="solidworks", instructions=INSTRUCTIONS, version="0.1.0")

# A modal dialog in SolidWorks blocks the single COM thread, and every later call would queue behind it
# forever. Calls wait at most TOOL_TIMEOUT seconds; after that, calls fail fast until the stuck one returns.
TOOL_TIMEOUT = float(os.environ.get("SW_TOOL_TIMEOUT", "180"))
_stuck: tuple[str, float, asyncio.Future] | None = None  # (tool, time.time() it started, its future)


def _acc_texts(hwnd: int) -> list[str]:
    """Static texts of a window via MSAA: the only way to read a TaskDialog's (DirectUIHWND) message."""
    import ctypes
    import uuid

    import pythoncom

    get, texts = pythoncom.DISPATCH_PROPERTYGET, []
    iid = ctypes.create_string_buffer(uuid.UUID("00020400-0000-0000-C000-000000000046").bytes_le, 16)  # IDispatch
    ptr = ctypes.c_void_p()
    if ctypes.oledll.oleacc.AccessibleObjectFromWindow(ctypes.c_void_p(hwnd), ctypes.c_long(-4),  # OBJID_CLIENT
                                                       iid, ctypes.byref(ptr)) or not ptr.value:
        return texts
    acc = pythoncom.ObjectFromAddress(ptr.value, pythoncom.IID_IDispatch)  # takes its own reference
    ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(  # IUnknown::Release of ours
        ctypes.cast(ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents[2])(ptr)

    def walk(acc: Any, depth: int) -> None:  # accChildCount -5001, accChild -5002, accName -5003, accRole -5006
        for i in range(1, min(acc.Invoke(-5001, 0, get, True), 50) + 1):
            try:
                child = acc.Invoke(-5002, 0, get, True, i)
                obj, cid = (child, 0) if child is not None else (acc, i)
                if obj.Invoke(-5006, 0, get, True, cid) == 41 and (name := obj.Invoke(-5003, 0, get, True, cid)):
                    texts.append(name.strip())  # ROLE_SYSTEM_STATICTEXT
                if child is not None and depth < 4:
                    walk(child, depth + 1)
            except pywintypes.com_error:
                continue

    try:
        walk(acc, 0)
    except pywintypes.com_error:
        pass
    return texts


def _sw_dialogs() -> list[str]:
    """Visible dialog boxes (#32770) of SLDWORKS.exe as "'title': text [buttons]". Win32/MSAA, no SolidWorks COM."""
    import pythoncom
    import win32api
    import win32con
    import win32gui
    import win32process

    pythoncom.CoInitialize()  # MSAA in this worker thread
    exe: dict[int, str] = {}

    def exe_of(hwnd: int) -> str:
        pid = win32process.GetWindowThreadProcessId(hwnd)[1]
        if pid not in exe:
            try:
                h = win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION | win32con.PROCESS_VM_READ, False, pid)
                try:
                    exe[pid] = os.path.basename(win32process.GetModuleFileNameEx(h, None)).lower()
                finally:
                    win32api.CloseHandle(h)
            except pywintypes.error:
                exe[pid] = ""
        return exe[pid]

    found: list[str] = []

    def on_window(hwnd: int, _: Any) -> bool:
        if (win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "#32770"
                and exe_of(hwnd) == "sldworks.exe"):
            texts: dict[str, list[str]] = {"Static": [], "Button": []}
            direct_ui: list[int] = []

            def on_child(child: int, _: Any) -> bool:
                kind = win32gui.GetClassName(child)
                if kind == "DirectUIHWND":
                    direct_ui.append(child)
                elif kind in texts and win32gui.IsWindowVisible(child) and (t := win32gui.GetWindowText(child).strip()):
                    texts[kind].append(t.replace("&", ""))
                return True

            try:
                win32gui.EnumChildWindows(hwnd, on_child, None)
            except pywintypes.error:
                pass
            for child in direct_ui:  # task dialogs (SolidWorks message boxes) draw their text in a DirectUIHWND
                try:
                    texts["Static"] += _acc_texts(child)
                except (pywintypes.error, pywintypes.com_error, OSError):
                    pass
            text = " ".join(texts["Static"])[:400]
            found.append(f"{win32gui.GetWindowText(hwnd)!r}: {text or '(no text)'}"
                         + (f" [buttons: {', '.join(texts['Button'][:6])}]" if texts["Button"] else ""))
        return True

    try:
        win32gui.EnumWindows(on_window, None)
    except pywintypes.error:
        pass
    return found


async def _blocked_error(tool: str, since: float) -> ToolError:
    try:
        dialogs = await asyncio.to_thread(_sw_dialogs)
    except Exception:  # the probe is best effort; the "busy" message must still get out
        dialogs = []
    waited = f"{tool} has been running for {time.time() - since:.0f} s (since {time.strftime('%H:%M:%S', time.localtime(since))})"
    if dialogs:
        return ToolError(f"SolidWorks is blocked by a dialog: {'; '.join(dialogs)}. {waited}. Ask the user to "
                         "answer/close it in SolidWorks; until then every SolidWorks tool fails immediately.")
    return ToolError(f"SolidWorks is still busy: {waited} and no SolidWorks dialog is visible (it may just be "
                     "slow, or a dialog is hidden behind another window). Its changes still apply when it finishes "
                     "but its result is lost. Every SolidWorks tool fails immediately until then; retry later "
                     "(check the model state again) or ask the user to check SolidWorks.")


def sw_tool(**tool_kwargs: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Register a synchronous SolidWorks function as an MCP tool run on the COM thread."""

    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(fn)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            global _stuck
            if _stuck is not None:
                if not _stuck[2].done():
                    raise await _blocked_error(_stuck[0], _stuck[1])
                _stuck = None
            started = time.time()
            fut = asyncio.ensure_future(swcom.run_com(fn, *args, **kwargs))
            try:
                done, _pending = await asyncio.wait({fut}, timeout=TOOL_TIMEOUT)
                if not done:
                    _stuck = (fn.__name__, started, fut)
                    fut.add_done_callback(lambda f: f.cancelled() or f.exception())  # no "never retrieved" log
                    raise await _blocked_error(fn.__name__, started)
                return fut.result()
            except ToolError:
                raise
            except swcom.SolidWorksError as exc:
                raise ToolError(str(exc)) from exc
            except pywintypes.com_error as exc:
                raise ToolError(f"{fn.__name__}: {swcom.com_error_text(exc)}") from exc
            except Exception as exc:  # surface the real cause to the model
                tb = traceback.format_exc(limit=4)
                raise ToolError(f"{fn.__name__} failed: {type(exc).__name__}: {exc}\n{tb}") from exc

        mcp.tool(**tool_kwargs)(wrapper)
        return fn  # keep the plain function importable for tests / sw_run_python

    return decorator
