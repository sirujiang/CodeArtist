"""Scene painting studies. Native marks form a colour study for successive
brush passes. Geometry is used for value grouping, never to crop the strokes.
"""

import math
import random

import cv2
import numpy as np
from PIL import Image

from . import illustration, surface_plans
from .brushwork import paint_pass, proposals
from .film_layers import Film
from .gordonhunt.marks import loaded_dab
from .kurtis.brush import broken_wave, oil_dab

SURFACES = (
    "other",
    "sky",
    "water",
    "vegetation",
    "architecture",
    "character",
    "metal",
    "cloth",
    "food",
    "ground",
    "light",
    "glass",
    "graphic",
)


def visible_surfaces(ops, w, h, *, ownership=False):
    labels = np.zeros((h, w), np.int32)
    groups = np.zeros(len(ops) + 1, np.uint8)
    for index, op in enumerate(ops, 1):
        look = op.get("appearance", {})
        options = op.get("options", {})
        if options.get("opacity", options.get("alpha", 255) / 255) < 0.4:
            continue
        name = look.get("surface", "other")
        if "glyph_weight" in op or look.get("color_role") in ("text", "eye"):
            name = "graphic"
        groups[index] = SURFACES.index(name) if name in SURFACES else 0
        if op["kind"] == "ellipse":
            x0, y0, x1, y1 = np.array(op["box"]) * [w, h, w, h]
            cv2.ellipse(
                labels,
                (round((x0 + x1) / 2), round((y0 + y1) / 2)),
                (round(abs(x1 - x0) / 2), round(abs(y1 - y0) / 2)),
                0,
                0,
                360,
                index,
                -1,
            )
        elif len(op.get("points", [])):
            pts = np.rint(np.asarray(op["points"]) * [w, h]).astype(np.int32)
            if op["kind"] == "stroke":
                cv2.polylines(
                    labels,
                    [pts],
                    False,
                    index,
                    max(1, round(op.get("width", 3) * w / 1000)),
                )
            else:
                cv2.fillPoly(labels, [pts], index)
    return (groups[labels], labels) if ownership else groups[labels]


def blur(field, radius):
    return cv2.GaussianBlur(field, (0, 0), max(0.45, radius))


def masses(shape, rng, scale):
    h, w = shape
    out = np.zeros(shape, np.float32)
    for n, gain in [(scale, 0.66), (scale * 3, 0.33), (scale * 8, 0.16)]:
        field = rng.standard_normal((max(2, round(n * h / w)), n)).astype(np.float32)
        out += cv2.resize(field, (w, h), interpolation=cv2.INTER_CUBIC) * gain
    return out


def mix(a, b, f):
    return a + (b - a) * f[..., None]


