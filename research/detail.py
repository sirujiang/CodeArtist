"""Paint small marks without giving every dab a full icon border or glass bevel.

The base renderer handles the surfaces. A second pass uses the authored paths,
the visible layer order and the medium's own pigments. No input bitmap required.
"""

import cv2 as cv
import numpy as np
from PIL import Image
from planning import stream


def palette(name, cfg, scene):
    def rgb(h):
        return list(bytes.fromhex(h.lstrip("#")))

    if name == "muji":
        return [rgb(cfg["ink"]), [255] * 3]
    if name == "liquid":
        return [rgb(h) for h in cfg["apple"]["colors"].split()] + [
            [31, 42, 70],
            [255] * 3,
        ]
    if name == "tonal":
        from styles.tonal import _palette

        return list(_palette(cfg, cfg.get("target_hue", cfg["hue"])).values())
    if name in ("sunday", "linen"):
        return [rgb(h) for h in cfg["palette"].values()]
    if name == "wash":
        return [rgb(pair[1]) for pair in cfg["pigments"].values()] + [[255, 250, 236]]
    return [
        rgb(h)
        for tones in cfg["leads" if name == "pencil" else "sticks"].values()
        for h in tones
    ]


def apply(layer, operations, name, cfg, scene, size, seed):
    colors = np.array(palette(name, cfg, scene), dtype=np.float32)
    colors = colors[np.argsort(colors @ [0.299, 0.587, 0.114])]
    val = colors @ [0.299, 0.587, 0.114]
    rgb = np.array(layer.convert("RGB"), dtype=np.float32)
    a = np.array(layer.getchannel("A"), dtype=np.float32) / 255
    rgb = rgb * a[:, :, None] + (1 - a[:, :, None]) * 255
    # Occlusion is defined by the original order, even when ink is reserved white.
    owner = np.zeros((size, size), np.int32)
    scale = size / 512
    clips = {}
    requests = {op.get("clip") for op in operations}
    for i, op in enumerate(operations, 1):
        if op.get("fine"):
            continue
        q = np.rint(np.asarray(op["points"]) * scale).astype(np.int32)
        if op["kind"] == "surface":
            cv.fillPoly(owner, [q], i)
        else:
            cv.polylines(owner, [q], False, i, max(1, round(scale * op["width"])))
        if op["id"] in requests:
            clips[op["id"]] = cv.fillPoly(np.zeros_like(a, dtype=np.uint8), [q], 1)
    strength = {
        "pencil": 0.69,
        "linen": 0.61,
        "wash": 0.65,
        "muji": 0.68,
        "liquid": 0.54,
        "sunday": 0.66,
        "crayon": 0.69,
        "tonal": 0.8,
    }[name]
    rng = stream(seed, "fine-paper")
    grain = rng.standard_normal(owner.shape, dtype=np.float32)
    for i, op in enumerate(operations, 1):
        if not op.get("fine"):
            continue
        pts = np.array(op["points"]) * scale
        x, y = np.maximum(np.floor(pts.min(0)).astype(int) - 4, 0)
        x1, y1 = np.minimum(np.ceil(pts.max(0)).astype(int) + 4, size)
        if x >= x1 or y >= y1:
            continue
        r = np.s_[y:y1, x:x1]
        mask = np.zeros((y1 - y, x1 - x), np.uint8)
        line = op["kind"] == "line"
        dry = name in {"crayon", "linen", "wash", "pencil"}
        jitter = min(scale, op.get("tooth", 0) * scale) * (0.47 if dry else 0.12)
        if jitter and not line:
            pts += stream(seed, op["id"]).normal(0, jitter, pts.shape)
        q = np.rint((pts - [x, y]) * 16).astype(np.int32)
        if line:
            cv.polylines(
                mask, [q], False, 255, max(1, round(op["width"] * scale)), cv.LINE_AA, 4
            )
        else:
            cv.fillPoly(mask, [q], 255, cv.LINE_AA, 4)
        if dry:
            mask = cv.GaussianBlur(mask, (3, 3), max(0.45, scale * 0.35))
        if op.get("clip"):
            mask *= clips[op["clip"]][r]
        mask[owner[r] > i] = 0
        src = np.asarray(op["source_color"], np.float32)
        luminance = src @ [0.299, 0.587, 0.114]
        # Match both value and colour bias, preserving the limited ink set.
        if name == "muji":
            pigment = colors[int(luminance > (174 if op.get("clip") else 184))]
        elif name == "tonal":
            pigment = colors[np.argmin(abs(val - luminance))]
        else:
            target = src + (src - luminance) * 1.7
            pigment = colors[
                np.argmin(
                    ((colors - target) ** 2).sum(1) + 1.3 * (val - luminance) ** 2
                )
            ]
        alpha = mask.astype(np.float32) / 255 * op.get("opacity", 1)
        amount = strength
        if op.get("clip"):
            amount = 0.9 if name != "muji" else 0.46
        if name == "sunday" and not op.get("clip"):
            if line:
                pigment = colors[0] if luminance < 150 else colors[-1]
            elif op["feature"] == "dab":
                pigment = colors[-1] if luminance > 160 else colors[0]
        if line:
            amount = 0.67 if name == "sunday" else 0.88
        if (
            name != "muji"
            and not line
            and not op.get("clip")
            and op["feature"] != "dab"
        ):
            # Shadows and folds take their colour from the material below.
            warm = rgb[r]
            if luminance < 146:
                local = warm * 0.54 + colors[0] * 0.46
            elif luminance < 210:
                local = warm * 0.79 + colors[0] * 0.21
            else:
                local = warm * 0.42 + colors[-1] * 0.58
            mix = {
                "sunday": 0.98,
                "wash": 0.72,
                "linen": 0.62,
                "crayon": 0.83,
                "liquid": 0.6,
                "tonal": 0.26,
                "pencil": 0.7,
            }[name]
            pigment = local * mix + pigment * (1 - mix)
        if name == "muji":
            # Stipple intermediate values, leave open paper untouched.
            if not line and not op.get("clip"):
                amount = 0.25 if luminance < 205 else 0.45
            dot_y, dot_x = np.ogrid[y:y1, x:x1]
            if op.get("clip"):
                amount = 0.92 if luminance < 160 else 0.68
            if not line and 138 < luminance < 234:
                step = max(2, round(scale * 1.7))
                alpha *= (dot_x + dot_y // 2) % step < max(1, step // 2)
        if op["feature"] == "cast":
            amount = 0.25
        if dry:
            alpha *= np.clip(0.94 + 0.28 * grain[r], 0.12, 1)
        if name == "pencil":
            alpha[::4, :] *= 0.6
        if name == "liquid" and not op.get("clip") and not line:
            amount *= 0.5
        rgb[r] += (pigment - rgb[r]) * (alpha * amount)[..., None]
    return Image.fromarray(np.uint8(np.clip(rgb + 0.5, 0, 255))).convert("RGBA")
