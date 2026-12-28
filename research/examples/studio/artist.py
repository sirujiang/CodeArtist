"""The little painter. Run from any directory with CodeArtist Research dependencies installed."""

import argparse
import json
import sys
from pathlib import Path

import cv2

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

import easel
import materials
import painter
import paper_gouache
from drawing import Page
from edition import page_style
from render import STYLES, adapt


def draw():
    page = Page()
    with page.group(y=100 / 6, scale=100 / 1536, key="studio"):
        easel.support(page)
        materials.left_jar(page)
        easel.frame(page)
        materials.rolls(page)
        materials.books(page)
        painter.coat(page)
        painter.brush_arm(page)
        painter.smock(page)
        painter.palette_arm(page)
        painter.portrait(page)
        materials.foreground(page)
    # One set of material roles for all media, including the gouache study.
    roles = {
        "mane": "skin",
        "nose": "ink",
        "blaze": "glint",
        "arm": "patch",
        "apron": "secondary",
        "board": "skin",
        "top": "gold",
        "paw_print": "glint",
        "painting": "water",
        "collar": "secondary",
        "canvas": "cream",
        "ear": "patch",
        "body": "patch",
        "tongue": "blush",
        "shirt": "cream",
        "tail": "patch",
    }
    for op in page.scene["operations"]:
        if op["feature"] in roles:
            op["color_role"] = roles[op["feature"]]
        if op["feature"] == "cast":
            op["fine"] = True
    return page.scene


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("out/studio"))
    p.add_argument("--width", type=int, default=1536)
    p.add_argument("--seed", type=int, default=41)
    choice = p.add_mutually_exclusive_group()
    choice.add_argument(
        "--style", default="paper_gouache", choices=STYLES + ["paper_gouache"]
    )
    p.add_argument("--hue", type=float)
    choice.add_argument(
        "--all",
        action="store_true",
        help="Render one composition in every bundled style",
    )
    p.add_argument("--config", type=Path, default=HERE / "paper_gouache.json")
    args = p.parse_args()
    cv2.setNumThreads(1)
    if args.width < 256 or args.seed < 0:
        p.error("Choose a width of at least 256 and a nonnegative seed")
    if args.hue is not None and (args.all or args.style != "tonal"):
        p.error("--hue needs --style tonal alone")
    doc = draw()
    if args.all:
        for name in STYLES:
            export(doc, page_style(name), name, args)
        return
    if args.style == "paper_gouache":
        style = (paper_gouache, json.loads(args.config.read_text(encoding="utf8")))
    else:
        style = page_style(args.style)

    export(doc, style, args.style, args)


def export(doc, style, key, args):
    result = adapt(doc, style, args.width, args.seed, hue=args.hue)
    if result.width == result.height:
        top = round(args.width / 6)
        result = result.crop((0, top, args.width, top + round(args.width * 2 / 3)))
    args.out.mkdir(parents=True, exist_ok=True)
    name = args.out / f"painter-{key}.png"
    result.save(name)
    print(name, len(doc["operations"]), "operations")


if __name__ == "__main__":
    main()
