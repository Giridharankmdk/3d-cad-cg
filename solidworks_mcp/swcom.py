"""COM plumbing for talking to SolidWorks 2018 (API version 26).

Every SolidWorks call must happen on one thread: COM objects belong to the
apartment that created them, and the MCP runtime would otherwise run each tool
on an arbitrary worker thread. ``run_com`` marshals work onto a single
dedicated thread that owns the connection.

Objects returned by SolidWorks are plain ``IDispatch`` pointers with no usable
type info, so we wrap them in the makepy-generated early-bound classes via
``typed(obj, "IModelDoc2")``. Early binding gives correct method/property
semantics and returns ByRef out-params as part of a result tuple.
"""

from __future__ import annotations

import concurrent.futures
import os
import threading
from pathlib import Path
from typing import Any, Callable, TypeVar

import pythoncom
import pywintypes
import win32com
import win32com.client
from win32com.client import VARIANT, gencache

T = TypeVar("T")

PROGID = os.environ.get("SW_PROGID", "SldWorks.Application.26")
SW_INSTALL_DIR = Path(os.environ.get("SW_INSTALL_DIR", r"D:\Apps\SOLIDWORKS"))

# Keep generated wrappers next to the project instead of %TEMP% (which gets cleaned).
_GEN_DIR = Path(__file__).resolve().parent.parent / ".gen_py"
_GEN_DIR.mkdir(exist_ok=True)
win32com.__gen_path__ = str(_GEN_DIR)
win32com.gen_py.__path__ = [str(_GEN_DIR)]  # where generated modules are imported from
gencache.__init__()  # re-read the cache index from the new location


# --------------------------------------------------------------------------- #
# Single COM thread
# --------------------------------------------------------------------------- #

def _com_init() -> None:
    pythoncom.CoInitialize()


_executor = concurrent.futures.ThreadPoolExecutor(
    max_workers=1, thread_name_prefix="sw-com", initializer=_com_init
)
_com_thread_ident: int | None = None


def _mark_thread() -> None:
    global _com_thread_ident
    _com_thread_ident = threading.get_ident()


_executor.submit(_mark_thread).result()


def on_com_thread() -> bool:
    return threading.get_ident() == _com_thread_ident


def call_com(fn: Callable[..., T], *args: Any, **kwargs: Any) -> T:
    """Run ``fn`` on the COM thread and block for the result (sync callers)."""
    if on_com_thread():
        return fn(*args, **kwargs)
    return _executor.submit(fn, *args, **kwargs).result()


async def run_com(fn: Callable[..., T], *args: Any, **kwargs: Any) -> T:
    """Run ``fn`` on the COM thread without blocking the event loop."""
    import asyncio

    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(_executor, lambda: fn(*args, **kwargs))


# --------------------------------------------------------------------------- #
# Type libraries
# --------------------------------------------------------------------------- #

_sw_mod = None
_const_mod = None


def _ensure_tlb(filename: str):
    tlb = pythoncom.LoadTypeLib(str(SW_INSTALL_DIR / filename))
    guid, lcid, _syskind, major, minor, _flags = tlb.GetLibAttr()
    return gencache.EnsureModule(guid, lcid, major, minor)


def swmod():
    """The makepy module for sldworks.tlb (interfaces such as IModelDoc2)."""
    global _sw_mod
    if _sw_mod is None:
        _sw_mod = _ensure_tlb("sldworks.tlb")
    return _sw_mod


def _constmod():
    global _const_mod
    if _const_mod is None:
        _const_mod = _ensure_tlb("swconst.tlb")
    return _const_mod


class _Constants:
    """Lazy access to swconst enums: ``C.swDocPART``."""

    def __getattr__(self, name: str) -> int:
        return getattr(_constmod().constants, name)


C = _Constants()


# --------------------------------------------------------------------------- #
# Wrapping helpers
# --------------------------------------------------------------------------- #

def typed(obj: Any, interface: str) -> Any:
    """Wrap a raw IDispatch returned by SolidWorks in its early-bound interface.

    Returns None when ``obj`` is None so callers can test the result directly.
    """
    if obj is None:
        return None
    raw = getattr(obj, "_oleobj_", obj)
    return getattr(swmod(), interface)(raw)


