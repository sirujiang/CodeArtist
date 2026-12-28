"""Optional proof boards, direct 64 px renders and diagnostic checks."""

import hashlib
import json

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw
from render import adapt


def assess(image, trace):
    from planning import operation_mask

    rgb = np.asarray(image)
    bg = np.array(list(bytes.fromhex(trace["background"].lstrip("#"))), dtype=np.int16)
    ys, xs = np.where(np.abs(rgb - bg).max(2) > 22)
    if not len(xs):
        raise ValueError("No visible pigment on this sheet")
    size = image.width
    margin = int(min(xs.min(), ys.min(), size - 1 - xs.max(), size - 1 - ys.max()))
    gray = cv.resize(
        cv.cvtColor(rgb, cv.COLOR_RGB2GRAY), (512, 512), interpolation=cv.INTER_LINEAR
    )
    owner = np.zeros((512, 512), np.int32)
    symbols = []
    warnings = []
    if margin == 0:
        warnings.append("touching edge")
    for i, op in enumerate(trace["operations"], 1):
        if op["omit"]:
            continue
        mask = operation_mask(op, 512)
        owner[mask > 0] = i
        if op["purpose"] == "symbol":
            symbols.append((i, op["id"], mask))
    checks = []
    for i, label, m in symbols:
        visible = owner == i
        share = visible.sum() / max(1, m.sum())
        # Local contrast is a cue only. The ring can include highlights and adjacent marks.
        r = max(3, round(512 / size))
        ring = (cv.dilate(m, np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0) & (m == 0)
        delta = (
            abs(float(np.median(gray[visible])) - float(np.median(gray[ring])))
            if ring.any() and visible.any()
            else 0.0
        )
        checks.append(
            {
                "id": label,
                "visible": round(float(share), 3),
                "contrast": round(delta, 1),
            }
        )
        if share < 0.15 or delta < 16:
            warnings.append(label + (" obscured" if share < 0.15 else " low contrast"))
    return {"margin": margin, "symbols": checks, "inspect": warnings}


def save_png(im, path, size):
    im.save(path)
    with Image.open(path) as png:
        if (
            png.mode != "RGB"
            or "transparency" in png.info
            or png.size != (size, size)
            or png.tobytes() != im.tobytes()
        ):
            raise ValueError(f"Opaque PNG verification failed: {path}")


def proof(out, items, index):
    n = len(items)
    cols = min(4, n)
    board = Image.new("RGB", (cols * 248, ((n + cols - 1) // cols) * 332), "#f3f2f0")
    text = ImageDraw.Draw(board)
    for i, item in enumerate(items):
        x, y = (i % cols) * 248 + 5, (i // cols) * 332 + 5
        text.rectangle((x, y, x + 237, y + 321), fill="white")
        with Image.open(out / item["png"]) as pic:
            pic.thumbnail((222, 222), Image.Resampling.LANCZOS)
            board.paste(pic, (x + 119 - pic.width // 2, y + 115 - pic.height // 2))
            small = pic.convert("L").resize((64, 64), Image.Resampling.LANCZOS)
            board.paste(small, (x + 128, y + 230))
        with Image.open(out / item["small"]) as thumb:
            board.paste(thumb, (x + 46, y + 230))
        text.text((x + 8, y + 301), item["id"] + " / " + item["style"], fill="#34384a")
    name = f"proof-{index:02}.png"
    board.save(out / name)
    return name


def render_proofs(a, out, docs, styles):
    for name in ["png", "small"]:
        (out / name).mkdir()
    items = []
    for key, doc in docs.items():
        expected = {op["id"] for op in doc["operations"] if op["purpose"] == "symbol"}
        src = f"source/{key}.py"
        digest = hashlib.sha256((out / src).read_bytes()).hexdigest()
        for style in styles:
            item = {
                "id": key,
                "style": style,
                "source": src,
                "sha256": digest,
            }
            for side, folder in [(a.size, "png"), (64, "small")]:
                if side == a.size and folder == "small":
                    item[folder] = item["png"]
                    item[folder + "_checks"] = item["png_checks"]
                    continue
                trace = {}
                im = adapt(doc, style, side, a.seed, hue=a.hue, trace=trace)
                item[folder] = f"{folder}/{key}-{style}.png"
                save_png(im, out / item[folder], side)
                check = assess(im, trace)
                present = {op["id"] for op in trace["operations"] if not op["omit"]}
                check["inspect"].extend(
                    label + " missing" for label in sorted(expected - present)
                )
                item[folder + "_checks"] = check
            items.append(item)
    boards = [
        proof(out, items[i : i + 12], i // 12 + 1) for i in range(0, len(items), 12)
    ]
    summary = {
        "size": a.size,
        "seed": a.seed,
        "hue": a.hue,
        "boards": boards,
        "items": items,
    }
    (out / "manifest.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf8"
    )
    return {
        "out": str(out),
        "boards": boards,
        "manifest": "manifest.json",
        "count": len(items),
        "inspect": [
            [o["id"], o["style"], k, o[k + "_checks"]["inspect"]]
            for o in items
            for k in ("png", "small")
            if o[k + "_checks"]["inspect"]
        ],
    }
