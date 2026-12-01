"""Run a steps file through the real MCP client inside a fresh part; "$DOC" in args becomes its title.

    uv run python tests/out/sketch/run_steps.py tests/out/sketch/steps_entities.json
The part is always closed at the end (even on failure).
"""
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from mcp import Client  # noqa: E402

from mcp_call import _render  # noqa: E402
from solidworks_mcp.server import mcp  # noqa: E402


def _sub(obj, title):
    if isinstance(obj, str):
        return obj.replace("$DOC", title)
    if isinstance(obj, list):
        return [_sub(o, title) for o in obj]
    if isinstance(obj, dict):
        return {k: _sub(v, title) for k, v in obj.items()}
    return obj


async def main(path: str) -> int:
    steps = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    failed = 0
    async with Client(mcp, raise_exceptions=False) as client:
        res = await client.call_tool("sw_new_document", {"doc_type": "part"})
        title = json.loads(res.content[0].text)["title"]
        print("=== new part", title)
        try:
            for n, (name, args) in enumerate(steps):
                args = _sub(args, title)
                result = await client.call_tool(name, args)
                err = bool(getattr(result, "is_error", False))
                failed += err
                print(f"=== [{n}] {name} {json.dumps(args)} -> {'ERROR' if err else 'ok'}")
                print(_render(result, f"sketch/{Path(path).stem}_{n:02d}_{name}"))
        finally:
            r = await client.call_tool("sw_close_document", {"doc": title})
            print("=== closed", title, r.content[0].text if r.content else r)
    print("FAILED STEPS:", failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1])))
