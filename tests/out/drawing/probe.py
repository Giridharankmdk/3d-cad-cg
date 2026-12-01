"""Scratch probes of the drawing API (run: uv run python tests/out/drawing/probe.py <title>)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C, typed  # noqa: E402


def probe(title):
    sw = swcom.app()
    doc = next(d for d in swcom.open_documents() if d.GetTitle() == title)
    print("doc", doc and doc.GetTitle(), doc and doc.GetPathName())
    dd = typed(doc, "IDrawingDoc")
    sh = typed(dd.GetCurrentSheet(), "ISheet")
    print("size", sh.GetSize(0.0, 0.0))
    print("props2", sh.GetProperties2())
    print("tmpl", repr(sh.GetTemplateName()))
    for g in dd.GetViews() or ():
        for v in swcom.typed_list(g, "IView"):
            print(v.GetName2(), v.Type, "pos", v.Position, "outline", v.GetOutline(), "sr", v.ScaleRatio,
                  v.ScaleDecimal, v.UseSheetScale, v.GetOrientationName(), v.GetReferencedModelName())


if __name__ == "__main__":
    swcom.call_com(probe, sys.argv[1])
