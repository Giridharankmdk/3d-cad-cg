"""Find void methods with ByRef params, and non-void ones with exactly one ByRef, to verify pywin32 return shapes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.tools import scripting as s  # noqa: E402


def run():
    ifaces = s._interfaces()
    void1, void2 = [], []
    for owner, m, is_m in s._catalog():
        if not is_m or owner not in ("ISldWorks", "IModelDoc2", "IModelDocExtension", "IModelView", "IPartDoc"):
            continue
        ret, args, _ = s._invoke_types(vars(ifaces[owner])[m])
        nby = sum(1 for a in args if a[0] & 0x4000)
        if ret in (24, 0) and nby == 1:
            void1.append(s._method_sig(owner, vars(ifaces[owner])[m]))
        if ret in (24, 0) and nby >= 2:
            void2.append(s._method_sig(owner, vars(ifaces[owner])[m]))
    print("VOID 1 BYREF:", *void1[:40], sep="\n  ")
    print("VOID 2+ BYREF:", *void2[:40], sep="\n  ")


swcom.call_com(run)
