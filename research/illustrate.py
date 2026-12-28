"""Shared drawing entry point for library prototypes and Python drawings."""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

from prototypes import CATALOG, build, resolve, search
from render import STYLES, adapt, select_styles
from scene import load_scene


def probe(query):
    try:
        hits = [resolve(query)]
        kind = "exact"
    except KeyError:
        hits = search(query)
        kind = "inspect" if hits else "create"
    return {
        "query": query,
        "route": kind,
        "total": len(hits),
        "matches": [CATALOG[k] for k in hits[:8]],
    }


def output_dir(path):
    if path is None:
        Path("out").mkdir(exist_ok=True)
        return Path(tempfile.mkdtemp(prefix="icons-", dir="out")).resolve()
    path = path.resolve()
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        raise ValueError("Choose a new or empty output directory")
    path.mkdir(parents=True, exist_ok=True)
    return path


def run(a):
    if a.find is not None:
        return {"styles": STYLES, "results": [probe(q) for q in a.find]}

    keys = [resolve(k) for k in a.ids]
    scenes = [(*load_scene(path), path) for path in a.scene]
    ids = keys + [key for key, _, _ in scenes]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Provide at least one subject and keep IDs unique")
    if a.size < 64 or a.seed < 0:
        raise ValueError("Use size >=64 and a nonnegative seed")
    styles = select_styles(a.style, a.all, a.hue)
    out = output_dir(a.out)
    editable = a.source or a.proof or a.export_only
    if editable:
        from editable import export

        (out / "source").mkdir()
    docs = {}
    for key in keys:
        docs[key] = (
            export(key, out / "source" / (key + ".py")) if editable else build(key)
        )
    for key, doc, path in scenes:
        if editable:
            shutil.copyfile(path, out / "source" / (key + ".py"))
        docs[key] = doc

    result = {"out": str(out)}
    if editable:
        result["sources"] = [f"source/{k}.py" for k in docs]
    if a.export_only:
        return result
    if a.proof:
        from proofs import render_proofs

        return render_proofs(a, out, docs, styles)

    (out / "png").mkdir()
    files = []
    for key, doc in docs.items():
        for style in styles:
            image = adapt(doc, style, a.size, a.seed, hue=a.hue)
            if (
                image.mode != "RGB"
                or "transparency" in image.info
                or image.size != (a.size, a.size)
            ):
                raise ValueError(f"Expected opaque RGB output for {key} / {style}")
            path = f"png/{key}-{style}.png"
            image.save(out / path)
            files.append(path)
    return {**result, "count": len(files), "png": files}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Skill launchers also accept --root DIR to select a trusted engine.",
    )
    parser.add_argument("ids", nargs="*", help="Library IDs or exact display names")
    parser.add_argument(
        "--scene",
        type=Path,
        action="append",
        default=[],
        help="Run a trusted Python drawing (.py) defining draw(d)",
    )
    parser.add_argument("--find", nargs="*", help="Search the library or list styles")
    parser.add_argument(
        "--out", type=Path, help="New or empty directory (default: new folder in out/)"
    )
    parser.add_argument(
        "--style",
        action="append",
        help="ID or full Chinese/English style name. Repeat for several styles",
    )
    parser.add_argument(
        "--all", action="store_true", help="Render all installed styles"
    )
    parser.add_argument("--size", type=int, default=768)
    parser.add_argument("--seed", type=int, default=41)
    parser.add_argument("--hue", type=float, help="Set Monochrome Print hue in degrees")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--source", action="store_true", help="Include editable Python with PNGs"
    )
    mode.add_argument(
        "--export-only", action="store_true", help="Save editable Python only"
    )
    mode.add_argument(
        "--proof",
        action="store_true",
        help="Include sources, small renders, boards and diagnostics",
    )
    a = parser.parse_args(argv)
    if a.find is not None and (
        a.ids or a.scene or a.export_only or a.proof or a.source
    ):
        parser.error("Use --find separately from output generation")
    try:
        print(json.dumps(run(a), ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
