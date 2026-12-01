"""Probe how SaveBMP frames the view at different sizes."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import win32gui  # noqa: E402
from PIL import Image  # noqa: E402

from solidworks_mcp import swcom  # noqa: E402

OUT = Path(__file__).resolve().parent / "probe"
OUT.mkdir(exist_ok=True)
sizes = [tuple(map(int, s.split("x"))) for s in sys.argv[1:]] or [(0, 0), (1280, 960), (800, 600), (600, 900)]


def main():
    doc = swcom.doc_by_name("view_box")
    doc = swcom.activate(doc)
    view = swcom.typed(doc.ActiveView, "IModelView")
    hwnd = view.GetViewHWnd()
    rect = win32gui.GetClientRect(hwnd)
    print("hwnd", hwnd, "client", rect, "frame", view.FrameLeft, view.FrameTop, view.FrameWidth, view.FrameHeight,
          "state", view.FrameState)
    print("visiblebox", view.GetVisibleBox(), "scale2", view.Scale2)
    doc.ShowNamedView2("*Front", 1)
    doc.ViewZoomtofit2()
    doc.GraphicsRedraw2()
    for w, h in sizes + [(rect[2], rect[3])]:
        p = OUT / f"front_{w}x{h}.bmp"
        ok = doc.SaveBMP(str(p), w, h)
        size = Image.open(p).size if p.exists() else None
        print(w, h, ok, size)
        if size:
            Image.open(p).save(p.with_suffix(".png"))
            p.unlink()


swcom.call_com(main)

