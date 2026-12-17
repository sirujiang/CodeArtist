"""Inspect styles or render native/authored scene documents."""

import argparse
import json
import runpy
import sys
from pathlib import Path
from .export import export_scene

from .api import describe, list_styles, render_document


def main():
    parser = argparse.ArgumentParser(prog="artstyle")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("styles")
    description = commands.add_parser("describe")
    description.add_argument("style", choices=list_styles())
    render = commands.add_parser("render")
    render.add_argument("document")
    render.add_argument("--style", required=True, choices=list_styles())
    render.add_argument("--output", required=True)
    create = commands.add_parser(
        "create", help="Execute a trusted Python scene and export PNG, JPEG or MP4"
    )
    create.add_argument("scene", type=Path, help="Python file defining build_scene")
    create.add_argument("--style", choices=[*list_styles(), "all"], required=True)
    create.add_argument(
        "--output", required=True, help="Use {style} in the filename for all styles"
    )
    create.add_argument("--size", default="960x540", metavar="WIDTHxHEIGHT")
    create.add_argument("--time", type=float, default=0, help="Start time in seconds")
    create.add_argument("--duration", type=float, help="Seconds of MP4 footage")
    create.add_argument("--fps", type=int, default=24)
    create.add_argument("--workers", type=int)
    create.add_argument("--seed", type=int, default=41)
    create.add_argument("--color-weight", type=float, default=1)
    args = parser.parse_args()
    if args.command == "styles":
        print("\n".join(list_styles()))
    elif args.command == "describe":
        print(json.dumps(describe(args.style), ensure_ascii=False, indent=2))
    elif args.command == "create":
        if args.style == "all" and "{style}" not in args.output:
            parser.error("Use --output 'out/{style}.png' for --style all")
        if not args.scene.is_file() or args.scene.suffix.lower() != ".py":
            parser.error("Supply a trusted Python scene file")
        try:
            size = tuple(int(n) for n in args.size.lower().split("x"))
        except ValueError:
            parser.error("Expected --size WIDTHxHEIGHT")
        sys.path.insert(0, str(args.scene.resolve().parent))
        try:
            build = runpy.run_path(str(args.scene.resolve())).get("build_scene")
            if not callable(build):
                parser.error("Missing build_scene(t, *, size, seed, color_weight)")
            for style in list_styles() if args.style == "all" else [args.style]:
                path = export_scene(
                    build,
                    style,
                    args.output.replace("{style}", style),
                    size=size,
                    time=args.time,
                    duration=args.duration,
                    fps=args.fps,
                    workers=args.workers,
                    seed=args.seed,
                    color_weight=args.color_weight,
                )
                print(path.resolve(), flush=True)
        finally:
            sys.path.pop(0)
    else:
        render_document(args.document, args.style).save(args.output)


if __name__ == "__main__":
    main()
