"""Crimson planes and brush-drawn indigo foliage."""

from .expressive import ramp, optical, flat
import cv2 as cv
import numpy as np

title = "红色的和谐"
accents = "ffbd20 ffe9ca 172953 264992 155338 da0130 2a1420"
version = "2.0"


def flourish(p, image, mask):
    h, w = mask.shape
    u = p.u
    r = np.random.default_rng(p.seed + 32)
    out = image.copy().astype("uint8")
    # A few large, asymmetrical gestures, selected by free space.
    space = cv.distanceTransform(
        np.pad(mask.astype("uint8"), 1)[1:-1, 1:-1], cv.DIST_L2, 5
    )
    yy, xx = np.indices((h, w), dtype="f")
    space = np.minimum(
        space, np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) + 0.018 * w
    )
    space *= 1 + 0.19 * p.noise(9, 6)
    t = np.linspace(0, 1, 35)[:, None]

    def ribbon(path, width, color, glint=False):
        tangent = np.gradient(path, axis=0)
        normal = (
            tangent[:, ::-1]
            * [-1, 1]
            / np.maximum(0.01, np.linalg.norm(tangent, axis=1, keepdims=True))
        )
        wide = (
            width
            * (0.13 + 0.87 * np.sin(t * np.pi) ** 0.72)
            * (1 + 0.06 * r.normal(size=t.shape))
        )
        poly = np.vstack([path + normal * wide, (path - normal * wide)[::-1]])
        cv.fillPoly(out, [np.rint(poly).astype("int32")], color, cv.LINE_AA)
        if glint:
            cv.polylines(
                out,
                [np.int32((path + normal * wide * 0.62)[4:-5])],
                False,
                (71, 82, 130),
                max(1, round(u * 1.7)),
                cv.LINE_AA,
            )

    def leaf(origin, ang, L, W):
        tangent = np.array([np.cos(ang), np.sin(ang)])
        path = origin + L * (
            t * tangent + 0.135 * np.sin(t * np.pi) * tangent[::-1] * [-1, 1]
        )
        ribbon(path, W, (28, 28, 53), True)

    count = 0
    for _ in range(9):
        _, rad, _, xy = cv.minMaxLoc(space)
        if rad < 40 * u:
            break
        count += 1
        R = np.clip(rad * 1.22, 69 * u, 158 * u)
        cx, cy = xy
        angle = r.uniform(-0.68, 0.68)
        rot = np.array(
            [[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]]
        )
        stem = np.hstack(
            [0.31 * np.sin(5.8 * t + 0.3) * r.choice([-1, 1]), 1.36 - 2.55 * t]
        )
        stem = np.array(xy) + R * stem @ rot
        ribbon(stem, 0.071 * R, (22, 21, 42), True)
        for k, side in [(6, -1), (14, 1), (22, -1), (28, 1)]:
            start = stem[k]
            q = t * r.uniform(4.4, 6.4)
            b = np.hstack(
                [
                    side * (1 - np.cos(q) * (1 - 0.81 * t)),
                    -np.sin(q) * (1 - 0.72 * t) - 0.28 * t,
                ]
            )
            path = start + R * r.uniform(0.48, 0.8) * b @ rot
            ribbon(path, 0.035 * R, (26, 24, 43), True)
            for j in [5, 11, 16]:
                a = path[j + 1] - path[j]
                leaf(path[j], np.arctan2(a[1], a[0]) - side * 0.85, 0.33 * R, 0.052 * R)
            if k in (14, 22):
                center = path[-1]
                for a in np.arange(6) * np.pi / 3:
                    leaf(center, a, 0.185 * R, 0.049 * R)
                cv.circle(
                    out,
                    np.int32(center),
                    max(1, int(R * 0.034)),
                    (232, 154, 48),
                    -1,
                    cv.LINE_AA,
                )
        dist = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
        space *= np.clip((dist / R - 1.42) / 0.9, 0, 1)
    p.passes.append(dict(ink_branches=count))
    return np.where(mask[..., None], out, image)


def paint(p):
    s, v = p.s, p.val
    field = p.sky | (s == 9)
    base = optical(
        p.rgb, ramp(v, "171528 241b32 53404c d27236 ffebcb"), np.full_like(v, 0.28)
    )
    base[field] = ramp(v[field], "850429 a10027 af0028 c30932")
    base[s == 3] = ramp(v[s == 3], "13222b 114138 1e6043 6b8f50")
    base[p.water] = ramp(v[p.water], "181e36 223465 315082 698aa0")
    base[p.lights] = [255, 194, 40]
    base[s == 5] = ramp(v[s == 5], "20192b 642d29 df9355 fff1d6 fff4e4")
    base[p.graphics] = p.rgb[p.graphics]
    # Broad, dark silhouettes separate complementary planes.
    area = np.bincount(p.ids.ravel())[p.ids]
    broad = (s == 4) & (area > v.size * 0.035) & (v < 0.58)
    base[broad] = ramp(v[broad], "102e31 215041 477353")
    if flat.get():
        return base
    c = flourish(p, base, field)
    ink = np.exp(-p.dist / 1.16) * np.clip(0.74 + 0.24 * p.noise(80, 46), 0, 1)
    c = optical(c, np.float32([31, 16, 29]), ink)
    d = p.noise(38, 25)
    e = p.noise(109, 74)
    jitter = (1 - 0.87 * p.graphics) * p.u
    xx = p.x * p.size[0] + jitter * (1.33 * d + 0.63 * e)
    yy = p.y * p.size[0] + jitter * (1.32 * p.noise(34, 27) + 0.64 * p.noise(108, 77))
    c = cv.remap(
        c, xx.astype("f"), yy.astype("f"), cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT
    )
    return (
        c
        + (p.paper * 6 + p.noise(21, 14) * 3 + e * 2 + p.noise(420, 240) * 3)[..., None]
    )
