"""Draw an editable four-stage research figure using two scenes and two library IDs."""

import argparse
import base64
import json
import re
import sys
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

import cv2

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import coastal_print
from prototypes import build
from render import STYLES, adapt
from scene import load_scene

SUBJECTS = ("rover", "satellite", "station", "laptop")
LABELS = {
    "en": ["Capture", "Relay", "Receive", "Analyze"],
    "zh": ["采集", "中继", "接收", "分析"],
}
DETAILS = {
    "en": ["Rover camera", "Orbital satellite", "Ground station", "Image processing"],
    "zh": ["探测车相机", "轨道卫星", "地面站", "图像处理"],
}


def paint(key, style, size, seed, hue=None):
    if key in {"rover", "station"}:
        _, scene = load_scene(HERE / f"{key}.py")
    else:
        scene = build(key)
    if style != "coastal_print":
        return adapt(scene, style=style, size=size, seed=seed, hue=hue)

    # Keep the worked example independent of the built-in style registry.
    config = json.loads((HERE / "coastal_print.json").read_text(encoding="utf-8"))
    return adapt(scene, (coastal_print, config), size, seed)


def uri(image):
    buf = BytesIO()
    image.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def compose(tiles, labels, details):
    layout = (HERE / "relay.svg").read_text(encoding="utf-8")
    fields = dict(tiles)
    fields.update({f"label{i}": escape(v) for i, v in enumerate(labels)})
    fields.update({f"detail{i}": escape(v) for i, v in enumerate(details)})
    return re.sub(r"\{\{(\w+)\}\}", lambda m: fields[m.group(1)], layout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--style", choices=sorted(set(STYLES + ["coastal_print"])), default="pencil"
    )
    parser.add_argument("--hue", type=float, help="Hue for tonal, in degrees")
    parser.add_argument(
        "--size", type=int, default=768, help="Embedded PNG width in pixels"
    )
    parser.add_argument("--seed", type=int, default=41)
    parser.add_argument("--lang", choices=LABELS, default="en")
    parser.add_argument(
        "--labels", nargs=4, help="Four short panel titles, left to right"
    )
    parser.add_argument("--out", type=Path, default=Path("out"))
    args = parser.parse_args()
    if args.hue is not None and (args.style != "tonal" or not 0 <= args.hue < 360):
        parser.error("Choose tonal and a hue in [0, 360)")
    if args.size < 64 or args.seed < 0:
        parser.error("Use size >= 64 and seed >= 0")
    cv2.setNumThreads(1)
    folder = args.out / (
        args.style + (f"-{args.hue:g}" if args.hue is not None else "")
    )
    folder.mkdir(parents=True, exist_ok=True)
    tiles = {}
    for key in SUBJECTS:
        image = paint(key, args.style, args.size, args.seed, args.hue)
        image.save(folder / f"{key}.png")
        tiles[key] = uri(image)
    svg = compose(tiles, args.labels or LABELS[args.lang], DETAILS[args.lang])
    dest = folder / "relay.svg"
    dest.write_text(svg, encoding="utf-8")
    print(dest)


if __name__ == "__main__":
    main()
