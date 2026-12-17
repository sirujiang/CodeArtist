"""Source colours resolved from authored semantic themes, independent of style."""

import copy

from .pipeline import representative

DEFAULT_THEME = {
    "default": "#B89B78",
    "roles": {
        "background": "#D5DFDA",
        "highlight": "#F1E8D4",
        "shadow": "#615F68",
        "contour": "#292C32",
        "detail": "#46434A",
        "eye": "#24252B",
        "text": "#292C32",
        "accent": "#C65C48",
    },
    "objects": {
        "sky": "#A4C7DA",
        "water": "#4F92AA",
        "leaf": "#60834E",
        "floor": "#99744F",
        "pelican": "#E8E4D7",
        "bicycle": "#55727F",
    },
    "materials": {
        "wood": "#9E7550",
        "leaf": "#60834E",
        "plant": "#60834E",
        "water": "#4F92AA",
        "metal": "#899CA1",
        "skin": "#D5A17D",
        "stone": "#92928B",
        "cloth": "#B65448",
        "linen": "#DDD8C6",
        "feathers": "#E8E4D7",
        "ceramic": "#BAC9C4",
        "fruit_skin": "#D8A74D",
        "plaster": "#B5C1AE",
        "wool": "#9C4E50",
        "ink": "#292C32",
    },
    "categories": {
        "plant": "#60834E",
        "food": "#D8A74D",
        "character": "#D8C8AD",
        "furniture": "#9E7550",
        "architecture": "#BBC4B8",
        "graphic": "#B65448",
    },
}


def source_color(tags, theme=None):
    """Resolve an authored semantic theme without consulting a target style."""
    config = copy.deepcopy(DEFAULT_THEME)
    for key, value in (theme or {}).items():
        if isinstance(value, dict):
            config.setdefault(key, {}).update(value)
        else:
            config[key] = value
    role = tags.get("color_role", "base")
    if role in config["roles"]:
        return representative(config["roles"][role]), "role:" + role
    for field, section in [
        ("object", "objects"),
        ("material", "materials"),
        ("category", "categories"),
    ]:
        key = tags.get(field, tags.get("object_type") if field == "object" else None)
        if key in config[section]:
            return representative(config[section][key]), field + ":" + str(key)
    return representative(config["default"]), "default"


def plan_source(document):
    result = {}
    for op in document["operations"]:
        tags = op.get("semantic", {})
        if "source_color" in op:
            result[op["id"]] = {
                "rgb": representative(op["source_color"]),
                "rule": "explicit_legacy_color",
            }
        else:
            color, rule = source_color(tags, document.get("source_theme"))
            result[op["id"]] = {"rgb": color, "rule": rule}
    return result
