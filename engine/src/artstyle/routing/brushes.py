"""Native brush defaults, shared by scene compilation and native authoring.
This module only consumes a profile and resolved pigment, never a scene painter.
"""
import numpy as np
from PIL import ImageColor

def native_options(profile, style, kind, pigment, material):
    lettering = material == "lettering"
    if lettering:
        material = "detail"
    p = profile
    key = pigment
    s = style
    opts = {}
    native = p["option_keys"].get(kind, [])
    if s == "cezanne":
        opts = dict(
            brush_size=5 if material == "detail" else 10,
            form={"kind": "ellipsoid"}
            if material in ("flower", "fur")
            else {
                "kind": "folds",
                "ridges": [
                    {"angle": 0.8, "offset": -0.2, "width": 0.3, "height": 0.18},
                    {"angle": 1.6, "offset": 0.4, "width": 0.25, "height": 0.14},
                ],
            }
            if material == "cloth"
            else {"kind": "plane", "flow": -0.65},
        )
    elif p["backend"] == "loaded_dabs":
        opts = dict(
            brush="fine"
            if material == "detail"
            else "water"
            if material == "water"
            else "mass",
            coverage=2.4,
        )
    elif s == "kitagishi":
        opts = dict(surface="flat", edge=None, softness=0.2)
    elif "surface" in native:
        opts = {"surface": "flat", "edge": None}
    if lettering:
        typography = p.get("typography", {})
        opts.update(typography.get("options", {}))
        if typography.get("light_options"):
            pigment = p["native_style"]["palette"][key]
            if isinstance(pigment, str):
                pigment = ImageColor.getrgb(pigment)
            if np.mean(pigment) > 170:
                opts.update(typography["light_options"])
    if p["backend"] == "reference_oil":
        opts["material"] = "lettering" if lettering else material
    return {k: v for k, v in opts.items() if k in native}

