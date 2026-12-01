"""Save the given test documents (by title) silently and report their dirty flags."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solidworks_mcp import swcom  # noqa: E402

OUT = str(Path(__file__).resolve().parent).lower()


def main():
    for name in sys.argv[1:]:
        doc = swcom.doc_by_name(name)
        assert doc.GetPathName().lower().startswith(OUT), "only save test docs"
        print(name, "save", doc.Save3(1, 0, 0), "dirty", doc.GetSaveFlag())


swcom.call_com(main)
