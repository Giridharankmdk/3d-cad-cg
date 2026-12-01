"""Remove the two components I accidentally inserted into another agent's assembly (now titled AsmTest)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from solidworks_mcp import swcom  # noqa: E402
from solidworks_mcp.swcom import typed  # noqa: E402


def main():
    doc = swcom.doc_by_name("AsmTest")
    assy = typed(doc, "IAssemblyDoc")
    doc.ClearSelection2(True)
    for n in ("AsmTestPlate-1@AsmTest", "AsmTestPin-1@AsmTest"):
        swcom.select(doc, n, "COMPONENT", append=True)
    print("delete", doc.EditDelete())
    doc.EditRebuild3()
    print([typed(c, "IComponent2").Name2 for c in assy.GetComponents(True)])
    print([(d.GetTitle(), d.GetPathName()) for d in swcom.open_documents()])


swcom.call_com(main)
