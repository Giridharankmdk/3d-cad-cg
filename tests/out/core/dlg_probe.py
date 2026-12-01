"""List visible #32770 windows of SLDWORKS.exe with every child's class and text (WM_GETTEXT)."""
import sys

import win32api
import win32con
import win32gui
import win32process


def wm_text(h):
    n = win32gui.SendMessageTimeout(h, win32con.WM_GETTEXTLENGTH, 0, 0, win32con.SMTO_ABORTIFHUNG, 500)[1]
    if not n:
        return ""
    buf = win32gui.PyMakeBuffer((n + 1) * 2)
    win32gui.SendMessageTimeout(h, win32con.WM_GETTEXT, n + 1, buf, win32con.SMTO_ABORTIFHUNG, 500)
    return buf.tobytes().decode("utf-16-le", "replace").split("\0")[0]


def exe(hwnd):
    pid = win32process.GetWindowThreadProcessId(hwnd)[1]
    try:
        h = win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION | win32con.PROCESS_VM_READ, False, pid)
        return win32process.GetModuleFileNameEx(h, None).lower()
    except Exception:
        return ""


def cb(hwnd, _):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "#32770" and exe(hwnd).endswith("sldworks.exe"):
        print("DIALOG", hwnd, repr(win32gui.GetWindowText(hwnd)))
        kids = []
        win32gui.EnumChildWindows(hwnd, lambda c, _: kids.append(c) or True, None)
        for c in kids:
            print("   ", win32gui.GetClassName(c), win32gui.IsWindowVisible(c), repr(win32gui.GetWindowText(c)), repr(wm_text(c)))
        if "--ok" in sys.argv:
            win32gui.PostMessage(hwnd, win32con.WM_COMMAND, win32con.IDOK, 0)
            print("   -> posted IDOK")
    return True


win32gui.EnumWindows(cb, None)
