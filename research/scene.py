"""Load a trusted Python drawing. Scene modules run with normal Python privileges."""

import re
import runpy
from pathlib import Path

from prototypes import build_drawing


def load_scene(path):
    """Read one .py file defining draw(d), optional ID and optional COLORS."""
    path = Path(path)
    if path.suffix.lower() != ".py" or not path.is_file():
        raise ValueError(f"Expected a trusted Python drawing (.py): {path}")
    try:
        module = runpy.run_path(str(path))
        key = module.get("ID", path.stem)
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", key):
            raise ValueError("Use a short lowercase snake_case ID or filename")
        draw = module.get("draw")
        if not callable(draw):
            raise TypeError("Define a draw(d) function")
        return key, build_drawing(key, draw, module.get("COLORS", {}))
    except Exception as exc:
        raise ValueError(f"{path}: {exc}") from exc
