"""Surface-specific colour studies and finishing marks for illustration media."""

import random

import cv2
import numpy as np
from PIL import Image
from .lashley.marks import dab

from ..core.contracts import seed_for
from .surface_plans import blur, mix


def plan(src, labels, style, broad, grain):
    unit = labels.shape[1] / 960
    sky, water, leaf, wall, body, metal, cloth, food, ground, light, glass, _ink = [
        labels == i for i in range(1, 13)
    ]
    if style == "catherinecordasco":
        # Let the blue wash show through large passages; keep opaque notes
        # of lemon and burnt orange on top. Shadows share the same violet.
        target = mix(src, np.float32([114, 139, 222]), sky * 0.65)
        target = mix(target, np.float32([66, 72, 142]), metal * 0.37)
        target = mix(target, np.float32([74, 78, 168]), water * 0.64)
        target = mix(target, np.float32([223, 188, 123]), (cloth | ground) * 0.17)
        target = mix(target, np.float32([105, 132, 55]), leaf * 0.40)
        target = mix(
            target,
            np.float32([245, 214, 58]),
            (food & (src[:, :, 0] > 180) & (src[:, :, 1] > 130)) * 0.51,
        )
        ochre = cloth & (src[..., 0] - src[..., 2] > 85)
        target = mix(target, np.float32([181, 91, 39]), ochre * 0.43)
        solids = leaf | food | body | metal | glass
        shadow = blur(solids.astype(np.float32), 2.1 * unit)
        shadow = cv2.warpAffine(
            shadow,
            np.float32([[1, 0, 12 * unit], [0, 1, 10 * unit]]),
            (src.shape[1], src.shape[0]),
        )
        target = mix(target, np.float32([85, 73, 110]), shadow * (~solids) * 0.34)
        target += (broad * 6 + grain * 3)[..., None] * np.float32([1, 0.94, 0.58])
        return target, np.where(sky | water, 0.06 * grain, 0.93 + 0.51 * broad)
    if style == "kitagishi":
        # The pale blue behind the figures is distinct from the green foliage.
        # Ornament comes exclusively from authored shapes.
        target = mix(src, np.float32([187, 215, 226]), sky * 0.64)
        target = mix(target, np.float32([99, 153, 181]), water * 0.48)
        target = mix(
            target, np.float32([68, 99, 79]), leaf * (src[..., 1] > src[..., 0]) * 0.44
        )
        target = mix(target, np.float32([42, 65, 83]), metal * 0.29)
        target = mix(target, np.float32([44, 64, 85]), ground * 0.34)
        target += (broad * 3 + grain * 2)[..., None]
        return target, -1.22 + 0.4 * broad
    # Keep the directional reflections from the native height field. Scumble
    # only the midtones, with cool shadows beside warm illuminated planes.
    target = mix(src, np.float32([103, 123, 195]), sky * 0.23)
    target += (broad * 6 + grain * 4)[..., None] * np.float32([1, 0.81, 0.58])
    return target, np.where(wall | ground, 1.52 + 0.25 * grain, -0.68 + 0.58 * broad)


def focal_color(rgb, labels, owners, ops, style):
    """Keep the subject's paper whites and coloured accents out of the ground glaze."""
    weight = np.asarray(
        [0.0] + [op["appearance"].get("harmony_weight", 1.0) for op in ops], np.float32
    )[owners]
    subject = np.isin(labels, (5, 7, 8))
    rgb = np.asarray(rgb, np.float32)
    value = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    red, green, blue = rgb.transpose(2, 0, 1)
    warm = (red - green > 26) & (red - blue > 36)
    target = rgb + (rgb - value[..., None]) * 0.22
    target += ((value - 115) * 0.12)[..., None]
    if style == "kitagishi":
        target = mix(target, np.float32([184, 35, 76]), (warm & (labels == 7)) * 0.64)
        target = mix(
            target, np.float32([253, 249, 244]), ((labels == 5) & (value > 187)) * 0.42
        )
    elif style == "catherinecordasco":
        target = mix(
            target,
            np.float32([255, 224, 42]),
            ((labels == 8) & (green > 154) & (red > 185)) * 0.56,
        )
    result = mix(rgb, target, subject * weight)
    return result


