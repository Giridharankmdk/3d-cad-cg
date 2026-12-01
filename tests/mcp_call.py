"""Call tools on the in-process MCP server, exactly as Claude would.

    uv run python tests/mcp_call.py --list
    uv run python tests/mcp_call.py sw_status
    uv run python tests/mcp_call.py sw_new_document '{"doc_type": "part"}'
    uv run python tests/mcp_call.py --script steps.json   # [["tool", {args}], ...] run in order
    uv run python tests/mcp_call.py --script steps.json --keep-going   # don't stop at the first error

After a step errors, later steps are skipped (they could act on the wrong document) unless --keep-going
is given; steps written as ["tool", {args}, "always"] (e.g. closing test documents) still run. Images returned by tools are written to tests/out/ and their paths printed.
Exit code is 1 if any call returned isError.
"""

from __future__ import annotations

import asyncio
import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp import Client  # noqa: E402

from solidworks_mcp.server import mcp  # noqa: E402

OUT = Path(__file__).resolve().parent / "out"


def _render(result, label: str) -> str:
    parts = []
    for i, block in enumerate(result.content):
        kind = getattr(block, "type", "?")
        if kind == "text":
            parts.append(block.text)
        elif kind == "image":
            OUT.mkdir(exist_ok=True)
            ext = block.mime_type.split("/")[-1] if hasattr(block, "mime_type") else "png"
            path = OUT / f"{label}_{i}.{ext}"
            path.write_bytes(base64.b64decode(block.data))
            parts.append(f"[image saved: {path}]")
        else:
            parts.append(repr(block))
    return "\n".join(parts)


async def main(argv: list[str]) -> int:
    failed = False
    keep_going = "--keep-going" in argv
    argv = [a for a in argv if a != "--keep-going"]
    async with Client(mcp, raise_exceptions=False) as client:
        if argv and argv[0] == "--list":
            tools = await client.list_tools()
            for t in tools.tools:
                print(f"{t.name}: {(t.description or '').splitlines()[0] if t.description else ''}")
            print(f"\n{len(tools.tools)} tools")
            return 0
        if argv and argv[0] == "--script":
            steps = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        else:
            steps = [[argv[0], json.loads(argv[1]) if len(argv) > 1 else {}]]
        stopped = None
        for n, (name, args, *flags) in enumerate(steps):
            if stopped is not None and "always" not in flags:
                print(f"=== [{n}] {name} skipped (step [{stopped}] failed; use --keep-going)")
                continue
            result = await client.call_tool(name, args)
            err = bool(getattr(result, "is_error", False))
            failed |= err
            print(f"=== [{n}] {name} {json.dumps(args)} -> {'ERROR' if err else 'ok'}")
            print(_render(result, f"{n:02d}_{name}"))
            if err and not keep_going and stopped is None:
                stopped = n
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
