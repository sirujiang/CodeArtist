"""Run CodeArtist Research. Use --root DIR to select the engine explicitly."""

import argparse
import os
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def engine(explicit):
    paths = (
        [explicit]
        if explicit
        else [
            os.environ.get("CODEARTIST_RESEARCH_ROOT") or os.environ.get("CA_R_ROOT"),
            SKILL.parent.parent / "research",
            Path.cwd(),
            SKILL.parent / "codeartist-research-draw" / "assets" / "engine",
            SKILL / "assets" / "engine",
        ]
    )
    for folder in paths:
        if not folder:
            continue
        root = Path(folder).resolve()
        if all(
            (root / name).is_file()
            for name in (
                "illustrate.py",
                "scene.py",
                "render.py",
                "planning.py",
                "prototypes/__init__.py",
                "styles/__init__.py",
            )
        ):
            return root
    raise ValueError(
        "Set --root to a CodeArtist Research project containing illustrate.py, scene.py and render.py."
    )


if __name__ == "__main__":
    selector = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    selector.add_argument("--root", type=Path)
    options, args = selector.parse_known_args()
    try:
        root = engine(options.root)
    except ValueError as exc:
        selector.error(str(exc))
    sys.path.insert(0, str(root))
    from illustrate import main

    main(args)
