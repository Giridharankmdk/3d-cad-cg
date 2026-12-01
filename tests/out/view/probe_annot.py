"""Which toggle hides annotations: swDisplayAllAnnotations (197) or swDisplayAnnotations (31)?"""
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from PIL import Image, ImageChops  # noqa: E402

from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import C  # noqa: E402

OUT = Path(__file__).resolve().parent / "probe"
OUT.mkdir(exist_ok=True)


def shot(doc, tag):
    p = os.path.join(tempfile.gettempdir(), "annot_probe.bmp")
    doc.GraphicsRedraw2()
    doc.SaveBMP(p, 0, 0)
    im = Image.open(p).convert("RGB")
    im.save(OUT / f"annot_{tag}.png")
    return im


def diff(a, b):
    return ImageChops.difference(a, b).getbbox()


def probe(name, add_note):
    doc = swcom.activate(swcom.doc_by_name(name))
    ext = swcom.typed(doc.Extension, "IModelDocExtension")
    if add_note:
        doc.ClearSelection2(True)
        note = doc.InsertNote("VIEW TEST NOTE")
        print(name, "note", note is not None)
        doc.ClearSelection2(True)
    doc.ViewZoomtofit2()
    base = shot(doc, f"{Path(name).stem}_base")
    for pref in (197, 31):
        before = ext.GetUserPreferenceToggle(pref, 0)
        ok = ext.SetUserPreferenceToggle(pref, 0, not before)
        im = shot(doc, f"{Path(name).stem}_{pref}")
        print(name, pref, "before", before, "set ok", ok, "after", ext.GetUserPreferenceToggle(pref, 0),
              "changed pixels bbox", diff(base, im))
        ext.SetUserPreferenceToggle(pref, 0, before)
    # legacy IModelDoc2 toggles too
    for pref in (197, 31):
        print(name, pref, "doc-level GetUserPreferenceToggle", doc.GetUserPreferenceToggle(pref))
    print(name, "dirty", doc.GetSaveFlag())


def main():
    probe("view_box.SLDDRW", add_note=False)
    probe("view_box", add_note=True)


swcom.call_com(main)
