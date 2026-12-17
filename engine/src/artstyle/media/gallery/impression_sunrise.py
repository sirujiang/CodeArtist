"""Veils of harbour mist, dry scumbles, broken reflected light."""

from .expressive import ramp, optical, flat, blur
import numpy as np
import cv2 as cv

title = "日出·印象"
version = "2.1"
accents = "ef552a db754d 274346 162d34 a7b1ab dea989 c2b798 648a8b"


def paint(p):
    s, v, x, y = p.s, p.val, p.x, p.y
    w, h = p.size
    u = p.u
    low = p.noise(8, 7)
    grain = p.noise(42, 67)
    # Chromatic depth from visible coverage and surface class.
    front = np.isin(s, [5, 6, 7, 8, 12])
    land = (s == 9) | (s == 3)
    sky = p.sky
    haze = blur(np.float32(sky), 9 * u)
    warmth = 0.6 - 0.56 * y * w / h + 0.09 * low + 0.036 * grain
    air = ramp(warmth, "396363 578283 8f9d9a b99981 e0ad93")
    rgb = ramp(v, "213937 3e6060 779291 b4ae99 cfc3ae")
    rgb[sky] = air[sky]
    rgb[land] = ramp(v[land], "284a4c 526f6d 7d9791 a8aba0")
    rgb[p.water] = ramp(
        (0.29 + 0.40 * y * w / h + 0.10 * low + 0.054 * grain)[p.water],
        "245153 457476 789997 9ba69b d1b291",
    )
    rgb[front] = ramp(
        np.clip((v[front] - 0.41) * 1.44 + 0.45, 0, 1),
        "101f22 173637 345252 83a09d d7c3a7",
    )
    rgb[s == 7] = ramp(v[s == 7], "0f2123 142f32 1d403f 597372 b3afa0")
    rgb[p.graphics] = p.rgb[p.graphics]
    # Only the most prominent emitters take the vermilion accent.
    n, ids, stats, centers = cv.connectedComponentsWithStats(p.lights.astype("uint8"))
    strengths = np.zeros(n, "f")
    if n > 1:
        areas = stats[1:, 4]
        strengths[1:] = (areas / max(500 * u * u, areas.max())) ** 1.65
        strengths[1:] *= np.clip(2.5 / np.sum(strengths[1:]), 0.28, 1)
    intensity = strengths[ids]
    rgb[p.lights] = ramp(intensity[p.lights], "c29b78 d88a61 f35b32 ff481e")
    if flat.get():
        return rgb
    veil = np.clip(0.24 + 0.09 * low - 0.32 * y + 0.10 * haze, 0.04, 0.42)
    veil[front | p.lights | p.water] *= 0.06
    veil[land] *= 0.61
    base = optical(rgb, air, veil)
    base = optical(
        base, blur(base, 6 * u), np.where(front | p.lights, 0.09, 0.32).astype("f")
    )
    base += ((0.8 + 2 * haze) * grain + low * 3)[..., None]
    # Broad brush dragged sideways, crossing strokes reserved for distant structures.
    a = -0.15 + 0.09 * p.noise(15, 9)
    a[p.water] = 0.03
    a[(s == 4) & (p.noise(18, 6) > 0.15)] = 1.52
    b = p.strokes(base, a, 52, 6, 1.8, 0.12, 13)
    b = 0.39 * b + 0.61 * base
    b = 0.68 * b + 0.32 * p.strokes(b, a, 25, 2.2, 1, 0.16, 16)
    # Recover form contrast from the pigment plan before dry-brush displacement.
    # A narrow dark deposit on the inside gives fine silhouettes some weight.
    area = np.bincount(p.ids.ravel())[p.ids] / (w * h)
    # Suppress seams between overlapping leaf clusters and structural fills.
    spans = np.zeros(len(p.ops) + 1, dtype="f")
    for k, op in enumerate(p.ops, 1):
        pts = op.get("points", [])
        if len(pts):
            spans[k] = np.ptp(np.asarray(pts)[:, 0])
    architecture = np.where(spans[p.ids] > 0.45, 0.20, 0.59)
    strength = np.select(
        [front, s == 4, s == 3, s == 9], [0.91, architecture, 0.71, 0.24], default=0
    ).astype("f")
    within = blur(np.float32(s == 3), 3 * u)
    contour = np.where(s == 3, np.clip((1 - within) * 3.5, 0.04, 1), 1).astype("f")
    edge = np.exp(-p.dist / 2.6)
    near = rgb - blur(rgb, 4 * u)
    wide = rgb - blur(rgb, 14 * u)
    b += (
        np.clip(0.48 * near + 0.52 * wide, -58, 58)
        * (0.09 + 0.56 * strength)[..., None]
    )
    b[front] += np.clip((v[front, None] - 0.52) * 58, -11, 27)
    b += (np.clip((v - 0.43) * 46, -16, 16) * strength)[..., None]
    load = np.clip(0.8 + 0.23 * grain + 0.15 * p.noise(128, 82), 0.3, 1.15)
    b = optical(
        b,
        np.float32([12, 39, 42]),
        strength * contour * load * (0.48 * edge + 0.12 * np.exp(-p.dist / 8)),
    )
    p.passes.append(dict(edge="broken cool contour", width=2.6))
    dx = (1.3 * p.noise(79, 58) + 0.95 * p.noise(307, 141)) * u
    dy = (1.2 * p.noise(67, 58) + 0.72 * p.noise(181, 156)) * u
    jitter = (1 - 0.77 * p.graphics) * (1 - 0.54 * strength)
    b = cv.remap(
        b,
        (x * w + dx * jitter).astype("f"),
        (y * w + dy * jitter).astype("f"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )
    # Tapered brush marks with an exposed streak of ground.
    r = np.random.default_rng(p.seed + 112)
    layer = b.astype("f").copy()

    def mark(i, j, L, k, col, angle):
        verts = np.float32(
            [
                [-0.59, 0],
                [-0.29, -0.4],
                [0.18, -0.48],
                [0.53, -0.08],
                [0.04, 0.03],
                [0.43, 0.21],
                [-0.12, 0.42],
            ]
        )
        verts *= L, k
        verts[:, 1] += verts[:, 0] * angle
        cv.fillPoly(layer, [np.int32(verts + [i, j])], col)

    for i, j in zip(r.integers(0, w, 3500), r.integers(0, h, 3500)):
        if not p.water[j, i] and not (land[j, i] and r.random() < 0.06):
            continue
        t = j / h
        c = r.choice(
            [
                [25, 61, 60],
                [37, 81, 84],
                [180, 166, 138],
                [78, 132, 132],
                [190, 178, 148],
            ]
        )
        mark(
            i,
            j,
            r.uniform(7, 41) * u * t,
            r.uniform(2, 6) * u * t,
            c.tolist(),
            r.normal(0, 0.09),
        )
    b = optical(b, layer, 0.52 * np.float32(p.water | land))
    for idx in np.argsort(-strengths)[:4]:
        power = strengths[idx]
        if power < 0.14:
            continue
        cx, cy = centers[idx]
        rad = np.sqrt(stats[idx, 4] / np.pi)
        glow = np.exp(-((x * w - cx) ** 2 + (y * w - cy) ** 2) / (rad * 1.7) ** 2)
        b = optical(b, np.float32([251, 102, 50]), 0.29 * glow * power)
        layer = b.copy()
        for j in np.arange(cy, h, 3.8 * u):
            i = cx + r.normal(0, rad * 0.15 + (j - cy) * 0.025)
            mark(
                i,
                j,
                r.uniform(5, 25) * u,
                r.uniform(2, 6) * u,
                [248, 102, 50],
                r.normal(0, 0.13),
            )
        b = optical(b, layer, 0.88 * power * np.float32(p.water))
    p.passes.append(dict(reflection_paths=int((strengths >= 0.14).sum())))
    return b + (p.paper * 5 + p.noise(270, 172) * 3)[..., None]
