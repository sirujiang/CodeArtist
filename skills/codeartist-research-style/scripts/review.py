"""Render the fixed Harbor set. Compare flat decisions, printed colours and grayscale and actual small icons."""

import argparse
import copy
import json
import sys
import time
from itertools import pairwise
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw


def board(rows, path):
    n = min(rows[0][1].width, 360)
    gap = 12
    page = Image.new("RGB", (3 * n + 4 * gap, 3 * n + 183), "#ebeae7")
    pen = ImageDraw.Draw(page)
    y = 0
    for label, background, column, height in [
        ("01   COLOUR PLAN", "white", 0, n),
        ("02   STICKER", "#fffdfa", 1, n),
        ("03   VALUE CHECK", "#18191f", 1, n),
        ("04   64 PX   /   DIRECT RENDER", "white", 2, 68),
    ]:
        pen.text((gap, y + 6), label, fill="#23222a")
        y += 26
        for i, row in enumerate(rows):
            x = gap + i * (n + gap)
            pen.rectangle((x, y, x + n - 1, y + height - 1), fill=background)
            tile = row[column]
            if tile.width > n:
                tile = tile.resize((n, n), Image.Resampling.LANCZOS)
            if label.startswith("03"):
                tile = tile.convert("L").convert("RGB")
            page.paste(
                tile,
                (x + (n - tile.width) // 2, y + (height - tile.height) // 2),
            )
        y += height
    page.save(path)


def masses(im, trace):
    """Do the broad planes separate even when fine outlines are ignored?"""
    from planning import operation_mask

    owner = np.zeros((512, 512), np.int32)
    for index, op in enumerate(trace["operations"], 1):
        if not op["omit"]:
            owner[operation_mask(op, 512) > 0] = index
    rgb = cv.resize(np.asarray(im), (512, 512), interpolation=cv.INTER_LINEAR)
    gray = cv.cvtColor(rgb, cv.COLOR_RGB2GRAY)
    parts = {}
    cores = []
    pairs = []
    for index, op in enumerate(trace["operations"], 1):
        if (
            op["kind"] != "surface"
            or op["visible"] < 0.035 * trace["area"]
            or op["omit"]
        ):
            continue
        region = np.uint8(owner == index)
        dist = cv.distanceTransform(region, cv.DIST_L2, 3)
        core = dist > min(7, dist.max() * 0.48)
        if core.sum() < 80:
            continue
        vals = gray[core]
        cores.append(vals)
        parts[op["id"]] = int(np.median(vals))
        for adjacent in op["neighbors"]:
            if adjacent in parts and abs(parts[adjacent] - parts[op["id"]]) < 16:
                pairs.append([adjacent, op["id"]])
    if not cores:
        return {"status": "too little area, inspect the printed lines"}
    a = np.concatenate(cores)
    dark = float((a < 45).mean())
    pale = float((a > 223).mean())
    gap = float(np.percentile(a, 85) - np.percentile(a, 15))
    return {
        "plane_medians": parts,
        "close_pairs": pairs,
        "dark_fraction": round(dark, 3),
        "pale_fraction": round(pale, 3),
        "p85_minus_p15": round(gap, 1),
        "check_value_structure": bool(
            (max(dark, pale) > 0.7 and gap < 56)
            or (len(parts) >= 3 and max(parts.values()) - min(parts.values()) < 29)
        ),
    }


def diagnostics(im, flat, reference, trace):
    # Include white planes of outlined subjects and exclude unused paper.
    from planning import operation_mask

    keep = np.zeros((512, 512), np.uint8)
    for op in trace["operations"]:
        if not op["omit"]:
            keep |= operation_mask(op, 512)
    keep = cv.resize(keep, im.size, interpolation=cv.INTER_NEAREST) > 0
    rgb = np.asarray(im)[keep]
    raw = np.asarray(flat)[:, :, :3][keep]
    delta = np.abs(rgb.astype(float) - raw).mean(axis=1)
    hsv = (
        cv.cvtColor(rgb.reshape(-1, 1, 3), cv.COLOR_RGB2HSV).reshape(-1, 3).astype(int)
    )
    visible = (hsv[:, 1] >= 60) & (np.ptp(rgb, axis=1) >= 32)
    hues = 2 * hsv[:, 0]
    missing = []
    for entry in reference.get("accents", [])[:6]:
        angle = entry["hue"]
        present = (np.abs((hues - angle + 180) % 360 - 180) < 24) & visible
        if present.sum() < max(3, 0.0005 * len(rgb)):
            missing.append(angle)
    return {
        "missing_hue_candidates": missing,
        "mean_rgb_difference_from_flat": round(float(delta.mean()), 2),
        "near_flat": bool((delta > 5).mean() < 0.025),
        "median_gray": float(np.median(rgb @ [0.299, 0.587, 0.114])),
    }


def ink_proof(trace, size, cfg):
    """Separate an existing ink-only renderer without changing its paint plan."""
    from planning import operation_mask

    paper = list(bytes.fromhex(trace["background"].lstrip("#")))
    ink = list(bytes.fromhex(cfg["ink"].lstrip("#")))
    surface = np.full((512, 512, 3), paper, np.uint8)
    for op in trace["operations"]:
        if op["omit"]:
            continue
        mode = op.get("mode")
        if mode not in ("outline", "line", "solid", "reserve"):
            raise ValueError("Need op['rgb'] or a monochrome plan with mode and ink")
        mask = operation_mask({**op, "width": op.get("pen", op["width"])}, 512)
        surface[mask > 0] = ink if mode in ("solid", "line") else paper
        if mode == "outline":
            cv.polylines(
                surface,
                [np.rint(op["points"]).astype(np.int32)],
                True,
                ink,
                max(1, round(op["pen"])),
            )
    return Image.fromarray(surface).resize((size, size), Image.Resampling.LANCZOS)


def compare(previous, out, results):
    old = json.loads((previous / "checks.json").read_text(encoding="utf8"))
    if any(old[k] != results[k] for k in ("style", "seed", "size")):
        raise ValueError("Compare the same style, seed and proof size")
    n = min(results["size"], 320)
    page = Image.new("RGB", (n * 3, n * 2 + 46), "#f6f6f6")
    draw = ImageDraw.Draw(page)
    for row, folder in enumerate([previous, out]):
        y = row * (n + 23)
        draw.text((10, y + 5), ["BEFORE", "AFTER"][row], fill="#363640")
        for col, key in enumerate(results["scenes"]):
            with Image.open(
                folder / f"{key}-{results['style']}-{results['size']}.png"
            ) as im:
                page.paste(
                    im.resize((n, n), Image.Resampling.LANCZOS), (col * n, y + 23)
                )
    page.save(out / "comparison.png")
    results["previous_digest"] = old["style_digest"]
    results["comparison"] = {
        key: {
            "previous_pass_64": old["scenes"][key]["64"]["pass"],
            "now_pass_64": checks["64"]["pass"],
            "flat_delta_change": round(
                checks["review"]["mean_rgb_difference_from_flat"]
                - old["scenes"][key]["review"]["mean_rgb_difference_from_flat"],
                2,
            ),
        }
        for key, checks in results["scenes"].items()
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("style")
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--size", type=int, default=256)
    p.add_argument("--seed", type=int, default=41)
    p.add_argument(
        "--verify",
        action="store_true",
        help="Check same-seed repeatability and edit stability on one small scene",
    )
    p.add_argument(
        "--compare",
        type=Path,
        help="An earlier review directory for this style, proof size and seed",
    )
    args = p.parse_args()
    if args.size <= 64 or args.seed < 0:
        p.error("Use a preview larger than 64 and a non-negative seed")
    root = args.root.resolve()
    if not (root / "check_harbor.py").is_file():
        p.error("Expected --root pointing to the CodeArtist Research project")
    sys.path.insert(0, str(root))
    from check_harbor import MARKS, measure, proof
    from planning import operation_mask
    from render import STYLES, adapt, build

    if args.style not in STYLES:
        p.error("Unknown style. Choose from " + str(STYLES))
    if args.out.exists() and any(args.out.iterdir()):
        p.error("Provide an empty or new proof folder for each iteration")
    args.out.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    import hashlib

    hashes = {
        ext: hashlib.sha256(
            (root / "styles" / (args.style + ext)).read_bytes()
        ).hexdigest()
        for ext in (".py", ".json")
    }
    results = {
        "style": args.style,
        "seed": args.seed,
        "size": args.size,
        "scenes": {},
        "style_digest": hashes,
    }
    numeric = root / "research" / args.style / "reference_color_model.json"
    reference = (
        json.loads(numeric.read_text(encoding="utf8")) if numeric.is_file() else {}
    )
    cfg = json.loads(
        (root / "styles" / (args.style + ".json")).read_text(encoding="utf8")
    )
    rows = []
    ok = True
    for key in ("laptop", "robot", "cat"):
        doc = build(key)
        original = copy.deepcopy(doc)
        row = []
        checks = {}
        for size in (args.size, 64):
            trace = {}
            im = adapt(doc, args.style, size, args.seed, trace=trace)
            expected = "RGB"
            if doc != original or im.mode != expected or im.size != (size, size):
                raise ValueError(
                    "The style changed the scene or violated the configured colour mode/size contract"
                )
            checks[str(size)] = measure(im, trace, MARKS[key])
            ok &= checks[str(size)]["pass"]
            tag = f"{key}-{args.style}-{size}"
            target = args.out / (tag + ".png")
            im.save(target)
            with Image.open(target) as saved:
                if saved.mode != "RGB" or "transparency" in saved.info:
                    raise ValueError(f"Transparent sticker: {target}")
                if saved.tobytes() != im.tobytes():
                    raise ValueError(f"Saved PNG differs from render: {target}")
                checks[str(size)]["opaque_png"] = True
                bg = tuple(bytes.fromhex(trace["background"].lstrip("#")))
                corners = all(
                    saved.getpixel((x, y)) == bg
                    for x in (0, size - 1)
                    for y in (0, size - 1)
                )
                checks[str(size)]["paper_corners"] = corners
                ok &= corners
            if size == args.size:
                if all("rgb" in op for op in trace["operations"] if not op["omit"]):
                    flat = proof(trace, size)
                elif "ink" in cfg and isinstance(cfg["ink"], str):
                    flat = ink_proof(trace, size, cfg)
                else:
                    raise ValueError(
                        "Provide flat RGB in plan() for each active operation"
                    )
                flat.save(args.out / (tag + "-flat.png"))
                checks["review"] = diagnostics(im, flat, reference, trace)
                checks["masses"] = masses(im, trace)
                row.append(flat)
                (args.out / (tag + ".json")).write_text(
                    json.dumps(trace, indent=2), encoding="utf8"
                )
            row.append(im)
        if args.verify and key == "robot":
            clone = copy.deepcopy(doc)
            extra = copy.deepcopy(doc["operations"][0])
            extra.update(id="probe", points=[[x - 2048, y] for x, y in extra["points"]])
            clone["operations"].insert(0, extra)
            # Reorder disjoint neighbouring operations, keeping visible geometry intact.
            swapped = copy.deepcopy(doc)
            ops = swapped["operations"]
            for i, (a, b) in enumerate(pairwise(ops)):
                if not np.any(
                    cv.dilate(operation_mask(a, 512), np.ones((21, 21), np.uint8))
                    & operation_mask(b, 512)
                ):
                    ops[i], ops[i + 1] = b, a
                    break
            else:
                raise ValueError("No disjoint pair for the order probe")
            for label, scene in [
                ("repeat", doc),
                ("off_canvas", clone),
                ("disjoint_reorder", swapped),
            ]:
                checks[label] = (
                    adapt(scene, args.style, 64, args.seed).tobytes()
                    == row[-1].tobytes()
                )
                ok &= checks[label]
        rows.append(row)
        results["scenes"][key] = checks
        print(
            key,
            "large",
            checks[str(args.size)]["pass"],
            "small",
            checks["64"]["pass"],
            "inspect values",
            checks["masses"].get("check_value_structure", False),
        )
    board(rows, args.out / "board.png")
    if args.compare:
        compare(args.compare, args.out, results)
    results.update(
        technical_pass=bool(ok), seconds=round(time.perf_counter() - start, 2)
    )
    (args.out / "checks.json").write_text(
        json.dumps(results, indent=2), encoding="utf8"
    )
    print("Board", args.out / "board.png", "Time", results["seconds"], "s")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
