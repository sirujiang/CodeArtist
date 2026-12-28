"""Estimate area colours and preserve small chromatic accents. Read-only image analysis."""

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageOps


def swatch(rgb):
    return bytes(np.clip(np.rint(rgb), 0, 255).astype(np.uint8)).hex()


def trim_bars(a):
    """Identify paired screen mattes only when the interior is visibly lighter."""
    opaque_black = (a[:, :, :3].max(axis=2) < 23) & (a[:, :, 3] > 245)

    def bounds(rows):
        n = len(rows)
        dark = rows.mean(axis=1) > 0.9
        interior = np.flatnonzero(~dark)
        if not len(interior):
            return 0, n
        l, r = int(interior[0]), int(interior[-1] + 1)
        if (
            min(l, n - r) > 0.012 * n
            and min(l, n - r) > 0.65 * max(l, n - r)
            and r - l > 0.4 * n
            and rows[l:r].mean() < 0.44
        ):
            return l, r
        return 0, n

    y0, y1 = bounds(opaque_black)
    x0, x1 = bounds(opaque_black[y0:y1].T)
    return x0, y0, x1, y1


def sample(path, roi=(0, 0, 1, 1), *, trim=False):
    with Image.open(path) as im:
        a = np.asarray(ImageOps.exif_transpose(im).convert("RGBA"))
    h, w = a.shape[:2]
    if trim:
        if tuple(roi) != (0, 0, 1, 1):
            raise ValueError("Use --roi or --trim-bars independently")
        left, top, right, bottom = trim_bars(a)
        roi = (left / w, top / h, right / w, bottom / h)
    x0, y0, x1, y1 = roi
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        raise ValueError("ROI must be normalized left top right bottom")
    if not trim:
        left, top, right, bottom = (
            int(x0 * w),
            int(y0 * h),
            int(np.ceil(x1 * w)),
            int(np.ceil(y1 * h)),
        )
    a = a[top:bottom, left:right]
    visible = a[:, :, 3] >= 96
    rgb = a[:, :, :3][visible]
    if not len(rgb):
        raise ValueError("No visible pixels in this region")
    rng = np.random.default_rng(41)
    src = rgb[rng.choice(len(rgb), min(len(rgb), 120000), replace=False)]
    # Quantize frequent colours in perceptual space, using actual RGB medians for the samples.
    lab = (
        cv.cvtColor(src.reshape(-1, 1, 3), cv.COLOR_RGB2LAB)
        .reshape(-1, 3)
        .astype(np.float32)
    )
    k = min(10, len(np.unique(lab, axis=0)))
    if k == 1:
        labels = np.zeros(len(src), int)
    else:
        cv.setRNGSeed(41)
        _, labels, _ = cv.kmeans(lab, k, None, (3, 40, 0.1), 3, cv.KMEANS_PP_CENTERS)
        labels = labels.ravel()
    masses = []
    for label in np.argsort(-np.bincount(labels)):
        group = src[labels == label]
        masses.append(
            {
                "rgb": swatch(np.median(group, axis=0)),
                "share": round(len(group) / len(src), 5),
            }
        )
    # Thin strokes may occupy too little area to earn a centroid.
    hsv = cv.cvtColor(src.reshape(-1, 1, 3), cv.COLOR_RGB2HSV).reshape(-1, 3)
    valid = (hsv[:, 1] >= 64) & (np.ptp(src, axis=1) >= 36)
    buckets = ((hsv[:, 0].astype(int) + 5) // 10) % 18
    accents = []
    for b in range(18):
        group = src[valid & (buckets == b)]
        if len(group) < max(1, len(src) * 0.00035):
            continue
        group = group[group.mean(axis=1).argsort()]
        levels = []
        for q in (0.15, 0.5, 0.90):
            start = int((len(group) - 1) * (q - 0.045))
            end = int((len(group) - 1) * (q + 0.045)) + 1
            levels.append(swatch(np.median(group[start:end], axis=0)))
        accents.append(
            {"hue": b * 20, "share": round(len(group) / len(src), 5), "levels": levels}
        )
    accents.sort(key=lambda x: -x["share"])
    gray = cv.cvtColor(a[:, :, :3], cv.COLOR_RGB2GRAY)

    def quantiles(x):
        return [float(round(float(v), 2)) for v in np.percentile(x, [10, 50, 90, 99])]

    # Noise on relatively quiet patches is a hint, not an ink prescription.
    quiet = visible & (
        cv.dilate(gray, np.ones((5, 5), np.uint8)).astype(int)
        - cv.erode(gray, np.ones((5, 5), np.uint8))
        < 30
    )
    residue = np.abs(
        gray.astype(np.float32) - cv.GaussianBlur(gray.astype(np.float32), (0, 0), 1.25)
    )
    # Interior high frequencies and strong contours are measured separately.
    core = (
        cv.erode(
            visible.astype("uint8"),
            np.ones((5, 5), np.uint8),
            borderType=cv.BORDER_CONSTANT,
            borderValue=0,
        )
        > 0
    )
    surface = quiet & core
    gx = cv.Sobel(gray, cv.CV_32F, 1, 0, ksize=3) / 8
    gy = cv.Sobel(gray, cv.CV_32F, 0, 1, ksize=3) / 8
    gradient = cv.magnitude(gx, gy)
    high = gradient[(gradient > 12) & core]
    valid_dir = (gradient > 1) & surface
    texture = {
        "edge_gradient": quantiles(high) if high.size else None,
        "edge_share": round(high.size / max(1, int(core.sum())), 4),
        "quiet_share": round(float(surface.sum() / max(1, visible.sum())), 4),
    }
    if valid_dir.sum() > 80:
        # Axial orientations, 0 and 180 degrees refer to the same line.
        angle = np.arctan2(gy[valid_dir], gx[valid_dir]) + np.pi / 2
        m = np.mean(np.exp(2j * angle))
        texture["alignment"] = round(float(abs(m)), 3)
        texture["axis_deg"] = (
            round(float(np.degrees(np.angle(m) / 2) % 180), 1)
            if abs(m) > 0.18
            else None
        )
    return {
        "texture": texture,
        "size": [w, h],
        "roi": list(roi),
        "pixel_bounds": [left, top, right, bottom],
        "trim_bars": trim,
        "visible_fraction": round(float(visible.mean()), 5),
        "method": "EXIF upright, alpha >= 96, seeded RGB sample, Lab clusters and independent 20 degree hue bins. Hex colours are sRGB. Accent levels p15/50/90. Gray and residual p10/50/90/99.",
        "areas": masses,
        "accents": accents,
        "gray": quantiles(gray[visible]),
        "quiet_residual": quantiles(residue[surface]) if surface.any() else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--roi", type=float, nargs=4, default=(0, 0, 1, 1))
    parser.add_argument(
        "--trim-bars", action="store_true", help="Ignore paired black screenshot bars"
    )
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = sample(args.image, args.roi, trim=args.trim_bars)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf8") as f:
            json.dump(result, f, indent=2)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
