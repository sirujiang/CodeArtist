"""Local dry gouache deposition. No subject geometry or reference overlays."""

import math
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .pigments import resolve_color, shade_field


def shape_paint(alpha, base, look, seed, scale, bbox, origin, coarse, rub):
    """Vary the contact around a contour in local, unclipped coordinates."""
    surface = look["surface"]
    role = look.get("color_role")
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    minor = min(w, h)
    if minor < 2 or role == "text":
        return alpha
    y, x = np.indices(alpha.shape, dtype=np.float32)
    u, v = (x + origin[0] - x0) / w, (y + origin[1] - y0) / h
    phase = (seed % 997) * (math.tau / 997)
    if role == "eye":
        # Mint outer paint and a dark pupil share the original eye silhouette.
        dist = ((u - 0.50) * 2) ** 2 + ((v - 0.50) * 2) ** 2
        rim = np.clip((dist - 0.31) * 6, 0, 1)[..., None]
        base[:] = base * (1 - rim) + np.float32([133, 180, 164]) * rim
        return alpha
    if role == "contour":
        base[:] = base * 0.54 + np.float32([81, 65, 75]) * 0.46
        return alpha
    if look.get("indigo_support"):
        # Deep indigo beneath the pale figures, laid in broad horizontal pulls.
        strokes = np.sin((v * h / max(0.1, scale)) / 3.8 + 1.8 * np.sin(u * 12 + phase))
        base[:] = 0.52 * base + 0.48 * np.float32([39, 52, 77])
        base += ((rub - 0.5) * 10 + strokes * 3)[..., None]
        return alpha
    if surface not in ("character", "vegetation", "food", "cloth"):
        return alpha
    # Rounded rises from a loaded brush and a much finer dry edge.
    amp = min(2.3 * scale, minor * 0.057)
    dx = amp * (
        0.63 * np.sin(10 * v + phase)
        + 0.36 * np.sin(22 * v - phase)
        + 0.32 * (rub - 0.5)
    )
    dy = amp * (
        0.66 * np.cos(9 * u - phase)
        + 0.33 * np.sin(21 * u + phase)
        + 0.36 * (rub - 0.5)
    )
    shifted = cv2.remap(
        alpha.astype(np.float32),
        (x + dx).astype(np.float32),
        (y + dy).astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    )
    # Paint dragged from top left, turning cool at the underside.
    edge = shifted - cv2.GaussianBlur(shifted, (0, 0), max(0.55, 3 * scale))
    drag = np.sin(v * 26 + np.sin(u * 5 + phase) * 1.25 + phase)
    tone = (0.5 - v) * 16 + (0.5 - u) * 7 + (rub - 0.5) * 9 + drag * 2.6
    base += tone[..., None] * [1.13, 0.94, 0.72]
    base -= np.maximum(edge, 0)[..., None] * [34, 44, 22]
    if surface == "character":
        # A rose-grey half tone on the underside of light gouache.
        base -= (
            np.clip((v - 0.45) * 1.9, 0, 1) * np.clip((base[..., 1] - 145) / 70, 0, 1)
        )[..., None] * [5, 20, 9]
    if surface == "vegetation":
        base += (coarse - 0.5)[..., None] * [24, 14, 6]
    return shifted