def typed_list(objs: Any, interface: str) -> list[Any]:
    """Wrap every element of a SAFEARRAY/tuple result; tolerate None."""
    if not objs:
        return []
    return [typed(o, interface) for o in objs]


def nothing() -> None:
    """VBA ``Nothing`` for IDispatch arguments of early-bound calls (e.g. SelectByID2 Callout).

    makepy's InvokeTypes marshals a plain None as a null IDispatch; a
    VARIANT(VT_DISPATCH, None) is rejected. (Late-bound/dynamic calls would need the VARIANT.)
    """
    return None


def byref_long(value: int = 0) -> VARIANT:
    return VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, value)


def com_error_text(exc: BaseException) -> str:
    if isinstance(exc, pywintypes.com_error):
        hr, msg, excinfo, _arg = exc.args
        detail = excinfo[2] if excinfo and len(excinfo) > 2 and excinfo[2] else ""
        return f"COM error {hr & 0xFFFFFFFF:#010x}: {msg}{' - ' + detail if detail else ''}"  # HRESULTs are signed
    return f"{type(exc).__name__}: {exc}"


class SolidWorksError(RuntimeError):
    """A SolidWorks call failed in a way the caller should see verbatim."""


# --------------------------------------------------------------------------- #
# Connection
# --------------------------------------------------------------------------- #

_app = None


def _connect(launch: bool):
    try:
        raw = win32com.client.GetActiveObject(PROGID)
    except pywintypes.com_error:
        if not launch:
            raise SolidWorksError(
                "SolidWorks is not running. Call sw_connect(launch=True) to start it."
            ) from None
        raw = win32com.client.Dispatch(PROGID)
    app = typed(raw, "ISldWorks")
    app.Visible = True
    return app


def app(launch: bool = False):
    """The connected ``ISldWorks``; (re)connects if the old link died.

    Only sw_connect passes ``launch=True``: a cold start can block on licence/recovery dialogs, so other
    tools fail with "call sw_connect(launch=True)" instead of silently starting SolidWorks.
    Must be called on the COM thread.
    """
    global _app
    if _app is not None:
        try:
            _app.RevisionNumber()
            return _app
        except pywintypes.com_error:
            _app = None  # SolidWorks was closed; reconnect below
    _app = _connect(launch)
    return _app


def active_doc(required: bool = True):
    """The active document as ``IModelDoc2`` (None if allowed and none open)."""
    doc = typed(app().ActiveDoc, "IModelDoc2")
    if doc is None and required:
        raise SolidWorksError("No active document. Open or create one first.")
    return doc


def _match_rank(d, want: str, want_path: str | None) -> int | None:
    """How well open document ``d`` matches the lower-cased name ``want`` (0 best); None if not at all."""
    title, path = d.GetTitle().lower(), d.GetPathName()
    if want_path and path and os.path.normcase(path) == want_path:
        return 0
    if title == want:
        return 1
    if path and Path(path).name.lower() == want:
        return 2
    # A drawing's title ends in its *active* sheet ("Draw1 - Sheet2"); a part and its drawing share a stem.
    if (path and Path(path).stem.lower() == want) or (
            d.GetType() == 3 and title.rsplit(" - ", 1)[0] in (want, want.rsplit(" - ", 1)[0])):
        return 3
    return None


def doc_by_name(name: str | None, required: bool = True, doc_type: int | tuple[int, ...] | None = None):
    """Find an open document by full path, title, file name or stem; None/'' means the active one.

    Candidates are ranked path > title > file name > stem/drawing base title; documents of ``doc_type``
    (swDocumentTypes_e, or a tuple of them) are preferred when any match, then visible ones. A tie at
    the best rank raises rather than guessing (bracket.SLDPRT vs bracket.SLDDRW for "bracket").
    """
    if not name:
        return active_doc(required)
    want = name.strip().lower()
    # Paths may use forward slashes or be relative to the server's working directory.
    want_path = os.path.normcase(os.path.abspath(name)) if ("/" in name or "\\" in name) else None
    found = [(r, d) for d in open_documents() if (r := _match_rank(d, want, want_path)) is not None]
    if doc_type is not None:
        types = doc_type if isinstance(doc_type, tuple) else (doc_type,)
        found = [(r, d) for r, d in found if d.GetType() in types] or found
    if found:
        best = min(r for r, _ in found)
        found = [d for r, d in found if r == best]
        found = [d for d in found if d.Visible] or found
    if len(found) > 1:
        listed = "; ".join(f"{d.GetTitle()!r} ({doc_type_name(d)}, {d.GetPathName() or 'unsaved'})" for d in found)
        raise SolidWorksError(f"{name!r} matches several open documents: {listed}. "
                              "Pass the exact title or full path (see sw_list_documents).")
    doc = found[0] if found else None
    if doc is None and required:
        raise SolidWorksError(f"No open document named {name!r}. See sw_list_documents for open titles/paths.")
    return doc


