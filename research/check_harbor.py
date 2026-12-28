"""Render three fixed scenes and check the contrast of their identifying marks."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

from planning import operation_mask
from prototypes import HARBOR, build
from render import STYLES, adapt, on_paper

# Fixtures are never imported by the rendering backends.
MARKS = {
    "laptop": {"bracket": 2, "slash": 1},
    "robot": {"lamp": 2, "smile": 1},
    "cat": {"eye": 2, "nose": 1},
}


def measure(image, trace, required):
    """Measure the change from a mark's core to the paper or paint around it."""
    if image.mode != "RGB" or "transparency" in image.info:
        raise ValueError("Sticker export must be RGB with no transparency")
    rgb = np.asarray(image, dtype=np.float32)
    gray = cv.cvtColor(rgb, cv.COLOR_RGB2GRAY)
    gray = cv.resize(gray, (512, 512), interpolation=cv.INTER_LINEAR)
    paper = np.array(list(bytes.fromhex(trace["background"].lstrip("#"))))
    ys, xs = np.where(np.max(np.abs(rgb - paper), axis=2) > 22)
    if not len(xs):
        raise ValueError("Empty output")
    margin = min(
        xs.min(), ys.min(), image.width - 1 - xs.max(), image.height - 1 - ys.max()
    )
    results = {key: [] for key in required}
    for op in trace["operations"]:
        key = op["feature"]
        if op["omit"] or key not in results:
            continue
        mask = operation_mask(op, 512)
        dist = cv.distanceTransform(mask, cv.DIST_L2, 5)
        around = cv.distanceTransform(1 - mask, cv.DIST_L2, 5)
        r = max(3, 512 / image.width)
        core = gray[dist > dist.max() * 0.42]
        ring = gray[(around >= r) & (around < r * 2.0)]
        delta = (
            abs(float(np.median(core)) - float(np.median(ring)))
            if core.size and ring.size
            else 0
        )
        results[key].append(round(delta, 1))
    ok = margin > 0 and all(
        len(results[k]) == count and min(results[k]) >= 20
        for k, count in required.items()
    )
    return {
        "margin_px": int(margin),
        "mode": image.mode,
        "contrast": results,
        "pass": bool(ok),
    }


def proof(trace, size):
    """Diagnostic colour separations with no edge effects or noise."""
    a = np.zeros((512, 512, 4), np.uint8)
    for op in trace["operations"]:
        if op["omit"]:
            continue
        rgb = op.get("rgb", op["source_color"])
        if op["kind"] == "line":
            op = {**op, "width": op.get("pen", op["width"])}
        a[operation_mask(op, 512) > 0] = [*rgb, 255]
    flat = Image.fromarray(a).resize((size, size), Image.Resampling.LANCZOS)
    return on_paper(flat, trace["background"])


def check(style, size, seed, out, *, hue=None):
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    for key in HARBOR:
        trace = {}
        image = adapt(build(key), style, size, seed, trace=trace, hue=hue)
        prefix = out / f"{key}-{style}"
        image.save(prefix.with_suffix(".png"))
        if all("rgb" in op for op in trace["operations"]):
            proof(trace, size).save(out / f"{key}-{style}-flat.png")
        results[key] = measure(image, trace, MARKS[key])
        trace["checks"] = results[key]
        prefix.with_suffix(".json").write_text(
            json.dumps(trace, indent=2), encoding="utf8"
        )
        print(key, results[key])
    return all(item["pass"] for item in results.values())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--style", default="wash", choices=STYLES)
    p.add_argument("--size", type=int, default=256)
    p.add_argument("--seed", type=int, default=41)
    p.add_argument("--out", type=Path, default=Path("out/harbor"))
    p.add_argument(
        "--hue", type=float, help="tonal primary hue in degrees (default 30)"
    )
    args = p.parse_args()
    if args.hue is not None and (args.style != "tonal" or not 0 <= args.hue < 360):
        p.error("--hue requires --style tonal and a value in [0, 360)")
    if args.size < 64:
        p.error("Contrast probes are calibrated for 64 px and larger")
    raise SystemExit(
        0 if check(args.style, args.size, args.seed, args.out, hue=args.hue) else 1
    )