def study(rgb, labels, style, rng, lights):
    h, w = labels.shape
    unit = w / 960
    luma = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    broad = masses(labels.shape, rng, 7)
    small = masses(labels.shape, rng, 26)
    if style in ("catherinecordasco", "kitagishi", "lashley"):
        return illustration.plan(rgb, labels, style, broad, small)
    if style in ("garybunt", "riona", "saitou"):
        return surface_plans.plan(rgb, labels, style, broad, small, lights)
    sky, water, leaves, walls, body, metal, cloth, food, ground, lights, glass, _ink = [
        labels == i for i in range(1, 13)
    ]
    figure = body | metal | cloth | food | glass | leaves
    air = sky | water
    if style == "cezanne":
        # Planes turn from lemon and warm earth into blue-green shadow.
        # The coloured shadow projects from the visible silhouette onto its support.
        plane = blur(figure.astype(np.float32), 11 * unit)
        shadow = cv2.warpAffine(
            plane, np.float32([[1, 0, 16 * unit], [0, 1, 10 * unit]]), (w, h)
        )
        shade = np.maximum(shadow - plane, 0)
        target = mix(rgb, np.float32([20, 42, 68]), shade * 0.88)
        light = 0.52 * broad + 0.27 * small
        target += light[..., None] * np.float32([25, 21, 11])
        target = mix(target, np.float32([42, 122, 128]), sky * 0.35)
        target = mix(target, np.float32([10, 47, 51]), leaves * 0.44)
        # Push the two ends of the value scale in different hue directions.
        turn = np.clip((luma - 125) / 86, -1, 1) * figure
        target += turn[..., None] * np.float32([36, 22, 7])
        target += (cloth * (luma > 115))[..., None] * np.float32([20, 20, 17])
        target = mix(target, np.float32([12, 46, 67]), (walls & (luma < 118)) * 0.12)
        target = mix(
            target,
            np.float32([235, 154, 36]),
            (food & (rgb[:, :, 0] > rgb[:, :, 2])) * 0.24,
        )
        # Broken dark seams articulate the turning planes of solid objects.
        solids = (food | leaves | glass | body).astype(np.float32)
        rim = solids * (1 - blur(solids, 4 * unit))
        target = mix(target, np.float32([22, 41, 70]), np.minimum(0.79, 1.18 * rim))
        # Model local value steps in the solids, leaving broad planes quiet.
        body_tone = blur(luma, 7 * unit)
        turn = np.clip((luma - body_tone) / 48, -1, 1)
        target += (solids * turn)[..., None] * np.float32([24, 16, 6])
        return target, -0.87 + 0.44 * broad + 0.14 * small
    if style == "gordonhunt":
        # Paint backlit solids with indigo and viridian. A cushion of
        # cool half-light separates them from the high-key negative shapes.
        edge = blur((~air).astype(np.float32), 23 * unit)
        value = np.clip(
            0.58 + 0.29 * broad + 0.15 * small - 0.58 * edge + 0.0026 * (luma - 155),
            0,
            1,
        )
        field = mix(
            np.float32([32, 56, 96]),
            np.float32([121, 193, 246]),
            np.minimum(1, value * 1.65),
        )
        field = mix(
            field, np.float32([181, 250, 240]), np.clip((value - 0.49) * 2, 0, 1)
        )
        target = mix(rgb, field, air * 0.90)
        key = np.clip(0.20 + 0.0018 * luma + 0.13 * broad + 0.1 * small, 0.07, 0.79)
        target = mix(target, np.float32([13, 24, 50]), (1 - key) * (~air & ~lights))
        target = mix(target, np.float32([16, 26, 44]), (leaves | ground) * 0.49)
        rim = np.maximum(0, 1 - edge) * (~air)
        target = mix(target, np.float32([110, 204, 219]), rim * 0.54)
        target = mix(target, rgb, (body | cloth | food) * 0.31)
        target += ((~air) * small)[..., None] * np.float32([5, 9, 12])
        return target, 0.35 * broad
    # Night values share a low blue-violet key. Reserve the lightest
    # strokes for actual light sources and their paths across the water.
    night = np.float32([26, 30, 66])
    target = mix(
        rgb, night, (~air & ~lights) * np.clip(0.40 + 0.21 * broad, 0.19, 0.68)
    )
    target = mix(target, night, walls * 0.36)
    target += (sky * (0.76 * broad + 0.40 * small))[..., None] * np.float32(
        [27, 23, 21]
    )
    target += (sky | water)[..., None] * np.float32([6, 7, 13])
    target += (water * small)[..., None] * np.float32([9, 8, 10])
    target = mix(
        target,
        np.float32([243, 220, 161]),
        lights * (rgb[..., 0] - rgb[..., 2] > 24) * 0.25,
    )
    target = mix(target, rgb, (body | metal | cloth | food) * 0.32)
    target = mix(target, np.float32([45, 57, 102]), (walls & (luma < 90)) * 0.18)
    # A cool penumbra breaks up large, uniformly illuminated windows.
    core = blur(lights.astype(np.float32), 4 * unit)
    target = mix(
        target, np.float32([73, 64, 97]), lights * np.clip(0.59 - core * 0.61, 0, 0.55)
    )
    target += np.maximum(core - lights.astype(np.float32), 0)[..., None] * np.float32(
        [49, 26, 10]
    )
    warm = lights & (rgb[..., 0] - rgb[..., 2] > 24)
    target = mix(target, night, warm * np.clip(0.42 - 0.32 * small, 0.06, 0.68))
    return target, -0.3 + 0.52 * broad + 0.18 * small