def open_documents() -> list[Any]:
    """All open documents (including invisible ones loaded by assemblies)."""
    docs = []
    d = typed(app().GetFirstDocument(), "IModelDoc2")
    while d is not None:
        docs.append(d)
        d = typed(d.GetNext(), "IModelDoc2")
    return docs


def _doc_key(doc) -> str:
    """Identity of an open document: its path, or its title while it has never been saved."""
    return (doc.GetPathName() or doc.GetTitle()).lower()


def activate(doc) -> Any:
    """Make ``doc`` the active window and return it re-fetched as active (no-op if it already is)."""
    sw, title, key = app(), doc.GetTitle(), _doc_key(doc)

    def current():
        a = active_doc(required=False)
        return a if a is not None and _doc_key(a) == key else None

    if (a := current()) is not None:
        return a
    errors = 0
    # A drawing's title carries its sheet ("Draw1 - Sheet1") and may not resolve, so try the path and the
    # base title too; the base may also be another document's title, hence the check of what got activated.
    for name in dict.fromkeys(n for n in (doc.GetPathName(), title, title.rsplit(" - ", 1)[0]) if n):
        # ActivateDoc3's last arg is a ByRef error code; makepy returns (doc, errors).
        _doc, errors = sw.ActivateDoc3(name, False, C.swDontRebuildActiveDoc, 0)
        if (a := current()) is not None:  # swDocNeedsRebuildWarning (2) is only a warning
            return a
    raise SolidWorksError(f"Could not activate {title!r} (swActivateDocError_e={errors}).")


DOC_TYPES = {1: "part", 2: "assembly", 3: "drawing"}


def doc_type_name(doc) -> str:
    return DOC_TYPES.get(doc.GetType(), "unknown")


# --------------------------------------------------------------------------- #
# Selection
# --------------------------------------------------------------------------- #

def select(doc, name: str, sel_type: str, append: bool = False, mark: int = 0,
           x: float = 0.0, y: float = 0.0, z: float = 0.0) -> None:
    """``SelectByID2`` with a clear error when nothing was selected.

    ``sel_type`` is the SolidWorks selection type string, e.g. "PLANE",
    "SKETCH", "BODYFEATURE", "EDGE", "FACE", "COMPONENT", "DIMENSION".
    For entities picked by coordinates pass name="" and x/y/z in metres (model coordinates).
    """
    ext = typed(doc.Extension, "IModelDocExtension")
    ok = ext.SelectByID2(name, sel_type, x, y, z, append, mark, nothing(),
                         C.swSelectOptionDefault)
    if not ok:
        kind = sel_type.upper()
        if not name:
            where = f" at ({to_mm(x):g}, {to_mm(y):g}, {to_mm(z):g}) mm"
            hint = ("The point must lie on the entity in MODEL coordinates; sw_list_faces_edges lists points "
                    "that select each face/edge." if kind in ("FACE", "EDGE", "VERTEX") else
                    "The point must lie on the entity in MODEL coordinates (not 2D sketch coordinates).")
        else:
            where = ""
            hint = {"COMPONENT": "Check the name with sw_list_components.",
                    "MATE": "Check the name with sw_list_mates.",
                    "DIMENSION": "Check the name with sw_list_dimensions.",
                    }.get(kind, "Check the name with sw_get_feature_tree.")
        raise SolidWorksError(f"Could not select {sel_type} {name!r}{where}. {hint}")


# --------------------------------------------------------------------------- #
# Units
# --------------------------------------------------------------------------- #

MM = 0.001  # SolidWorks API lengths are always metres


def mm(v: float) -> float:
    return v * MM


def to_mm(v_m: float) -> float:
    return round(v_m / MM, 6)
