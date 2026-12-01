import win32gui, win32process, sys
pid=int(sys.argv[1])
def cb(h,_):
    if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1]==pid:
        print(h, repr(win32gui.GetClassName(h)), repr(win32gui.GetWindowText(h)))
    return True
win32gui.EnumWindows(cb,None)