def paint(image, ops, style, seed, *, report=None, plate=None):
    w, h = image.size
    unit = w / 960
    rng = np.random.default_rng(int(seed) & 0xFFFFFFFFFFFFFFFF)
    labels, owners = visible_surfaces(ops, w, h, ownership=True)
    if not labels.any():
        return image.copy()
    src = np.asarray(image, dtype=np.float32)
    if style == "garo":
        raw = src if plate is None else np.asarray(plate, dtype=np.float32)
        return illustration.print_plates(raw, labels, ops, owners, seed, report, image)
    lights = surface_plans.sources(ops, owners, labels)
    film = Film(image.size, style)
    target, flow = study(src, labels, style, rng, lights)
    if style == "riona":
        backplates = np.array(
            [False] + [bool(op["appearance"].get("background_wall")) for op in ops]
        )
        target = mix(target, src, backplates[owners] * 0.93)
    from ..colors.harmony import harmonize

    if style in ("kitagishi", "catherinecordasco"):
        target = illustration.focal_color(target, labels, owners, ops, style)
    elif style != "lashley":
        target = harmonize(target, labels, owners, ops, style)
    target = np.clip(target, 0, 255).astype(np.float32)
    grey = cv2.cvtColor(target, cv2.COLOR_RGB2GRAY)
    # A structure tensor integrates neighbouring edge orientations, so a
    # broken outline can be picked up again by the next brush load.
    sm = blur(grey, 2 * unit)
    dx = cv2.Sobel(sm, -1, 1, 0)
    dy = cv2.Sobel(sm, -1, 0, 1)
    a = blur(dx * dx - dy * dy, 4 * unit)
    b = blur(2 * dx * dy, 4 * unit)
    tangent = 0.5 * np.arctan2(b, a) + math.pi / 2
    edge = np.clip(np.sqrt(np.hypot(a, b)) / 95, 0, 1)
    turn = 0.5 * np.arctan2(np.sin(2 * (tangent - flow)), np.cos(2 * (tangent - flow)))
    angle = flow + turn * edge
    angle[labels == 2] *= 0.12
    # A lean, coloured wash leaves room for the body paint to establish value.
    tone = {
        "catherinecordasco": [229, 215, 179],
        "kitagishi": [195, 192, 161],
        "lashley": [63, 56, 80],
        "cezanne": [95, 105, 91],
        "gordonhunt": [24, 42, 76],
        "kurtis": [48, 47, 75],
        "garybunt": [108, 87, 71],
        "riona": [154, 108, 103],
        "saitou": [34, 71, 81],
    }[style]
    ground = 0.67 * blur(target, 6.5 * unit) + 0.33 * np.float32(tone)
    canvas = Image.fromarray(np.uint8(ground))

    passes = {
        "catherinecordasco": [(19, 51, 20, 1.0), (8, 22, 9, 0.65), (3.5, 9, 3, 0.29)],
        "kitagishi": [(14, 32, 18, 1.0), (6, 14, 8, 0.78), (3, 6, 3, 0.33)],
        "lashley": [(18, 40, 17, 0.86), (8, 18, 8, 0.70)],
        "garybunt": [(15, 35, 16, 1.0), (6.5, 16, 7, 0.86), (3, 8, 3, 0.44)],
        "riona": [(20, 63, 19, 1.0), (9, 28, 9, 0.56), (4, 10, 3, 0.21)],
        "saitou": [(16, 29, 14, 1.0), (8, 16, 6, 0.61), (3.5, 7, 3, 0.22)],
        "cezanne": [(17, 40, 18, 1.0), (8.2, 20, 9, 0.9), (3.3, 9, 3, 0.37)],
        "gordonhunt": [(11, 20, 15, 1.0), (5.3, 9, 7, 1.0), (2.6, 4, 3, 0.39)],
        "kurtis": [(11, 30, 11, 1.0), (5, 15, 4.7, 0.96), (2.6, 7, 2.2, 0.58)],
    }
    for stage, settings in enumerate(passes[style]):
        stats = paint_pass(
            canvas,
            target,
            labels,
            owners,
            ops,
            style,
            seed,
            stage,
            settings,
            angle,
            edge,
            film=film,
        )
        if report is not None:
            report.append(stats)
    # Retain narrow accents from the native brush study, particularly eyes,
    # lettering, reflected glints and rigging smaller than the final brush.
    amount = 0.08 + 0.38 * edge
    if style == "kurtis":
        amount[labels == 2] = 0.53
    if style == "riona":
        amount = np.where(
            labels == 1,
            0.96,
            np.where((labels == 4) | (labels == 9), 0.78, 0.58 + 0.34 * edge),
        )
    if style == "saitou":
        amount = np.where((labels == 1) | (labels == 2), 0.88, 0.56 + 0.34 * edge)
    if style == "garybunt":
        amount = 0.16 + 0.52 * edge
    if style == "catherinecordasco":
        amount = np.where((labels == 1) | (labels == 2), 0.87, 0.67 + 0.30 * edge)
    if style == "kitagishi":
        amount = 0.82 + 0.16 * edge
    if style == "lashley":
        amount = np.where(labels == 1, 0.69, 0.51 + 0.36 * edge)
    final = mix(np.asarray(canvas, np.float32), target, amount)
    detail = (labels == 5) | (labels == 6) | (labels == 7) | (labels == 8)
    final = mix(final, src, detail * edge * (0.09 if style == "saitou" else 0.33))
    if style == "gordonhunt":
        enamel = Image.fromarray(np.uint8(final.clip(0, 255)))
        # Separate high-key contacts from the darker interstices. Shape
        # and value respond to the underlying brush study at each location.
        pixels = enamel.load()
        for x, y, key, _, chance in proposals(
            owners, ops, max(1.3, 4.1 * unit), seed, 3
        ):
            px, py = x, y
            if pixels[x, y][1] > 223 or chance > max(0.035, (grey[y, x] - 82) / 116):
                continue
            if labels[y, x] not in (1, 2, 3):
                continue
            light = float(grey[y, x]) / 255
            leaf = labels[y, x] == 3
            if leaf:
                light = float(src[y, x, 1]) / 255
            if light < 0.31:
                continue
            r = random.Random(key)
            if r.random() > (0.34 if leaf else min(0.94, 0.02 + 1.14 * light**1.65)):
                continue
            size = unit * r.uniform(1.4, 7.8) * (0.68 + 0.54 * light)
            if leaf:
                color = r.choice([(70, 123, 122), (127, 181, 137), (166, 220, 171)])
            elif r.random() < 0.21 * light:
                color = r.choice([(255, 251, 210), (225, 255, 247), (207, 246, 255)])
            else:
                color = r.choice(
                    [
                        (139, 236, 242),
                        (123, 215, 250),
                        (163, 249, 238),
                        (98, 190, 241),
                        (133, 182, 243),
                    ]
                )
            r.fast_video = True
            loaded_dab(
                enamel,
                px,
                py,
                size * 1.14,
                size * 0.86,
                r.uniform(-0.74, 0.52),
                color,
                r,
                232,
            )
        final = np.array(enamel, dtype=np.float32)
    if style == "kurtis":
        # Silver accents are picked from the actual native reflection paths.
        silver = Image.fromarray(np.uint8(final.clip(0, 255)))
        pixels = silver.load()
        for x, y, key, _, chance in proposals(
            owners, ops, max(1.3, 3.4 * unit), seed, 3
        ):
            px, py = x, y
            if pixels[x, y][1] > 209:
                continue
            if (
                labels[y, x] == 10
                and grey[y, x] > 96
                and chance < 0.36
                and src[y, x, 0] - src[y, x, 2] > 24
            ):
                r = random.Random(key)
                oil_dab(
                    silver,
                    px,
                    py,
                    r.uniform(1.6, 5) * unit,
                    1.5 * unit,
                    r.choice(["#fff3b8", "#ecc282", "#fbfbe3"]),
                    r.uniform(-1, 1),
                    r,
                )
            if labels[y, x] != 2 or grey[y, x] < 153:
                continue
            r = random.Random(key)
            broken_wave(
                silver,
                px,
                py,
                r.uniform(3, 21) * unit,
                r.uniform(0.4, 1.5) * unit,
                r.choice([(238, 239, 202), (220, 241, 235), (160, 198, 214)]),
                r,
                215,
            )
        final = np.array(silver, dtype=np.float32)
    if style in ("garybunt", "riona", "saitou"):
        final = surface_plans.accents(
            final, style, lights, labels, owners, ops, seed, src
        )
    if style in ("catherinecordasco", "kitagishi", "lashley"):
        final = illustration.finish(
            final, src, labels, owners, ops, style, seed, lights
        )
    if style != "lashley":
        final = film.finish(final, unit, rng)
    if style == "garybunt":
        # Bend long ruler-straight joins by less than a brush width.
        yy, xx = np.indices(labels.shape, dtype=np.float32)
        dx = unit * (
            1.35 * np.sin(yy / (29 * unit)) + 0.65 * np.sin((xx + yy) / (11 * unit))
        )
        dy = unit * (
            1.6 * np.sin(xx / (47 * unit)) + 0.6 * np.cos((yy - xx) / (13 * unit))
        )
        final = cv2.remap(
            final, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
        )

    protected = (labels == 12) | (labels == 0)
    final[protected] = src[protected]
    return Image.fromarray(np.uint8(final.clip(0, 255)))
