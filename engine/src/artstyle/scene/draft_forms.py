"""Interpret draft object geometry through registered, medium-specific form rules.

Input objects carry bounds, operation IDs and form intent, never finished edges.
Native painters remain responsible for brush deposition. No raster warp or mask.
"""

import copy
import math

import numpy as np

from ..api import describe
from .forms import clip, compile_form, describe_forms

LANGUAGES = {
    "garo": ("line_fill", 0.018),
    "saitou": ("rounded_oil", 0.012),
    "kurtis": ("broken_oil", 0.015),
    "garybunt": ("broken_oil", 0.022),
    "lashley": ("broken_oil", 0.018),
    "riona": ("rounded_oil", 0.018),
    "catherinecordasco": ("broken_oil", 0.018),
    "gordonhunt": ("broken_oil", 0.022),
    "cezanne": ("facets", 0.025),
    "kitagishi": ("round", 0.028),
}


def describe_draft_forms(style):
    language, strength = LANGUAGES[style]
    return dict(
        language=language,
        strength=strength,
        scope="object-local coherent contours; semantic radial and flow providers where available",
        pixel_postprocessing=False,
    )


def _round(p, passes):
    for _ in range(passes):
        q = np.roll(p, -1, axis=0)
        p = np.stack([p * 0.8 + q * 0.2, p * 0.2 + q * 0.8], axis=1).reshape(-1, 2)
    return p


def contour(points, box, language, strength, closed=True):
    p = np.array(points, float)
    lo = np.array(box[:2])
    span = np.maximum(np.array(box[2:]) - lo, 1e-7)
    q = (p - lo) / span
    if language in ("wash", "rounded_oil", "round", "ink", "botanical") and closed:
        q = _round(q, 2 if language in ("wash", "ink") else 1)
    if language in ("facets", "prism", "carved", "cut") and len(q) > 10:
        from ..core.cv import approx_poly_dp

        q = np.asarray(
            approx_poly_dp(q, 0.012 if language == "carved" else 0.025, closed),
            dtype=float,
        )
    if language == "orthogonal":
        q = np.round(q * 12) / 12
        out = []
        for a, b in zip(q, np.roll(q, -1, axis=0)):
            out.extend([a, [b[0], a[1]]])
        q = np.array(out)
    elif language == "geometric" and closed and len(q) > 20:
        center = q.mean(axis=0)
        radius = np.ptp(q, axis=0) / 2
        q = np.array(
            [
                center + radius * [math.cos(a), math.sin(a)]
                for a in np.linspace(0, math.tau, 36, endpoint=False)
            ]
        )
    elif language == "mechanical":
        q = np.round(q * 35) / 35
    elif language not in ("architectural", "pixel", "ornament", "point"):
        # One continuous object-local field deforms every constituent part together.
        x, y = q[:, 0].copy(), q[:, 1].copy()
        q[:, 0] += (
            strength * np.sin(y * 6.2 + x * 2.1) * (1 if language != "prism" else 2)
        )
        q[:, 1] += strength * 0.7 * np.sin(x * 7.3 - y * 2.4)
        if language == "prism":
            q[:, 0] += 0.1 * (q[:, 1] - 0.5)
    p = lo + q * span
    if language == "pixel":
        p = np.round(p * np.array([480, 270])) / np.array([480, 270])
    return clip(p.tolist()) if closed else np.clip(p, 0, 1).tolist()


