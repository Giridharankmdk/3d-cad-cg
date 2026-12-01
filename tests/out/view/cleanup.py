"""Close every document this module's tests created (anything saved under tests/out/view, plus titles given)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solidworks_mcp import swcom  # noqa: E402

OUT = str(Path(__file__).resolve().parent).lower()
extra = {t.lower() for t in sys.argv[1:]}


def main():
    sw = swcom.app()
    # assemblies/drawings first so their referenced part closes cleanly afterwards
    docs = sorted(swcom.open_documents(), key=lambda d: -d.GetType())
    for d in docs:
        title, path = d.GetTitle(), d.GetPathName()
        if (path and path.lower().startswith(OUT)) or title.lower() in extra:
            print("closing", title, path)
            sw.CloseDoc(title)
    print("open now:", [(d.GetTitle(), d.GetPathName()) for d in swcom.open_documents()])


swcom.call_com(main)