def paint_node(image, n, style, seed):
    rng = np.random.default_rng(seed)
    w, h = image.size
    scale = w / 1000
    if n["kind"] == "path":
        pts = n["points"]
        r = n.get("width_px", 2) / 2
        bbox = (
            min(x for x, y in pts) - r,
            min(y for x, y in pts) - r,
            max(x for x, y in pts) + r,
            max(y for x, y in pts) + r,
        )
    elif n["kind"] == "ellipse":
        bbox = n["box"]
    else:
        pts = n["points"]
        bbox = (
            min(x for x, y in pts),
            min(y for x, y in pts),
            max(x for x, y in pts),
            max(y for x, y in pts),
        )
    x0 = max(0, int(bbox[0]) - 4)
    y0 = max(0, int(bbox[1]) - 4)
    x1 = min(w, math.ceil(bbox[2]) + 5)
    y1 = min(h, math.ceil(bbox[3]) + 5)
    if x1 <= x0 or y1 <= y0:
        return
    size = (x1 - x0, y1 - y0)
    mw, mh = size
    # Subpixel coverage keeps rounded hand-drawn contours crisp, not blurred.
    aa = 3
    mask = Image.new("L", (mw * aa, mh * aa))
    d = ImageDraw.Draw(mask)
    if n["kind"] == "ellipse":
        d.ellipse(
            tuple(
                v * aa for v in (bbox[0] - x0, bbox[1] - y0, bbox[2] - x0, bbox[3] - y0)
            ),
            fill=255,
        )
    elif n["kind"] == "path":
        d.line(
            [((x - x0) * aa, (y - y0) * aa) for x, y in pts],
            fill=255,
            width=max(1, round(n.get("width_px", 2) * aa)),
            joint="curve",
        )
    else:
        d.polygon([((x - x0) * aa, (y - y0) * aa) for x, y in pts], fill=255)
    mask = mask.resize(size, Image.Resampling.LANCZOS)

    def noise(step):
        a = rng.integers(
            0,
            256,
            (max(2, math.ceil(mh / step)), max(2, math.ceil(mw / step))),
            dtype=np.uint8,
        )
        return (
            np.asarray(
                Image.fromarray(a).resize(size, Image.Resampling.BICUBIC), dtype=float
            )
            / 255
        )

    coarse = noise(max(8, 55 * scale))
    fine = noise(max(2, 4 * scale))
    rub = noise(max(3, 18 * scale))
    yy, xx = np.mgrid[:mh, :mw]
    a = np.asarray(mask)
    warped = (
        a[
            np.clip(yy + np.rint((rub - 0.5) * 1.4 * scale).astype(int), 0, mh - 1),
            np.clip(xx + np.rint((fine - 0.5) * 1.4 * scale).astype(int), 0, mw - 1),
        ]
        / 255
    )
    base = shade_field(size, n["role"], style, seed, n).astype(float)
    base += (coarse - 0.5)[..., None] * 12 + (fine - 0.5)[..., None] * 9
    if "_gouache" in n:
        warped = shape_paint(
            warped, base, n["_gouache"], seed, scale, bbox, (x0, y0), coarse, rub
        )
    layer = Image.fromarray(np.uint8(np.clip(base, 0, 255)))
    ld = ImageDraw.Draw(layer)
    amount = n.get("scumble", 0.5)
    density = int(mw * mh / (180 * max(0.4, scale * scale)) * amount)
    for _ in range(density):
        x = int(rng.integers(mw))
        y = int(rng.integers(mh))
        if coarse[y, x] < 0.36:
            continue
        delta = float(rng.uniform(-13, 14))
        c = tuple(np.uint8(np.clip(base[y, x] + delta, 0, 255)))
        length = float(rng.uniform(3, 18) * scale)
        tilt = float(rng.uniform(-0.5, 0.5))
        ld.line(
            (x, y, x + length, y + tilt * length),
            fill=c,
            width=max(1, int(rng.uniform(0.7, 2) * scale)),
        )
    dryness = float(n.get("dryness", 0.10))
    alpha = warped * (
        0.96
        - dryness
        * np.clip((fine - 0.42) * 3, 0, 1)
        * np.clip((coarse - 0.25) * 2, 0, 1)
    )
    alpha *= n.get("opacity", 1)
    mask = Image.fromarray(np.uint8(np.clip(alpha * 255, 0, 255)))
    softness = n.get("softness", style.get("edge_softness", 0.22)) * scale
    if softness:
        mask = mask.filter(ImageFilter.GaussianBlur(softness))
    image.paste(layer, (x0, y0), mask)
    edge = n.get("edge", style.get("default_edge"))
    if edge:
        ed = ImageDraw.Draw(image)
        color = tuple(resolve_color(edge, style).astype(int))
        width = max(1, round(n.get("edge_width", style.get("edge_width", 0.9)) * scale))
        if n["kind"] == "ellipse":
            ed.ellipse(bbox, outline=color, width=width)
        elif n["kind"] == "polygon":
            ed.line(pts + [pts[0]], fill=color, width=width, joint="curve")
