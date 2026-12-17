"""Variable-pressure brush runs. Each mark and its ridge are generated from geometry."""

import numpy as np
import cv2 as cv
from .expressive import optical


def drag(p, base, theta, length, width, density, scatter, load, tint, mask=None):
    w, h = p.size
    rng = p.rng
    count = int(w * h * density / (p.u**2 * width * length))
    x = rng.integers(w, size=count)
    y = rng.integers(h, size=count)
    angle = theta[y, x] + rng.normal(0, scatter, count)
    scale = rng.uniform(0.42, 1.54, count)
    L = p.u * length * scale
    W = p.u * width * rng.uniform(0.5, 1.44, count)
    tangent = np.stack([np.cos(angle), np.sin(angle)], 1)
    normal = tangent[:, ::-1] * [-1, 1]
    pos = np.stack([x, y], 1)
    z = np.linspace(-0.5, 0.5, 7)
    bend = rng.normal(0, 0.48, (count, 1)) * W[:, None] * (1 - 4 * z * z)
    mid = (
        pos[:, None, :]
        + (L[:, None] * z)[..., None] * tangent[:, None, :]
        + bend[..., None] * normal[:, None, :]
    )
    half = (
        rng.uniform(0.28, 0.64, (count, 7))
        * [0.14, 0.84, 1, 1, 1, 0.75, 0.23]
        * W[:, None]
    )[..., None] * normal[:, None, :]
    poly = np.rint(np.concatenate([mid + half, (mid - half)[:, ::-1]], axis=1)).astype(
        "int32"
    )
    ridge = np.rint(mid - 0.48 * half).astype("int32")
    tone = rng.normal(size=(count, 1)) * np.asarray(tint)
    col = (base[y, x] + tone + rng.normal(0, load, (count, 1))).clip(0, 255)
    bright = (col + [23, 21, 16]).clip(0, 255).astype(int).tolist()
    out = base.clip(0, 255).astype("uint8")
    use = np.ones(count, bool) if mask is None else mask[y, x]
    for i, c in enumerate(col.astype(int).tolist()):
        if use[i]:
            cv.fillPoly(out, [poly[i]], c, cv.LINE_AA)
            if W[i] > 2.4:
                cv.polylines(out, [ridge[i, 1:6]], False, bright[i], 1, cv.LINE_AA)
    p.passes.append(dict(loaded_strokes=int(use.sum()), length=length, width=width))
    return out.astype("f")


def slip(p, c, amount):
    w, h = p.size
    scale = amount * p.u * (1 - 0.9 * p.graphics)
    dx = p.noise(49, 34) + 0.42 * p.noise(245, 174)
    dy = p.noise(49, 34) + 0.42 * p.noise(245, 174)
    return cv.remap(
        c,
        (p.x * w + dx * scale).astype("f"),
        (p.y * w + dy * scale).astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )


def pigment_planes(p, rgb, warm, cool, strength):
    """Keep pigment hue after value remapping, pair cool shade with sunlit colour."""
    chroma = p.rgb - p.val[..., None] * 255
    body = ~(p.sky | p.water | p.lights | p.graphics)
    rgb = rgb + chroma * (strength * body)[..., None]
    light = 0.51 * p.noise(7, 6) + 0.27 * p.noise(24, 17) + 0.16 * p.noise(73, 54)
    light += 0.48 * (p.val - 0.5)
    light = np.clip(light, -1, 1)
    rgb += np.maximum(light, 0)[..., None] * np.float32(warm)
    rgb += np.maximum(-light, 0)[..., None] * np.float32(cool)
    rgb[p.graphics] = p.rgb[p.graphics]
    return np.clip(rgb, 0, 255).astype("f")


def recover_edges(p, c, plan, ink, strength, atmosphere=0):
    """Return paint to the correct side of each boundary, preserving thin marks."""
    from .expressive import blur

    weight = np.exp(-p.dist / 1.65)
    delta = plan - blur(plan, 3.2 * p.u)
    seam = np.clip(plan + 0.58 * delta, 0, 255)
    distant = np.isin(p.s, [1, 2, 3, 4, 9])
    depth = 1 - atmosphere * distant
    c = optical(c, seam, weight * 0.84 * depth)
    # Use deeper pigment at silhouettes, less on internal brushwork.
    k = np.ones((3, 3), np.uint8)
    silhouette = cv.dilate(p.s, k) != cv.erode(p.s, k)
    inside = ~(p.sky | p.water | (p.s == 9))
    pulse = np.clip(0.91 + 0.13 * p.noise(154, 95), 0.6, 1)
    line = (
        strength
        * depth
        * pulse
        * (0.33 + 0.55 * silhouette + 0.12 * inside)
        * np.exp(-p.dist / 0.72)
    )
    c = optical(c, np.float32(ink), line)
    c[p.graphics] = plan[p.graphics]
    p.passes.append(dict(contour_strength=strength))
    return c
