"""Show a SolidWorks message box from a worker thread, read its text via MSAA, then click OK."""
import ctypes
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pythoncom  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

from solidworks_mcp import app as app_mod  # noqa: E402
from solidworks_mcp import swcom  # noqa: E402

MSG = "MCP dialog-text probe - this box closes itself"


def show():
    swcom.call_com(lambda: swcom.app().SendMsgToUser2(MSG, swcom.C.swMbWarning, swcom.C.swMbOkCancel))


threading.Thread(target=show, daemon=True).start()
time.sleep(3)
t = time.time()
print("dialogs:", app_mod._sw_dialogs(), f"({time.time() - t:.2f}s)")
pythoncom.CoInitialize()
get = pythoncom.DISPATCH_PROPERTYGET


def dump(acc, depth, cid=0):
    try:
        print("  " * depth, "role", acc.Invoke(-5006, 0, get, True, cid), "name", repr(acc.Invoke(-5003, 0, get, True, cid)))
    except Exception as e:
        print("  " * depth, "ERR", e)
    if cid:
        return
    try:
        n = acc.Invoke(-5001, 0, get, True)
    except Exception as e:
        print("  " * depth, "count ERR", e); return
    for i in range(1, n + 1):
        try:
            ch = acc.Invoke(-5002, 0, get, True, i)
        except Exception as e:
            ch = None
        if ch is not None:
            dump(ch, depth + 1)
        else:
            dump(acc, depth + 1, i)


def top(hwnd, _):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "#32770" and win32gui.GetWindowText(hwnd) == "SOLIDWORKS":
        hs = [hwnd]
        win32gui.EnumChildWindows(hwnd, lambda c, _: hs.append(c) or True, None)
        for h in hs[:2]:
            print("HWND", h, win32gui.GetClassName(h), "texts:", app_mod._acc_texts(h))
            import uuid
            iid = ctypes.create_string_buffer(uuid.UUID("00020400-0000-0000-C000-000000000046").bytes_le, 16)
            ptr = ctypes.c_void_p()
            ctypes.oledll.oleacc.AccessibleObjectFromWindow(ctypes.c_void_p(h), ctypes.c_long(-4), iid, ctypes.byref(ptr))
            dump(pythoncom.ObjectFromAddress(ptr.value, pythoncom.IID_IDispatch), 1)
    return True


win32gui.EnumWindows(top, None)
# dismiss
def cb(hwnd, _):
    if win32gui.IsWindowVisible(hwnd) and win32gui.GetClassName(hwnd) == "#32770" and win32gui.GetWindowText(hwnd) == "SOLIDWORKS":
        win32gui.PostMessage(hwnd, win32con.WM_COMMAND, win32con.IDCANCEL, 0)
        print("cancel posted")
    return True
win32gui.EnumWindows(cb, None)
time.sleep(2)
