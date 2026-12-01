"""Live tests for the documents.py review fixes (import, overwrite, discard_changes, close_all reporting).

uv run python tests/out/documents_fix/drive.py <scenario>
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from mcp import Client  # noqa: E402

from solidworks_mcp.server import mcp  # noqa: E402

OUT = Path(__file__).resolve().parent
TPL = r"C:\ProgramData\SolidWorks\SOLIDWORKS 2018\templates"

BOX = """
doc.ClearSelection2(True)
select(doc, "Front Plane", "PLANE")
sm = typed(doc.SketchManager, "ISketchManager")
sm.InsertSketch(True); sm.AddToDB = True
sm.CreateCenterRectangle(0, 0, 0, mm(25), mm(15), 0)
sm.AddToDB = False; sm.InsertSketch(True)
doc.ClearSelection2(True)
select(doc, "Sketch1", "SKETCH")
fm = typed(doc.FeatureManager, "IFeatureManager")
f = typed(fm.FeatureExtrusion2(True, False, False, 0, 0, mm(20), 0, False, False, False, False, 0, 0,
      False, False, False, False, True, True, True, 0, 0, False), "IFeature")
result = f.Name if f else None
"""
GEOM = """
bodies = typed(doc, "IPartDoc").GetBodies2(-1, True) if doc.GetType() == 1 else None
mp = typed(typed(doc.Extension, "IModelDocExtension").CreateMassProperty(), "IMassProperty")
result = {"title": doc.GetTitle(), "bodies": [typed(b, "IBody2").GetType() for b in (bodies or ())],
          "mass_kg": mp.Mass if mp else None, "vol_mm3": mp.Volume * 1e9 if mp else None,
          "asm_tpl_pref": sw.GetUserPreferenceStringValue(C.swDefaultTemplateAssembly)}
