"""Semantic appearance routing: no scene IDs, timelines or source-style branches."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

SURFACES = {
    "sky",
    "water",
    "vegetation",
    "ground",
    "architecture",
    "character",
    "cloth",
    "metal",
    "food",
    "glass",
    "graphic",
    "light",
}


@lru_cache(maxsize=32)
def policy(style):
    from ..api import describe

    descriptor = describe(style)
    data = descriptor.get("appearance_policy")
    if data is None:
        path = Path(__file__).resolve().parents[1] / "profiles" / style / "appearance_policy.json"
        data = json.loads(path.read_text(encoding="utf-8"))
    palette = descriptor["native_style"]["palette"]
    if set(data["groups"]) != SURFACES:
        raise ValueError("Incomplete appearance policy: " + style)
    for names in data["groups"].values():
        if not names or any(k not in palette for k in names):
            raise ValueError("Unknown appearance pigment: " + style)
    from ..colors.rules import validate_selection
    validate_selection(data['selection'], SURFACES)
    return data


def surface(tags, material="paint"):
    explicit = tags.get("surface")
    if explicit:
        if explicit not in SURFACES:
            raise ValueError("Unknown semantic surface: " + explicit)
        return explicit
    mat = tags.get("material", material)
    obj = tags.get("object", "")
    category = tags.get("category", "")
    if tags.get("color_role") == "text" or mat in ("lettering", "ink"):
        return "graphic"
    if category == "lighting" or obj in ("lamp", "lantern", "moon", "star"):
        return "light"
    if mat in ("sky", "water", "metal", "glass", "cloth"):
        return mat
    if mat in ("linen", "wool", "fabric"):
        return "cloth"
    if mat in ("leaf", "plant", "foliage", "bark"):
        return "vegetation"
    if mat in ("feathers", "fur", "skin"):
        return "character"
    if category in ("food", "fruit"):
        return "food"
    if mat in ("fruit_skin", "bread", "food"):
        return "food"
    if category == "character":
        return "character"
    if category == "vehicle":
        return "metal"
    if obj in ("ground", "floor", "road", "shore"):
        return "ground"
    if obj in ("sky", "water", "sea"):
        return "water" if obj == "sea" else obj
    return "architecture"


def light_colors(cfg, kind):
    """A style may share one light palette across all authored light kinds."""
    if not kind:
        return None
    colors = cfg.get("light_colors", {})
    return colors.get(kind, colors.get("*"))


def resolve_role(cfg,tags,material="paint"):
    group=surface(tags,material)
    role=tags.get('color_role','base')
    if role in ('base','paint'):
        role=cfg.get("part_roles",{}).get(tags.get("part"),role)
    if role in ('text','eye','contour'):
        group='graphic'
    elif light_colors(cfg,tags.get('light_kind')):
        group='light'
    return group,role


def appearance(style, tags, material, kind, points):
    cfg = policy(style)
    group,role=resolve_role(cfg,tags,material)
    light=group=='light' and role!='shadow'
    glossy = group in ("metal", "glass", "water")
    look = {
        "surface": group,
        "material": tags.get("material", material),
        "color_role": role,
        "emission": light,
        "highlight_strength": cfg[
            "specular_strength" if glossy else "highlight_strength"
        ],
    }
    if 'emission_strength' in tags:
        from ..colors.pipeline import weight
        look['emission_strength'] = weight(tags['emission_strength'])
    reflection = cfg.get("reflections", {}).get(group)
    if reflection is None and (tags.get("depth") == "background" or role == "background"):
        reflection = cfg.get("background_reflection")
    if reflection and group != "graphic" and kind != "stroke" and role in ("base", "background", "paint"):
        look["reflection"] = dict(reflection)
    if group == "water" and kind != "stroke" and role in ("base", "background", "paint") and cfg.get("water_marks"):
        look["water_marks"] = dict(cfg["water_marks"])
    return look


def sky_regions(document):
    """Shared vertical extent for large sky fills; clouds remain separate."""
    boxes = []
    for op in document['operations']:
        if op['kind'] != 'fill' or surface(op.get('semantic', {}), op.get('material', 'paint')) != 'sky':
            continue
        pts = np.asarray(op.get('points', []))
        if len(pts) < 3 or np.ptp(pts[:, 0]) < .55:
            continue
        boxes.append((op['id'], float(pts[:, 1].min()), float(pts[:, 1].max())))
    if not boxes:
        return {}
    extent = [min(b[1] for b in boxes), max(b[2] for b in boxes)]
    return {b[0]: extent for b in boxes}


def brush_options(style, op, look, profile, pigment):
    group = look["surface"]
    role = look["color_role"]
    kind = op["kind"]
    detail = (
        kind == "stroke"
        or role in ("text", "eye", "contour")
        or op.get("glyph_weight") is not None
    )
    material = {
        "vegetation": "leaf",
        "character": "fur",
        "architecture": "paint",
        "ground": "paint",
        "food": "flower",
        "graphic": "lettering",
        "light": "paint",
    }.get(group, group)
    if detail and group != "graphic":
        material = "detail"
    from .brushes import native_options

    result = native_options(profile, style, kind, pigment, material)
    points = op.get("points")
    if points is None and "box" in op:
        x0, y0, x1, y1 = op["box"]
        points = [[x0, y0], [x1, y1]]
    pts = np.asarray(points if points is not None else [[0, 0], [1, 1]])
    minor = float(np.min(np.ptp(pts, axis=0))) * 1000
    fine = detail or minor < 25
    if style == "catherinecordasco":
        result.update(
            material=material,
            brush="detail" if fine else "mass",
            coverage=5,
            length=3 if fine else 8,
            width=1.4 if fine else 3,
        )
    elif style == "cezanne":
        result.update(
            brush_size=1.8 if fine else 4,
            material="paint" if group == "food" else material,
        )
    elif style == "gordonhunt":
        result.update(
            brush="fine" if fine else ("water" if group == "water" else "mass"),
            coverage=3.2,
            length=1.4 if fine else 3,
            width=0.8 if fine else 1.8,
        )
    elif style == "garybunt":
        result.update(
            material=material, length=4 if fine else 10, width=1.4 if fine else 4
        )
    elif style == "kitagishi":
        result.update(surface="flat", edge=None, softness=0.12)
    elif style == "kurtis":
        result.update(
            brush="wave" if group == "water" else "oil",
            stroke_scale=0.45 if fine else 0.72,
        )
    elif style == "lashley":
        result.update(
            material=material,
            length=5 if fine else 13,
            coverage=1,
            spacing=40,
            luminous=look["emission"],
            lettering_glow=0.12 if look["emission"] else 0,
        )
    elif style == "riona":
        result.update(coverage=1, softness=0.001)
    elif style == "saitou" and kind != "stroke":
        result.update(brush="pigment", rough=0.1)
    allowed = profile["option_keys"].get(kind, [])
    return {k: v for k, v in result.items() if k in allowed}


def resolve_appearance(style, profile, op, tags, material, pigment):
    """Resolve one operation's complete target appearance before rendering."""
    look = appearance(style, tags, material, op["kind"], op.get("points", []))
    options = brush_options(style, op, look, profile, pigment)
    allowed = profile["option_keys"].get(op["kind"], [])
    opacity = op.get("opacity", op.get("options", {}).get("opacity"))
    if opacity is not None:
        if "opacity" in allowed:
            options["opacity"] = opacity
        elif "alpha" in allowed:
            options["alpha"] = round(255 * opacity)
    decorations = op.get("native_options", {})
    unsupported = set(decorations) - set(allowed)
    if unsupported:
        raise ValueError(f"{style}: unsupported decoration options: {sorted(unsupported)}")
    options.update(decorations)
    return look, options
