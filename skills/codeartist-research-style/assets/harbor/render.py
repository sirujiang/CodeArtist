"""Render a named prototype or a freshly authored scene."""

import argparse
import importlib
import json
from pathlib import Path

from PIL import Image

from planning import analyze
from prototypes import HARBOR, REGISTRY, build

ROOT = Path(__file__).resolve().parent
STYLES = sorted(p.stem for p in (ROOT / "styles").glob("*.json"))


DEFAULT = STYLES[0] if STYLES else None


def _style(style):
    if style not in STYLES:
        raise ValueError(style)
    cfg = json.loads((ROOT / "styles" / f"{style}.json").read_text(encoding="utf8"))
    return importlib.import_module("styles." + style), cfg


def _prepare(doc, size, module, cfg, hue):
    if hue is not None:
        if "hue" not in cfg or not 0 <= hue < 360:
            raise ValueError("Choose a hue in [0, 360) for a hue-enabled style")
        cfg = {**cfg, "target_hue": hue}
    scene = analyze(doc, size)
    scene["background"] = cfg.get("background") or "ffffff"
    if hasattr(module, "plan"):
        module.plan(scene, cfg)
    return scene


def plan(doc, style=DEFAULT, size=768, *, hue=None):
    return _prepare(doc, size, *_style(style), hue)


def adapt(doc, style=DEFAULT, size=768, seed=41, *, trace=None, hue=None):
    layer, scene = _paint_layer(doc, style, size, seed, hue=hue)
    if trace is not None:
        trace.update(scene, style=style, seed=seed)
    return on_paper(layer, scene["background"])


def _paint_layer(doc, style, size, seed, *, hue=None):
    """Keep a working alpha channel for media that use negative space."""
    module, cfg = _style(style)
    scene = _prepare(doc, size, module, cfg, hue)
    active = [op for op in scene["operations"] if not op["omit"]]
    return module.apply({**scene, "operations": active}, cfg, size, seed), scene


def on_paper(image, background):
    """Flatten transparent working paint onto an opaque stock at export time."""
    stock = Image.new("RGB", image.size, "#" + background.lstrip("#"))
    stock.paste(image, mask=image.getchannel("A"))
    return stock


def render(key, size=768, style=DEFAULT, seed=41, *, hue=None, **params):
    return adapt(build(key, **params), style, size, seed, hue=hue)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("key", choices=[*REGISTRY, "harbor"])
    p.add_argument("--style", choices=STYLES)
    p.add_argument("--size", type=int, default=768)
    p.add_argument("--seed", type=int, default=41)
    p.add_argument("--out", type=Path, default=Path("out"))
    p.add_argument(
        "--trace", action="store_true", help="save geometry and paint decisions"
    )
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for key in HARBOR if a.key == "harbor" else [a.key]:
        for style in [a.style] if a.style else STYLES:
            trace = {} if a.trace else None
            im = adapt(build(key), style, a.size, a.seed, trace=trace)
            im.save(a.out / f"{key}-{style}.png")
            if trace is not None:
                (a.out / f"{key}-{style}.json").write_text(
                    json.dumps(trace, indent=2), encoding="utf8"
                )
