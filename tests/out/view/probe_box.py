"""Probe GetVisibleBox vs the view window geometry (DPI aware) and model placement in a native SaveBMP."""
import ctypes
import sys
from pathlib import Path

ctypes.windll.shcore.SetProcessDpiAwareness(2)  # physical pixels for win32gui
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import win32gui  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

from solidworks_mcp import swcom  # noqa: E402

OUT = Path(__file__).resolve().parent / "probe"
OUT.mkdir(exist_ok=True)
orient = sys.argv[1] if len(sys.argv) > 1 else "*Front"


def bbox_dark(im):
    # model pixels are much darker than the scene background
    g = im.convert("L").point(lambda v: 255 if v < 150 else 0)
    return g.getbbox()


def main():
    doc = swcom.activate(swcom.doc_by_name("view_box"))
    view = swcom.typed(doc.ActiveView, "IModelView")
    hwnd = view.GetViewHWnd()
    cl = win32gui.GetClientRect(hwnd)
    org = win32gui.ClientToScreen(hwnd, (0, 0))
    print("client", cl, "client origin on screen", org, "window rect", win32gui.GetWindowRect(hwnd))
    top = win32gui.GetAncestor(hwnd, 2)
    print("top", win32gui.GetWindowText(top), win32gui.GetWindowRect(top))
    # children of the view's parent overlapping it (e.g. FeatureManager pane)
    parent = win32gui.GetParent(hwnd)
    kids = []
    win32gui.EnumChildWindows(parent, lambda h, _: kids.append(h) or True, None)
    for h in kids:
        if win32gui.IsWindowVisible(h) and win32gui.GetParent(h) == parent:
            print("  sibling", h, win32gui.GetClassName(h), win32gui.GetWindowRect(h))
    doc.ShowNamedView2(orient, -1)
    doc.ViewZoomtofit2()
    doc.GraphicsRedraw2()
    print("visiblebox", view.GetVisibleBox())
    p = OUT / "native.bmp"
    doc.SaveBMP(str(p), 0, 0)
    im = Image.open(p).convert("RGB")
    print("native size", im.size, "dark bbox", bbox_dark(im))
    for k in (2,):
        p2 = OUT / f"native_x{k}.bmp"
        doc.SaveBMP(str(p2), im.width * k, im.height * k)
        im2 = Image.open(p2).convert("RGB")
        print(f"x{k} size", im2.size, "dark bbox", bbox_dark(im2))


swcom.call_com(main)
