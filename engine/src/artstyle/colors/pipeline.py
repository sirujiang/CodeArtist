"""Semantic colour planning shared by all styles. No geometry or raster edits.

Authored source colours are immutable. A plan blends source and native style
colours in OKLab before pigment deposition; native palettes remain intact.
"""

import copy
import math

import numpy as np
from PIL import ImageColor

from .mixing import from_oklab, to_oklab

SCHEMA = "artstyle.authored.v1"
ROLES = {
    "base",
    "background",
    "subject",
    "accent",
    "shadow",
    "highlight",
    "contour",
    "detail",
    "eye",
    "text",
    "pattern",
    "patch",
    "flower",
    "paint",
}


def rgb(value):
    if isinstance(value, str):
        return list(ImageColor.getrgb(value))
    a = np.asarray(value)
    if (
        a.shape != (3,)
        or not np.issubdtype(a.dtype, np.number)
        or not np.isfinite(a).all()
        or np.any((a < 0) | (a > 255))
    ):
        raise ValueError("Expected RGB channels in [0,255] or a CSS colour")
    return np.rint(a).astype(int).tolist()


def representative(value):
    if isinstance(value, (list, tuple)) and value and isinstance(value[0], str):
        return np.rint(np.mean([rgb(c) for c in value], axis=0)).astype(int).tolist()
    return rgb(value)


def weight(value):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0 <= value <= 1
    ):
        raise ValueError("color_weight must be finite in [0,1]")
    return float(value)


def mix(source, target, amount):
    amount = weight(amount)
    if amount == 0:
        return rgb(source)
    if amount == 1:
        return rgb(target)
    return from_oklab(to_oklab(source) * (1 - amount) + to_oklab(target) * amount)


def style_color(style, source, semantic):
    """Native material hint only. Does not select the final scene colour."""
    from ..api import describe

    p = describe(style)
    palette = p["native_style"]["palette"]
    role = semantic.get("color_role", "base")
    name = semantic.get("object", semantic.get("object_type", ""))
    if name not in palette:
        name = semantic.get("material", "")
    if name not in palette:
        alias = {
            "background": "paper",
            "text": "ink",
            "contour": "ink",
            "eye": "ink",
            "shadow": "ink",
            "accent": "accent",
            "highlight": "paper",
        }.get(role, "primary")
        name = p["aliases"][alias]
    return name, representative(palette[name])


