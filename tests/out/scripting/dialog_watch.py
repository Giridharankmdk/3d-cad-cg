"""Watchdog: for up to N s, report and close modal dialogs (#32770) owned by SLDWORKS.exe."""
import sys
import time

import win32con
import win32gui
import win32process
secs = float(sys.argv[1]) if len(sys.argv) > 1 else 40
pids = {int(sys.argv[2])}  # SLDWORKS.exe pid


def texts(hwnd):
    out = []
    win32gui.EnumChildWindows(hwnd, lambda h, _: out.append(win32gui.GetWindowText(h)) or True, None)
    return [t for t in out if t.strip()]


def dialogs():
    found = []

    def cb(h, _):
        if win32gui.IsWindowVisible(h) and win32gui.GetClassName(h) == "#32770":
            _, pid = win32process.GetWindowThreadProcessId(h)
            if not pids or pid in pids:
                found.append(h)
        return True

    win32gui.EnumWindows(cb, None)
    return found


seen = set(dialogs())  # pre-existing ones are left alone
for h in seen:
    print(f"pre-existing #32770: {win32gui.GetWindowText(h)!r}", flush=True)
end = time.time() + secs
while time.time() < end:
    found = dialogs()
    for h in found:
        if h in seen:
            continue
        seen.add(h)
        print(f"DIALOG {time.strftime('%X')} title={win32gui.GetWindowText(h)!r} texts={texts(h)}", flush=True)
        if "close" in sys.argv:
            time.sleep(1)
            win32gui.PostMessage(h, win32con.WM_CLOSE, 0, 0)
            print("  WM_CLOSE sent", flush=True)
    time.sleep(0.5)
print("watch done", flush=True)
