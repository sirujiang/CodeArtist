"""One immutable reference distribution per style, independent of frame contents."""

from functools import lru_cache

import numpy as np

from ..core.cv import lab_to_rgb, rgb_to_lab
from .palette import style_color_model


@lru_cache(maxsize=32)
def reference(style):
    model = style_color_model(style)
    samples = rgb_to_lab(np.asarray(model["rgb"], np.float32)[None] / 255)[0]
    weight = np.array(model["weights"], float)
    if not np.isfinite(weight).all() or np.any(weight < 0) or weight.sum() <= 0:
        raise ValueError("Invalid reference weights for " + style)
    weight /= weight.sum()
    order = np.argsort(samples[:, 0])
    cdf = np.cumsum(weight[order]) - 0.5 * weight[order]
    curve = np.interp(np.linspace(0, 1, 101), cdf, samples[order, 0])
    # The mode of a smooth distribution does not depend on whether a
    # frequently used colour was split into multiple histogram entries.
    delta = samples[:, None] - samples[None, :]
    mass = np.exp(-np.sum(delta**2, axis=2) / (2 * 16**2)) @ weight
    dominant = samples[np.argmax(mass)]
    return samples, weight, curve, dominant


@lru_cache(maxsize=32)
def prior(style):
    from .selection import palette

    _, _, _, labs = palette(style)
    samples, weights, curve, dominant = reference(style)
    diff = labs[:, None, :] - samples[None, :, :]
    support = np.exp(-np.sum(diff * diff, axis=2) / (2 * 17**2)) @ weights
    rarity = -np.log(np.maximum(0.001, support / support.max()))
    return rarity, curve, dominant


def project(style, colors):
    """Continuous pigment affinity in Lab. No nearest-neighbour switch."""
    samples, weights, _, _ = reference(style)
    diff = colors[:, None, :] - samples[None, :, :]
    diff[:, :, 0] *= 1.28
    logits = np.log(weights[None, :] + 1e-12) - np.sum(diff**2, axis=2) / (2 * 17**2)
    probability = np.exp(logits - logits.max(axis=1, keepdims=True))
    return (probability @ samples) / probability.sum(axis=1, keepdims=True)


@lru_cache(maxsize=24)
def glaze_table(style):
    # Use a fixed RGB lattice and trilinear interpolation. Only the target
    # colour study is adjusted; the light, material and stroke passes follow.
    nodes = np.linspace(0, 1, 17, dtype=np.float32)
    rgb = np.stack(np.meshgrid(nodes, nodes, nodes, indexing="ij"), axis=-1).reshape(
        -1, 3
    )
    lab = rgb_to_lab(rgb[None])[0]
    shift = project(style, lab) - lab
    # Fade the ambient tint as the pigment gets more saturated.
    chroma = np.linalg.norm(lab[:, 1:], axis=1)
    shift *= np.clip((76 - chroma) / 37, 0.22, 1.0)[:, None]
    shift[:, 0] = np.clip(shift[:, 0] * 0.74, -19, 19)
    shift[:, 1:] = np.clip(shift[:, 1:], -26, 26)
    mapped = lab_to_rgb((lab + shift)[None])[0]
    return ((mapped - rgb) * 255).reshape(17, 17, 17, 3)


def harmonize(target, labels, owners, ops, style):
    """A shared ambient pigment for broad masses; reserve high chroma for accents."""
    table = glaze_table(style)
    strength = np.array(
        [0, 0.57, 0.49, 0.39, 0.51, 0.24, 0.26, 0.21, 0.21, 0.50, 0, 0.29, 0],
        np.float32,
    )
    amounts = [0.0]
    for op in ops:
        look = op.get("appearance", {})
        role = look.get("color_role")
        amounts.append(
            look.get("harmony_weight", 1.0)
            * (0.25 if role in ("highlight", "accent", "flower") else 1.0)
        )
    result = np.empty_like(target, dtype=np.float32)
    weights = np.asarray(amounts, np.float32)
    for y in range(0, len(target), 96):
        sl = slice(y, y + 96)
        v = np.clip(target[sl], 0, 255).astype(np.float32) * (16 / 255)
        i = np.minimum(v.astype(np.int32), 15)
        f = v - i.astype(np.float32)
        r, g, b = i.transpose(2, 0, 1)
        delta = np.zeros_like(v)
        for a in (0, 1):
            for c in (0, 1):
                for d in (0, 1):
                    fraction = (
                        (f[:, :, 0] if a else 1 - f[:, :, 0])
                        * (f[:, :, 1] if c else 1 - f[:, :, 1])
                        * (f[:, :, 2] if d else 1 - f[:, :, 2])
                    )
                    delta += table[r + a, g + c, b + d] * fraction[..., None]
        result[sl] = (
            target[sl] + delta * (strength[labels[sl]] * weights[owners[sl]])[..., None]
        )
    return result
