"""Does SaveBMP/GetVisibleBox work on a document whose window is not the active one?"""
import ctypes
import sys
from pathlib import Path

ctypes.windll.shcore.SetProcessDpiAwareness(2)
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import win32gui  # noqa: E402
from PIL import Image  # noqa: E402

from solidworks_mcp import swcom  # noqa: E402

OUT = Path(__file__).resolve().parent / "probe"


def main():
    swcom.activate(swcom.doc_by_name("view_asm"))
    doc = swcom.doc_by_name("view_box")
    print("active:", swcom.active_doc().GetTitle())
    view = swcom.typed(doc.ActiveView, "IModelView")
    hwnd = view.GetViewHWnd()
    print("hwnd", hwnd, "visible", win32gui.IsWindowVisible(hwnd), "client", win32gui.GetClientRect(hwnd),
          "visiblebox", view.GetVisibleBox())
    doc.ShowNamedView2("*Top", 5)
    doc.ViewZoomtofit2()
    p = OUT / "inactive.bmp"
    print("SaveBMP", doc.SaveBMP(str(p), 0, 0))
    im = Image.open(p)
    print(im.size)
    im.save(OUT / "inactive.png")
    p.unlink()
    print("active after:", swcom.active_doc().GetTitle())


swcom.call_com(main)
