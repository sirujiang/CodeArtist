"""Prepare one shared illustration scene for all eight icon renderers."""

import json
from importlib import import_module

from render import ROOT


# These are brush settings for a full page, not eight different compositions.
def page_style(name):
    config = json.loads((ROOT / "styles" / f"{name}.json").read_text(encoding="utf8"))
    if name == "muji":
        config["brush"].update(outline=1.8, detail=1.0, minimum=0.95)
    if name == "sunday":
        config["ground"] = False
        config["pen"].update(
            outer=2.15, inner=1.35, rounding=1.3, swing=0.15, softness=0.24, wander=1.2
        )
    if name == "crayon":
        config["brush"].update(wobble=0.56, rim=3.6, retrace=0.53)
    if name == "pencil":
        config["pencil"].update(diameter=4.3, gap=1.8, rim=1.2, wander=0.8)
    return import_module(f"styles.{name}"), config