def print_plates(src, labels, ops, owners, seed, report, substrate=None):
    """Separate native inks without the old portrait-size scan and abrasion."""
    h, w = labels.shape
    unit = w / 960
    rng = np.random.default_rng(int(seed) & 0xFFFFFFFFFFFFFFFF)
    pixels = src.astype(np.float32)
    r, g, b = pixels.transpose(2, 0, 1)
    # Preserve unrecognised pigments and partially blended source colours.
    keys = [
        (15, 173, 231),
        (247, 46, 24),
        (255, 241, 16),
        (248, 245, 226),
        (18, 27, 26),
    ]
    inks = [
        (74, 169, 239),
        (238, 58, 36),
        (255, 236, 25),
        (252, 248, 233),
        (22, 20, 28),
    ]
    full = np.array(
        [0.0] + [o["appearance"].get("harmony_weight", 1.0) for o in ops], np.float32
    )[owners]
    masks = []
    for source, target in zip(keys, inks):
        plate = (r == source[0]) & (g == source[1]) & (b == source[2])
        masks.append(plate)
        pixels[plate] = target
    # Separate dark material from key ink, so spokes survive against shadow.
    roles = np.asarray([""] + [o["appearance"].get("color_role", "") for o in ops])[
        owners
    ]
    pixels[(labels == 6) & (roles == "shadow") & masks[4]] = inks[0]
    cloth = np.asarray(
        [False] + [o["appearance"].get("material") == "cloth" for o in ops]
    )
    pixels[(labels == 7) & cloth[owners] & masks[3] & (roles == "base")] = inks[1]
    # Small dark details on faces must separate from the blue field.
    tiny = [False]
    for op in ops:
        if op["kind"] == "ellipse":
            x0, y0, x1, y1 = op["box"]
            tiny.append(abs((x1 - x0) * (y1 - y0)) < 0.001)
        elif op["kind"] == "fill":
            extent = np.ptp(np.asarray(op["points"]), axis=0)
            tiny.append(extent.prod() < 0.001)
        else:
            tiny.append(False)
    pixels[(labels == 5) & masks[0] & np.asarray(tiny)[owners]] = inks[4]
    pixels[roles == "eye"] = inks[4]
    pixels[(labels == 5) & (roles == "highlight")] = inks[3]
    # Subtle paper pickup mostly on the blue field, clean ink on the key plate.
    fibre = rng.normal(0, 1, (h, w)).astype(np.float32)
    mottling = blur(fibre, unit * 1.25)
    gain = np.where(masks[0], 3.4, 1.3)
    pixels += (fibre * gain + 7 * mottling)[..., None]
    scuff = (fibre > 2.96) & masks[0]
    pixels[scuff] += [49, 33, 11]
    if report is not None:
        report.append(
            {"process": "spot_inks", "coverage_pixels": [int(m.sum()) for m in masks]}
        )
    # The native key line already carries a small independent registration offset.
    result = mix(src, pixels, full)
    result = blur(result, 0.48 * unit)
    ground = src if substrate is None else np.asarray(substrate)
    result[labels == 0] = ground[labels == 0]
    return Image.fromarray(np.uint8(result.clip(0, 255)))


def twilight(oil, src, labels, owners, ops, seed):
    """Scumble the masonry and break large luminous planes into groups of light."""
    from .brushwork import proposals

    unit = labels.shape[1] / 960
    value = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
    wall = (labels == 4) | (labels == 9)
    emitting = np.asarray([False] + [bool(op["appearance"].get("emission")) for op in ops])
    emit = (labels == 10) & emitting[owners] & (value > 115)
    spill = blur(emit.astype(np.float32), 24 * unit)
    near = np.clip(spill * 4, 0, 1)
    shade = np.clip((168 - value) / 92, 0, 1) * wall
    # The colour of the return light varies with the distance to a window.
    oil += shade[..., None] * (
        np.float32([-9, -4, 8]) + near[..., None] * [32, 15, -13]
    )
    if not wall.any() and not emit.any():
        return oil
    canvas = Image.fromarray(np.uint8(oil.clip(0, 255)))
    before = np.asarray(canvas, np.float32)
    for x, y, key, patch, chance in proposals(owners, ops, max(3, 8.5 * unit), seed, 6):
        if (
            not wall[y, x]
            or chance > (0.63 if labels[y, x] == 4 else 0.31)
            or value[y, x] > 164
        ):
            continue
        r = random.Random(key)
        warm = r.random() < 0.24 + 0.56 * near[y, x]
        shift = (
            r.choice([(50, 28, 5), (26, 6, -10), (56, 36, 17)])
            if warm
            else r.choice([(-20, -17, -8), (7, 15, 36), (-13, -10, 7)])
        )
        color = np.clip(oil[y, x] + np.float32(shift), 0, 255)
        angle = (1.49 if labels[y, x] == 4 and patch[1] % 3 else 0.08) + r.uniform(
            -0.28, 0.28
        )
        dab(canvas, x, y, unit * r.uniform(5, 17), color, angle, r)
    oil += (
        (np.asarray(canvas, np.float32) - before)
        * shade[..., None]
        * np.where(labels == 4, 0.62, 0.32)[..., None]
    )
    if not emit.any():
        return oil
    # Cool interstices between warm impasto clusters. Preserve fine bulbs.
    thick = (
        np.clip((blur(emit.astype(np.float32), 13 * unit) - 0.54) * 2.4, 0, 1) * emit
    )
    if not thick.any():
        return oil
    canvas = Image.fromarray(np.uint8(oil.clip(0, 255)))
    before = np.asarray(canvas, np.float32)
    for x, y, key, patch, chance in proposals(owners, ops, max(2, 6.4 * unit), seed, 8):
        if not thick[y, x] or chance > 0.62:
            continue
        r = random.Random(key)
        col = r.choice([(105, 82, 75), (83, 77, 86), (161, 97, 46), (188, 124, 53)])
        dab(canvas, x, y, unit * r.uniform(8, 17), col, r.uniform(-1.5, 1.5), r)
        for k in range(r.randint(1, 4)):
            a = r.uniform(-1.5, 1.5)
            color = r.choice([(255, 245, 163), (255, 255, 222), (255, 203, 79)])
            dab(
                canvas,
                x + unit * r.uniform(-6, 6),
                y + unit * r.uniform(-6, 6),
                unit * r.uniform(3, 9),
                color,
                a,
                r,
            )
    return oil + (np.asarray(canvas, np.float32) - before) * thick[..., None] * 0.59