"""
P = lambda name: str(OUT / name)  # noqa: E731


class Session:
    def __init__(self, client):
        self.c, self.n, self.failures = client, 0, []

    async def __call__(self, name, args=None, expect_error=False):
        args = args or {}
        r = await self.c.call_tool(name, args)
        err = bool(getattr(r, "is_error", False))
        text = "\n".join(getattr(b, "text", repr(b)) for b in r.content)
        print(f"=== [{self.n}] {name} {json.dumps(args)} -> {'ERROR' if err else 'ok'}"
              f"{' (expected)' if err and expect_error else ''}")
        print(text[:2500])
        if err != expect_error:
            self.failures.append(f"[{self.n}] {name}: {'unexpected error' if err else 'expected an error'}")
        self.n += 1
        try:
            return json.loads(text)
        except ValueError:
            return text


async def others(s, mine):
    """Visible documents this test did not create (the user's Part1, other agents' docs): always excluded."""
    r = await s("sw_list_documents")
    keys = {m.lower() for m in mine}
    return [d["path"] or d["title"] for d in r["documents"]
            if d["visible"] and (d["path"] or d["title"]).lower() not in keys]


async def new_box(s, mine, path=None):
    r = await s("sw_new_document", {"doc_type": "part", "template": TPL + r"\Part.prtdot"})
    t = r["title"]; mine.append(t)
    await s("sw_run_python", {"code": BOX, "doc": t})
    if path:
        await s("sw_save_as", {"path": path, "doc": t}); mine[-1] = path
    return mine[-1]


async def saveas(s, mine):
    box = await new_box(s, mine, P("df_box.SLDPRT"))
    for ext in ("step", "igs", "x_t", "x_b"):
        await s("sw_save_as", {"path": P(f"df_box.{ext}"), "doc": box})
    await s("sw_save_as", {"path": P("df_box.step"), "doc": box}, expect_error=True)          # exists
    await s("sw_save_as", {"path": P("df_box.step"), "doc": box, "overwrite": True})          # replaced
    await s("sw_save_as", {"path": box, "doc": box}, expect_error=True)                       # own file: hint sw_save
    await s("sw_save_as", {"path": box, "doc": box, "overwrite": True})                       # own file, explicit
    other = await new_box(s, mine)                                                            # unsaved, dirty
    await s("sw_save_as", {"path": box.lower().replace("\\", "/"), "doc": other, "overwrite": True},
            expect_error=True)                                                                # another open doc's file
    await s("sw_close_document", {"doc": other}, expect_error=True)                           # dirty: refused
    r = await s("sw_close_document", {"doc": other, "discard_changes": True}); mine.remove(other)
    assert r["unsaved_changes_discarded"] is True, r
    await s("sw_close_document", {"doc": box}); mine.remove(box)                              # clean: no flag needed


async def imports(s, mine):
    for ext in ("step", "igs", "x_t", "x_b"):
        r = await s("sw_open_document", {"path": P(f"df_box.{ext}")})
        if isinstance(r, dict):
            mine.append(r["title"])
            await s("sw_run_python", {"code": GEOM, "doc": r["title"]})
            await s("sw_close_document", {"doc": r["title"], "discard_changes": True}); mine.remove(r["title"])
    await s("sw_open_document", {"path": P("df_box.step"), "read_only": True}, expect_error=True)
    await s("sw_open_document", {"path": P("df_box.dxf")}, expect_error=True)
    await s("sw_open_document", {"path": P("missing.step")}, expect_error=True)
    await s("sw_list_documents")


async def asm_import(s, mine):
    box = P("df_box.SLDPRT")
    r = await s("sw_new_document", {"doc_type": "assembly", "template": TPL + r"\Assembly.asmdot"})
    t = r["title"]; mine.append(t)
    await s("sw_insert_component", {"path": box, "doc": t})
    await s("sw_insert_component", {"path": box, "x": 80, "doc": t})
    asm = P("df_asm.SLDASM")
    await s("sw_save_as", {"path": asm, "doc": t}); mine[-1] = asm
    await s("sw_save_as", {"path": P("df_asm.step"), "doc": asm})
    await s("sw_close_document", {"doc": asm}); mine.remove(asm)
    await s("sw_list_documents")
    r = await s("sw_open_document", {"path": P("df_asm.step")})
    if isinstance(r, dict):
        mine.append(r["title"])
        await s("sw_run_python", {"code": GEOM, "doc": r["title"]})
        await s("sw_list_documents")
        await s("sw_close_document", {"doc": r["title"], "discard_changes": True}); mine.remove(r["title"])
    await s("sw_list_documents")


MARK = "doc.SetSaveFlag(); result = bool(doc.GetSaveFlag())"


async def closeall(s, mine):
    box, asm = P("df_box.SLDPRT"), P("df_asm.SLDASM")
    # 1) save=False: unsaved drawing (title fallback), a dirty new part, an assembly whose hidden part is dirty.
    r = await s("sw_new_document", {"doc_type": "drawing", "template": TPL + r"\Drawing.drwdot"}); mine.append(r["title"])
    await new_box(s, mine)
    await s("sw_open_document", {"path": asm}); mine.append(asm)
    await s("sw_run_python", {"code": MARK, "doc": box})                                      # hidden, dirty
    await s("sw_list_documents")
    r = await s("sw_close_all", {"exclude": await others(s, mine)})
    mine.clear()
    await s("sw_list_documents")
    # 2) save=True with the hidden part dirty.
    await s("sw_open_document", {"path": asm}); mine.append(asm)
    await s("sw_run_python", {"code": MARK, "doc": box})
    r = await s("sw_close_all", {"save": True, "exclude": await others(s, mine)})
    mine.clear()
    await s("sw_list_documents")
    # 2b) save=True, the assembly is kept: its dirty hidden part must be neither saved nor reported discarded.
    await s("sw_open_document", {"path": asm}); mine.append(asm)
    await s("sw_run_python", {"code": MARK, "doc": box})
    await s("sw_run_python", {"code": "result = list(doc.GetDependencies2(True, False, False) or ())", "doc": asm})
    r = await s("sw_close_all", {"save": True, "exclude": await others(s, mine) + [asm]})
    await s("sw_list_documents")
    await s("sw_close_document", {"doc": asm}, expect_error=True)                             # hidden ref dirty
    r = await s("sw_close_document", {"doc": asm, "discard_changes": True}); mine.clear()
    assert r["references_discarded"] == ["df_box"], r
    await s("sw_list_documents")
    # 2c) sw_close_document(save=True) saves the dirty hidden reference.
    await s("sw_open_document", {"path": asm}); mine.append(asm)
    await s("sw_run_python", {"code": MARK, "doc": box})
    r = await s("sw_close_document", {"doc": asm, "save": True}); mine.clear()
    await s("sw_list_documents")
    # 3) sw_close_document on an unsaved drawing by its base title.
    r = await s("sw_new_document", {"doc_type": "drawing", "template": TPL + r"\Drawing.drwdot"}); mine.append(r["title"])
    base = r["title"].rsplit(" - ", 1)[0]
    await s("sw_close_document", {"doc": base, "discard_changes": True}); mine.clear()
    await s("sw_list_documents")


async def main(scenario: str) -> int:
    async with Client(mcp, raise_exceptions=False) as client:
        s = Session(client)
        mine: list[str] = []
        try:
            await globals()[scenario](s, mine)
        finally:
            for t in mine:  # close everything we created, even on failure
                await s("sw_close_document", {"doc": t, "discard_changes": True})
        print("\nFAILURES:", s.failures or "none")
        return 1 if s.failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1])))
