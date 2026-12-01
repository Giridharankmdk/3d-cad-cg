"""Entry point: import every tool module (registration happens on import) and serve over stdio."""

from __future__ import annotations

import importlib
import pkgutil

from . import tools
from .app import mcp


def load_tools() -> list[str]:
    names = []
    for info in pkgutil.iter_modules(tools.__path__):
        importlib.import_module(f"{tools.__name__}.{info.name}")
        names.append(info.name)
    return names


load_tools()


def main() -> None:
    mcp.run("stdio")


if __name__ == "__main__":
    main()