def finish(rgb, src, labels, owners, ops, style, seed, lights):
    h, w = labels.shape
    u = w / 960
    if style == "catherinecordasco":
        # Irregular paint boundaries, with more drag along fabric and leaves.
        y, x = np.indices(labels.shape, dtype=np.float32)
        strength = (
            np.where((labels == 7) | (labels == 3), 2.9, 1.3).astype(np.float32) * u
        )
        dx = strength * (0.68 * np.sin(y / (24 * u)) + 0.25 * np.sin((x + y) / (6 * u)))
        dy = strength * (0.70 * np.sin(x / (35 * u)) + 0.25 * np.sin((x - y) / (9 * u)))
        return cv2.remap(
            rgb, x + dx, y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
        )
    if style == "kitagishi":
        return rgb
    # Native impasto already contains a specular lobe and a diffuse halo.
    # Preserve both in light, with broader second-pass strokes only in shade.
    value = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
    gleam = np.clip((value - 122) / 88, 0, 1)
    detail = np.isin(labels, (5, 6, 7, 8, 10))
    keep = np.maximum(gleam, np.where(detail, 0.91, 0.47))
    oil = mix(rgb, src, keep)
    oil = focal_color(oil.astype(np.float32), labels, owners, ops, style)
    oil += (oil - blur(oil, 1.55 * u)) * 0.24
    oil = twilight(oil, src, labels, owners, ops, seed)
    # Broken horizontal streaks below visible emitters, clipped to the
    # receiving plane. All taps for a given light share the same seed.
    plane = np.isin(labels, (2, 9))
    if not plane.any() or not lights:
        return oil
    canvas = Image.fromarray(np.uint8(oil.clip(0, 255)))
    original = np.asarray(canvas, np.float32)
    for name, cx, cy, rad in sorted(lights, key=lambda a: -a[3])[:48]:
        if rad < 3.5 * u:
            continue
        # Locate the plane behind occluders before clipping to visible pixels.
        reach = round(75 * u)
        band = plane[:, max(0, int(cx) - reach) : int(cx) + reach + 1]
        ys = np.flatnonzero((band.mean(axis=1) > 0.16) & (np.arange(h) > cy))
        if not len(ys):
            continue
        r = random.Random(seed_for(seed, name))
        length = min(h - ys[0], 7 * rad)
        for _ in range(min(86, round(4 * rad / u))):
            t = r.random() ** 1.6
            y = ys[0] + t * length
            x = cx + r.gauss(0, rad * (0.16 + 0.33 * t))
            size = r.uniform(1.5, 8) * u
            c = r.choice([(255, 228, 143), (236, 166, 71), (255, 247, 196)])
            if r.random() > t * 0.85:
                dab(canvas, x, y, size * 1.6, c, r.uniform(-0.6, 0.6), r)
    reflected = np.asarray(canvas, np.float32) - original
    return oil + (reflected * 0.54 + blur(reflected, 4 * u) * 0.49) * plane[..., None]