def compile_colors(document, style, *, color_weight=None, style_plan=None):
    """Compile authored intent; weight=1 uses original native pigment identities."""
    from ..api import describe
    from ..routing.appearance import resolve_appearance
    from ..scene.document import prepare_document
    from .source import plan_source
    from .selection import plan

    if document.get("schema") != SCHEMA:
        raise ValueError("Expected " + SCHEMA)
    amount = weight(
        document.get("color_weight", 0.4) if color_weight is None else color_weight
    )
    doc = prepare_document(document, style)
    profile = describe(style)
    sources = plan_source(doc)
    selected, allocation, lock = plan(doc, style, style_plan)
    report = {
        "schema": "artstyle.color-plan.v1",
        "style": style,
        "color_weight": amount,
        "policy_version": "reference-harmony-v2",
        "reference_allocation": allocation,
        "style_plan": lock,
        "operations": [],
        "warnings": copy.deepcopy(doc.get("diagnostics", [])),
    }
    ops = []
    from ..routing.appearance import sky_regions
    sky_extents = sky_regions(doc) if style == "riona" else {}
    light_x = None
    sky_light = None
    reflected_lights = []
    if style == "kurtis":
        for item in doc['operations']:
            semantic = item.get('semantic', {})
            if semantic.get('object') in ('moon','sun') or semantic.get('part') in ('moon','sun','sun_core'):
                points = item.get('points', [])
                if points:
                    light_x = (min(p[0] for p in points)+max(p[0] for p in points))/2
                    sky_light = dict(x=light_x,
                                     y=(min(p[1] for p in points)+max(p[1] for p in points))/2,
                                     radius=(max(p[0] for p in points)-min(p[0] for p in points))/2)
            kind = semantic.get('light_kind')
            light_id = semantic.get('object_id', item['id']) if kind == 'window' else item['id']
            already_collected = any(light['object_id'] == light_id for light in reflected_lights)
            if kind in ('lamp','window') and not semantic.get('part','').endswith('glow') and not already_collected:
                points = item.get('points', [])
                if points:
                    reflected_lights.append(dict(
                        object_id=light_id,
                        x=(min(p[0] for p in points)+max(p[0] for p in points))/2,
                        y=(min(p[1] for p in points)+max(p[1] for p in points))/2,
                        pigment=selected[item['id']]['native_pigment']))
    colors = []
    ids = set()
    for original in doc["operations"]:
        op = copy.deepcopy(original)
        identity = op["id"]
        if identity in ids:
            raise ValueError("Duplicate operation ID: " + identity)
        ids.add(identity)
        tags = op.pop("semantic", {})
        hint = op.pop("color_hint", {})
        if tags.get("color_role", "base") not in ROLES:
            raise ValueError("Unknown color_role")
        source = sources[identity]["rgb"]
        op.pop("source_color", None)
        material = op.pop("material", tags.get("material", "paint"))
        chosen = selected[identity]
        key = chosen["native_pigment"]
        target = chosen["rgb"]
        look, defaults = resolve_appearance(style, profile, op, tags, material, key)
        if style == "riona" and tags.get("object") == "wall" and tags.get("depth") == "background":
            look["background_wall"] = True
        if identity in sky_extents:
            look["sky_extent"] = sky_extents[identity]
        if style == "kurtis" and tags.get("depth"):
            look["depth"] = tags["depth"]
        if style == "kurtis" and look['surface'] in ('sky','water'):
            look["light_x"] = light_x
            if look["surface"] == "sky":
                look["sky_light"] = sky_light
            if look['surface'] == 'water':
                look['reflected_lights'] = reflected_lights
        if style == "riona" and "riona_dab_depth" in tags:
            depth = float(tags["riona_dab_depth"])
            if not math.isfinite(depth) or not 0 <= depth <= 1:
                raise ValueError("riona_dab_depth must be in [0, 1]")
            look["dab_depth"] = depth
        if style == "riona" and tags.get("riona_soft_accent"):
            look["soft_accent"] = True
        if style == "riona" and tags.get("riona_round_stroke"):
            look["round_stroke"] = True
        if style == "riona" and tags.get("riona_classic_dabs"):
            look["classic_dabs"] = True
        if tags.get("decorative_lights") is False:
            look["decorative_lights"] = False
        op["appearance"] = look
        op["options"] = defaults
        op.pop("opacity", None)
        op.pop("native_options", None)
        local = weight(tags.get("color_weight", amount))
        if local!=1:look["harmony_weight"]=local
        if "tones" in chosen:
            look["tones"] = [mix(source, tone, local) for tone in chosen["tones"]]
        final = mix(source, target, local)
        if local == 1:
            # Crucially: no fit_N, no colour model, no remapped native palette.
            op["pigment"] = key
        else:
            op["pigment"] = "fit_" + str(len(colors))
            colors.append(final)
        ops.append(op)
        report["operations"].append(
            {
                "id": identity,
                "semantic": tags,
                "color_hint": hint,
                "source": source,
                "source_rule": sources[identity]["rule"],
                "style_pigment": key,
                "style_color": target,
                "selection": chosen["reason"],
                "appearance": look,
                "brush_options": copy.deepcopy(defaults),
                "weight": local,
                "final": final,
            }
        )
    result = {
        "schema": "artstyle.document.v1",
        "size": doc.get("size", [1440, 810]),
        "operations": ops,
        "color_plan": report,
    }
    if colors:
        n = len(colors)
        result["color_model"] = {
            "schema": "artstyle.color-model.v1",
            "rgb": colors,
            "weights": [1 / n] * n,
            "neighbors": [{"indices": [i], "weights": [1.0]} for i in range(n)],
            "background_index": 0,
            "preserve_native": True,
        }
    return result, report
