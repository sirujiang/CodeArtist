"""Pool measurements by reference, retaining colour families and tonal support."""

import colorsys

import numpy as np


def light(c):
    return sum(w * n for w, n in zip((0.299, 0.587, 0.114), bytes.fromhex(c)))


def mix(a, b, f):
    return bytes(
        round((1 - f) * x + f * y) for x, y in zip(bytes.fromhex(a), bytes.fromhex(b))
    ).hex()


def chroma(c):
    return max(bytes.fromhex(c)) - min(bytes.fromhex(c))


def combine(reports):
    # Keep actual samples. Give each source one vote, regardless of resolution.
    areas = []
    families = {}
    for report in reports:
        areas.extend(
            dict(row, share=row["share"] / len(reports)) for row in report["areas"]
        )
        for row in report["accents"]:
            families.setdefault(row["hue"], []).append(row)
    accents = []
    for hue, rows in families.items():
        levels = []
        for i in range(3):
            samples = [bytes.fromhex(row["levels"][i]) for row in rows]
            levels.append(
                bytes(
                    np.rint(np.median([list(p) for p in samples], axis=0)).astype(
                        "uint8"
                    )
                ).hex()
            )
        accents.append(
            {
                "hue": hue,
                "levels": levels,
                "support": len(rows),
                "share": round(sum(r["share"] for r in rows) / len(reports), 6),
            }
        )
    return {
        "areas": sorted(areas, key=lambda r: -r["share"]),
        "accents": sorted(accents, key=lambda r: (-r["support"], -r["share"])),
        "reference_count": len(reports),
    }


def model(report):
    masses = report["areas"]
    families = report["accents"]
    chromatic = [row["levels"][1] for row in families]
    colors = [r["rgb"] for r in masses] + [c for row in families for c in row["levels"]]
    dark, lightest = min(colors, key=light), max(colors, key=light)
    if light(dark) > 72:
        dark = mix(dark, "211c1b", 0.86)
    if light(lightest) < 234:
        lightest = mix(lightest, "fffaf0", 0.88)
    night = sum(r["share"] for r in masses if light(r["rgb"]) < 65) > 0.55
    linework = sum(r["share"] for r in masses if light(r["rgb"]) > 235) > 0.48
    tones = [
        r["rgb"]
        for r in masses
        if 90 < light(r["rgb"]) < 224 and chroma(r["rgb"]) >= 16
    ]
    if night:
        # A dark background is not evidence that the entire subject should be ink.
        base = chromatic[0] if chromatic else masses[0]["rgb"]
        body = mix(base, lightest, 0.52)
    elif linework:
        body = lightest
    else:
        body = next(iter(tones or chromatic), masses[0]["rgb"])
        if light(body) < 96 or light(body) > 226:
            body = mix(body, lightest if light(body) < 96 else dark, 0.36)

    def hue_distance(c):
        def h(x):
            return colorsys.rgb_to_hsv(*bytes.fromhex(x))[0]

        return abs((h(c) - h(body) + 0.5) % 1 - 0.5)

    support = [c for c in tones + chromatic if abs(light(c) - light(body)) > 31]
    second = max(
        support,
        key=lambda c: hue_distance(c) + 0.004 * chroma(c),
        default=mix(body, dark, 0.54),
    )
    accent = max(
        chromatic[:8],
        key=lambda c: (
            chroma(c) + 45 * hue_distance(c) + 0.27 * abs(light(body) - light(c))
        ),
        default=dark,
    )
    if accent == second and len(set(chromatic)) > 1:
        accent = next(c for c in chromatic if c != second)
    palette = {
        "body": body,
        "secondary": second,
        "accent": accent,
        "dark": dark,
        "light": lightest,
        "shade": mix(second, dark, 0.54),
        "cream": mix(body, lightest, 0.85),
        "alternate": mix(second, lightest, 0.25),
    }
    # An accent often covers very little paper. Preserve it without sacrificing the main hue.
    if not night and not linework and hue_distance(second)>.15:
        if light(body)>174 and light(second)<152:
            palette["alternate"]=mix(second,lightest,.54)
        elif light(body)>174:
            palette["alternate"]=mix(second,dark,.09)
    roles = {
        "base": "body",
        "secondary": "secondary",
        "accent": "accent",
        "shade": "shade",
        "patch": "dark",
        "glint": "light",
        "cream": "cream",
        "ink": "dark",
        "gold": "accent",
        "leaf": "secondary",
        "water": "secondary",
        "skin": "cream",
        "blush": "accent",
    }
    return {
        "background": "ffffff",
        "outline": 4 if light(body) > 226 else 0,
        "palette": palette,
        "roles": roles,
        "source_tint": 0.08,
        "min_symbol_delta": 62,
    }
