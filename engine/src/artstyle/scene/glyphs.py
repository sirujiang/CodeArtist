"""Font outlines used by scene authoring and native typography."""

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont


@lru_cache(maxsize=256)
def glyph_contours(text, font):
    from ..core.cv import extract_outer_with_holes

    f = None
    if font:
        try:
            f = ImageFont.truetype(font, 110)
        except OSError:
            try:
                from .authoring import resolve_font

                f = ImageFont.truetype(resolve_font(font), 110)
            except Exception:
                f = None
    if f is None:
        for cand in (
            "DejaVuSans.ttf",
            "Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ):
            try:
                f = ImageFont.truetype(cand, 110)
                break
            except OSError:
                pass
    if f is None:
        f = ImageFont.load_default(size=110)
    bb = f.getbbox(text)
    if bb[2] <= bb[0]:
        return []
    im = Image.new("L", (bb[2] - bb[0] + 6, bb[3] - bb[1] + 6))
    ImageDraw.Draw(im).text((3 - bb[0], 3 - bb[1]), text, font=f, fill=255)
    out = []
    for pts, holes in extract_outer_with_holes(np.array(im), simplify_eps=0.6):
        if len(pts) < 3:
            continue
        for hole in holes:
            if len(hole) >= 3:
                a, b = min(
                    ((a, b) for a in range(len(pts)) for b in range(len(hole))),
                    key=lambda q: sum(
                        (pts[q[0]][j] - hole[q[1]][j]) ** 2 for j in (0, 1)
                    ),
                )
                pts = (
                    pts[: a + 1]
                    + hole[b:]
                    + hole[:b]
                    + [hole[b], pts[a]]
                    + pts[a + 1 :]
                )
        out.append([[x / im.width, y / im.height] for x, y in pts])
    return out