def interpret_draft(document, style, *, seed=41):
    doc = copy.deepcopy(document)
    intent = doc.pop("form_intent", None)
    if not intent:
        return doc, dict(changed=False)
    profile = describe(style)
    language, strength = LANGUAGES[style]
    objects = intent["objects"]
    byop = {i: o for o in objects for i in o["operations"]}
    sourcegroups = doc.get("color_intent", {}).get("groups", {})
    groups = copy.deepcopy(sourcegroups)
    ops = []
    done = set()
    semantic = 0
    for original in doc["operations"]:
        obj = byop.get(original["id"])
        if obj is None:
            ops.append(original)
            continue
        oid = obj["id"]
        kind = obj["kind"]
        if kind in ("radial", "flow") and describe_forms(style)["supported"]:
            if oid in done:
                continue
            done.add(oid)
            spec = dict(
                id=oid,
                kind="citrus" if kind == "radial" else "flow",
                pigments={
                    k: "intent_" + k for k in ["base", "light", "accent", "dark"]
                },
            )
            if kind == "radial":
                spec.update(box=obj["bounds"], rotation=obj.get("rotation", 0))
            else:
                spec.update(spine=obj["spine"], width=obj.get("width", 18))
            generated = compile_form(spec, style, size=tuple(doc["size"]), seed=seed)
            semantic += 1
            for op in generated:
                role = {"intent_light": "highlight", "intent_dark": "contour"}.get(
                    op["pigment"], "paint"
                )
                groups[op["id"]] = {
                    "group": oid
                    + (
                        "/highlight"
                        if role == "highlight"
                        else "/contour"
                        if role == "contour"
                        else "/body"
                    ),
                    "role": role,
                }
                op["pigment"] = "primary"
                ops.append(op)
            continue
        op = copy.deepcopy(original)
        if op["kind"] not in ("fill", "stroke"):
            ops.append(op)
            continue
        op["points"] = contour(
            op["points"], obj["bounds"], language, strength, op["kind"] == "fill"
        )
        if len(op["points"]) < (3 if op["kind"] == "fill" else 2):
            continue
        # Quantization can collapse a short source stroke to a single point.
        if (
            op["kind"] == "stroke"
            and np.linalg.norm(np.diff(np.asarray(op["points"]), axis=0), axis=1).sum()
            < 1e-8
        ):
            continue
        visual = sourcegroups.get(op["id"], {}).get("role", "paint")
        if (
            language in ("wash", "ink", "broken_oil", "rounded_oil", "flowing_oil")
            and visual == "contour"
        ):
            # Replace a rigid solid silhouette with an open, pressure-modulated edge.
            op["kind"] = "stroke"
            op["width"] = 1.8 if language in ("wash", "ink") else 3.0
            op["points"] = op["points"][: max(2, int(len(op["points"]) * 0.88))]
            op["options"] = {
                k: v
                for k, v in op["options"].items()
                if k in profile["option_keys"]["stroke"]
            }
            if profile["pressure"] != "unsupported":
                op["pressure"] = [0.08, 0.85, 0.6, 0.12]
        if language == "line" and op["kind"] == "fill":
            op["kind"] = "stroke"
            op["points"] += op["points"][:1]
            op["width"] = 1.6
            op["options"] = {
                k: v
                for k, v in op["options"].items()
                if k in profile["option_keys"]["stroke"]
            }
            if op["id"] in groups:
                groups[op["id"]]["role"] = "contour"
        if (
            language in ("facets", "prism")
            and op["kind"] == "fill"
            and visual == "paint"
            and kind == "vessel"
            and op["id"] not in obj.get("protected_operations", [])
            and len(op["points"]) >= 5
        ):
            # Reconstruct glass as overlapping planar masses, rather than one silhouette.
            q = op["points"]
            center = np.mean(q, axis=0).tolist()
            for j in range(0, len(q), 2):
                face = copy.deepcopy(op)
                face["id"] += f"/plane{j}"
                face["points"] = [
                    center,
                    q[j],
                    q[(j + 1) % len(q)],
                    q[(j + 2) % len(q)],
                ]
                groups[face["id"]] = {"group": oid + f"/plane{j % 3}", "role": "paint"}
                ops.append(face)
        else:
            ops.append(op)
    doc["operations"] = ops
    if "color_intent" in doc:
        doc["color_intent"]["groups"] = {o["id"]: groups[o["id"]] for o in ops}
    return doc, dict(
        changed=True,
        style=style,
        language=language,
        semantic_objects=semantic,
        input_operations=len(document["operations"]),
        output_operations=len(ops),
    )


def add_form_detail(document, objects, style):
    """Optional native directional-mark module. Existing operations remain byte-identical."""
    doc = copy.deepcopy(document)
    doc.pop("color_intent", None)
    doc.pop("form_intent", None)
    profile = describe(style)
    language, _ = LANGUAGES[style]
    extra = []
    for obj in objects:
        if obj["kind"] not in ("radial", "vessel"):
            continue
        matches = [o for o in doc["operations"] if o["id"].startswith(obj["id"] + "/")]
        if not matches:
            continue
        paint = next(
            (
                o["pigment"]
                for o in matches
                if "highlight" in o["id"] or "pith" in o["id"]
            ),
            matches[-1]["pigment"],
        )
        x0, y0, x1, y1 = obj["bounds"]
        cx = (x0 + x1) / 2
        cy = (y0 + y1) / 2
        rx = (x1 - x0) * 0.5
        ry = (y1 - y0) * 0.5
        protected = [
            o
            for o in matches
            if any(o["id"].startswith(k) for k in obj.get("protected_operations", []))
            and o["kind"] == "fill"
        ]
        paths = []
        if obj["kind"] == "radial":
            for j in range(27):
                a = j * math.tau / 27 + 0.06
                paths.append(
                    [
                        [
                            cx + rx * r * math.cos(a + 0.08 * r),
                            cy + ry * r * math.sin(a + 0.08 * r),
                        ]
                        for r in np.linspace(0.32, 0.76, 8)
                    ]
                )
        else:
            for j in range(7):
                x = x0 + (x1 - x0) * (0.25 + j * 0.08)
                paths.append(
                    [
                        [
                            x + (x1 - x0) * 0.016 * math.sin(k * 0.5 + j),
                            y0 + (y1 - y0) * (0.38 + k * 0.055),
                        ]
                        for k in range(9)
                    ]
                )
        if protected:
            from shapely.geometry import LineString, Polygon
            from shapely.ops import unary_union

            obstacles = unary_union(
                [Polygon(o["points"]).buffer(0.004) for o in protected]
            )
            visible = []
            for path in paths:
                segments = LineString(path).difference(obstacles)
                for segment in (
                    [segments]
                    if segments.geom_type == "LineString"
                    else getattr(segments, "geoms", [])
                ):
                    if segment.geom_type == "LineString" and not segment.is_empty:
                        visible.append(list(segment.coords))
            paths = visible
        for j, path in enumerate(paths):
            opts = {}
            if "dry" in profile["option_keys"]["stroke"]:
                opts["dry"] = 0.25
            if "bend" in profile["option_keys"]["stroke"]:
                opts["bend"] = 0.18
            op = dict(
                id=obj["id"] + f"/form_detail/{j}",
                kind="stroke",
                points=np.clip(path, 0, 1).tolist(),
                width=0.7 if language in ("carved", "line", "pixel") else 1.3,
                pigment=paint,
                options=opts,
            )
            if profile["pressure"] != "unsupported":
                op["pressure"] = [0.08, 0.75, 1, 0.1]
            extra.append(op)
    doc["operations"] += extra
    return doc, dict(
        base_operations_unchanged=True,
        added_native_directional_marks=len(extra),
        opacity_or_noise_upgrade=False,
    )
