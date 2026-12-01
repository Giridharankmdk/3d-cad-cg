"""List visible top-level dialog windows of the SolidWorks process (no COM)."""
import sys
import win32gui
import win32process

pid = None
for arg in sys.argv[1:]:
    pid = int(arg)


def cb(h, out):
    if win32gui.IsWindowVisible(h):
        _t, p = win32process.GetWindowThreadProcessId(h)
        cls = win32gui.GetClassName(h)
        if (pid is None or p == pid) and cls == "#32770":
            kids = []
            win32gui.EnumChildWindows(h, lambda c, k: k.append((win32gui.GetClassName(c), win32gui.GetWindowText(c), win32gui.GetDlgCtrlID(c))), kids)
            out.append((h, p, win32gui.GetWindowText(h), kids))


res = []
win32gui.EnumWindows(cb, res)
for r in res:
    print(r)
