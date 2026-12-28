"""Shared, JSON-serializable geometry analysis. Never modify the authored scene."""

import zlib
from collections import Counter

import cv2 as cv
import numpy as np


def stream(seed, label):
    return np.random.default_rng([seed, zlib.crc32(str(label).encode())])


def purpose(op):
    if op.get("purpose"):
        return op["purpose"]
    feature = op["feature"]
    if feature in {"eye", "lamp", "nose", "smile", "mouth", "iris", "nostril", "logo"}:
        return "symbol"
    if feature in {"toe", "rib", "seam", "divider", "clover", "catchlight", "brow"}:
        return "ornament"
    if op["kind"] == "line":
        return "structure" if op["width"] >= 14 else "line"
    if op["color_role"] in {"accent", "blush", "gold", "leaf"}:
        return "accent"
    return "body"


def operation_mask(op, side):
    pts = np.rint(np.asarray(op["points"])).astype(np.int32)
    mask = np.zeros((side, side), np.uint8)
    if op["kind"] == "surface":
        rings = [pts] + [np.rint(h).astype(np.int32) for h in op.get("holes", [])]
        cv.fillPoly(mask, rings, 1)
    else:
        cv.polylines(mask, [pts], False, 1, max(1, round(op["width"])))
    return mask


def analyze(doc, size):
    """Measure opaque ownership separately from paint order and transparency."""
    side = doc.get("space", 512)
    if side != 512 or size < 1:
        raise ValueError("Expected a 512-unit drawing and a positive output size")
    owner = np.zeros((side, side), np.int32)
    ops = []
    counts = Counter()
    for source in doc["operations"]:
        op = dict(source)
        op["feature"] = feature = op.get("feature") or op.get("part", "").lower()
        op["purpose"] = purpose(op)
        op["group"] = op.get("group", [])
        mask = operation_mask(op, side)
        x, y, w, h = cv.boundingRect(mask)
        if not w:
            continue
        if (
            not op.get("id")
            or str(op["id"]).startswith("paint")
            and str(op["id"])[5:10].isdigit()
        ):
            op["id"] = f"{feature}:{counts[feature]}"
        counts[feature] += 1
        span = min(w, h) if op["kind"] == "surface" else max(w, h)
        px = span * size / side
        # Only decorative details may disappear automatically.
        omit = op["purpose"] == "ornament" and px < 1.35
        covered = owner[mask != 0]
        beneath = np.bincount(covered).argmax()
        op.update(
            bounds=[x, y, w, h],
            area=int(covered.size),
            span_px=round(px, 3),
            under=ops[beneath - 1]["id"] if beneath else None,
            omit=omit,
            neighbors=[],
        )
        ops.append(op)
        if not omit:
            owner[mask != 0] = len(ops)

    visible = np.bincount(owner.ravel(), minlength=len(ops) + 1)
    for i, op in enumerate(ops, 1):
        op["visible"] = int(visible[i])
    # Count contacts in the final image, including background as the outside edge.
    padded = np.pad(owner, 1)
    edges = Counter()
    for a, b in [(padded[:-1], padded[1:]), (padded[:, :-1], padded[:, 1:])]:
        diff = a != b
        a, b = a[diff], b[diff]
        codes, freq = np.unique(
            np.minimum(a, b) * (len(ops) + 1) + np.maximum(a, b), return_counts=True
        )
        for code, n in zip(codes, freq):
            edges[divmod(int(code), len(ops) + 1)] += int(n)
    for (i, j), length in edges.items():
        if i:
            ops[i - 1]["neighbors"].append(ops[j - 1]["id"])
            ops[j - 1]["neighbors"].append(ops[i - 1]["id"])
        else:
            ops[j - 1]["outside"] = length
    return {
        **doc,
        "operations": ops,
        "size": size,
        "bounds": list(cv.boundingRect((owner > 0).astype("uint8"))),
        "area": int(np.count_nonzero(owner)),
    }


def stroke_width(op, size, width):
    """Set an output-space floor for identity marks and structural strokes."""
    floor = {"symbol": 1.05, "structure": 1.3, "line": 0.66}.get(op["purpose"], 0)
    return max(width, min(width * 2.1, floor * 512 / size))
