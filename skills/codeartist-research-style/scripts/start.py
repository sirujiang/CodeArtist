"""Set up one isolated CodeArtist Research style and its numeric observations. Never replace a style."""

import argparse
import json
import keyword
import re
import shutil
from pathlib import Path

from palette import combine, model
from sample import sample

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("name")
    p.add_argument(
        "--also",
        type=Path,
        action="append",
        default=[],
        help="Additional reference, repeat for each image",
    )
    p.add_argument(
        "--root",
        required=True,
        type=Path,
        help="Existing CodeArtist Research project or a new workspace for --standalone",
    )
    p.add_argument(
        "--standalone",
        action="store_true",
        help="Create a fresh three-scene project at --root",
    )
    p.add_argument(
        "--trim-bars", action="store_true", help="Ignore paired black screenshot bars"
    )
    p.add_argument("--roi", nargs=4, type=float, default=(0, 0, 1, 1))
    args = p.parse_args()
    root = args.root.resolve()
    name = args.name
    if not re.fullmatch("[a-z][a-z0-9_]{0,47}", name) or keyword.iskeyword(name):
        p.error("Choose a short lowercase Python module name without path separators")
    if args.standalone:
        if root.exists() and (not root.is_dir() or any(root.iterdir())):
            p.error("--standalone needs a new or empty folder")
    elif not all(
        (root / f).is_file()
        for f in ("planning.py", "render.py", "styles/__init__.py")
    ):
        p.error("Select CodeArtist Research with --root, or use --standalone with a new directory")
    py = root / "styles" / (name + ".py")
    cfg = py.with_suffix(".json")
    research = root / "research" / name
    ref = research / "reference_color_model.json"
    if any(f.exists() for f in (py, cfg, research, py.with_suffix(""))):
        p.error("Already in use. Pick a fresh ID or edit the intended style directly.")
    try:
        reports = [
            sample(path, args.roi, trim=args.trim_bars)
            for path in [args.image, *args.also]
        ]
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    report = (
        reports[0] if len(reports) == 1 else {**combine(reports), "references": reports}
    )
    if args.standalone:
        shutil.copytree(
            ASSETS / "harbor",
            root,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    research.mkdir(parents=True, exist_ok=False)
    for path, text in [
        (ref, json.dumps(report, indent=2)),
        (cfg, json.dumps(model(report), indent=2)),
        (py, (ASSETS / "draft.py").read_text(encoding="utf-8-sig").rstrip()),
    ]:
        with path.open("x", encoding="utf8") as f:
            f.write(text + "\n")
    print("Numeric reference:", ref)
    print("Area:", report["areas"][:5], "Accents:", report["accents"][:6])
    print("Draft only. Review the palette and implement the visual medium in", py)


if __name__ == "__main__":
    main()
