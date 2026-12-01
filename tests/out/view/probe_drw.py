"""Probe SaveBMP + visible box for a drawing and an assembly window."""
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
OUT.mkdir(exist_ok=True)


def main():
    for name in sys.argv[1:] or ["view_box.SLDDRW", "view_asm"]:
        doc = swcom.activate(swcom.doc_by_name(name))
        view = swcom.typed(doc.ActiveView, "IModelView")
        hwnd = view.GetViewHWnd()
        cl = win32gui.GetClientRect(hwnd)
        org = win32gui.ClientToScreen(hwnd, (0, 0))
        doc.ViewZoomtofit2()
        doc.GraphicsRedraw2()
        print(name, doc.GetTitle(), "client", cl, "origin", org, "visiblebox", view.GetVisibleBox(),
              "mode", view.DisplayMode)
        stem = Path(name).stem + Path(name).suffix.replace(".", "_")
        for w, h in [(0, 0), (cl[2] * 2, cl[3] * 2)]:
            p = OUT / f"{stem}_{w}x{h}.bmp"
            ok = doc.SaveBMP(str(p), w, h)
            if p.exists():
                im = Image.open(p)
                print("  ", w, h, ok, im.size)
                im.save(p.with_suffix(".png"))
                p.unlink()
            else:
                print("  ", w, h, ok, "no file")


swcom.call_com(main)
